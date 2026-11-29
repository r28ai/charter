"""``scripts/graphql_schema.py`` — a GraphQL schema, and a pack's documents, read.

The same small schema is written in the definition language and as an
introspection result, and both must read the same: Linear publishes the first,
Shopify answers the second.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


gql = sys.modules.get("graphql_schema") or _load("graphql_schema")

SDL = '''
schema { query: Query mutation: Mutation }

"""
An issue.
"""
type Issue implements Node {
  id: ID!
  "The title."
  title: String!
  priority: Int @deprecated(reason: "Use priorityLabel.")
  labels(first: Int = 50, after: String): LabelConnection!
}

interface Node { id: ID! }
type LabelConnection { nodes: [Label!]! pageInfo: PageInfo! }
type Label { id: ID! name: String! }
type PageInfo { hasNextPage: Boolean! endCursor: String }

enum IssueState {
  OPEN
  CLOSED @deprecated
}

"""
Filters issues.
"""
input IssueFilter {
  title: StringComparator
  and: [IssueFilter!]
  state: IssueState
}
input StringComparator @oneOf { eq: String, in: [String!] }
input IssueCreateInput { title: String!, teamId: String!, priority: Int = 0 }

union SearchResult = Issue | Label
scalar DateTime

type Query {
  issues(first: Int, after: String, filter: IssueFilter): IssueConnection!
  issue(id: String!): Issue
  search(term: String!): [SearchResult!]!
}
type IssueConnection { nodes: [Issue!]! pageInfo: PageInfo! }
type IssuePayload { success: Boolean! issue: Issue }
type Mutation { issueCreate(input: IssueCreateInput!): IssuePayload! }
extend type Query { viewer: Label }
directive @cacheControl(maxAge: Int) on FIELD_DEFINITION | OBJECT
'''


def test_the_definition_language_reads_every_kind_of_type():
    schema = gql.parse_sdl(SDL)
    issue = schema.types["Issue"]
    assert (issue.kind, issue.description, issue.interfaces) == ("OBJECT", "An issue.", ["Node"])
    assert issue.fields["title"].description == "The title."
    assert str(issue.fields["labels"].type) == "LabelConnection!"
    assert issue.fields["labels"].args["first"].default == "50"
    assert (issue.fields["priority"].deprecated, issue.fields["priority"].deprecation_reason) == (
        True,
        "Use priorityLabel.",
    )
    assert schema.types["IssueState"].enum_values == {"OPEN": False, "CLOSED": True}
    assert schema.types["StringComparator"].one_of
    create = schema.types["IssueCreateInput"].input_fields
    assert (create["title"].required, create["priority"].required) == (True, False)
    assert schema.types["SearchResult"].possible_types == ["Issue", "Label"]
    assert set(schema.root("query").fields) == {"issues", "issue", "search", "viewer"}
    assert schema.root("mutation").name == "Mutation"


def test_an_introspection_result_reads_as_the_same_schema():
    """Shopify's explorer endpoint answers an introspection query; Linear publishes
    the file. Both arrive at one model."""

    def ref(kind, name=None, of=None):
        return {"kind": kind, "name": name, "ofType": of}

    result = {
        "data": {
            "__schema": {
                "queryType": {"name": "QueryRoot"},
                "mutationType": None,
                "subscriptionType": None,
                "types": [
                    {
                        "kind": "OBJECT",
                        "name": "QueryRoot",
                        "description": None,
                        "fields": [
                            {
                                "name": "product",
                                "description": "One product.",
                                "args": [
                                    {
                                        "name": "id",
                                        "description": None,
                                        "type": ref("NON_NULL", of=ref("SCALAR", "ID")),
                                        "defaultValue": None,
                                    }
                                ],
                                "type": ref("OBJECT", "Product"),
                                "isDeprecated": False,
                                "deprecationReason": None,
                            }
                        ],
                    },
                    {
                        "kind": "ENUM",
                        "name": "ProductStatus",
                        "enumValues": [
                            {"name": "ACTIVE", "isDeprecated": False},
                            {"name": "UNLISTED", "isDeprecated": False},
                        ],
                    },
                ],
            }
        }
    }
    schema = gql.from_introspection(result)
    product = schema.root("query").fields["product"]
    assert (str(product.args["id"].type), product.args["id"].required) == ("ID!", True)
    assert schema.types["ProductStatus"].enum_values == {"ACTIVE": False, "UNLISTED": False}


@pytest.mark.parametrize(
    "knows, asked",
    [
        ({"isOneOf", "includeDeprecated"}, [True]),
        # Snapshot's, Apollo's, Open Targets': deprecated arguments, no `isOneOf`.
        ({"includeDeprecated"}, [True, False]),
        # AniList's, Sourcegraph's, Hasura's: neither.
        (set(), [True, False, False]),
    ],
    ids=["current", "no-oneof", "neither"],
)
def test_a_server_older_than_the_introspection_query_is_asked_its_own(monkeypatch, knows, asked):
    """15 of the corpus's 39 endpoints refuse a query naming a field their server
    predates, and nothing could be drafted from them. Each is asked again leaving
    out only the newest field it refused, so a server that deprecates arguments
    still says which: asked the oldest form at once, it would omit them."""
    import io
    import json
    import urllib.error

    schema = {"queryType": {"name": "Query"}, "types": [{"kind": "OBJECT", "name": "Query"}]}
    seen = []

    def urlopen(request, timeout=None):
        query = json.loads(request.data)["query"]
        seen.append("isOneOf" in query)
        unknown = [
            word
            for word in ("isOneOf", "includeDeprecated")
            if word not in knows
            and (word in query if word == "isOneOf" else "args(includeDeprecated" in query)
        ]
        if unknown:
            body = {"errors": [{"message": f"Cannot query {unknown[0]}."}]}
            raise urllib.error.HTTPError(
                request.full_url, 400, "Bad Request", {}, io.BytesIO(json.dumps(body).encode())
            )
        assert ("args(includeDeprecated" in query) == ("includeDeprecated" in knows)
        return io.BytesIO(json.dumps({"data": {"__schema": schema}}).encode())

    monkeypatch.setattr(gql.urllib.request, "urlopen", urlopen)
    assert gql.load_schema("https://api.test/graphql").query == "Query"
    assert seen == asked


def test_an_endpoint_that_answers_no_schema_says_why(monkeypatch):
    """One that refuses every form names the first refusal; one that answers a web
    page (Hashnode's) says so, not that JSON was expected at line 1."""
    import io
    import json

    def refusing(request, timeout=None):
        return io.BytesIO(json.dumps({"errors": [{"message": "Not authorised."}]}).encode())

    monkeypatch.setattr(gql.urllib.request, "urlopen", refusing)
    with pytest.raises(ValueError, match="Not authorised"):
        gql.load_schema("https://closed.test/graphql")
    monkeypatch.setattr(
        gql.urllib.request, "urlopen", lambda request, timeout=None: io.BytesIO(b"<!DOCTYPE html>")
    )
    with pytest.raises(ValueError, match="no JSON"):
        gql.load_schema("https://page.test/graphql")


def test_a_document_reads_as_the_operation_it_runs():
    operation = gql.parse_document(
        """
        query Issues($first: Int = 25, $after: String, $filter: IssueFilter) {
          issues(first: $first, after: $after, filter: $filter) {
            nodes { id title ...LabelParts state: priority }
            pageInfo { hasNextPage endCursor }
            ... on IssueConnection { __typename }
          }
        }
        fragment LabelParts on Issue { labels(first: 10) { nodes { name } } }
        """
    )
    assert (operation.kind, operation.name) == ("query", "Issues")
    assert {n: (str(t), d) for n, (t, d) in operation.variables.items()} == {
        "first": ("Int", "25"),
        "after": ("String", None),
        "filter": ("IssueFilter", None),
    }
    (top,) = operation.selections
    assert (top.name, top.args) == (
        "issues",
        {"first": "$first", "after": "$after", "filter": "$filter"},
    )
    nodes = top.children[0]
    fields = [(on, s.alias, s.name) for on, s in gql.selected(nodes.children, operation.fragments)]
    assert fields == [
        (None, None, "id"),
        (None, None, "title"),
        ("Issue", None, "labels"),
        (None, "state", "priority"),
    ]


def test_a_description_can_say_what_the_schema_does_not_publish():
    """Linear's convention: the tag opens the description, in either case."""
    schema = gql.parse_sdl(
        """
        type Query {
          "[Internal] For staff."
          staff(first: Int, "[INTERNAL] Sorted." sort: String): String
          "[Deprecated] Use issues."
          old: String
          "Issues, [Internal] or not."
          issues: String
        }
        enum State { OPEN "[Internal] Staff only." HIDDEN }
        """
    )
    query = schema.types["Query"]
    assert {n: f.offered for n, f in query.fields.items()} == {
        "staff": False,
        "old": False,
        "issues": True,
    }
    assert {n: a.offered for n, a in query.fields["staff"].args.items()} == {
        "first": True,
        "sort": False,
    }
    assert schema.types["State"].offered_values == ["OPEN"]


def test_a_block_string_loses_its_common_indentation():
    (token, _end) = gql.tokenize('"""\n    One.\n      Two.\n    """')
    assert token.value == "One.\n  Two."


@pytest.mark.parametrize(
    "text",
    ["type A { x: }", "query { a } query { b }", 'type A { x: String @deprecated(reason: "y" }'],
)
def test_what_does_not_parse_is_refused_rather_than_guessed(text):
    with pytest.raises(ValueError):
        gql.parse_sdl(text) if text.startswith("type") else gql.parse_document(text)
