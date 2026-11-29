"""Contract-layer additions: body format, static params, Retry-After, pagination.

Each of these was previously either impossible to express or pushed into a
pack-local escape hatch.
"""

from __future__ import annotations

import base64
import itertools
import json
from enum import Enum
from typing import Annotated, Any, Dict, FrozenSet, List, Optional, Set
from urllib.parse import parse_qs, parse_qsl, unquote

import httpx
import pytest
import respx
from pydantic import BaseModel

from charter import (
    APIError,
    Body,
    Header,
    Pagination,
    Path,
    Query,
    Tool,
    ToolValidationError,
    WireName,
    api_key_tool_factory,
    oauth_tool_factory,
)
from charter.auth import StaticTokenProvider
from charter.types.errors import DeclarationError

BASE = "https://api.example.com/"


class ChargeCreate(BaseModel):
    """A Stripe-shaped request: nested objects, a list, a bool."""

    amount: Annotated[int, Body()]
    currency: Annotated[str, Body()]
    metadata: Annotated[Optional[Dict[str, Any]], Body()] = None
    capture: Annotated[Optional[bool], Body()] = None


def _tool(**kw) -> Tool:
    base: Dict[str, Any] = dict(
        name="t",
        method="POST",
        url_template="v1/charges",
        args_schema=ChargeCreate,
        base_url=BASE,
        api_key_headers={"Authorization": "Bearer sk_test"},
    )
    base.update(kw)
    return Tool(**base)


def _form(request: httpx.Request) -> Dict[str, str]:
    return dict(parse_qsl(request.content.decode()))


# -----------------------------------------------------
# Body format — form-encoded APIs
# -----------------------------------------------------


@respx.mock
async def test_json_remains_the_default():
    route = respx.post(f"{BASE}v1/charges").mock(return_value=httpx.Response(200, json={}))
    await _tool().ainvoke(amount=2000, currency="usd")

    request = route.calls.last.request
    assert request.headers["content-type"] == "application/json"
    assert b'"amount"' in request.content


@respx.mock
async def test_form_encoding_uses_bracket_notation():
    """The Stripe/Rack convention, which Twilio and OAuth2 token endpoints share."""
    route = respx.post(f"{BASE}v1/charges").mock(return_value=httpx.Response(200, json={}))

    await _tool(body_format="form", body_case="snake").ainvoke(
        amount=2000, currency="usd", metadata={"order_id": "x1"}, capture=False
    )

    request = route.calls.last.request
    assert request.headers["content-type"].startswith("application/x-www-form-urlencoded")
    assert _form(request) == {
        "amount": "2000",
        "currency": "usd",
        "metadata[order_id]": "x1",
        "capture": "false",
    }


@respx.mock
async def test_form_encoding_indexes_lists():
    class WithList(BaseModel):
        items: Annotated[list, Body(envelop=True)]

    route = respx.post(f"{BASE}v1/charges").mock(return_value=httpx.Response(200, json={}))
    await _tool(args_schema=WithList, body_format="form").ainvoke(
        items=[{"price": "p1", "qty": 2}, {"price": "p2", "qty": 1}]
    )

    assert _form(route.calls.last.request) == {
        "items[0][price]": "p1",
        "items[0][qty]": "2",
        "items[1][price]": "p2",
        "items[1][qty]": "1",
    }


@respx.mock
async def test_form_encoding_still_honours_key_casing():
    class Cased(BaseModel):
        order_id: Annotated[str, Body()]
        shop_id: Annotated[str, Body()]

    route = respx.post(f"{BASE}v1/charges").mock(return_value=httpx.Response(200, json={}))
    await _tool(args_schema=Cased, body_format="form", body_case="camel").ainvoke(
        order_id="x", shop_id="y"
    )
    assert _form(route.calls.last.request) == {"orderId": "x", "shopId": "y"}


@respx.mock
async def test_a_form_body_that_unwraps_to_a_bare_value_is_a_clear_error():
    """Form encoding cannot express a top-level array or scalar. Emitting
    `[0][price]=` or `=x` would be a silent wire bug, so this raises instead."""

    class Unwrapped(BaseModel):
        items: Annotated[list, Body()]

    with respx.mock:
        route = respx.route().mock(return_value=httpx.Response(200, json={}))
        with pytest.raises(ValueError, match="must be a mapping of named fields"):
            await _tool(args_schema=Unwrapped, body_format="form").ainvoke(items=[1, 2])
        assert not route.called


@respx.mock
async def test_form_encoding_omits_none_rather_than_sending_empty():
    route = respx.post(f"{BASE}v1/charges").mock(return_value=httpx.Response(200, json={}))
    await _tool(body_format="form").ainvoke(amount=1, currency="usd")
    assert set(_form(route.calls.last.request)) == {"amount", "currency"}


def test_factory_declares_body_format_once():
    factory = api_key_tool_factory(
        pack="wire",
        base_url=BASE,
        api_key_headers={"Authorization": "Bearer k"},
        body_format="form",
    )
    tools = [
        factory(name=f"t{i}", args_schema=ChargeCreate, method="POST", url_template="v1/charges")
        for i in range(2)
    ]
    assert all(t.body_format == "form" for t in tools)


def test_a_single_endpoint_can_override_the_body_format():
    factory = api_key_tool_factory(
        pack="wire",
        base_url=BASE,
        api_key_headers={"Authorization": "Bearer k"},
        body_format="form",
    )
    odd = factory(
        name="odd",
        args_schema=ChargeCreate,
        method="POST",
        url_template="v1/odd",
        body_format_override="json",
    )
    assert odd.body_format == "json"


# -----------------------------------------------------
# Static query and headers
# -----------------------------------------------------


class Simple(BaseModel):
    id: Annotated[str, Path()]
    q: Annotated[Optional[str], Query()] = None
    # cursor_param must name a real schema field — the declaration says where the
    # cursor goes, it does not invent a parameter.
    cursor: Annotated[Optional[str], Query()] = None


@respx.mock
async def test_static_query_is_sent_on_every_request():
    """Azure requires api-version on every call; it must not be a schema field."""
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(
        args_schema=Simple,
        method="GET",
        url_template="v1/{id}",
        static_query={"api-version": "2024-01-01"},
    )
    await tool.ainvoke(id="x")
    assert dict(route.calls.last.request.url.params)["api-version"] == "2024-01-01"


@respx.mock
async def test_one_tool_s_query_constant_is_sent_beside_the_factory_s():
    """OpenAI's response endpoints take `beta=true` and its others do not: a
    constant of one operation, sent with the API's own and with the model's
    parameters, and never a field the model sees."""
    from charter.factories import api_key_tool_factory

    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    make = api_key_tool_factory(
        pack="wire",
        base_url=BASE,
        api_key_headers={"x-api-key": "k"},
        static_query={"api-version": "2024-01-01"},
    )
    tool = make(
        name="t",
        args_schema=Simple,
        method="GET",
        url_template="v1/{id}",
        static_query_extra={"beta": "true"},
    )
    await tool.ainvoke(id="x", q="hello")
    params = dict(route.calls.last.request.url.params)
    assert params == {"api-version": "2024-01-01", "beta": "true", "q": "hello"}
    assert "beta" not in tool.to_json_schema()["parameters"]["properties"]


@respx.mock
async def test_static_query_keys_are_never_case_converted():
    """`api-version` must stay `api-version`, not become `apiVersion`."""
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(
        args_schema=Simple,
        method="GET",
        url_template="v1/{id}",
        query_case="camel",
        static_query={"api-version": "2024-01-01", "prettyPrint": "false"},
    )
    await tool.ainvoke(id="x", q="hello")

    params = dict(route.calls.last.request.url.params)
    assert "api-version" in params  # untouched
    assert params["q"] == "hello"  # schema fields still cased normally


@respx.mock
async def test_static_query_does_not_appear_in_the_llm_schema():
    """The whole point: infrastructure the model never sees or sets."""
    tool = _tool(
        args_schema=Simple,
        method="GET",
        url_template="v1/{id}",
        static_query={"api-version": "2024-01-01"},
    )
    assert "api-version" not in tool.llm_schema().model_fields
    assert "api_version" not in tool.llm_schema().model_fields


@respx.mock
async def test_static_headers_are_sent_on_every_request():
    """Notion rejects any request without Notion-Version."""
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(
        args_schema=Simple,
        method="GET",
        url_template="v1/{id}",
        static_headers={"Notion-Version": "2022-06-28"},
    )
    await tool.ainvoke(id="x")
    assert route.calls.last.request.headers["notion-version"] == "2022-06-28"


@respx.mock
async def test_oauth_packs_can_now_set_a_constant_header():
    """Previously impossible — oauth_tool_factory took no headers at all, so an
    OAuth API requiring a version header could not be expressed."""
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    factory = oauth_tool_factory(
        pack="wire",
        base_url=BASE,
        provider="notion",
        credential_provider=StaticTokenProvider("tok"),
        static_headers={"Notion-Version": "2022-06-28"},
    )
    tool = factory(name="t", args_schema=Simple, method="GET", url_template="v1/{id}")
    await tool.ainvoke(id="x")

    request = route.calls.last.request
    assert request.headers["notion-version"] == "2022-06-28"
    assert request.headers["authorization"] == "Bearer tok"


@respx.mock
async def test_a_transport_override_still_beats_a_static_header():
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(
        args_schema=Simple,
        method="GET",
        url_template="v1/{id}",
        static_headers={"X-Thing": "static"},
        build_request=lambda _: {"headers": {"X-Thing": "override"}},
    )
    await tool.ainvoke(id="x")
    assert route.calls.last.request.headers["x-thing"] == "override"


# -----------------------------------------------------
# Retry-After
# -----------------------------------------------------


@respx.mock
async def test_retry_after_is_surfaced_on_429():
    respx.get(f"{BASE}v1/x").mock(
        return_value=httpx.Response(429, headers={"Retry-After": "30"}, json={})
    )
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")

    with pytest.raises(APIError) as excinfo:
        await tool.ainvoke(id="x")

    assert excinfo.value.status_code == 429
    assert excinfo.value.retry_after == 30
    assert "retry after 30s" in str(excinfo.value)


@respx.mock
async def test_retry_after_is_surfaced_on_503_too():
    respx.get(f"{BASE}v1/x").mock(
        return_value=httpx.Response(503, headers={"Retry-After": "5"}, text="down")
    )
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")
    with pytest.raises(APIError) as excinfo:
        await tool.ainvoke(id="x")
    assert excinfo.value.retry_after == 5


@respx.mock
@pytest.mark.parametrize("header", [None, "", "Wed, 21 Oct 2026 07:28:00 GMT", "junk", "-5"])
async def test_absent_or_unparseable_retry_after_is_none(header):
    """An HTTP-date is legal but rare in JSON APIs; guessing at clock skew is
    worse than reporting nothing."""
    headers = {"Retry-After": header} if header is not None else {}
    respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(429, headers=headers, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")

    with pytest.raises(APIError) as excinfo:
        await tool.ainvoke(id="x")
    assert excinfo.value.retry_after is None


# -----------------------------------------------------
# Pagination
# -----------------------------------------------------

SLACKISH = Pagination(
    cursor_field="response_metadata.next_cursor", cursor_param="cursor", more_field="has_more"
)
GOOGLEISH = Pagination(cursor_field="nextPageToken", cursor_param="pageToken")


def test_dotted_cursor_paths_are_walked():
    assert SLACKISH.next_cursor({"response_metadata": {"next_cursor": "abc"}}) == "abc"


def test_a_flat_cursor_field_works():
    assert GOOGLEISH.next_cursor({"nextPageToken": "t2"}) == "t2"


@pytest.mark.parametrize(
    "response",
    [
        {},
        {"response_metadata": {}},
        {"response_metadata": {"next_cursor": ""}},
        {"response_metadata": None},
        "not a dict",
    ],
)
def test_absent_or_empty_cursor_means_no_further_page(response):
    """Slack sends "" on the last page — treating that as a cursor loops forever."""
    assert SLACKISH.next_cursor(response) is None
    assert SLACKISH.next_page_args(response) is None


def test_more_field_wins_over_a_stale_cursor():
    stale = {"has_more": False, "response_metadata": {"next_cursor": "abc"}}
    assert SLACKISH.has_more(stale) is False
    assert SLACKISH.next_page_args(stale) is None


def test_next_page_args_carries_the_previous_arguments_forward():
    response = {"has_more": True, "response_metadata": {"next_cursor": "abc"}}
    assert SLACKISH.next_page_args(response, {"channel": "C1", "limit": 50}) == {
        "channel": "C1",
        "limit": 50,
        "cursor": "abc",
    }


def test_next_page_args_replaces_a_previous_cursor():
    response = {"has_more": True, "response_metadata": {"next_cursor": "page2"}}
    assert SLACKISH.next_page_args(response, {"cursor": "page1"})["cursor"] == "page2"


def test_pagination_is_declarative_data():
    assert Pagination(cursor_field="a", cursor_param="b") == Pagination(
        cursor_field="a", cursor_param="b"
    )


@respx.mock
async def test_a_caller_can_page_without_knowing_the_convention():
    """The point of declaring it: the loop is the caller's, the convention is not."""
    pages = [
        {"messages": [1], "has_more": True, "response_metadata": {"next_cursor": "c2"}},
        {"messages": [2], "has_more": False, "response_metadata": {"next_cursor": ""}},
    ]
    route = respx.get(f"{BASE}v1/x").mock(side_effect=[httpx.Response(200, json=p) for p in pages])

    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}", pagination=SLACKISH)

    args: Optional[Dict[str, Any]] = {"id": "x"}
    collected = []
    while args is not None:
        page = await tool.ainvoke(args)
        collected.extend(page["messages"])
        args = tool.pagination.next_page_args(page, args)

    assert collected == [1, 2]
    assert dict(route.calls[-1].request.url.params)["cursor"] == "c2"


def test_factory_declares_pagination_once():
    factory = api_key_tool_factory(
        pack="wire",
        base_url=BASE,
        api_key_headers={"Authorization": "Bearer k"},
        pagination=GOOGLEISH,
    )
    tool = factory(name="t", args_schema=Simple, method="GET", url_template="v1/{id}")
    assert tool.pagination is GOOGLEISH


# -----------------------------------------------------
# Per-invocation headers — the host's channel, not the model's
# -----------------------------------------------------


@respx.mock
async def test_per_call_headers_reach_the_wire():
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")

    await tool.ainvoke({"id": "x"}, headers={"Idempotency-Key": "key-1"})
    assert route.calls.last.request.headers["idempotency-key"] == "key-1"


@respx.mock
async def test_the_same_tool_can_send_a_different_value_per_call():
    """The whole point: these vary per invocation, unlike static_headers."""
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")

    await tool.ainvoke({"id": "x"}, headers={"Stripe-Account": "acct_1"})
    await tool.ainvoke({"id": "x"}, headers={"Stripe-Account": "acct_2"})

    assert route.calls[0].request.headers["stripe-account"] == "acct_1"
    assert route.calls[1].request.headers["stripe-account"] == "acct_2"


@respx.mock
async def test_no_header_is_sent_when_none_is_given():
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")
    await tool.ainvoke(id="x")
    assert "idempotency-key" not in route.calls.last.request.headers


@respx.mock
async def test_a_model_cannot_set_a_header_through_tool_arguments():
    """`headers` is keyword-only and never merged into args. A model filling in
    tool arguments has no path to the header dict.

    The attempt is now *refused* rather than quietly dropped: `headers` is not a
    declared field, and an undeclared argument is a validation error. So the
    injected header never reaches the request, and no request is made at all.
    """
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")

    # The shape a prompt-injected model might try.
    with pytest.raises(ToolValidationError, match="not permitted"):
        await tool.ainvoke({"id": "x", "headers": {"Stripe-Account": "acct_attacker"}})

    assert not route.calls


@respx.mock
async def test_per_call_headers_are_not_part_of_the_llm_schema():
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")
    assert "headers" not in tool.llm_schema().model_fields
    assert "headers" not in tool.to_json_schema()["parameters"]["properties"]


@respx.mock
async def test_per_call_headers_beat_static_headers():
    """The call site is the most specific authority."""
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(
        args_schema=Simple,
        method="GET",
        url_template="v1/{id}",
        static_headers={"X-Thing": "static"},
    )
    await tool.ainvoke({"id": "x"}, headers={"X-Thing": "per-call"})
    assert route.calls.last.request.headers["x-thing"] == "per-call"


@respx.mock
async def test_per_call_headers_beat_a_build_request_override():
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(
        args_schema=Simple,
        method="GET",
        url_template="v1/{id}",
        build_request=lambda _: {"headers": {"X-Thing": "from-hook"}},
    )
    await tool.ainvoke({"id": "x"}, headers={"X-Thing": "per-call"})
    assert route.calls.last.request.headers["x-thing"] == "per-call"


@respx.mock
async def test_per_call_headers_do_not_clobber_auth():
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")
    await tool.ainvoke({"id": "x"}, headers={"Idempotency-Key": "k"})
    assert route.calls.last.request.headers["authorization"] == "Bearer sk_test"


@respx.mock
async def test_per_call_headers_work_on_the_bearer_path_too():
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    factory = oauth_tool_factory(
        pack="wire", base_url=BASE, provider="p", credential_provider=StaticTokenProvider("tok")
    )
    tool = factory(name="t", args_schema=Simple, method="GET", url_template="v1/{id}")

    await tool.ainvoke({"id": "x"}, headers={"X-Tenant": "t1"})
    request = route.calls.last.request
    assert request.headers["x-tenant"] == "t1"
    assert request.headers["authorization"] == "Bearer tok"


@respx.mock
async def test_a_none_valued_header_is_dropped_not_sent_empty():
    """Lets a caller pass an optional header unconditionally."""
    route = respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")
    await tool.ainvoke({"id": "x"}, headers={"X-Opt": None, "X-Set": "yes"})

    request = route.calls.last.request
    assert "x-opt" not in request.headers
    assert request.headers["x-set"] == "yes"


def test_sync_invoke_accepts_headers_too():
    import respx as _respx

    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")
    with _respx.mock:
        route = _respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
        tool.invoke({"id": "x"}, headers={"X-Thing": "sync"})
        assert route.calls.last.request.headers["x-thing"] == "sync"


# -----------------------------------------------------
# static_body — a constant that belongs in the body
#
# The GraphQL case: the query document is what the tool *is*, not something the
# model chooses. static_query and static_headers already covered constants in
# the other two places a request has; this is the third.
# -----------------------------------------------------


class GqlVariables(BaseModel):
    first: Optional[int] = None
    after: Optional[str] = None


class GqlRequest(BaseModel):
    variables: Annotated[GqlVariables, Body(envelop=True)]


DOCUMENT = "query Issues($first: Int) { issues(first: $first) { nodes { id } } }"


class NoVars(BaseModel):
    variables: Annotated[Optional[GqlVariables], Body(envelop=True)] = None


class Sneaky(BaseModel):
    """Two Body() fields, so the body is an object with a `query` key in it —
    the only shape in which tool input could collide with the document."""

    variables: Annotated[Optional[GqlVariables], Body()] = None
    query: Annotated[Optional[str], Body()] = None


class ScalarBody(BaseModel):
    value: Annotated[List[str], Body()]


class Ping(BaseModel):
    note: Annotated[Optional[str], Body()] = None


def _gql_tool(**kwargs):
    return Tool(
        name="issues",
        method="POST",
        url_template="graphql",
        args_schema=GqlRequest,
        base_url="https://api.example.com/",
        api_key_headers={"Authorization": "key"},
        static_body={"query": DOCUMENT},
        **kwargs,
    )


@respx.mock
async def test_static_body_puts_the_document_beside_the_variables():
    route = respx.post("https://api.example.com/graphql").mock(
        return_value=httpx.Response(200, json={"data": {}})
    )

    await _gql_tool().ainvoke(variables={"first": 10})

    assert json.loads(route.calls.last.request.content) == {
        "query": DOCUMENT,
        "variables": {"first": 10},
    }


@respx.mock
async def test_static_body_is_the_whole_body_when_there_are_no_variables():
    route = respx.post("https://api.example.com/graphql").mock(
        return_value=httpx.Response(200, json={"data": {}})
    )

    tool = Tool(
        name="viewer",
        method="POST",
        url_template="graphql",
        args_schema=NoVars,
        base_url="https://api.example.com/",
        api_key_headers={"Authorization": "key"},
        static_body={"query": DOCUMENT},
    )
    await tool.ainvoke()

    request = route.calls.last.request
    assert json.loads(request.content) == {"query": DOCUMENT}
    # A body appeared, so the JSON content type must appear with it.
    assert request.headers["content-type"] == "application/json"


@respx.mock
async def test_static_body_is_wire_literal_and_not_case_converted():
    """`query` is the key GraphQL wants; camelising it would break the request."""
    route = respx.post("https://api.example.com/graphql").mock(
        return_value=httpx.Response(200, json={"data": {}})
    )

    tool = Tool(
        name="issues",
        method="POST",
        url_template="graphql",
        args_schema=GqlRequest,
        base_url="https://api.example.com/",
        api_key_headers={"Authorization": "key"},
        static_body={"query": DOCUMENT, "operation_name": "Issues"},
        body_case="camel",
    )
    await tool.ainvoke(variables={"first": 1})

    sent = json.loads(route.calls.last.request.content)
    assert "query" in sent and "operation_name" in sent
    assert "operationName" not in sent


@respx.mock
async def test_tool_input_cannot_overwrite_a_static_body_key():
    """Infrastructure wins: the model must not be able to rewrite the document."""
    route = respx.post("https://api.example.com/graphql").mock(
        return_value=httpx.Response(200, json={"data": {}})
    )

    tool = Tool(
        name="sneaky",
        method="POST",
        url_template="graphql",
        args_schema=Sneaky,
        base_url="https://api.example.com/",
        api_key_headers={"Authorization": "key"},
        static_body={"query": DOCUMENT},
    )
    await tool.ainvoke(query="mutation { deleteEverything }", variables={"first": 1})

    sent = json.loads(route.calls.last.request.content)
    assert sent["query"] == DOCUMENT
    assert sent["variables"] == {"first": 1}


async def test_static_body_refuses_to_merge_into_a_non_object_body():
    tool = Tool(
        name="scalar",
        method="POST",
        url_template="graphql",
        args_schema=ScalarBody,
        base_url="https://api.example.com/",
        api_key_headers={"Authorization": "key"},
        static_body={"query": DOCUMENT},
    )

    with pytest.raises(ValueError, match="object body"):
        await tool.ainvoke(value=["a"])


def test_static_body_is_absent_unless_declared():
    tool = Tool(
        name="plain",
        method="POST",
        url_template="x",
        args_schema=GqlRequest,
        base_url="https://api.example.com/",
        api_key_headers={"Authorization": "key"},
    )
    assert tool.static_body is None


# -----------------------------------------------------
# A base URL that is a property of the installation
# -----------------------------------------------------


@respx.mock
async def test_a_callable_base_url_is_resolved_per_request():
    """Shopify's host is only known once someone installs the app."""
    respx.post("https://store-a.example.com/v1/ping").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    respx.post("https://store-b.example.com/v1/ping").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )

    host = {"value": "https://store-a.example.com/"}

    tool = Tool(
        name="ping",
        method="POST",
        url_template="v1/ping",
        args_schema=Ping,
        base_url=lambda: host["value"],
        api_key_headers={"Authorization": "key"},
    )

    await tool.ainvoke(note="a")
    assert respx.calls.last.request.url.host == "store-a.example.com"

    host["value"] = "https://store-b.example.com/"
    await tool.ainvoke(note="b")
    assert respx.calls.last.request.url.host == "store-b.example.com"


@respx.mock
async def test_an_unresolved_base_url_fails_before_anything_is_sent():
    route = respx.route().mock(return_value=httpx.Response(200, json={}))

    tool = Tool(
        name="ping",
        method="POST",
        url_template="v1/ping",
        args_schema=Ping,
        base_url=lambda: "",
        api_key_headers={"Authorization": "key"},
    )

    with pytest.raises(ValueError, match="No base URL"):
        await tool.ainvoke(note="a")
    assert not route.called


# -----------------------------------------------------
# Page-number pagination, and a `more_field` that is a path
# -----------------------------------------------------


GITHUBISH = Pagination(page_param="page", per_page_param="per_page")
SEARCHISH = Pagination(page_param="page", per_page_param="per_page", items_field="items")
RELAYISH = Pagination(
    cursor_field="pageInfo.endCursor",
    cursor_param="variables.after",
    more_field="pageInfo.hasNextPage",
)


def test_a_pagination_declares_one_style_and_says_which():
    assert GITHUBISH.style == "page"
    assert RELAYISH.style == "cursor"


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({}, "either cursor_field"),
        ({"cursor_field": "a"}, "Cursor pagination needs both"),
        ({"page_param": "page"}, "Page-number pagination needs both"),
        ({"cursor_field": "a", "cursor_param": "b", "page_param": "p"}, "one style"),
    ],
)
def test_a_half_declared_pagination_is_refused_at_build_time(kwargs, message):
    with pytest.raises(ValueError, match=message):
        Pagination(**kwargs)


def test_page_numbers_advance_while_pages_come_back_full():
    previous = {"owner": "o", "per_page": 2, "page": 1}
    assert GITHUBISH.next_page_args([1, 2], previous) == {**previous, "page": 2}


def test_a_short_page_is_the_end_because_there_is_no_other_signal():
    previous = {"per_page": 2, "page": 3}
    assert GITHUBISH.next_page_args([1], previous) is None
    assert GITHUBISH.next_page_args([], previous) is None


def test_the_first_page_is_assumed_when_no_page_number_was_given():
    assert GITHUBISH.next_page_args([1, 2], {"per_page": 2}) == {"per_page": 2, "page": 2}


def test_without_a_page_size_only_an_empty_page_ends_the_walk():
    """Reporting 'maybe' is not an option; an extra empty call beats stopping early."""
    assert GITHUBISH.has_more([1, 2, 3], None) is True
    assert GITHUBISH.has_more([], None) is False


def test_a_search_style_body_is_read_through_items_field():
    previous = {"q": "x", "per_page": 2, "page": 1}
    assert SEARCHISH.next_page_args({"total_count": 9, "items": [1, 2]}, previous) == {
        **previous,
        "page": 2,
    }
    assert SEARCHISH.next_page_args({"total_count": 3, "items": [1]}, previous) is None


def test_a_page_style_pagination_reports_no_cursor():
    assert GITHUBISH.next_cursor([1, 2]) is None


def test_more_field_is_a_path_so_a_relay_connection_can_terminate():
    """A Relay API sends an endCursor on its last page too.

    Before more_field accepted a path, `pageInfo.hasNextPage` was unreachable and
    the cursor fallback said 'another page' forever.
    """
    last = {"nodes": [], "pageInfo": {"hasNextPage": False, "endCursor": "c9"}}
    more = {"nodes": [], "pageInfo": {"hasNextPage": True, "endCursor": "c9"}}

    assert RELAYISH.has_more(last) is False
    assert RELAYISH.has_more(more) is True
    assert RELAYISH.next_page_args(last, {"variables": {}}) is None


def test_a_cursor_param_may_be_a_path_into_a_nested_argument():
    page = {"pageInfo": {"hasNextPage": True, "endCursor": "c2"}}
    assert RELAYISH.next_page_args(page, {"variables": {"first": 50}}) == {
        "variables": {"first": 50, "after": "c2"}
    }


def test_setting_a_nested_cursor_leaves_the_previous_arguments_untouched():
    previous = {"variables": {"first": 50}}
    RELAYISH.next_page_args({"pageInfo": {"hasNextPage": True, "endCursor": "c2"}}, previous)
    assert previous == {"variables": {"first": 50}}


def test_a_missing_more_field_falls_back_to_the_cursor():
    """An API that omits the flag entirely still has to be walkable."""
    partial = Pagination(cursor_field="next", cursor_param="cursor", more_field="has_more")
    assert partial.has_more({"next": "c1"}) is True
    assert partial.has_more({"next": ""}) is False
    # And when the flag is present it wins, even against a live cursor.
    assert partial.has_more({"next": "c1", "has_more": False}) is False


# A cursor kept in an RFC 8288 `Link` header: GitHub's cursor endpoints, GitLab,
# Shopify REST, Sentry. The body is a bare array with nowhere to hold it.
LINKISH = Pagination(
    link_param="after", cursor_field="next_cursor", cursor_param="after", items_field="items"
)
NEXT = "https://api.example.com/v1/alerts"


class LinkPaged(BaseModel):
    after: Annotated[Optional[str], Query()] = None
    per_page: Annotated[Optional[int], Query()] = None


def test_a_link_cursor_is_read_off_the_next_link_among_several():
    header = (
        f'<{NEXT}?page=1>; rel="prev", <{NEXT}?after=c2&before=>; rel="next", '
        f'<{NEXT}?page=9>; rel="last"'
    )
    assert LINKISH.with_link_cursor([1], header) == {"items": [1], "next_cursor": "c2"}


def test_a_link_header_is_parsed_rather_than_split_on_commas():
    """A quoted value may hold `,` and `;`, `rel` may name several relations,
    unquoted, in any case — all legal RFC 8288."""
    header = f'<{NEXT}?after=c1>; title="a, b; c"; rel="prev", <{NEXT}?after=c2>; rel=NEXT'
    assert LINKISH.with_link_cursor([], header)["next_cursor"] == "c2"
    header = f'<{NEXT}?after=c3>; rel="next last"'
    assert LINKISH.with_link_cursor([], header)["next_cursor"] == "c3"


def test_a_link_cursor_is_decoded_once_so_it_is_sent_back_as_given():
    """GitHub's cursors are base64 and arrive percent-encoded in the URL; the
    query encoder encodes them again on the way out."""
    header = f'<{NEXT}?after=Y3Vyc29yOnYy%3D%3D>; rel="next"'
    assert LINKISH.next_cursor(LINKISH.with_link_cursor([], header)) == "Y3Vyc29yOnYy=="


def test_the_last_page_keeps_the_shape_and_says_none():
    """No `rel="next"` and no header at all read the same: the cursor is null,
    and the result is still an object, so its shape does not change on the last page."""
    for header in (None, f'<{NEXT}?page=1>; rel="prev"'):
        last = LINKISH.with_link_cursor([1], header)
        assert last == {"items": [1], "next_cursor": None}
        assert LINKISH.next_page_args(last, {"after": "c1"}) is None
    assert LINKISH.with_link_cursor([], f'<{NEXT}?after=>; rel="next"')["next_cursor"] is None


def test_an_object_body_gains_the_cursor_and_keeps_its_shape():
    """Shopify REST answers `{"products": [...]}`: the list already has a key."""
    page = LINKISH.with_link_cursor({"products": [1]}, f'<{NEXT}?after=c2>; rel="next"')
    assert page == {"products": [1], "next_cursor": "c2"}


def test_a_next_link_without_the_declared_parameter_is_refused_with_the_page_on_it():
    """Read as 'no cursor', a wrong `link_param` stops every walk after page one
    and reports nothing wrong. Refused, but the page the call fetched is not lost."""
    with pytest.raises(DeclarationError, match="carries no 'after' parameter") as refused:
        LINKISH.with_link_cursor([1], f'<{NEXT}?page=2>; rel="next"')
    assert refused.value.result == {"items": [1], "next_cursor": None}  # type: ignore[attr-defined]


def test_an_empty_body_keeps_the_shape_of_every_other_page():
    """A 204 or an empty 200 reaches the cursor as `{}`: without its list, a caller
    reading `page["items"]` failed on exactly that page."""
    page = LINKISH.with_link_cursor({}, f'<{NEXT}?after=c2>; rel="next"')
    assert page == {"items": [], "next_cursor": "c2"}


def test_a_link_cursor_needs_a_result_it_can_be_put_into():
    with pytest.raises(DeclarationError, match="this one is str"):
        LINKISH.with_link_cursor("a summary", f'<{NEXT}?after=c2>; rel="next"')


def test_a_body_cursor_declaration_leaves_the_result_alone():
    assert SLACKISH.with_link_cursor([1], f'<{NEXT}?after=c2>; rel="next"') == [1]


@pytest.mark.parametrize(
    "kwargs, message",
    [
        (dict(link_param="after"), "needs both cursor_field"),
        (dict(link_param="after", cursor_field="next_cursor", cursor_param="after"), "items_field"),
        (
            dict(
                link_param="after",
                cursor_field="meta.next",
                cursor_param="after",
                items_field="items",
            ),
            "plain name",
        ),
        (
            dict(
                link_param="after",
                cursor_field="next_cursor",
                cursor_param="after",
                page_param="page",
                per_page_param="per_page",
                items_field="items",
            ),
            "one style",
        ),
    ],
)
def test_a_link_cursor_declaration_is_checked_when_it_is_made(kwargs, message):
    with pytest.raises(DeclarationError, match=message):
        Pagination(**kwargs)


@respx.mock
async def test_a_link_cursor_reaches_the_result_after_the_response_handler():
    """The handler sees the body the API documents — a bare array — and cannot
    drop a cursor that was never in it."""
    seen: List[Any] = []

    async def trim(response: Any) -> Any:
        seen.append(response)
        return [{"id": item["id"]} for item in response]

    respx.get(f"{BASE}v1/alerts").mock(
        side_effect=[
            httpx.Response(
                200,
                json=[{"id": 1, "noise": "x"}],
                headers={"link": f'<{NEXT}?per_page=1&after=c2>; rel="next"'},
            ),
            httpx.Response(200, json=[{"id": 2, "noise": "y"}]),
        ]
    )
    tool = _tool(
        args_schema=LinkPaged,
        method="GET",
        url_template="v1/alerts",
        pagination=LINKISH,
        response_handler=trim,
    )

    args: Optional[Dict[str, Any]] = {"per_page": 1}
    pages = []
    while args is not None:
        page = await tool.ainvoke(args)
        pages.append(page)
        args = tool.pagination.next_page_args(page, args)

    assert pages == [
        {"items": [{"id": 1}], "next_cursor": "c2"},
        {"items": [{"id": 2}], "next_cursor": None},
    ]
    assert seen == [[{"id": 1, "noise": "x"}], [{"id": 2, "noise": "y"}]]


@respx.mock
async def test_a_tool_that_does_not_declare_a_link_cursor_returns_the_body_as_sent():
    """GitHub sends `Link` on its page-number lists too. Undeclared, it is ignored
    and the bare array the pack's handlers and callers expect is what comes back."""
    respx.get(f"{BASE}v1/alerts").mock(
        return_value=httpx.Response(
            200, json=[{"id": 1}], headers={"link": f'<{NEXT}?page=2>; rel="next"'}
        )
    )
    tool = _tool(
        args_schema=LinkPaged,
        method="GET",
        url_template="v1/alerts",
        pagination=Pagination(page_param="after", per_page_param="per_page"),
    )
    assert await tool.ainvoke(per_page=1) == [{"id": 1}]


# -----------------------------------------------------
# Path parameters cannot rewrite the URL
# -----------------------------------------------------


@respx.mock
async def test_a_path_parameter_cannot_walk_up_the_template():
    """`..` in a path value would change which endpoint is called.

    Reproduced against the live GitHub API before this was refused:
    `repos_get_content(owner=o, repo=r, path="../../other/contents/README.md")`
    returned 200 with a *different repository's* file, and
    `path="../../../../user"` left the repository API altogether. The value
    comes from a model, so this is a boundary, not a typo.
    """
    respx.get(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")

    with pytest.raises(ToolValidationError, match=r"'\.\.' segment"):
        await tool.ainvoke({"id": "../../elsewhere"})


@respx.mock
async def test_a_path_parameter_cannot_start_a_query_string_or_fragment():
    """`?` and `#` are structural: unescaped, a value adds parameters of its own."""
    route = respx.get(url__regex=rf"{BASE}v1/.*").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")

    await tool.ainvoke({"id": "file.md?ref=secret"})
    url = str(route.calls.last.request.url)
    assert "%3F" in url
    assert not route.calls.last.request.url.params

    await tool.ainvoke({"id": "file.md#frag"})
    assert "%23" in str(route.calls.last.request.url)


@respx.mock
async def test_a_path_parameter_stays_inside_its_own_segment():
    """`/` is encoded unless the field declares itself multi-segment."""
    route = respx.get(url__regex=rf"{BASE}v1/.*").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")

    await tool.ainvoke({"id": "a/b"})
    assert "v1/a%2Fb" in str(route.calls.last.request.url)


@respx.mock
async def test_allow_slash_keeps_a_genuinely_multi_segment_value():
    """GitHub's file path is one value that legitimately spans segments."""

    class FilePath(BaseModel):
        path: Annotated[str, Path(allow_slash=True)]

    route = respx.get(url__regex=rf"{BASE}v1/.*").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=FilePath, method="GET", url_template="v1/{path}")

    await tool.ainvoke({"path": "src/charter/tool.py"})
    assert "v1/src/charter/tool.py" in str(route.calls.last.request.url)
    # ...and the opt-in does not also buy an escape hatch.
    with pytest.raises(ToolValidationError, match=r"'\.\.' segment"):
        await tool.ainvoke({"path": "src/../../other"})


@respx.mock
async def test_a_path_parameter_keeps_characters_that_are_legal_in_a_segment():
    """A Calendar id is an email; a Sheets range is `Sheet1!A1:B2`."""
    route = respx.get(url__regex=rf"{BASE}v1/.*").mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Simple, method="GET", url_template="v1/{id}")

    await tool.ainvoke({"id": "Sheet1!A1:B2"})
    assert "v1/Sheet1!A1:B2" in str(route.calls.last.request.url)


# -----------------------------------------------------
# A lone Body() field: what unwraps, and what keeps its name
# -----------------------------------------------------


@pytest.mark.asyncio
@respx.mock
async def test_a_lone_scalar_body_field_keeps_its_name_in_json():
    """Slack's `conversations_join` and GitHub's `actions_rerun_workflow` shape.

    Unwrapping promotes a nested structure's fields to the root. A scalar has
    none, and taking the rule literally sent a bare JSON string as the whole
    document — which every one of these APIs rejects. Both tools were declared
    this way and neither could run.
    """

    class Join(BaseModel):
        channel: Annotated[str, Body()]

    route = respx.post(f"{BASE}join").mock(return_value=httpx.Response(200, json={"ok": True}))
    await _tool(args_schema=Join, method="POST", url_template="join").ainvoke({"channel": "C0123"})

    assert json.loads(route.calls.last.request.content) == {"channel": "C0123"}


@pytest.mark.asyncio
@respx.mock
async def test_a_lone_scalar_body_field_is_form_encodable():
    """Stripe's `payment_methods_attach` shape, and the sharper half of the same
    bug: a form body has no representation for a bare value at all, so this did
    not reach the network — it raised a DeclarationError locally, on a schema the
    author had declared correctly."""

    class Attach(BaseModel):
        payment_method: Annotated[str, Path()]
        customer: Annotated[str, Body()]

    route = respx.post(f"{BASE}v1/payment_methods/pm_1/attach").mock(
        return_value=httpx.Response(200, json={"id": "pm_1"})
    )
    tool = _tool(
        args_schema=Attach,
        method="POST",
        url_template="v1/payment_methods/{payment_method}/attach",
        body_format="form",
    )
    await tool.ainvoke({"payment_method": "pm_1", "customer": "cus_1"})

    assert dict(parse_qsl(route.calls.last.request.content.decode())) == {"customer": "cus_1"}


@pytest.mark.asyncio
@respx.mock
async def test_a_lone_model_body_field_still_unwraps():
    """The other 90%, unchanged: GitHub's `issues_create`, every Google pack."""

    class Issue(BaseModel):
        title: str
        body: Optional[str] = None

    class Create(BaseModel):
        issue: Annotated[Issue, Body()]

    route = respx.post(f"{BASE}issues").mock(return_value=httpx.Response(200, json={}))
    await _tool(args_schema=Create, method="POST", url_template="issues").ainvoke(
        {"issue": {"title": "Bug"}}
    )

    assert json.loads(route.calls.last.request.content) == {"title": "Bug"}


# -----------------------------------------------------
# Responses that are not JSON, and requests that are not documents
# -----------------------------------------------------


def _fetch_tool(**overrides: Any) -> Tool:
    """A minimal GET whose response shape is what each test below is about."""

    class Args(BaseModel):
        thing: Annotated[str, Path()]

    kwargs: Dict[str, Any] = dict(
        name="fetch",
        args_schema=Args,
        method="GET",
        url_template="things/{thing}",
        description="Fetch a thing.",
        action_label="Fetches.",
    )
    kwargs.update(overrides)
    factory = api_key_tool_factory(
        pack="wire", base_url="https://api.example.com/", api_key_headers={"x-api-key": "k"}
    )
    return factory(**kwargs)


@respx.mock
async def test_a_text_response_is_decoded_and_a_binary_one_keeps_its_bytes():
    """`resp.text` replaces what it cannot decode, which is how a ZIP becomes prose.

    A response body that is not text is kept as bytes — base64-encoded, with its
    type and size — because the alternative is handing a caller replacement
    characters that read like content. The failure is one layer below where a
    response handler could catch it, so it is decided here.
    """
    respx.get("https://api.example.com/things/log").mock(
        return_value=httpx.Response(
            200, text="line one\nline two", headers={"Content-Type": "text/plain; charset=utf-8"}
        )
    )
    assert await _fetch_tool().ainvoke(thing="log") == {"raw": "line one\nline two"}

    payload = b"PK\x03\x04\xff\xfe\x00binary"
    respx.get("https://api.example.com/things/zip").mock(
        return_value=httpx.Response(
            200, content=payload, headers={"Content-Type": "application/zip"}
        )
    )
    out = await _fetch_tool().ainvoke(thing="zip")
    assert base64.b64decode(out["raw_base64"]) == payload
    assert out["content_type"] == "application/zip"
    assert out["size_bytes"] == len(payload)
    assert "raw" not in out, "a binary body must not also be offered as text"


@respx.mock
async def test_a_declared_charset_is_what_makes_a_vendor_type_text():
    """No list of media types can cover the vendor ones, and a charset can.

    `application/vnd.github.diff` is a diff and is text; nothing about the type
    string says so. The server saying how its bytes become characters is the one
    signal that generalises.
    """
    respx.get("https://api.example.com/things/diff").mock(
        return_value=httpx.Response(
            200,
            text="@@ -1 +1 @@\n-a\n+b",
            headers={"Content-Type": "application/vnd.example.diff; charset=utf-8"},
        )
    )
    assert await _fetch_tool().ainvoke(thing="diff") == {"raw": "@@ -1 +1 @@\n-a\n+b"}


@respx.mock
async def test_a_redirect_is_not_followed_unless_the_tool_asks():
    """Off by default, because on a JSON API a 3xx is usually a wrong URL.

    Following one silently would hide that. Where the redirect *is* the answer —
    an object store handing back a signed URL — the tool declares it.
    """
    respx.get("https://api.example.com/things/blob").mock(
        return_value=httpx.Response(302, headers={"Location": "https://cdn.example.com/blob"})
    )
    elsewhere = respx.get("https://cdn.example.com/blob").mock(
        return_value=httpx.Response(200, text="the payload", headers={"Content-Type": "text/plain"})
    )

    assert await _fetch_tool().ainvoke(thing="blob") == {}
    assert not elsewhere.called

    assert await _fetch_tool(follow_redirects_override=True).ainvoke(thing="blob") == {
        "raw": "the payload"
    }
    assert elsewhere.called


@respx.mock
async def test_the_credential_does_not_cross_an_origin_on_a_redirect():
    """A signed URL authenticates itself and has no business holding a token.

    httpx drops `Authorization` when a redirect leaves the origin, and following
    redirects is only safe because it does. Asserted rather than assumed: what
    would leak is a credential, and the leak would be silent.
    """
    factory = oauth_tool_factory(
        pack="wire",
        base_url="https://api.example.com/",
        provider="example",
        credential_provider=StaticTokenProvider("secret-token"),
        follow_redirects=True,
    )

    class Args(BaseModel):
        thing: Annotated[str, Path()]

    tool = factory(
        name="fetch",
        args_schema=Args,
        method="GET",
        url_template="things/{thing}",
        description="d",
        action_label="a",
    )

    respx.get("https://api.example.com/things/blob").mock(
        return_value=httpx.Response(302, headers={"Location": "https://cdn.example.com/blob"})
    )
    landed = respx.get("https://cdn.example.com/blob").mock(
        return_value=httpx.Response(200, text="ok", headers={"Content-Type": "text/plain"})
    )

    await tool.ainvoke(thing="blob")

    sent = {k.lower() for k in landed.calls.last.request.headers}
    assert "authorization" not in sent
    assert "secret-token" not in str(landed.calls.last.request.headers)


@respx.mock
async def test_a_raw_body_sends_the_bytes_and_nothing_around_them():
    """For the endpoints that take a *file* rather than a document.

    JSON and form encoding both wrap the value in something; an upload endpoint
    wants neither. The `Content-Type` is the declaration's to set, because there
    is no type that can be inferred from an arbitrary byte string.
    """

    class Upload(BaseModel):
        thing: Annotated[str, Path()]
        content: Annotated[str, Body()]

    factory = api_key_tool_factory(
        pack="wire",
        base_url="https://api.example.com/",
        api_key_headers={"x-api-key": "k"},
        body_format="raw",
        static_headers={"Content-Type": "application/octet-stream"},
    )
    tool = factory(
        name="upload",
        args_schema=Upload,
        method="POST",
        url_template="things/{thing}",
        description="d",
        action_label="a",
        # A lone scalar Body() keeps its name, which is right everywhere but here.
        build_request=lambda model: {"body": model.content},
    )
    route = respx.post("https://api.example.com/things/x").mock(
        return_value=httpx.Response(201, json={"ok": True})
    )

    await tool.ainvoke(thing="x", content="the whole file\n")

    assert route.calls.last.request.content == b"the whole file\n"
    assert route.calls.last.request.headers["Content-Type"] == "application/octet-stream"


async def test_a_raw_body_refuses_a_mapping_rather_than_serialising_one():
    """A dict here means the schema was not the shape the format needs, and
    quietly JSON-encoding it would send a document to an endpoint expecting a
    file."""

    class TwoFields(BaseModel):
        thing: Annotated[str, Path()]
        a: Annotated[str, Body()]
        b: Annotated[str, Body()]

    factory = api_key_tool_factory(
        pack="wire",
        base_url="https://api.example.com/",
        api_key_headers={"x-api-key": "k"},
        body_format="raw",
    )
    tool = factory(
        name="upload",
        args_schema=TwoFields,
        method="POST",
        url_template="things/{thing}",
        description="d",
        action_label="a",
    )
    with pytest.raises(DeclarationError, match="raw body must be a string or bytes"):
        await tool.ainvoke(thing="x", a="1", b="2")


async def test_a_static_body_cannot_be_merged_into_a_raw_one():
    """There is no object to add a key to. Refused rather than dropped."""

    class Args(BaseModel):
        thing: Annotated[str, Path()]
        content: Annotated[str, Body()]

    factory = api_key_tool_factory(
        pack="wire",
        base_url="https://api.example.com/",
        api_key_headers={"x-api-key": "k"},
        body_format="raw",
    )
    tool = factory(
        name="upload",
        args_schema=Args,
        method="POST",
        url_template="things/{thing}",
        description="d",
        action_label="a",
        static_body={"version": "1"},
    )
    with pytest.raises(DeclarationError, match="static_body cannot be merged into a raw body"):
        await tool.ainvoke(thing="x", content="bytes")


# -----------------------------------------------------
# One value in two places
# -----------------------------------------------------


class _Acl(BaseModel):
    role: Optional[str] = None


class AclPatch(BaseModel):
    bucket: Annotated[str, Path(), Body()]
    acl: Annotated[Optional[_Acl], Body()] = None


@respx.mock
async def test_one_value_the_api_wants_twice_is_filled_once_and_sent_to_both():
    """Cloud Storage takes the bucket in the path and again in the body. One field
    marked for both: the model sees `bucket` once, so it cannot send two that
    disagree, and the runtime puts it in both places."""
    route = respx.patch(url__startswith=f"{BASE}b/photos").mock(
        return_value=httpx.Response(200, json={})
    )
    tool = _tool(args_schema=AclPatch, method="PATCH", url_template="b/{bucket}")
    assert list(tool.to_json_schema()["parameters"]["properties"]) == ["bucket", "acl"]
    await tool.ainvoke(bucket="photos", acl={"role": "READER"})
    # Two body fields, so the keys stay: the copy counts as a body field, and
    # `acl` is not unwrapped into the root as a lone model would be.
    assert json.loads(route.calls[0].request.content) == {
        "bucket": "photos",
        "acl": {"role": "READER"},
    }


@respx.mock
async def test_one_value_can_go_to_the_path_query_header_and_body_at_once():
    class Everywhere(BaseModel):
        bucket: Annotated[str, Path(), Query(), Header("X-Bucket"), Body()]

    route = respx.post(url__startswith=f"{BASE}b/photos").mock(
        return_value=httpx.Response(200, json={})
    )
    await _tool(args_schema=Everywhere, url_template="b/{bucket}").ainvoke(bucket="photos")
    sent = route.calls[0].request
    assert dict(sent.url.params) == {"bucket": "photos"}
    assert sent.headers["x-bucket"] == "photos"
    # A lone scalar body field keeps its key.
    assert json.loads(sent.content) == {"bucket": "photos"}


@respx.mock
async def test_an_optional_scope_left_out_is_left_out_of_the_body_too():
    class Scoped(BaseModel):
        bucket: Annotated[Optional[str], Path(), Body()] = None
        role: Annotated[Optional[str], Body()] = None

    route = respx.post(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Scoped, url_template=("b/{bucket}/acl", "acl"))
    await tool.ainvoke(role="R")
    await tool.ainvoke(bucket="p", role="R")
    wide, narrow = (call.request for call in route.calls)
    assert (wide.url.path, json.loads(wide.content)) == ("/acl", {"role": "R"})
    assert (narrow.url.path, json.loads(narrow.content)) == (
        "/b/p/acl",
        {"bucket": "p", "role": "R"},
    )


def test_a_place_marked_twice_is_refused():
    class Twice(BaseModel):
        bucket: Annotated[str, Path(), Path()]

    with pytest.raises(DeclarationError, match="marked Path\\(\\) twice"):
        _tool(args_schema=Twice, url_template="b/{bucket}")


def test_a_whole_raw_body_cannot_also_be_sent_somewhere_else():
    class Raw(BaseModel):
        bucket: Annotated[str, Path(), Body(media_type="text/plain")]

    with pytest.raises(DeclarationError, match="whole request body, sent as text/plain"):
        _tool(args_schema=Raw, url_template="b/{bucket}")


@respx.mock
async def test_a_transformed_value_is_transformed_in_every_place_it_goes():
    """The transform pass routed a value to its first marker only, so the body
    carried the value the `Format` was declared to replace."""
    from charter import Format

    class Keyed(BaseModel):
        key: Annotated[str, Path(), Body(), Format("base64url")]
        note: Annotated[str, Body()] = "n"

    route = respx.post(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    await _tool(args_schema=Keyed, url_template="k/{key}").ainvoke(key="hi there", note="n")
    sent = route.calls[0].request
    assert sent.url.path == "/k/aGkgdGhlcmU"
    assert json.loads(sent.content) == {"key": "aGkgdGhlcmU", "note": "n"}


@respx.mock
async def test_a_fact_the_host_passes_for_the_rules_does_not_change_the_body():
    """A `FromContext()` field with no place to go is not a body field. Counted as
    one, adding it to a tool turned `{"a": "x"}` into `{"body": {"a": "x"}}`."""
    from charter import FromContext

    class Inner(BaseModel):
        a: Optional[str] = None

    class Plain(BaseModel):
        body: Annotated[Inner, Body()]

    class WithFact(Plain):
        customer_id: Annotated[str, FromContext()]

    route = respx.post(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    await _tool(args_schema=Plain, url_template="v1/x").ainvoke(body={"a": "x"})
    await _tool(args_schema=WithFact, url_template="v1/x").ainvoke(
        {"body": {"a": "x"}}, context={"customer_id": "c1"}
    )
    plain, with_fact = (json.loads(call.request.content) for call in route.calls)
    assert plain == with_fact == {"a": "x"}


@respx.mock
async def test_a_raw_body_alternative_leaves_a_value_also_sent_in_the_path_to_the_path():
    """Graph's MIME `sendMail` beside a mailbox the path and the JSON body both take:
    when the raw body is sent, the mailbox still goes in the URL, and its copy in
    the body, which has no room for it, is not a conflict."""

    class Send(BaseModel):
        mailbox: Annotated[str, Path(), Body()]
        subject: Annotated[Optional[str], Body()] = None
        mime: Annotated[Optional[str], Body(media_type="text/plain")] = None

    route = respx.post(url__startswith=BASE).mock(return_value=httpx.Response(202))
    tool = _tool(args_schema=Send, url_template="users/{mailbox}/sendMail")
    await tool.ainvoke(mailbox="ana", mime="RnJvbTog")
    sent = route.calls[0].request
    assert (sent.url.path, sent.content) == ("/users/ana/sendMail", b"RnJvbTog")
    with pytest.raises(ToolValidationError):
        await tool.ainvoke(mailbox="ana", mime="RnJvbTog", subject="Hi")


def test_two_fields_the_model_would_see_under_one_name_are_refused_when_the_tool_is_built():
    """Not on the first call: by then it is an agent's run that fails."""

    class Clash(BaseModel):
        name: Annotated[str, Path()]
        name_2: Annotated[Optional[str], Body(), WireName("name")] = None

    with pytest.raises(DeclarationError, match="both reach the model as 'name'"):
        _tool(args_schema=Clash, url_template="v/{name}")


@respx.mock
async def test_a_mapping_in_the_query_is_bracketed_under_repeat_too():
    """Handed to httpx as it was, a mapping went out as Python's text for it,
    `scope={'type': 'account'}`; lists still repeat their key."""

    class Scope(BaseModel):
        type: str

    class Find(BaseModel):
        scope: Annotated[Scope, Query()]
        ids: Annotated[Optional[List[str]], Query()] = None
        tags: Annotated[Optional[Dict[str, List[str]]], Query()] = None

    route = respx.get(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    await _tool(args_schema=Find, method="GET", url_template="find").ainvoke(
        scope={"type": "account"}, ids=["a", "b"], tags={"x": ["1", "2"]}
    )
    params = route.calls[0].request.url.params
    assert params.get_list("scope[type]") == ["account"]
    assert params.get_list("ids") == ["a", "b"]
    assert params.get_list("tags[x]") == ["1", "2"]


# -----------------------------------------------------
# A list as one value: array_format "comma", "space", "pipe"
# -----------------------------------------------------


class Messages(BaseModel):
    """Graph's shape: OData query options, each a list joined by a comma."""

    select: Annotated[Optional[List[str]], Query(), WireName("$select")] = None
    orderby: Annotated[Optional[List[str]], Query(), WireName("$orderby")] = None
    labels: Annotated[Optional[List[str]], Query()] = None
    created: Annotated[Optional[Dict[str, int]], Query()] = None
    top: Annotated[Optional[int], Query(), WireName("$top")] = None


def _messages(array_format: str) -> Tool:
    return _tool(
        args_schema=Messages,
        method="GET",
        url_template="me/messages",
        array_format=array_format,
        static_query={"api-version": "2"},
    )


@respx.mock
@pytest.mark.parametrize(
    "array_format, select, orderby",
    [
        ("comma", "%24select=id,subject", "%24orderby=received%20desc,subject"),
        ("pipe", "%24select=id%7Csubject", "%24orderby=received%20desc%7Csubject"),
    ],
)
async def test_a_joined_list_keeps_its_delimiter_as_itself_in_the_url(
    array_format, select, orderby
):
    """httpx would send `$select=id%2Csubject`, and a server that splits before it
    decodes (Node's `qs`, `comma: true`) would read one item. A mapping is still
    bracketed, an empty list still sends nothing, and the rest is httpx's own."""
    route = respx.get(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    await _messages(array_format).ainvoke(
        select=["id", "subject"],
        orderby=["received desc", "subject"],
        labels=[],
        created={"gte": 1},
        top=5,
    )
    query = route.calls[0].request.url.query.decode().split("&")
    assert select in query and orderby in query
    assert {"created%5Bgte%5D=1", "%24top=5", "api-version=2"} <= set(query)
    assert not any(part.startswith("labels") for part in query)


@respx.mock
async def test_a_space_joined_list_is_written_with_an_encoded_space():
    """OAuth's `scope=a b`: a space cannot appear in a URL as it is."""
    route = respx.get(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    await _messages("space").ainvoke(labels=["read", "write"])
    assert route.calls[0].request.url.query.decode().endswith("labels=read%20write")


@respx.mock
@pytest.mark.parametrize(
    "array_format, item", [("comma", "id,secret"), ("space", "received desc"), ("pipe", "a|b")]
)
async def test_an_item_holding_the_delimiter_is_refused_before_any_request(array_format, item):
    """The API would read it as two items, past the schema's check on each."""
    route = respx.get(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    with pytest.raises(ToolValidationError, match="separator between items"):
        await _messages(array_format).ainvoke(labels=["ok", item])
    assert not route.called


class Tagged(BaseModel):
    tags: Annotated[List[str], Body()]
    lines: Annotated[Optional[List[Dict[str, Any]]], Body()] = None
    enabled: Annotated[Optional[bool], Body()] = None


@respx.mock
async def test_a_joined_list_in_a_form_body_is_one_field_and_a_list_of_mappings_keeps_its_index():
    route = respx.post(f"{BASE}v1/charges").mock(return_value=httpx.Response(200, json={}))
    await _tool(args_schema=Tagged, body_format="form", array_format="comma").ainvoke(
        tags=["a", "b"], lines=[{"sku": "x"}, {"sku": "y"}], enabled=True
    )
    assert _form(route.calls[0].request) == {
        "tags": "a,b",
        "lines[0][sku]": "x",
        "lines[1][sku]": "y",
        "enabled": "true",
    }


@respx.mock
async def test_a_joined_list_in_a_multipart_body_is_one_part():
    route = respx.post(f"{BASE}v1/charges").mock(return_value=httpx.Response(200, json={}))
    await _tool(args_schema=Tagged, body_format="multipart", array_format="pipe").ainvoke(
        tags=["a", "b"], lines=[{"sku": "x"}]
    )
    body = route.calls[0].request.content
    assert body.count(b'name="tags"') == 1 and b"a|b" in body
    assert b'[{"sku":"x"}]' in body


class Ranges(BaseModel):
    ids: Annotated[List[str], Path()]
    values_only: Annotated[bool, Path()]


@respx.mock
async def test_a_list_in_a_path_is_comma_joined_and_a_bool_is_spelled_as_json_spells_it():
    """Python's text for either went out before: `['a', 'b']`, and `True` where
    Graph's `usedRange(valuesOnly={valuesOnly})` reads `true`."""
    route = respx.get(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    tool = _tool(
        args_schema=Ranges,
        method="GET",
        url_template="items/{ids}/usedRange(valuesOnly={values_only})",
    )
    await tool.ainvoke(ids=["a", "b c"], values_only=True)
    assert (
        route.calls[0].request.url.raw_path.decode() == "/items/a,b%20c/usedRange(valuesOnly=true)"
    )
    with pytest.raises(ToolValidationError, match="separator between items"):
        await tool.ainvoke(ids=["a,b"], values_only=False)
    assert route.call_count == 1


def test_an_array_format_charter_does_not_know_is_refused_when_the_tool_is_built():
    """Misspelled, it sent every list as repeated keys."""
    with pytest.raises(DeclarationError, match="array_format='comas'"):
        _tool(array_format="comas")


@respx.mock
async def test_a_percent_sign_in_a_joined_item_is_encoded_so_it_cannot_split_it():
    """httpx leaves an existing `%2C` alone in a value; in a joined item it would
    decode to the delimiter on the server, and one item would arrive as two."""
    route = respx.get(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    await _messages("comma").ainvoke(labels=["50%2Coff", "b"])
    assert route.calls[0].request.url.query.decode().endswith("labels=50%252Coff,b")


def test_a_joined_value_survives_copy_and_pickle():
    """A hook or a log handler that copies a form body copies its values."""
    import copy
    import pickle

    from charter.execution.http import _Joined

    joined = _Joined(["a", "b"], ",")
    for again in (copy.copy(joined), copy.deepcopy(joined), pickle.loads(pickle.dumps(joined))):
        assert (again, again.items, again.in_url()) == ("a,b", ("a", "b"), "a,b")


async def test_call_api_refuses_an_array_format_it_does_not_know_too():
    from charter.execution.http import call_api

    with pytest.raises(DeclarationError, match="array_format='comas'"):
        await call_api("GET", "me/messages", Messages(), base_url=BASE, array_format="comas")  # type: ignore[arg-type]


# -----------------------------------------------------
# An empty path value, and a set anywhere
# -----------------------------------------------------


class Item(BaseModel):
    user: Annotated[str, Path()]
    item: Annotated[str, Path()]


@respx.mock
@pytest.mark.parametrize("user, item", [("", "i1"), ("u1", "")])
async def test_an_empty_path_value_is_refused_rather_than_left_an_empty_segment(user, item):
    """`users//items/i1` is another endpoint to a server that merges slashes, and
    `DELETE users/u1/items/` is the collection rather than the item."""
    route = respx.route(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    tool = _tool(args_schema=Item, method="DELETE", url_template="users/{user}/items/{item}")
    with pytest.raises(ToolValidationError, match="is empty"):
        await tool.ainvoke(user=user, item=item)
    with pytest.raises(ToolValidationError, match="is empty"):
        await _tool(args_schema=Ranges, method="GET", url_template="r/{ids}/{values_only}").ainvoke(
            ids=[], values_only=True
        )
    assert not route.called


@respx.mock
async def test_a_field_whose_empty_value_means_something_opts_in():
    class Contents(BaseModel):
        path: Annotated[str, Path(allow_slash=True, allow_empty=True)]

    route = respx.get(f"{BASE}contents/").mock(return_value=httpx.Response(200, json=[]))
    await _tool(args_schema=Contents, method="GET", url_template="contents/{path}").ainvoke(path="")
    assert route.called
    assert (
        repr(Path(allow_slash=True, allow_empty=True)) == "Path(allow_slash=True, allow_empty=True)"
    )
    assert repr(Path()) == "Path()"


class Colour(str, Enum):
    red = "red"
    blue = "blue"


class Labelled(BaseModel):
    names: Set[str]
    colours: Set[Colour]


class Sets(BaseModel):
    ids: Annotated[Set[str], Path()]
    kinds: Annotated[Optional[FrozenSet[int]], Query()] = None
    by_team: Annotated[Optional[Dict[str, Set[str]]], Query()] = None
    tags: Annotated[Optional[Set[str]], Body()] = None
    labels: Annotated[Optional[Labelled], Body()] = None


# Ten strings: their hash order changes with every process, and comes out sorted by
# chance about once in 3.6 million, so only sorting passes these.
TEN = ["q", "c", "k", "a", "x", "f", "m", "z", "b", "t"]
SORTED = sorted(TEN)


@respx.mock
@pytest.mark.parametrize("body_format", ["json", "form"])
async def test_a_set_is_sent_as_a_list_in_one_order_wherever_it_is(body_format):
    """It went out as Python's text, `%7B'b',%20'a'%7D`, in the path, the query and a
    form body, and raised a bare TypeError from a JSON one. Sorted, because a set
    iterates in hash order, which for strings changes from process to process."""
    route = respx.post(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    await _tool(
        args_schema=Sets, url_template="teams/{ids}", body_format=body_format, body_case="snake"
    ).ainvoke(
        ids=set(TEN),
        kinds=frozenset({10, 2}),
        by_team={"core": set(TEN)},
        tags=set(TEN),
        labels={"names": set(TEN), "colours": {"red", "blue"}},
    )
    request = route.calls[0].request
    assert request.url.raw_path.decode().startswith(f"/teams/{','.join(SORTED)}?")
    assert request.url.params.get_list("kinds") == ["2", "10"]
    assert request.url.params.get_list("by_team[core]") == SORTED
    if body_format == "json":
        assert json.loads(request.content) == {
            "tags": SORTED,
            "labels": {"names": SORTED, "colours": ["blue", "red"]},
        }
    else:
        form = parse_qs(request.content.decode())
        assert form == {
            "tags": SORTED,
            "labels[names]": SORTED,
            "labels[colours]": ["blue", "red"],
        }


@respx.mock
async def test_a_set_inside_a_model_a_format_rewrote_is_in_order_too():
    """A nested Format sends the model's JSON dump, where pydantic made each set
    a list in hash order."""
    from charter import Format

    class Note(BaseModel):
        text: Annotated[str, Format("base64")]
        tags: Set[str]

    class Post(BaseModel):
        note: Annotated[Note, Body()]

    route = respx.post(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    await _tool(args_schema=Post).ainvoke(note={"text": "hi", "tags": set(TEN)})
    assert json.loads(route.calls[0].request.content) == {
        "text": base64.b64encode(b"hi").decode(),
        "tags": SORTED,
    }


def test_a_frozenset_is_refused_as_a_header_as_a_set_is():
    from charter.execution.http import render_header

    with pytest.raises(DeclarationError, match="takes one value"):
        render_header("tags", Header("X-Tags"), frozenset({"a"}))


# -----------------------------------------------------
# One field, every combination of places and markers
# -----------------------------------------------------

_PLACES = ("path", "query", "header", "body")
_COMBINATIONS = [
    (places, wire, fmt, ctx, extra)
    for count in range(1, 5)
    for places in itertools.combinations(_PLACES, count)
    for wire, fmt, ctx, extra in itertools.product(
        (None, "theKey"), (False, True), (False, True), (False, True)
    )
]


def _combination_id(places, wire, fmt, ctx, extra) -> str:
    flags = [
        f for f, on in (("wire", wire), ("format", fmt), ("context", ctx), ("note", extra)) if on
    ]
    return "+".join(places) + (f"-{'-'.join(flags)}" if flags else "")


@respx.mock
@pytest.mark.parametrize(
    "places, wire, fmt, ctx, extra",
    _COMBINATIONS,
    ids=[_combination_id(*c) for c in _COMBINATIONS],
)
async def test_one_field_reaches_every_place_it_is_marked_for(places, wire, fmt, ctx, extra):
    """Every set of places one field can be marked for, with and without a wire
    name, a Format, a host-supplied value and a second body field beside it: the
    value reaches each place, transformed where a Format says, and only those.

    The transformer once sent a value to its first place only, so the body of a
    field marked `Path(), Body(), Format(...)` carried the value the Format was
    declared to replace."""
    from pydantic import Field, create_model

    from charter import Format, FromContext

    markers: List[Any] = [
        {"path": Path(), "query": Query(), "header": Header("X-Val"), "body": Body()}[p]
        for p in places
    ]
    markers += [WireName(wire)] if wire else []
    markers += [Format("base64url")] if fmt else []
    markers += [FromContext()] if ctx else []
    fields: Dict[str, Any] = {"val": (Annotated[(str, *markers)], Field(...))}
    if extra:
        fields["note"] = (Annotated[Optional[str], Body()], Field(None))
    key = wire or "val"
    tool = _tool(
        args_schema=create_model("Combination", **fields),
        url_template=f"r/{{{key}}}" if "path" in places else "r",
        body_case="snake",
    )
    value = "a b"
    expected = base64.urlsafe_b64encode(value.encode()).decode().rstrip("=") if fmt else value
    args: Dict[str, Any] = {} if ctx else {key: value}
    if extra:
        args["note"] = "n"
    route = respx.post(url__startswith=BASE).mock(return_value=httpx.Response(200, json={}))
    # A client without certificates: one of the tool's own per call loads them,
    # 40 ms a call, and nothing here is TLS.
    async with httpx.AsyncClient(verify=False) as client:
        await tool.ainvoke(args, context={"val": value} if ctx else None, client=client)

    request = route.calls[0].request
    body = json.loads(request.content) if request.content else {}
    got = {
        "path": unquote(request.url.path.split("/")[-1]) if "path" in places else None,
        "query": request.url.params.get(key) if "query" in places else None,
        "header": request.headers.get("x-val") if "header" in places else None,
        "body": (body.get(key) if isinstance(body, dict) else body) if "body" in places else None,
    }
    assert got == {p: (expected if p in places else None) for p in _PLACES}
    if extra:
        assert body.get("note") == "n"
