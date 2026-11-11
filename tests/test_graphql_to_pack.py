"""``scripts/graphql_to_pack.py`` — a GraphQL schema drafted into a pack.

One small schema carries each construct the drafter decides something about. The
property the rest stand on is the same as the OpenAPI drafter's: a draft compared
with the schema it came from differs in nothing.
"""

from __future__ import annotations

import importlib
import importlib.util
import json
import sys
from pathlib import Path

import httpx
import pytest
import respx
from pydantic import ValidationError

import charter.packs

_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


gql = sys.modules.get("graphql_schema") or _load("graphql_schema")
drafter = sys.modules.get("graphql_to_pack") or _load("graphql_to_pack")
drift = sys.modules.get("compare_pack_to_spec") or _load("compare_pack_to_spec")

SCHEMA = """
type Query {
  "List issues."
  issues(
    first: Int = 50, after: String, filter: IssueFilter, unread: Boolean @deprecated
  ): IssueConnection!
  "One issue."
  issue(id: ID!): Issue
  "Find anything."
  search(term: String!): [Result!]!
  return(id: ID!): Issue
  oldIssues: [Issue!]! @deprecated(reason: "Use issues.")
  "[Internal] Issues for staff."
  staffIssues: [Issue!]!
}
type Mutation {
  "Create an issue."
  issueCreate(input: IssueCreateInput!): IssuePayload!
}
type Issue { id: ID! title: String! state: IssueState labels(first: Int!): [String!] }
type IssueConnection { nodes: [Issue!]! pageInfo: PageInfo! }
type PageInfo { hasNextPage: Boolean! endCursor: String }
type IssuePayload { success: Boolean! issue: Issue }
type Label { id: ID! name: String! }
union Result = Issue | Label
enum IssueState { OPEN CLOSED }
input IssueFilter {
  "Matches the title."
  title: StringComparator
  state: IssueState
  and: [IssueFilter!]
}
input StringComparator @oneOf { eq: String, contains: String }
input IssueCreateInput {
  "The title."
  title: String!
  "Where it starts."
  state: IssueState = OPEN
  legacyField: String @deprecated
  "[Internal] The title as a Prosemirror document."
  titleData: String
}
"""


@pytest.fixture
def pack(tmp_path, monkeypatch):
    source = tmp_path / "schema.graphql"
    source.write_text(SCHEMA)
    root = tmp_path / "packs"
    root.mkdir()
    monkeypatch.setattr(charter.packs, "__path__", [*charter.packs.__path__, str(root)])
    argv = [str(source), "--pack", "gengql", "--endpoint", "https://api.x.test/graphql"]
    assert drafter.main([*argv, "--out", str(root / "gengql"), "--no-format"]) == 0
    importlib.invalidate_caches()
    module = importlib.import_module("charter.packs.gengql")
    module.configure(api_key="test")
    yield module
    for name in [m for m in sys.modules if m.startswith("charter.packs.gengql")]:
        del sys.modules[name]


def test_every_root_field_but_the_deprecated_and_the_internal_is_a_tool(pack):
    names = {tool.name for tool in pack.TOOLS}
    # `return` is a Python keyword, as one of Shopify's root queries is.
    assert names == {"issues", "issue", "search", "return_", "issue_create"}


def test_a_draft_compared_with_its_own_schema_differs_in_nothing(pack):
    report = drift.Report("gengql", "schema.graphql", None)
    drift.compare_graphql(report, list(pack.TOOLS), gql.parse_sdl(SCHEMA))
    assert (report.matched, report.tools) == (5, 5)
    assert report.findings == {}


def test_the_document_is_fixed_and_the_model_fills_only_variables(pack):
    document = pack.issue_create.static_body["query"]
    operation = gql.parse_document(document)
    assert (operation.kind, list(operation.variables)) == ("mutation", ["input"])
    schema = pack.issue_create.to_json_schema()["parameters"]
    assert "query" not in json.dumps(schema["properties"])
    # One level of a mutation payload, so the issue it made comes back.
    assert "issue {" in document and "success" in document


def test_a_connection_pages_by_its_cursor(pack):
    assert pack.issues.pagination is not None
    assert pack.issue.pagination is None
    document = pack.issues.static_body["query"]
    assert "pageInfo {" in document and "endCursor" in document
    # A field that needs an argument is not selected: there is no value to give it.
    assert "labels" not in document


def test_a_union_selects_its_typename_and_each_member_s_id(pack):
    document = pack.search.static_body["query"]
    assert (
        "__typename" in document and "... on Issue {" in document and "... on Label {" in document
    )


def test_the_schema_s_rules_reach_the_model_s_view(pack):
    schema = pack.issue_create.llm_schema()
    # @oneOf: exactly one comparator.
    issues = pack.issues.llm_schema()
    with pytest.raises(ValidationError, match="exactly one"):
        issues.model_validate({"variables": {"filter": {"title": {"eq": "a", "contains": "b"}}}})
    # An enum is closed.
    with pytest.raises(ValidationError):
        issues.model_validate({"variables": {"filter": {"state": "TRIAGE"}}})
    # A deprecated input is withheld, and a default is told rather than sent.
    fields = schema.model_json_schema()["$defs"]["IssueCreateInput_LLM"]["properties"]
    assert "legacyField" not in fields and "legacy_field" not in fields
    # What Linear's descriptions call internal is not drafted at all, nor is a
    # deprecated argument, which the document would otherwise name.
    assert "title_data" not in pack.types.IssueCreateInput.model_fields
    assert "unread" not in pack.queries.ISSUES
    assert "Defaults to `OPEN` when omitted." in json.dumps(fields)


@respx.mock
async def test_a_call_sends_the_document_and_camel_cased_variables(pack):
    route = respx.post("https://api.x.test/graphql").mock(
        return_value=httpx.Response(200, json={"data": {"issue": {"id": "i1", "title": "T"}}})
    )
    result = await pack.issue.ainvoke({"variables": {"id": "i1"}})
    body = json.loads(route.calls.last.request.content)
    assert body["variables"] == {"id": "i1"}
    assert body["query"] == pack.queries.ISSUE
    assert result == {"id": "i1", "title": "T"}


@respx.mock
async def test_graphql_s_errors_array_is_a_failure(pack):
    respx.post("https://api.x.test/graphql").mock(
        return_value=httpx.Response(200, json={"errors": [{"message": "Cannot query field"}]})
    )
    with pytest.raises(Exception, match="Cannot query field"):
        await pack.issue.ainvoke({"variables": {"id": "i1"}})
