"""
Conformance — properties every pack must have, checked mechanically.

The other test files check what a pack *does*. This one checks that a pack's
declarations are true, across all of them at once, without knowing anything
about any particular API.

It exists because of a pattern in this repository's own bug history. Six bugs
were found while writing the GitHub, Linear, Shopify and Docs packs. Five of the
six were silent — nothing raised, every call returned 200, and the whole suite
stayed green:

* every ``model_validator`` was dropped from the derived LLM view, so every
  ``oneof`` in the repository was enforced against the wire schema and never
  against the model's input;
* two Google packs sent snake_case query parameters, which Google ignores, so
  every filter was silently discarded;
* a Relay pagination could not reach ``pageInfo.hasNextPage`` and never
  terminated;
* a factory-level pagination labelled twenty-two retrieve and write endpoints
  with a cursor parameter they do not accept;
* failure detection was written into per-tool response handlers, where the
  first tool added without one reports a failed write as a success.

Every one of them is mechanically checkable, which is what the checks below do.

A test that only passes is doing nothing. Each check here was verified by
breaking the property on purpose and confirming it failed — nine of the ten
mutations tried were caught, and the tenth is named below as a known gap rather
than papered over.

Three properties this file deliberately does **not** check, because they are not
decidable from the declarations alone:

* **Whether ``more_field`` is needed.** Google omits ``nextPageToken`` on the
  last page, so the cursor fallback is correct there; a Relay connection sends
  one, so it is not. Rather than guess, the termination test checks the
  behaviour that matters, and requires ``more_field`` only where the cursor path
  says Relay.
* **Whether a declaration names the *right* key.** ``items_field="nope"`` is
  self-consistent: this file builds its fixtures from the same declaration it is
  checking, so it cannot tell a wrong key from a right one. Only a recorded
  response can, which is what the per-pack ``respx`` tests are for.
* **Whether a schema matches the vendor's current API.** That is drift, and it
  needs the published spec — GitHub's OpenAPI, Google's discovery documents,
  Linear's and Shopify's GraphQL SDL — rather than introspection.
"""

from __future__ import annotations

import asyncio
import importlib
import inspect
import json
import pkgutil
import re
import textwrap
import types
import typing
from typing import Any, Dict, FrozenSet, Iterator, List, Optional, Set, Tuple, Type

import pytest
from pydantic import BaseModel
from pydantic.alias_generators import to_camel
from tests._examples import example_problems
from tests._wire_sample import call_everything, listed, selected_paths

from charter.auth import StaticTokenProvider
from charter.execution.schema import LLMBase, should_include_field
from charter.tool import Tool
from charter.types import Mode
from charter.types.markers import Body, Gloss, Query, ServerDefault, Undocumented

PACK_NAMES = [
    "gmail",
    "gcalendar",
    "gsheets",
    "gdocs",
    "gdrive",
    "gforms",
    "slack",
    "github",
    "stripe",
    "linear",
    "shopify",
    "firecrawl",
    "notion",
    "granola",
    "tavily",
    "outlook",
    "luma",
    "elevenlabs",
]

PACKS = {name: importlib.import_module(f"charter.packs.{name}") for name in PACK_NAMES}


def _submodules(package):
    """Every module under a pack's ``types`` package, imported."""
    found = []
    path = getattr(package, "__path__", None)
    if path is None:
        return found
    for info in pkgutil.walk_packages(path, prefix=f"{package.__name__}."):
        try:
            found.append(importlib.import_module(info.name))
        except Exception:
            continue
    return found


GOOGLE_PACKS = ["gmail", "gcalendar", "gsheets", "gdocs", "gdrive", "gforms"]

ALL_TOOLS = [(name, tool) for name, pack in PACKS.items() for tool in pack.TOOLS]
PAGING_TOOLS = [(n, t) for n, t in ALL_TOOLS if t.pagination is not None]

# Endpoints that genuinely list, and are a POST because the query does not fit
# in a URL. Enumerated rather than inferred: see
# test_only_endpoints_that_page_declare_pagination.
POST_LIST_ENDPOINTS = {
    ("notion", "search"),
    ("notion", "data_sources_query"),
    # The agents that depend on any of a list of knowledge base documents.
    ("elevenlabs", "documents_get_bulk_agents"),
}

# PATCH endpoints that are an *operation* rather than a partial update of a
# resource, and whose argument is therefore mandatory: appending blocks with no
# blocks, or replacing a page's Markdown with no Markdown, are not requests with
# a sensible meaning. See test_a_patch_body_mandates_nothing.
PATCH_OPERATIONS = {
    ("notion", "blocks_children_append"),
    ("notion", "pages_update_markdown"),
}


def _ids(pairs):
    return [f"{pack}.{tool.name}" for pack, tool in pairs]


def _accepts(schema: Type[BaseModel], name: str) -> bool:
    """Whether ``schema`` accepts ``name``, allowing for the LLM view's aliases.

    A declaration may spell a field the way the *wire* spells it while the schema
    spells it snake_case — ``cursor_param="pageToken"`` against a ``page_token``
    field. The LLM view accepts both, so both are correct here.
    """
    fields = schema.model_fields
    if name in fields:
        return True
    return any(to_camel(field) == name for field in fields)


# -----------------------------------------------------
# Declarations must name something real
# -----------------------------------------------------


@pytest.mark.parametrize("pack, tool", PAGING_TOOLS, ids=_ids(PAGING_TOOLS))
def test_a_pagination_names_fields_the_schema_accepts(pack: str, tool: Tool):
    """A cursor with nowhere to go is a declaration that cannot be followed."""
    pagination = tool.pagination
    assert pagination is not None
    declared = [
        pagination.cursor_param,
        pagination.page_param,
        pagination.per_page_param,
    ]
    for param in [p for p in declared if p]:
        # A dotted param reaches into a nested argument; the root is the field.
        root = param.split(".")[0]
        assert _accepts(tool.args_schema, root), (
            f"{pack}.{tool.name} declares {param!r}, but its schema has no such "
            f"field: {sorted(tool.args_schema.model_fields)}"
        )


@pytest.mark.parametrize("pack, tool", ALL_TOOLS, ids=_ids(ALL_TOOLS))
def test_only_endpoints_that_page_declare_pagination(pack: str, tool: Tool):
    """Declared on a factory, pagination lands on every retrieve and write too.

    That was twenty-two wrong declarations across four shipped packs: a
    `balance_retrieve` advertising `starting_after`, a `chat_postMessage`
    advertising `cursor`. Harmless at runtime, and wrong — and anything built on
    the declaration inherits the error.

    A GET is the usual shape of a list, and a GraphQL query is a POST carrying a
    constant document, so those two pass on their own. The third shape is an API
    that lists through a POST because the query is too big for a URL — Notion's
    search and data source query take a whole filter tree in the body. Those are
    named here one at a time rather than admitted by a rule, because the point
    of this check is that a *write* cannot quietly claim to paginate, and
    "POST with a body" is every write there is.
    """
    if tool.pagination is None:
        return
    if (pack, tool.name) in POST_LIST_ENDPOINTS:
        return
    assert tool.method == "GET" or tool.static_body is not None, (
        f"{pack}.{tool.name} is a {tool.method} that declares pagination"
    )


@pytest.mark.parametrize("pack, tool", PAGING_TOOLS, ids=_ids(PAGING_TOOLS))
def test_a_pagination_walk_terminates(pack: str, tool: Tool):
    """The end of a list must be reachable, whatever the API's convention.

    Checked behaviourally rather than by inspecting `more_field`, because
    whether that field is needed depends on something no declaration records:
    Google omits its cursor on the last page, Relay sends one.
    """
    pagination = tool.pagination
    assert pagination is not None

    if pagination.style == "page":
        previous: Dict[str, Any] = {pagination.per_page_param: 2, pagination.page_param: 1}

        def wrap(items: List[Any]) -> Any:
            return {pagination.items_field: items} if pagination.items_field else items

        # It must advance while pages come back full...
        assert pagination.next_page_args(wrap([{"id": 1}, {"id": 2}]), previous) is not None, (
            f"{pack}.{tool.name} stops on a full page — it would read only page one"
        )
        # ...and stop when one comes back short or empty.
        assert pagination.next_page_args(wrap([{"id": 1}]), previous) is None
        assert pagination.next_page_args(wrap([]), previous) is None
        return

    # Cursor style. A last page arrives in one of two shapes, and which one
    # decides whether `more_field` is optional.
    assert pagination.next_page_args({}, {}) is None, (
        f"{pack}.{tool.name} does not stop when the cursor is absent"
    )

    # A Relay connection sends `endCursor` on its last page too, so the "a
    # non-empty cursor means another page" fallback never terminates against
    # one. `pageInfo` in the path is the reliable signal that this is Relay.
    if "pageInfo" in (pagination.cursor_field or ""):
        assert pagination.more_field, (
            f"{pack}.{tool.name} pages a Relay connection with no more_field. "
            f"Relay sends endCursor on the last page, so the cursor fallback "
            f"would walk forever — declare pageInfo.hasNextPage."
        )

    if pagination.more_field:
        exhausted = _nest(pagination.more_field, False)
        _merge(exhausted, _nest(pagination.cursor_field or "", "a-stale-cursor"))
        assert pagination.next_page_args(exhausted, {}) is None, (
            f"{pack}.{tool.name} keeps paging after the API said there is no more"
        )
        # And it must still advance while the API says there is more.
        live = _nest(pagination.more_field, True)
        _merge(live, _nest(pagination.cursor_field or "", "next-cursor"))
        assert pagination.next_page_args(live, {}) is not None, (
            f"{pack}.{tool.name} stops while the API says there is another page"
        )


GRAPHQL_PAGING_TOOLS = [
    (n, t)
    for n, t in PAGING_TOOLS
    if isinstance(t.static_body, dict) and isinstance(t.static_body.get("query"), str)
]


@pytest.mark.parametrize("pack, tool", GRAPHQL_PAGING_TOOLS, ids=_ids(GRAPHQL_PAGING_TOOLS))
def test_a_graphql_tool_selects_what_it_pages_by(pack: str, tool: Tool):
    """A GraphQL tool sends a fixed document, and the cursor it pages by comes
    back only if the document asks for it. The drafter wrote 1,417 tools paging
    by `pageInfo.endCursor` without selecting `pageInfo` (Relay connections with
    `edges` and no `nodes`: Saleor's, Braintree's, Atlassian's): the walk could
    not take a second step, and the first returned no items."""
    pagination = tool.pagination
    assert pagination is not None and isinstance(tool.static_body, dict)
    paths = selected_paths(tool.static_body["query"])
    for field in [f for f in (pagination.cursor_field, pagination.more_field) if f]:
        assert field in paths, (
            f"{pack}.{tool.name} pages by {field!r}, which its document does not select"
        )


def _nest(path: str, value: Any) -> Dict[str, Any]:
    """Build the smallest response body that puts ``value`` at ``path``.

    ``"pageInfo.hasNextPage"`` -> ``{"pageInfo": {"hasNextPage": value}}``, and
    ``"data[-1].id"`` -> ``{"data": [{"id": value}]}`` — a bracketed segment
    means a list, which is how Stripe's derived cursor is written.
    """
    if not path:
        return {}
    built: Any = value
    for segment in reversed(path.split(".")):
        key, bracket, _ = segment.partition("[")
        if bracket:
            built = [built]
        built = {key: built}
    return built


def _merge(target: Dict[str, Any], extra: Dict[str, Any]) -> None:
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            _merge(target[key], value)
        else:
            target[key] = value


# -----------------------------------------------------
# Failure detection belongs to the contract layer
# -----------------------------------------------------


@pytest.mark.parametrize("pack", PACK_NAMES)
def test_no_response_handler_decides_whether_a_call_failed(pack: str):
    """Failure detection is a fact about the API, so it is declared, not written.

    In a response handler the check is opt-in per tool, and the first tool added
    without it reports a failed write as a success. That is the shape this
    project has removed three times: Slack's `ok:false`, the API-key guard, and
    the GraphQL mutation check.
    """
    try:
        handlers = importlib.import_module(f"charter.packs.{pack}.response_handlers")
    except ModuleNotFoundError:
        return

    source = inspect.getsource(handlers)
    for forbidden in ("raise APIError", "raise CredentialError"):
        assert forbidden not in source, (
            f"charter.packs.{pack}.response_handlers contains {forbidden!r}. Failure "
            f"detection belongs on an Envelope, where the runtime enforces it on "
            f"every call — including tools added later."
        )


@pytest.mark.parametrize("pack", PACK_NAMES)
def test_an_envelope_is_declared_once_for_the_whole_api(pack: str):
    """Every tool in a pack sees the same failure predicate, or none does."""
    envelopes = {id(t.envelope) for t in PACKS[pack].TOOLS}
    assert len(envelopes) == 1, (
        f"charter.packs.{pack} declares different envelopes on different tools; a "
        f"success predicate is a property of the API"
    )


# -----------------------------------------------------
# The LLM view must keep the schema's promises
# -----------------------------------------------------


# LLMBase declares a validator of its own, which every generated model inherits.
# Counting it would make any derived model look as though it carried the wire
# schema's rules — the check would then pass on a model with none.
_INHERITED = frozenset(LLMBase.__pydantic_decorators__.model_validators)
_INHERITED_FIELD_RULES = frozenset(LLMBase.__pydantic_decorators__.field_validators)


def _withheld(field: Any) -> bool:
    """True if this field, and its whole subtree, is kept out of the LLM view.

    ``Mode("response_only")`` and ``Mode("disabled")`` are the two the runtime
    enforces whatever mode a tool is in. A rule on a model reachable only through
    such a field is not missing from ``llm_schema()`` — the model is, and that is
    the marker doing its job.
    """
    for marker in field.metadata or ():
        if isinstance(marker, Mode) and marker.modes & {"response_only", "disabled"}:
            return True
    return False


def _nested_models(model: Type[BaseModel]) -> Iterator[Type[BaseModel]]:
    """Every model reachable from ``model``'s fields the LLM view still shows."""
    for field in model.model_fields.values():
        if _withheld(field):
            continue
        annotation = field.annotation
        for candidate in [annotation, *getattr(annotation, "__args__", ())]:
            for item in [candidate, *getattr(candidate, "__args__", ())]:
                if isinstance(item, type) and issubclass(item, BaseModel):
                    yield item


def _rules(
    model: Type[BaseModel], seen: Set[Any] | None = None
) -> Dict[Tuple[str, str], Tuple[str, ...]]:
    """Every validator in a schema tree, as ``(model, rule) -> fields judged``.

    A model validator judges the whole object, so its fields are empty. A field
    validator names the fields it is registered for, which is what decides
    whether the LLM view is allowed to have dropped it: ``_carry_validators``
    skips one whose every target was filtered out by ``Mode``, because Pydantic
    rejects a validator naming a field the model does not have.

    Naming each rule rather than each model is what makes the check catch a
    model that kept one of its two rules.
    """
    seen = seen if seen is not None else set()
    if model in seen:
        return {}
    seen.add(model)

    name = model.__name__.removesuffix("_LLM")
    decorators = model.__pydantic_decorators__
    found: Dict[Tuple[str, str], Tuple[str, ...]] = {
        (name, rule): () for rule in set(decorators.model_validators) - _INHERITED
    }
    for rule, decorator in decorators.field_validators.items():
        if rule in _INHERITED_FIELD_RULES:
            continue
        found[(name, rule)] = tuple(decorator.info.fields)

    for nested in _nested_models(model):
        found.update(_rules(nested, seen))
    return found


def _visible_fields(model: Type[BaseModel], seen: Set[Any] | None = None) -> Dict[str, Set[str]]:
    """``{model name: the fields it still declares}``, walked the same way."""
    seen = seen if seen is not None else set()
    if model in seen:
        return {}
    seen.add(model)

    found = {model.__name__.removesuffix("_LLM"): set(model.model_fields)}
    for nested in _nested_models(model):
        found.update(_visible_fields(nested, seen))
    return found


@pytest.mark.parametrize("pack, tool", ALL_TOOLS, ids=_ids(ALL_TOOLS))
def test_every_cross_field_rule_survives_into_the_llm_view(pack: str, tool: Tool):
    """The model's input is the one that needs checking, and it was not checked.

    ``create_model`` builds a new class and validators are not fields, so every
    ``oneof`` a pack author wrote was enforced against the wire schema and
    dropped from the view the model fills in.

    Both kinds count. A rule that judges two fields is a ``model_validator`` and
    a rule that judges one is a ``field_validator``, and which one a pack author
    reached for is a fact about the rule's shape rather than about how much it
    matters — Granola's "``workspace`` cannot be mixed with another scope" is a
    field validator, and dropping it would be as silent as dropping a oneof.
    """
    wire = _rules(tool.args_schema)
    llm = _rules(tool.llm_schema())
    visible = _visible_fields(tool.llm_schema())

    missing = []
    for (model, rule), judged in wire.items():
        if model not in visible:
            # The whole model is gone from the LLM view, so its rules are not
            # missing — the Mode marker withheld the subtree, on purpose.
            continue
        if judged and not set(judged) & visible[model]:
            # Every field this rule judges is withheld, and Pydantic will not
            # accept a validator naming a field the model does not have.
            continue
        if (model, rule) not in llm:
            missing.append(f"{model}.{rule}")

    assert not missing, (
        f"{pack}.{tool.name}: rules {sorted(missing)} are enforced on the wire "
        f"schema but not on llm_schema(), which is what validates model input"
    )


@pytest.mark.parametrize("pack, tool", ALL_TOOLS, ids=_ids(ALL_TOOLS))
def test_no_optional_field_is_secretly_required(pack: str, tool: Tool):
    """An ``Annotated[Optional[str], Query()]`` with no ``= None`` is required.

    The single most common bug in a hand-written pack, and invisible until a
    model is forced to invent a value for a filter it did not want.
    """
    required = tool.to_json_schema()["parameters"].get("required", [])
    for name in required:
        field = tool.args_schema.model_fields.get(name)
        if field is None:
            continue
        assert not _admits_none(field.annotation), (
            f"{pack}.{tool.name}.{name} is Optional yet required — it is missing a `= None` default"
        )


def _admits_none(annotation: Any) -> bool:
    """Whether the field's own type takes None, read off the type rather than its repr.

    The repr misled: a union member with constraints of its own,
    ``Annotated[List[str], Field(min_length=1)]``, prints its FieldInfo, and that
    says ``annotation=NoneType`` in a field that admits no None at all.
    """
    while typing.get_origin(annotation) is typing.Annotated:
        annotation = typing.get_args(annotation)[0]
    if typing.get_origin(annotation) in (typing.Union, types.UnionType):
        return type(None) in typing.get_args(annotation)
    return annotation is type(None)


# -----------------------------------------------------
# A method's semantics are part of its contract
# -----------------------------------------------------


def _body_models(tool: Tool, *, obliged_only: bool = False) -> List[Type[BaseModel]]:
    """The models a tool sends as its request body, in the LLM's view.

    ``obliged_only`` keeps the ones reached through a *required* body field —
    the models a caller has to fill in to call the tool at all.
    """
    found: List[Type[BaseModel]] = []
    for field in tool.llm_schema().model_fields.values():
        if not any(isinstance(m, Body) for m in field.metadata):
            continue
        if obliged_only and not field.is_required():
            continue
        annotation = field.annotation
        for candidate in [annotation, *getattr(annotation, "__args__", ())]:
            if isinstance(candidate, type) and issubclass(candidate, BaseModel):
                found.append(candidate)
    return found


@pytest.mark.parametrize("pack, tool", ALL_TOOLS, ids=_ids(ALL_TOOLS))
def test_a_patch_body_mandates_nothing(pack: str, tool: Tool):
    """PATCH means "change these, leave the rest", so its body mandates nothing.

    The way this breaks is reuse: one resource model serves create, update and
    patch, and the field that create legitimately requires is then required on
    the endpoint whose whole purpose is not having to send it. Recolouring a
    Gmail label would mean reading the label first just to echo its name back.

    The wrapper field stays required — you must send *a* body. It is the
    contents that must all be optional.

    Which is also the limit of it: what makes a requirement a bug is being
    *forced* into it. A body field that is itself optional is one the caller
    opts into — Firecrawl's monitor webhook is replaced whole or left alone,
    and a webhook without a URL is not a webhook, so its ``url`` is the API's
    own shape rather than a create model leaking into an update. Every other
    PATCH body in the packs is reached through a required field, so this costs
    the check nothing on them.

    The exceptions are listed in ``PATCH_OPERATIONS``, and they are exceptions
    to the *premise* rather than to the rule: those endpoints do not patch a
    resource, they perform an operation whose argument happens to travel as a
    PATCH body. Reuse of a resource model — the bug this check exists for —
    cannot happen there, because there is no resource model.
    """
    if tool.method != "PATCH":
        return
    if (pack, tool.name) in PATCH_OPERATIONS:
        return

    for model in _body_models(tool, obliged_only=True):
        required = [n for n, f in model.model_fields.items() if f.is_required()]
        assert not required, (
            f"{pack}.{tool.name} is a PATCH whose body {model.__name__} requires "
            f"{required}; a partial update cannot demand a field it is not changing"
        )


# -----------------------------------------------------
# Casing must match the API, not the default
# -----------------------------------------------------


@pytest.mark.parametrize("pack", GOOGLE_PACKS)
def test_google_packs_send_camel_cased_query_parameters(pack: str):
    """Google documents its query parameters in camelCase, and Calendar, Gmail and
    Drive ignore a name they do not recognise.

    Two shipped packs sent `max_results` and `value_render_option` for weeks.
    Google happens to accept those two (checked 2026-10-24), but not every
    snake_case spelling: `i_cal_uid` was ignored and the filter returned every event.
    """
    for tool in PACKS[pack].TOOLS:
        snake = [
            name
            for name, field in tool.args_schema.model_fields.items()
            if "_" in name and any(isinstance(m, Query) for m in field.metadata)
        ]
        if snake:
            assert tool.query_case == "camel", (
                f"{pack}.{tool.name} has snake_case query fields {snake} but "
                f"query_case={tool.query_case!r}; Google may ignore them"
            )


# -----------------------------------------------------
# Every tool is usable by a model and describable to a person
# -----------------------------------------------------


@pytest.mark.parametrize("pack, tool", ALL_TOOLS, ids=_ids(ALL_TOOLS))
def test_every_tool_is_described_for_both_audiences(pack: str, tool: Tool):
    assert tool.description.strip(), f"{pack}.{tool.name} has no description"
    assert tool.action_label, f"{pack}.{tool.name} has no action_label"


@pytest.mark.parametrize("pack, tool", ALL_TOOLS, ids=_ids(ALL_TOOLS))
def test_every_tool_builds_a_well_formed_function_definition(pack: str, tool: Tool):
    definition = tool.to_json_schema()
    assert definition["name"] == tool.name
    assert definition["parameters"]["type"] == "object"


def _offline(monkeypatch: pytest.MonkeyPatch, pack: str, tool: Tool) -> None:
    """Give ``tool`` a credential and a host without configuring its pack.

    Patched on the provider the tool holds and restored after the test, so no
    other test ever sees a pack configured by this one.
    """
    assert tool.credential_provider is not None, f"{pack}.{tool.name} has no credential provider"
    static = StaticTokenProvider("conformance")
    monkeypatch.setattr(tool.credential_provider, "get_credentials", static.get_credentials)
    if callable(tool.base_url):
        # Shopify's host is the store, which with nothing configured is this.
        assert pack == "shopify", f"teach this check how to point {pack} at a host"
        monkeypatch.setenv("SHOPIFY_SHOP", "conformance")


# A valid input for each tool whose own rules no generated input meets: a value
# the schema leaves unconstrained (GitHub's `ref` starts with `refs/`), or fields
# that must agree (Notion's `type` names the one object that is set; Calendar's
# import needs an `iCalUID`). Without one, the check below never sent these tools
# and passed them. A new tool that lands here needs one written.
_VALID_INPUTS: Dict[Tuple[str, str], Dict[str, Any]] = {
    ("gcalendar", "events_import"): {
        "calendarId": "x",
        "event": {
            "iCalUID": "x@example.com",
            "start": {"date": "2026-01-01"},
            "end": {"date": "2026-01-02"},
        },
    },
    ("github", "git_refs_create"): {
        "owner": "o",
        "repo": "r",
        "ref": "refs/heads/x",
        "sha": "0123456789abcdef0123456789abcdef01234567",
    },
    ("github", "repos_compare_commits"): {"owner": "o", "repo": "r", "basehead": "main...feature"},
    ("notion", "pages_update_markdown"): {
        "pageId": "x",
        "body": {"type": "replace_content", "replaceContent": {"newStr": "x"}},
    },
    ("notion", "comments_create"): {
        "body": {
            "parent": {"type": "page_id", "pageId": "x"},
            "richText": [{"type": "text", "text": {"content": "x"}}],
        }
    },
}


@pytest.mark.parametrize("pack, tool", ALL_TOOLS, ids=_ids(ALL_TOOLS))
def test_no_value_reaches_the_wire_as_python_s_text(
    pack: str, tool: Tool, monkeypatch: pytest.MonkeyPatch
):
    """Every tool, called with every field filled, sends each value as the API
    spells it, never as Python's text for it.

    That text is what a value becomes when nothing on the way to the wire knew how
    to spell it, and each instance was silent: a mapping in the query went out as
    `scope={'type': 'account'}`, a `bool` in the path as `True`, a set as
    `{'b', 'a'}`, and the API answered and read something else. Called offline,
    against a catch-all route, with inputs built from the schema the model sees;
    a tool no input reaches fails, since it was never checked at all.
    """
    _offline(monkeypatch, pack, tool)
    given = [_VALID_INPUTS[(pack, tool.name)]] if (pack, tool.name) in _VALID_INPUTS else []
    _sent, problems = asyncio.run(call_everything(tool, inputs=given))
    assert not problems, (
        f"{pack}.{tool.name} sent Python's text, or failed to send:{listed(problems)}"
    )


@pytest.mark.parametrize("pack, tool", ALL_TOOLS, ids=_ids(ALL_TOOLS))
def test_a_static_constant_is_never_reachable_from_tool_arguments(pack: str, tool: Tool):
    """Constants are infrastructure. A model that can set one can redirect the call.

    A query constant too, the factory's or a tool's own (`static_query_extra`).
    """
    fields = set(tool.llm_schema().model_fields)
    constants = (tool.static_headers or {}), (tool.static_body or {}), (tool.static_query or {})
    for constant in constants:
        for key in constant:
            assert key not in fields, (
                f"{pack}.{tool.name} declares {key!r} as a constant and also exposes "
                f"it as a tool argument"
            )


@pytest.mark.parametrize("pack", PACK_NAMES)
def test_a_pack_exports_exactly_the_tools_it_names(pack: str):
    """A reference taken by name must be the object configure() reaches."""
    module = PACKS[pack]
    for tool in module.TOOLS:
        assert getattr(module, tool.name, None) is tool, (
            f"charter.packs.{pack}.{tool.name} is not the object in TOOLS"
        )
    names: List[str] = [t.name for t in module.TOOLS]
    assert len(names) == len(set(names))


def _docstring_example(module: Any) -> Optional[str]:
    """The first indented block of a pack's docstring that calls a tool."""
    lines = inspect.cleandoc(module.__doc__ or "").split("\n")
    i = 0
    while i < len(lines):
        if lines[i].startswith("    ") and (i == 0 or not lines[i - 1].strip()):
            end = i
            while end < len(lines) and (lines[end].startswith("    ") or not lines[end].strip()):
                end += 1
            block = textwrap.dedent("\n".join(lines[i:end]))
            if ".ainvoke(" in block or ".invoke(" in block:
                return block
            i = end
        else:
            i += 1
    return None


@pytest.mark.parametrize("pack", PACK_NAMES)
def test_the_docstring_example_is_one_the_pack_accepts(pack: str):
    """``help(charter.packs.<pack>)`` opens on an example, and it is code people copy.

    Nothing ran it. Every pack docstring imported ``StaticTokenProvider`` from
    ``charter``, which stopped exporting it when credentials moved to
    ``charter.auth`` before 0.1.0, and the first line of the example raised
    ``ImportError`` in every release. ``tests/_examples.py`` says what is checked
    and why it is checked rather than run.
    """
    example = _docstring_example(PACKS[pack])
    assert example, f"charter.packs.{pack} has no example in its docstring"
    problems = example_problems(example)
    assert not problems, f"charter.packs.{pack}'s docstring example:\n  " + "\n  ".join(problems)


@pytest.mark.parametrize("pack_name", PACK_NAMES)
def test_every_model_facing_parameter_is_described(pack_name):
    """A parameter with no description is one the model chooses blind.

    gcalendar shipped nineteen of them — `singleEvents` decides whether recurring
    events come back expanded, and the model had nothing to go on. It went
    unnoticed because the benchmark harness substituted the pydantic-derived
    title, so every measurement was taken against a schema the SDK does not emit.
    """
    module = importlib.import_module(f"charter.packs.{pack_name}")
    missing = [
        f"{tool.name}.{name}"
        for tool in module.TOOLS
        for name, prop in (tool.to_json_schema()["parameters"].get("properties") or {}).items()
        if not (prop.get("description") or "").strip() and not prop.get("$ref")
    ]
    assert not missing, f"{pack_name} ships undescribed parameters: {missing}"


# A field the vendor marks server-owned that the model is still offered, with the
# reason each one is not a bug. Every entry was read on the vendor's own
# reference page, because the phrase alone does not settle it: two of these are
# conditionally read-only and two are sentences about something else.
_SERVER_OWNED_EXCEPTIONS = {
    # "If this sheet is a DATA_SOURCE sheet, this field is output only" — so it
    # is writable on the grid sheets a caller actually creates.
    ("gsheets", "gridProperties"),
    # "Read only when true. When false, you can set to true."
    ("gsheets", "importFunctionsExternalUrlAccessAllowed"),
    # The content restriction a caller sets. "read-only" is what the field
    # means, not who owns it.
    ("gdrive", "readOnly"),
    # "If only read-only fields such as calendar properties or ACLs have
    # changed" — the phrase describes other fields in the same sentence.
    ("gcalendar", "syncToken"),
    # "Indicates if the rule is read-only and cannot be modified or deleted by the
    # rules REST API" — what the flag means, not who owns it. Graph's Update rule
    # page lists `isReadOnly` among the properties a PATCH may change.
    ("outlook", "isReadOnly"),
    # "Output only ... `documentTitle` can be set on create, but cannot be
    # modified by a batchUpdate request." Google's own next sentence contradicts
    # the marker, and `Mode("create")` is why this is offered on forms_create
    # and on nothing else.
    ("gforms", "documentTitle"),
    # "Read only. The question ID. On creation, it can be provided..." — and
    # UpdateItemRequest is documented as a read-modify-write that keeps the ID,
    # so withholding it would break the only way to edit a question.
    ("gforms", "questionId"),
}

_SAYS_SERVER_OWNED = re.compile(r"output only|read-only|read only", re.I)


def _described_leaves(
    node: Dict[str, Any],
    defs: Dict[str, Any],
    path: str = "",
    seen: Optional[Set[str]] = None,
):
    """(path, description) for every described field in a published schema.

    ``seen`` is one set for the whole walk rather than a per-branch trail. A
    trail is what this data punishes: Linear's filter types are mutually
    referential, so routes through them multiply, and walking `teams_list` that
    way produced 13,936,305 leaves in 30 seconds without finishing. With 17 such
    tools in the pack the test could not complete at all, which is why it had
    never been seen to finish since the Linear schemas began generating.

    What the single set costs is multiplicity, not coverage. Every definition is
    still visited, and every described field in it reported; a definition reached
    from two places is reported at the first path that reaches it. The question
    here is whether a server-owned field is offered anywhere, so one route to it
    answers it and a thousand only bury the answer."""
    seen = set() if seen is None else seen
    for name, prop in (node.get("properties") or {}).items():
        here = f"{path}.{name}" if path else name
        if prop.get("description"):
            yield here, prop["description"]
        options = [o for o in prop.get("anyOf", []) if o.get("type") != "null"]
        target = options[0] if len(options) == 1 else prop
        ref = target.get("$ref") or (target.get("items") or {}).get("$ref")
        if not ref:
            continue
        key = ref.rsplit("/", 1)[-1]
        if key in defs and key not in seen:
            seen.add(key)
            yield from _described_leaves(defs[key], defs, here, seen)


@pytest.mark.parametrize("pack_name", PACK_NAMES)
def test_no_field_the_vendor_calls_server_owned_reaches_the_model(pack_name):
    """A field the server sets is one the model can only get wrong.

    `Mode("response_only")` is the marker, and the cascade means a child of a
    withheld parent needs none of its own, so this asks the published schema
    rather than the declarations: what is the model actually offered.

    Google Calendar's `conferenceData.createRequest.status.statusCode` is what
    it found. `createRequest` is a field a caller does send, so the status rode
    along into every write that can attach a conference, and Google documents it
    Read-only.
    """
    module = importlib.import_module(f"charter.packs.{pack_name}")
    offered = {}
    for tool in module.TOOLS:
        params = tool.to_json_schema()["parameters"]
        for path, description in _described_leaves(params, params.get("$defs", {})):
            leaf = path.rsplit(".", 1)[-1]
            if (pack_name, leaf) in _SERVER_OWNED_EXCEPTIONS:
                continue
            if _SAYS_SERVER_OWNED.search(description):
                offered.setdefault(f"{tool.name}:{path}", description[:80])
    assert not offered, (
        f"{pack_name} offers the model fields the vendor calls server-owned: {sorted(offered)}"
    )


def _glosses(
    model: Type[BaseModel],
    seen: Set[Any] | None = None,
    modes: Optional[FrozenSet[str]] = None,
    pruned: FrozenSet[str] = frozenset(),
    path: str = "",
) -> Set[str]:
    """Every `Gloss` text declared anywhere in a schema tree.

    ``modes`` reads the tree as a tool in those modes is offered it. A field a
    custom ``Mode`` keeps out of that tool's view is not offered, so neither is
    its gloss: Outlook's file attachment glosses its ``contentBytes``, and the
    draft update that withholds attachments (``mode="update"``) does not lose a
    gloss by not showing it. ``pruned`` does the same for a projection, by field
    path as the runtime matches it: Linear's curated `teams_list` cuts the filter
    fields that gloss its string-array comparator.
    """
    seen = seen if seen is not None else set()
    if model in seen:
        return set()
    seen.add(model)
    found: Set[str] = set()
    for name, field in model.model_fields.items():
        field_path = f"{path}.{name}" if path else name
        if field_path in pruned:
            continue
        if modes is not None and not should_include_field(field, modes):
            continue
        # Everything the pack adds to what the model reads: its lessons, the API's
        # defaults, and its description of a field the API leaves undescribed.
        found.update(
            marker.text
            for marker in getattr(field, "metadata", [])
            if isinstance(marker, (Gloss, ServerDefault, Undocumented))
        )
        if _withheld(field):
            continue
        annotation = field.annotation
        for candidate in [annotation, *getattr(annotation, "__args__", ())]:
            for item in [candidate, *getattr(candidate, "__args__", ())]:
                if isinstance(item, type) and issubclass(item, BaseModel):
                    found.update(_glosses(item, seen, modes, pruned, field_path))
    return found


@pytest.mark.parametrize("pack_name", PACK_NAMES)
def test_every_gloss_a_pack_declares_reaches_the_model(pack_name):
    """A gloss that lands nowhere is worse than no gloss at all.

    It reads as declared and is not, which is the failure the marker was written
    to prevent one level down. The first implementation had exactly this bug for
    `Format` fields: pydantic rebuilds a FieldInfo from its explicitly set
    attributes, so appending to `.description` silently did nothing for a
    retyped field and worked everywhere else.

    Checked against `to_json_schema()`, the schema the adapters hand to a model,
    rather than against the pass that writes it.
    """
    module = importlib.import_module(f"charter.packs.{pack_name}")
    lost = []
    for tool in module.TOOLS:
        # What the runtime takes out of the view: the projection, and the fields
        # the host fills from `context`.
        pruned = frozenset(tool._prune) | frozenset(tool._context)
        declared = _glosses(tool.args_schema, modes=tool.modes, pruned=pruned)
        if not declared:
            continue
        published = json.dumps(tool.to_json_schema())
        # Escaped the way the published text is escaped. Comparing the raw
        # sentence reported five false misses the moment a gloss quoted a
        # string value: `is "1500"` is `is \"1500\"` inside a JSON document.
        lost.extend(
            f"{tool.name}: {text}" for text in declared if json.dumps(text)[1:-1] not in published
        )
    assert not lost, f"{pack_name} declares glosses the model never sees: {lost}"


@pytest.mark.parametrize("pack_name", PACK_NAMES)
def test_no_gloss_reaches_the_documented_description(pack_name):
    """The wire schema's description is the API's own text, and stays diffable
    against the reference page. A gloss belongs in the LLM view only."""
    module = importlib.import_module(f"charter.packs.{pack_name}")
    leaked = []
    for tool in module.TOOLS:
        for text in _glosses(tool.args_schema):
            for field_name, field in tool.args_schema.model_fields.items():
                if text in (field.description or ""):
                    leaked.append(f"{tool.name}.{field_name}")
    assert not leaked, f"{pack_name} wrote a gloss into a documented description: {leaked}"


@pytest.mark.parametrize("pack_name", PACK_NAMES)
def test_no_conflict_rule_names_a_field_that_does_not_exist(pack_name):
    """A `ConflictsWith` naming an undeclared field never fires, and nothing says
    so — the rule reads as enforced and is not. Cheap to check from the same
    declarations the runtime reads."""
    from charter.conflicts import conflict_map

    module = importlib.import_module(f"charter.packs.{pack_name}")
    dangling = [
        f"{tool}.{rule['field']} -> {other['field']}"
        for tool, rules in conflict_map(module.TOOLS).items()
        for rule in rules
        for other in rule["excludes"]
        if not other["declared"]
    ]
    assert not dangling, f"{pack_name} declares rules that can never fire: {dangling}"


def test_no_pack_model_was_rewritten_by_its_own_llm_view():
    """Building a tool's LLM view must not rewrite the model it was built from.

    ``create_model`` is free to mutate the ``FieldInfo`` objects it is handed,
    and the builder hands it the pack's own. Whether that bites depends on the
    Pydantic version: under 2.7 it repointed the source annotation at the
    generated class, so ``IdComparator`` read ``IdComparator_LLM`` after one
    build and ``IdComparator_LLM_LLM`` after the next. The pinned version does
    not, which is the only reason no pack carries the damage today.

    It is asserted rather than assumed because the failure is silent and
    compounding: a self-referential model defeats the cycle cache — keyed on
    ``id(original_schema)``, which never matches an already-generated class — so
    every nesting level rebuilds every nested type afresh, inlined, up to the
    depth limit. More than one ``_LLM`` suffix is the visible tell.
    """
    corrupted = []
    for pack_name in PACKS:
        types_module = importlib.import_module(f"charter.packs.{pack_name}.types")
        for module in {types_module, *_submodules(types_module)}:
            for cls_name, cls in vars(module).items():
                if not (isinstance(cls, type) and issubclass(cls, BaseModel)):
                    continue
                for field_name, field in cls.model_fields.items():
                    if "_LLM" in str(field.annotation):
                        corrupted.append(
                            f"{pack_name}.{cls_name}.{field_name} -> {field.annotation}"
                        )

    assert not corrupted, (
        "the LLM view rewrote the annotations on the models it was built from:\n  "
        + "\n  ".join(sorted(set(corrupted))[:10])
    )


def _models_declared_by(pack_name: str) -> Iterator[Type[BaseModel]]:
    """Every model class a pack's own modules define, once each."""
    package = PACKS[pack_name]
    seen: Set[int] = set()
    for module in {package, *_submodules(package)}:
        for cls in vars(module).values():
            if (
                isinstance(cls, type)
                and issubclass(cls, BaseModel)
                and cls.__module__.startswith(f"charter.packs.{pack_name}")
                and id(cls) not in seen
            ):
                seen.add(id(cls))
                yield cls


@pytest.mark.parametrize("pack_name", PACK_NAMES)
def test_every_pack_model_is_built_on_first_use(pack_name):
    """A model a pack declares is a ``PackModel``, so importing the pack builds none of them.

    Built at definition, a pack's models were most of its import time: 5.2s of the
    5.9s the engineering family took to list its 59 tools, and Codex — which starts
    its turn while servers are still starting — saw none. One model declared on
    ``BaseModel`` is one model built at import for every user of the pack, used or not.
    """
    from charter.types.model import PackModel

    eager = sorted(
        f"{cls.__module__}.{cls.__qualname__}"
        for cls in _models_declared_by(pack_name)
        if not issubclass(cls, PackModel)
    )
    assert not eager, (
        f"{len(eager)} {pack_name} model(s) subclass BaseModel rather than PackModel, so "
        "they are built when the pack is imported:\n  " + "\n  ".join(eager[:10])
    )


def _kinds(tools):
    """Every kind of credential these tools declare, the default (None) first."""
    kinds = [None]
    for tool in tools:
        for kind in tool.kind_scopes:
            if kind not in kinds:
                kinds.append(kind)
    return kinds


def _scope_clauses(tools, kind=None):
    from charter.auth.scopes import _options, _requirements

    return [_options(r) for t in tools for r in _requirements(t, kind) if _options(r)]


def _runnable(tools, kind=None):
    """The tools that can run under ``kind`` at all: no ``Unavailable`` among them."""
    from charter.auth import Unavailable
    from charter.auth.scopes import _requirements

    return [t for t in tools if not any(isinstance(r, Unavailable) for r in _requirements(t, kind))]


@pytest.mark.parametrize("pack_name", [*PACK_NAMES, "every pack together"])
def test_a_packs_scopes_agree_and_cover_every_tool(pack_name):
    """Where tools offer alternative scopes, they agree on which is narrower.

    ``scopes_for`` reads which scope covers which off the ``AnyOf`` lists
    themselves, so two tools listing the same two scopes in opposite orders leave
    it unable to choose, and a consent screen built from them fails at runtime.
    Across all packs at once too: an agent mixes packs, and Google's six share
    their scopes. Whatever it picks must meet every tool's requirements, under
    every kind of credential the pack declares, for every tool that kind can run.
    """
    from charter.auth import scopes_for
    from charter.types.errors import DeclarationError

    tools = (
        [t for _, t in ALL_TOOLS] if pack_name == "every pack together" else PACKS[pack_name].TOOLS
    )
    kinds = [None] if pack_name == "every pack together" else _kinds(tools)
    for kind in kinds:
        runnable = _runnable(tools, kind)
        try:
            chosen = set(scopes_for(runnable, kind=kind))
        except DeclarationError as exc:
            raise AssertionError(f"{pack_name} [{kind}]: {exc}") from None
        unmet = [c for c in _scope_clauses(runnable, kind) if not chosen & set(c)]
        assert not unmet, f"{pack_name} [{kind}]: scopes_for leaves {unmet[:3]} unmet"


@pytest.mark.parametrize("pack_name", PACK_NAMES)
def test_every_tool_answers_for_every_kind_of_credential_its_pack_declares(pack_name):
    """A kind one tool declares, every tool in the pack declares.

    ``scopes_for(tools, kind=github.APP)`` answers for whichever tools it is
    handed, so a tool with nothing under that kind is either a gap (it inherited
    nothing and asks for nothing) or an error at the worst moment (a host
    building an App's permissions finds out when the call is refused). A tool
    that cannot run under a kind says so with ``Unavailable``, which is an
    answer. And the pack agrees on which kind a plain list means.
    """
    tools = PACKS[pack_name].TOOLS
    declared = set(_kinds(tools)) - {None}
    gaps = [
        f"{t.name} has nothing for {sorted(str(k) for k in declared - set(t.kind_scopes))}"
        for t in tools
        if declared - set(t.kind_scopes)
    ]
    assert not gaps, f"{pack_name}: " + "; ".join(gaps[:5])
    defaults = {t.default_kind for t in tools}
    assert len(defaults) == 1, f"{pack_name}: tools disagree on the default kind: {defaults}"
    if declared:
        assert None not in defaults, (
            f"{pack_name} declares {sorted(str(k) for k in declared)} but not which kind a "
            "plain list of scopes means"
        )


@pytest.mark.parametrize("pack_name", PACK_NAMES)
def test_every_pack_says_which_version_it_declares_and_where_that_is_specified(pack_name):
    """``API_VERSION`` and ``SPEC_URL``, declared and exported by every pack.

    A pack declares one version of an API, so checking it for drift means reading
    the source of that version, and a vendor's default spec describes its newest.
    Both were got wrong before this existed: the Stripe pack pins
    ``2026-08-26.dahlia`` and was compared with a spec for ``2026-09-30.endive``,
    and the GitHub pack, pinned to ``2022-11-28``, with GitHub's unversioned file.
    ``None`` is an answer — an API with no versions, a vendor that publishes no
    spec — and the comment beside it says which.
    """
    pack = PACKS[pack_name]
    for name in ("API_VERSION", "SPEC_URL"):
        assert hasattr(pack, name), f"{pack_name} does not declare {name}"
        assert name in pack.__all__, f"{pack_name} declares {name} but does not export it"
    version, spec_url = pack.API_VERSION, pack.SPEC_URL
    assert version is None or (isinstance(version, str) and version.strip()), (
        f"{pack_name}.API_VERSION is {version!r}: a version, or None for an unversioned API"
    )
    assert spec_url is None or (isinstance(spec_url, str) and spec_url.startswith("https://")), (
        f"{pack_name}.SPEC_URL is {spec_url!r}: where the spec is published, or None"
    )
