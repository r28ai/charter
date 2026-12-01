"""``scripts/compare_pack_to_spec.py`` — what moved between a pack and its spec.

Each test drafts a small pack with the generator, changes the spec the way a
vendor does, and asserts the comparison reports exactly that. The first property
is the one the rest stand on: a pack compared with the spec it was drafted from
differs in nothing, so whatever the script reports for a shipped pack is the
vendor's change or the review's, never the script's.
"""

from __future__ import annotations

import copy
import importlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional

import pytest
from pydantic import BaseModel, create_model

import charter.packs

_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


generator = sys.modules.get("openapi_to_pack") or _load("openapi_to_pack")
drift = _load("compare_pack_to_spec")


@pytest.fixture
def packs_dir(tmp_path, monkeypatch):
    root = tmp_path / "packs"
    root.mkdir()
    monkeypatch.setattr(charter.packs, "__path__", [*charter.packs.__path__, str(root)])
    yield root
    for name in [m for m in sys.modules if m.startswith("charter.packs.gen")]:
        del sys.modules[name]


def _draft(packs_dir: Path, pack: str, spec: Dict[str, Any]) -> Path:
    source = packs_dir.parent / f"{pack}.json"
    source.write_text(json.dumps(spec))
    out = str(packs_dir / pack)
    assert generator.main([str(source), "--pack", pack, "--out", out, "--no-format"]) == 0
    importlib.invalidate_caches()
    importlib.import_module(f"charter.packs.{pack}")
    return source


def _against(packs_dir: Path, pack: str, spec: Dict[str, Any]):
    changed = packs_dir.parent / f"{pack}-changed.json"
    changed.write_text(json.dumps(spec))
    return drift.compare(pack, str(changed))


SHOP: Dict[str, Any] = {
    "openapi": "3.0.3",
    "info": {"title": "Shop", "version": "2026-01-01"},
    "servers": [{"url": "https://api.shop.test/v1"}],
    "components": {
        "securitySchemes": {"key": {"type": "apiKey", "in": "header", "name": "X-Key"}},
        "schemas": {
            "Address": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City."},
                    "kind": {"type": "string", "enum": ["home", "work"], "description": "Kind."},
                },
            }
        },
    },
    "paths": {
        "/orders": {
            "get": {
                "operationId": "listOrders",
                "description": "List orders.",
                "parameters": [
                    {
                        "name": "status",
                        "in": "query",
                        "description": "Status.",
                        "schema": {"type": "string", "enum": ["open", "closed"]},
                    }
                ],
            },
            "post": {
                "operationId": "createOrder",
                "description": "Create an order.",
                "requestBody": {
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "required": ["item"],
                                "properties": {
                                    "item": {"type": "string", "description": "Item."},
                                    "shipTo": {"$ref": "#/components/schemas/Address"},
                                },
                            }
                        }
                    }
                },
            },
        },
        "/orders/{id}": {
            "get": {
                "operationId": "getOrder",
                "description": "Get one order.",
                "parameters": [
                    {
                        "name": "id",
                        "in": "path",
                        "required": True,
                        "description": "Its id.",
                        "schema": {"type": "string"},
                    }
                ],
            }
        },
    },
}


def test_a_pack_compared_with_the_spec_it_was_drafted_from_differs_in_nothing(packs_dir):
    source = _draft(packs_dir, "genshop", SHOP)
    report = drift.compare("genshop", str(source))
    assert (report.matched, report.tools) == (3, 3)
    assert report.findings == {}
    assert not report.drifted


def test_a_discovery_document_round_trips_too(packs_dir):
    from tests.test_openapi_to_pack import TASKS_DISCOVERY

    source = _draft(packs_dir, "gentasks", TASKS_DISCOVERY)
    report = drift.compare("gentasks", str(source))
    assert report.findings == {}
    assert report.stated_version == "v2"


def test_two_inputs_the_api_names_the_same_are_compared_as_two(packs_dir):
    """GitHub's variable update takes `name` in the path and in the body. Keyed by
    wire name alone, one overwrote the other and the body's was reported missing."""
    from tests.test_openapi_to_pack import VARIABLES

    source = _draft(packs_dir, "genvars", VARIABLES)
    tool = importlib.import_module("charter.packs.genvars").update_variable
    args = drift.tool_args(tool)
    assert (args["name"].where, args["name@body"].where) == ("path", "body")
    assert (args["value"].where, args["value@body"].where) == ("query", "body")
    assert drift.compare("genvars", str(source)).findings == {}


def test_what_a_vendor_changes_is_reported_where_a_reviewer_acts_on_it(packs_dir):
    _draft(packs_dir, "genshop", SHOP)
    spec = copy.deepcopy(SHOP)
    listing = spec["paths"]["/orders"]["get"]
    listing["parameters"][0]["required"] = True
    listing["parameters"][0]["schema"]["enum"] = ["open"]
    listing["parameters"].append(
        {"name": "since", "in": "query", "description": "After.", "schema": {"type": "string"}}
    )
    address = spec["components"]["schemas"]["Address"]["properties"]
    address["kind"]["enum"].append("pickup")
    address["zip"] = {"type": "string", "description": "Postcode."}
    spec["paths"]["/orders/{id}"] = {
        "delete": {"operationId": "deleteOrder", "description": "Delete one.", "parameters": []}
    }

    report = _against(packs_dir, "genshop", spec)
    assert report.findings == {
        drift.NEW: ["list_orders.since (query)", "create_order.ship_to.zip (body)"],
        drift.SPEC_ONLY_VALUES: ["create_order.ship_to.kind: 'pickup'"],
        drift.PACK_ONLY_VALUES: ["list_orders.status: 'closed'"],
        drift.REQUIRED_BY_SPEC: ["list_orders.status: pack optional, spec required"],
        drift.UNMATCHED: ["get_order: GET /v1/orders/{}"],
        drift.NEW_OPERATIONS: ["DELETE /v1/orders/{}"],
    }


def test_a_spec_that_describes_another_version_is_an_upgrade_not_drift(packs_dir):
    _draft(packs_dir, "genshop", SHOP)
    assert importlib.import_module("charter.packs.genshop").API_VERSION == "2026-01-01"
    report = _against(
        packs_dir, "genshop", {**SHOP, "info": {**SHOP["info"], "version": "2026-06-01"}}
    )
    (line,) = report.findings[drift.VERSION]
    assert line.startswith("the spec describes 2026-06-01; the pack declares 2026-01-01")


def test_a_pack_with_nothing_machine_readable_to_compare_is_skipped_and_says_so(packs_dir):
    _draft(packs_dir, "genshop", SHOP)
    assert drift.compare("genshop").skipped == (
        "no machine-readable spec (the comment on SPEC_URL says why)"
    )


# -----------------------------------------------------
# Unions: matching members, and a pack that flattens one
# -----------------------------------------------------


class _Select(BaseModel):
    question_type: Literal["select"]
    multiple: Literal[False] = False


class _MultiSelect(BaseModel):
    question_type: Literal["select"]
    multiple: Literal[True]
    max_choices: Optional[int] = None


class _Text(BaseModel):
    question_type: Literal["text"]


def test_a_union_member_is_paired_with_the_one_that_shares_the_most_tags():
    """Two `select` members, told apart only by `multiple`: Luma's answers."""
    pairs = list(drift._pairs([_MultiSelect, _Text], [_Select, _MultiSelect, _Text]))
    assert pairs == [(_MultiSelect, _MultiSelect), (_Text, _Text)]


class _Wait(BaseModel):
    type: Literal["wait"]
    milliseconds: int


class _Click(BaseModel):
    type: Literal["click"]
    selector: str


def test_a_union_the_pack_flattens_compares_as_the_members_merged():
    """Firecrawl's spec has one action per `type`; its pack, one `Action` with
    every field. Merged, a field is required only where every member requires it."""
    merged = drift._merged([_Wait, _Click])
    assert set(merged) == {"type", "milliseconds", "selector"}
    assert merged["type"].values == {"wait", "click"}
    assert merged["type"].required
    assert not merged["selector"].required and not merged["milliseconds"].required


def test_every_report_section_is_printed_in_order():
    report = drift.Report("p", "https://x.test/spec.json", "v1")
    report.add(drift.NEW_OPERATIONS, "GET /v1/new")
    report.add(drift.NEW, "t.added (query)")
    printed = drift.render(report, None).splitlines()
    sections: List[str] = [
        line.strip() for line in printed if line.startswith("  ") and line.endswith("):")
    ]
    assert sections == [f"{drift.NEW} (1):", f"{drift.NEW_OPERATIONS} (1):"]
    # Neither breaks a call, and the report says so rather than "nothing differs".
    assert "nothing to act on" in printed[1]


def test_inputs_are_keyed_by_location_whatever_order_the_pack_declares_them_in():
    """Keyed by declaration order, a pack with its body field first paired the
    body with the draft's path parameter."""
    from typing import Annotated

    from charter import Body, Tool, WireName
    from charter import Path as PathMarker

    class BodyFirst(BaseModel):
        body_name: Annotated[Optional[str], Body(), WireName("name", wire_only=True)] = None
        name: Annotated[str, PathMarker()]

    tool = Tool(
        name="t",
        method="PATCH",
        url_template="v/{name}",
        args_schema=BodyFirst,
        base_url="https://x.test/",
        api_key_headers={"k": "v"},
    )
    args = drift.tool_args(tool)
    assert (args["name"].where, args["name@body"].where) == ("path", "body")


def test_every_operation_a_tool_routes_to_is_covered(packs_dir):
    """Graph's `messages_list` calls `/me/mailFolders/{id}/messages` and
    `/me/messages`; both are operations the pack has."""
    from charter import Tool

    spec = copy.deepcopy(SHOP)
    spec["paths"]["/stores/{store}/orders"] = {
        "get": copy.deepcopy(spec["paths"]["/orders"]["get"])
    }
    spec["paths"]["/stores/{store}/orders"]["get"]["operationId"] = "listStoreOrders"
    spec["paths"]["/stores/{store}/orders"]["get"]["parameters"].append(
        {"name": "store", "in": "path", "required": True, "schema": {"type": "string"}}
    )
    source = _draft(packs_dir, "genshop", spec)
    pack = importlib.import_module("charter.packs.genshop")
    listing = pack.list_orders
    both = Tool(
        name="list_orders",
        method="GET",
        url_template=("v1/stores/{store}/orders", "v1/orders"),
        args_schema=pack.list_store_orders.args_schema,
        base_url="https://api.shop.test/",
        api_key_headers={"k": "v"},
    )
    report = drift.Report("genshop", str(source), None)
    others = [t for t in pack.TOOLS if t not in (listing, pack.list_store_orders)]
    drafted = importlib.import_module("charter.packs.genshop").TOOLS
    drift.compare_tools(report, [both, *others], list(drafted))
    assert drift.NEW_OPERATIONS not in report.findings


@pytest.mark.parametrize(
    "url, graphql",
    [
        ("https://raw.githubusercontent.com/linear/linear/master/schema.graphql", True),
        ("https://shopify.dev/admin-graphql-direct-proxy/2026-07", True),
        ("https://docs.x.test/graphql-api/openapi.json", False),
        ("https://docs.x.test/openapi.json", False),
    ],
)
def test_graphql_is_told_from_a_rest_spec_by_the_url_s_shape(url, graphql):
    assert drift._is_graphql(url) is graphql


def test_one_field_sent_to_two_places_compares_equal_to_two_fields(packs_dir):
    """A pack reviewed into one `name` (`Path(), Body()`) against a draft that has it
    twice is the same request on the wire, so it is not drift, nor is the body
    copy's requiredness: it is always sent."""
    from typing import Annotated

    from tests.test_openapi_to_pack import VARIABLES

    from charter import Body, Query, Tool, WireName
    from charter import Path as PathMarker

    source = _draft(packs_dir, "genvars", VARIABLES)
    drafted = importlib.import_module("charter.packs.genvars")
    assert "body_name" in drafted.update_variable.args_schema.model_fields

    class Reviewed(BaseModel):
        repo: Annotated[str, PathMarker()]
        name: Annotated[str, PathMarker(), Body()]
        value: Annotated[Optional[str], Query()] = None
        body_value: Annotated[Optional[str], Body(), WireName("value", wire_only=True)] = None

    reviewed = Tool(
        name="update_variable",
        method="PATCH",
        url_template="repos/{repo}/variables/{name}",
        args_schema=Reviewed,
        base_url="https://api.vars.test/",
        api_key_headers={"k": "v"},
    )
    assert drift.tool_args(reviewed)["name@body"].copy
    report = drift.Report("genvars", str(source), None)
    drift.compare_tools(report, [reviewed], list(drafted.TOOLS))
    assert report.findings == {}


def test_of_two_draft_tools_at_one_route_the_one_of_the_same_name_is_compared():
    """Google serves many methods at `v1/{+name}`; the first was paired with every
    pack tool at that route."""
    from typing import Annotated

    from charter import Path as PathMarker
    from charter import Query, Tool

    def tool(name: str, field: str) -> Tool:
        model = type(
            f"{name}Req",
            (BaseModel,),
            {
                "__annotations__": {
                    "name": Annotated[str, PathMarker()],
                    field: Annotated[Optional[str], Query()],
                },
                field: None,
            },
        )
        return Tool(
            name=name,
            method="GET",
            url_template="v1/{name}",
            args_schema=model,
            base_url="https://x.test/",
            api_key_headers={"k": "v"},
        )

    spaces, messages = tool("spaces_get", "view"), tool("messages_get", "thread")
    report = drift.Report("p", None, None)
    drift.compare_tools(report, [tool("messages_get", "thread")], [spaces, messages])
    assert drift.NEW not in report.findings and drift.PACK_ONLY not in report.findings
    assert report.findings[drift.NEW_OPERATIONS] == ["GET /v1/{}"]


class _IsEmpty(BaseModel):
    is_empty: Literal[True]


class _IsNotEmpty(BaseModel):
    is_not_empty: Literal[True]


def test_union_members_with_one_tag_are_told_apart_by_their_fields():
    """Notion's filter conditions all carry the tag `True`; paired by tag alone, a
    draft compared with itself reported `is_empty` new and `is_not_empty` gone."""
    pairs = dict(drift._pairs([_IsNotEmpty, _IsEmpty], [_IsEmpty, _IsNotEmpty]))
    assert pairs == {_IsNotEmpty: _IsNotEmpty, _IsEmpty: _IsEmpty}


def test_a_list_the_spec_spells_another_way_is_reported_for_the_tools_that_send_one(packs_dir):
    """A Stripe draft sent `expand=a&expand=b`, answered 400 "Invalid array": a
    pack whose spelling the spec contradicts is drift, on the tools it touches."""
    spec = copy.deepcopy(SHOP)
    tags = {
        "name": "tags",
        "in": "query",
        "description": "Tags.",
        "schema": {"type": "array", "items": {"type": "string"}},
    }
    spec["paths"]["/orders"]["get"]["parameters"].append(tags)
    _draft(packs_dir, "genshop", spec)
    joined = copy.deepcopy(spec)
    joined["paths"]["/orders"]["get"]["parameters"][-1].update(style="form", explode=False)
    report = _against(packs_dir, "genshop", joined)
    assert report.findings == {
        drift.SPELLING: [
            "list_orders: the pack sends array_format='repeat', the spec declares 'comma'"
        ]
    }


# ------------------------------------------------------------------
# The baseline: only what moved since the findings already seen
# ------------------------------------------------------------------


def _vendor_moves(packs_dir: Path, monkeypatch, spec: Dict[str, Any]) -> None:
    """Point the drafted pack's SPEC_URL at ``spec``, as the vendor's file changing."""
    published = packs_dir.parent / "genshop-published.json"
    published.write_text(json.dumps(spec))
    pack = importlib.import_module("charter.packs.genshop")
    monkeypatch.setattr(pack, "SPEC_URL", str(published))


def test_a_baseline_reports_only_what_moved_since_it_was_recorded(
    packs_dir, monkeypatch, tmp_path, capsys
):
    """Most findings for a shipped pack are the review's decisions and stay true for
    its life. Reported every run, they buried the one a vendor had just made."""
    _draft(packs_dir, "genshop", SHOP)
    baseline = tmp_path / "baseline.json"
    decided = copy.deepcopy(SHOP)
    decided["components"]["schemas"]["Address"]["properties"]["kind"]["enum"].append("pickup")
    _vendor_moves(packs_dir, monkeypatch, decided)
    assert drift.main(["genshop", "--baseline", str(baseline), "--accept"]) == 0
    refused = "create_order.ship_to.kind: 'pickup'"
    assert drift.load_baseline(baseline) == {"genshop": {drift.SPEC_ONLY_VALUES: [refused]}}

    capsys.readouterr()
    assert drift.main(["genshop", "--baseline", str(baseline)]) == 0
    assert "nothing new since the baseline" in capsys.readouterr().out

    moved = copy.deepcopy(decided)
    moved["paths"]["/orders"]["get"]["parameters"][0]["required"] = True
    _vendor_moves(packs_dir, monkeypatch, moved)
    assert drift.main(["genshop", "--baseline", str(baseline)]) == 1
    out = capsys.readouterr().out
    assert "New since the baseline, " + drift.REQUIRED_BY_SPEC in out
    assert "list_orders.status: pack optional, spec required" in out
    assert refused not in out


def test_a_finding_the_spec_no_longer_produces_is_reported_too(
    packs_dir, monkeypatch, tmp_path, capsys
):
    """A vendor dropping the field a review left out is also the spec moving."""
    _draft(packs_dir, "genshop", SHOP)
    baseline = tmp_path / "baseline.json"
    decided = copy.deepcopy(SHOP)
    decided["components"]["schemas"]["Address"]["properties"]["kind"]["enum"].append("pickup")
    _vendor_moves(packs_dir, monkeypatch, decided)
    assert drift.main(["genshop", "--baseline", str(baseline), "--accept"]) == 0
    _vendor_moves(packs_dir, monkeypatch, SHOP)
    capsys.readouterr()
    assert drift.main(["genshop", "--baseline", str(baseline)]) == 1
    assert (
        "No longer found, " + drift.SPEC_ONLY_VALUES + ": create_order.ship_to.kind: 'pickup'"
        in capsys.readouterr().out
    )


def test_operations_a_pack_leaves_out_are_not_baselined(packs_dir, monkeypatch, tmp_path):
    """A pack is a chosen subset: Graph's spec has 17,945 operations its pack does not
    carry, and a new one is not drift in what the pack ships."""
    _draft(packs_dir, "genshop", SHOP)
    baseline = tmp_path / "baseline.json"
    _vendor_moves(packs_dir, monkeypatch, SHOP)
    assert drift.main(["genshop", "--baseline", str(baseline), "--accept"]) == 0
    more = copy.deepcopy(SHOP)
    more["paths"]["/orders/{id}"]["delete"] = {
        "operationId": "deleteOrder",
        "description": "Delete one.",
        "parameters": [],
    }
    _vendor_moves(packs_dir, monkeypatch, more)
    assert drift.main(["genshop", "--baseline", str(baseline)]) == 0
    assert drift.load_baseline(baseline) == {}


def test_accepting_one_pack_keeps_every_other_pack_s_findings(tmp_path):
    baseline = tmp_path / "baseline.json"
    refused = {drift.SPEC_ONLY_VALUES: ["b: 'x'", "a: 'y'"]}
    luma = drift.Report("luma", "spec", "v1", findings=refused)
    stricter = {drift.REQUIRED_BY_PACK: ["x: pack required, spec optional"]}
    stripe = drift.Report("stripe", "spec", "v1", findings=stricter)
    drift.write_baseline(baseline, [luma, stripe], {})
    fixed = drift.Report("luma", "spec", "v1", findings={drift.NEW_OPERATIONS: ["GET /v1/new"]})
    drift.write_baseline(baseline, [fixed], drift.load_baseline(baseline))
    assert drift.load_baseline(baseline) == {"stripe": stricter}
    drift.write_baseline(baseline, [luma], drift.load_baseline(baseline))
    assert drift.load_baseline(baseline)["luma"] == {drift.SPEC_ONLY_VALUES: ["a: 'y'", "b: 'x'"]}


def test_what_the_vendor_adds_and_no_call_needs_is_printed_and_never_recorded(
    packs_dir, monkeypatch, tmp_path, capsys
):
    """726 of the first baseline's 883 lines were this, and recording it buried the
    31 that said a field the spec requires was never sent."""
    _draft(packs_dir, "genshop", SHOP)
    baseline = tmp_path / "baseline.json"
    more = copy.deepcopy(SHOP)
    since = {"name": "since", "in": "query", "description": "After.", "schema": {"type": "string"}}
    more["paths"]["/orders"]["get"]["parameters"].append(since)
    _vendor_moves(packs_dir, monkeypatch, more)
    assert drift.main(["genshop", "--baseline", str(baseline), "--accept"]) == 0
    assert drift.load_baseline(baseline) == {}
    assert "list_orders.since (query)" in capsys.readouterr().out
    assert drift.main(["genshop", "--baseline", str(baseline)]) == 0

    # The same field, required: every call that leaves it out fails.
    more["paths"]["/orders"]["get"]["parameters"][-1]["required"] = True
    _vendor_moves(packs_dir, monkeypatch, more)
    assert drift.main(["genshop", "--baseline", str(baseline), "--accept"]) == 1
    assert drift.load_baseline(baseline) == {
        "genshop": {drift.NEW_REQUIRED: {"list_orders.since (query)": ""}}
    }


def test_what_can_break_a_call_is_accepted_only_with_a_reason(
    packs_dir, monkeypatch, tmp_path, capsys
):
    """An agent reviewing drift accepts when accepting is the easy action. Here it is
    a claim written beside the finding, which a reviewer can check."""
    _draft(packs_dir, "genshop", SHOP)
    baseline = tmp_path / "baseline.json"
    stricter = copy.deepcopy(SHOP)
    stricter["paths"]["/orders"]["get"]["parameters"][0]["required"] = True
    _vendor_moves(packs_dir, monkeypatch, stricter)
    assert drift.main(["genshop", "--baseline", str(baseline), "--accept"]) == 1
    line = "list_orders.status: pack optional, spec required"
    assert line in capsys.readouterr().out

    assert drift.main(["genshop", "--baseline", str(baseline)]) == 1
    assert "Recorded without a reason, " + drift.REQUIRED_BY_SPEC in capsys.readouterr().out

    document = json.loads(baseline.read_text())
    why = "The reference page says status is optional; the spec is wrong."
    document["packs"]["genshop"][drift.REQUIRED_BY_SPEC][line] = why
    baseline.write_text(json.dumps(document))
    assert drift.main(["genshop", "--baseline", str(baseline)]) == 0
    # Accepting again keeps the reason the reviewer wrote.
    assert drift.main(["genshop", "--baseline", str(baseline), "--accept"]) == 0
    assert drift.load_baseline(baseline)["genshop"][drift.REQUIRED_BY_SPEC] == {line: why}


def test_a_field_with_a_default_is_sent_so_the_spec_requiring_it_is_met():
    """Gmail's `userId` defaults to `me`: 28 tools reported it optional where the
    spec requires it, though every call sends it."""
    report = drift.Report("gmail", "spec", "v1")
    own = drift.Arg("userId", "path", False, set(), [], False, always_sent=True)
    other = drift.Arg("userId", "path", True, set(), [], False)
    drift.Comparison(report).field("drafts_create.userId", own, other, 0)
    assert report.findings == {}


def test_a_system_parameter_the_spec_lists_apart_is_not_only_in_the_pack():
    """Google's `fields` and `alt` are listed beside the operations, and the API
    takes them: offering one can break no call."""
    report = drift.Report("gdrive", "spec", "v3")
    own = drift.Arg("fields", "query", False, set(), [], False)
    drift.Comparison(report, system=["fields"]).fields("about_get", {"fields": own}, {}, 0)
    assert report.findings == {}


def test_accept_needs_a_baseline_and_the_pack_s_own_spec():
    with pytest.raises(SystemExit):
        drift.main(["luma", "--accept"])
    with pytest.raises(SystemExit):
        drift.main(["luma", "--baseline", "--accept", "--spec", "x.json"])


def test_the_findings_do_not_depend_on_the_order_the_spec_lists_its_properties(packs_dir):
    """Google serves a discovery document's properties in another order on every
    fetch. A model two fields share is reported under the first one reached, so the
    same finding moved between runs and a baseline could never settle."""
    spec = copy.deepcopy(SHOP)
    body = spec["paths"]["/orders"]["post"]["requestBody"]["content"]["application/json"]
    body["schema"]["properties"]["billTo"] = {"$ref": "#/components/schemas/Address"}
    _draft(packs_dir, "genshop", spec)
    spec["components"]["schemas"]["Address"]["properties"]["zip"] = {"type": "string"}
    found = []
    for order in (["item", "shipTo", "billTo"], ["billTo", "item", "shipTo"]):
        shuffled = copy.deepcopy(spec)
        target = shuffled["paths"]["/orders"]["post"]["requestBody"]["content"]
        properties = target["application/json"]["schema"]["properties"]
        target["application/json"]["schema"]["properties"] = {k: properties[k] for k in order}
        found.append(_against(packs_dir, "genshop", shuffled).findings)
    assert found[0] == found[1] == {drift.NEW: ["create_order.bill_to.zip (body)"]}


def test_a_union_with_any_string_beside_its_literals_is_open():
    """Notion's date filter is a date or a keyword such as `today`. A pack that takes
    any string accepts both, and was reported as refusing the seven keywords."""
    from typing import Union

    assert drift._parts(Union[str, Literal["today", "tomorrow"]]) == (set(), [])
    assert drift._parts(Optional[Literal["today", "tomorrow"]])[0] == {"today", "tomorrow"}


def test_a_path_parameter_renamed_is_the_same_input(packs_dir):
    """Only a path parameter's value reaches the wire, so Stripe's `{intent}` and the
    pack's `{payment_intent}` are one input, not one missing from each side."""
    _draft(packs_dir, "genshop", SHOP)
    spec = copy.deepcopy(SHOP)
    spec["paths"]["/orders/{order}"] = spec["paths"].pop("/orders/{id}")
    spec["paths"]["/orders/{order}"]["get"]["parameters"][0]["name"] = "order"
    assert _against(packs_dir, "genshop", spec).findings == {}


def _tool(name: str, template: str, schema: type) -> Any:
    from charter import Tool

    return Tool(
        name=name,
        method="GET",
        url_template=template,
        args_schema=schema,
        base_url="https://x.test/v1.0/",
        api_key_headers={"Authorization": "test"},
    )


def test_a_value_the_pack_writes_into_the_route_fills_the_spec_s_parameter():
    """Outlook's rules live in `inbox`, which the pack writes into the route where
    the spec has `{mailFolder-id}`. Paired by position, the rule id was compared
    with the folder's, and nine lines said both were missing."""
    from typing import Annotated as A

    from pydantic import Field

    from charter.types import Path as PathMarker

    class Mine(BaseModel):
        rule_id: A[str, Field(...), PathMarker()]

    class Theirs(BaseModel):
        mail_folder_id: A[str, Field(...), PathMarker()]
        message_rule_id: A[str, Field(...), PathMarker()]

    own = _tool("rules_get", "me/mailFolders/inbox/messageRules/{rule_id}", Mine)
    spec = _tool(
        "rules_get", "me/mailFolders/{mail_folder_id}/messageRules/{message_rule_id}", Theirs
    )
    mine, theirs = drift.tool_args(own), drift.tool_args(spec)
    drift._pair_path_parameters(own, spec, mine, theirs)
    assert set(theirs) == {"ruleid"}


def _union_bodies():
    """Outlook's `attachment`, a file or an item attachment, as ElevenLabs' video
    request is one of seven models: each member tagged by its `@odata.type`."""
    from typing import Annotated as A
    from typing import Union

    from pydantic import Field

    from charter.types import Body, WireName
    from charter.types import Path as PathMarker

    def member(tag: str, sizes: tuple, field: str) -> type:
        return create_model(
            f"Attachment{tag.title()}",
            odata_type=(A[Literal[tag], WireName("@odata.type")], tag),  # type: ignore[valid-type]
            size=(Optional[Literal[sizes]], None),  # type: ignore[valid-type]
            **{field: (str, ...)},
        )

    def request(*members: type) -> type:
        return create_model(
            "Request",
            message_id=(A[str, Field(...), PathMarker()], ...),
            attachment=(A[Union[members], Field(...), Body()], ...),  # type: ignore[valid-type]
        )

    def tool(schema: type) -> Any:
        from charter import Tool

        return Tool(
            name="attachments_create",
            method="POST",
            url_template="me/messages/{message_id}",
            args_schema=schema,
            base_url="https://x.test/v1.0/",
            api_key_headers={"Authorization": "test"},
        )

    return member, request, tool


def _compared(own: Any, spec: Any) -> Dict[str, List[str]]:
    report = drift.Report("pack", None, None)
    drift.compare_tools(report, [own], [spec])
    return report.findings


def test_two_union_bodies_are_compared_member_by_member():
    """ElevenLabs' video request pooled seven models' resolutions: Seedance 2.5
    refusing the `4k` its spec allows hid behind Seedance 2's, and a model the pack
    lacked showed only as values. Paired, each member answers for itself, and one
    only the spec has is named by its tag."""
    member, request, tool = _union_bodies()
    pack = tool(
        request(
            member("file", ("s", "m"), "content_bytes"), member("item", ("s", "m", "l"), "item")
        )
    )
    spec = tool(
        request(
            member("file", ("s", "m", "l"), "content_bytes"),
            member("item", ("s", "m", "l"), "item"),
            member("reference", ("s", "m"), "url"),
        )
    )
    findings = _compared(pack, spec)
    assert findings[drift.SPEC_ONLY_VALUES] == [
        "attachments_create.size: 'l'",
        "attachments_create.@odata.type: 'reference'",
    ]
    assert drift.PACK_ONLY not in findings and drift.NEW_REQUIRED not in findings


def test_a_union_body_against_one_flattened_compares_its_members_merged():
    """Outlook's pack spreads a file attachment's fields out where the spec keeps
    the union: compared with the members merged, not as a `body` the pack lacks."""
    member, request, tool = _union_bodies()
    union = tool(request(member("file", ("s",), "content_bytes"), member("item", ("s",), "item")))
    flat = tool(request(member("file", ("s",), "content_bytes")))
    findings = _compared(flat, union)
    assert "attachments_create.body (body)" not in str(findings)
    assert findings.get(drift.NEW) == ["attachments_create.item (body)"]


# ------------------------------------------------------------------
# GraphQL: a tool is its document, compared with the schema it runs on
# ------------------------------------------------------------------

_GRAPHQL_SCHEMA = """
type Query { issues(first: Int, after: String, filter: IssueFilter): IssueConnection! }
type Mutation { issueCreate(input: IssueCreateInput!): IssuePayload! }
type IssueConnection { nodes: [Issue!]! pageInfo: PageInfo! }
type PageInfo { hasNextPage: Boolean! endCursor: String }
type Issue { id: ID! title: String! state: IssueState }
type IssuePayload { success: Boolean! issue: Issue }
enum IssueState { OPEN CLOSED }
input IssueFilter { title: StringComparator, state: IssueState, and: [IssueFilter!] }
input StringComparator { eq: String }
input IssueCreateInput { title: String!, teamId: String! }
"""

_ISSUES = """
query Issues($first: Int, $after: String, $filter: IssueFilter) {
  issues(first: $first, after: $after, filter: $filter) {
    nodes { id title state }
    pageInfo { hasNextPage endCursor }
  }
}
"""
_ISSUE_CREATE = """
mutation IssueCreate($input: IssueCreateInput!) {
  issueCreate(input: $input) { success issue { id title } }
}
"""


def _graphql_tools():
    from typing import Annotated as A

    from pydantic import Field

    from charter import Tool
    from charter.types import Body

    class StringComparator(BaseModel):
        eq: Optional[str] = None

    class IssueFilter(BaseModel):
        title: Optional[StringComparator] = None
        state: Optional[Literal["OPEN", "CLOSED"]] = None
        and_: Optional[List[IssueFilter]] = Field(None, alias="and")

    class IssuesVariables(BaseModel):
        first: Optional[int] = None
        after: Optional[str] = None
        filter: Optional[IssueFilter] = None

    class IssueCreateInput(BaseModel):
        title: str
        team_id: str

    class IssueCreateVariables(BaseModel):
        input: IssueCreateInput

    def request(variables):
        return type(
            "Request",
            (BaseModel,),
            {"__annotations__": {"variables": A[variables, Field(...), Body(envelop=True)]}},
        )

    def tool(name, variables, document):
        return Tool(
            name=name,
            method="POST",
            url_template="graphql",
            args_schema=request(variables),
            base_url="https://api.x.test/",
            static_body={"query": document},
            api_key_headers={"Authorization": "test"},
        )

    return [
        tool("issues_list", IssuesVariables, _ISSUES),
        tool("issue_create", IssueCreateVariables, _ISSUE_CREATE),
    ]


def _graphql_report(schema_text: str):
    gql = sys.modules.get("graphql_schema") or _load("graphql_schema")
    report = drift.Report("gengraphql", "schema.graphql", None)
    drift.compare_graphql(report, _graphql_tools(), gql.parse_sdl(schema_text))
    return report


def test_a_graphql_pack_compared_with_its_own_schema_differs_in_nothing():
    report = _graphql_report(_GRAPHQL_SCHEMA)
    assert (report.matched, report.tools) == (2, 2)
    assert report.findings == {}


def test_what_a_graphql_vendor_changes_is_reported_where_a_reviewer_acts_on_it():
    """Linear and Shopify were never checked: the comparison read no GraphQL.

    A selected field the schema drops fails the whole query, so it has a section of
    its own; one it deprecates still works, and is named with Linear's reason.
    """
    changed = (
        _GRAPHQL_SCHEMA.replace(
            "title: String! state", 'title: String! @deprecated(reason: "Use name.") state'
        )
        .replace("{ OPEN CLOSED }", "{ OPEN CLOSED TRIAGE }")
        .replace("teamId: String! }", "teamId: String!, priority: Int! }")
        .replace("filter: IssueFilter)", "filter: IssueFilter, sort: String!)")
        .replace("{ success: Boolean!", "{ ok: Boolean!")
        .replace("teamId: String!", 'teamId: String! @deprecated(reason: "Use team.")')
        .replace("eq: String }", '"[DEPRECATED] Use is." eq: String }')
    )
    assert _graphql_report(changed).findings == {
        drift.NEW_REQUIRED: [
            "issues_list.sort (argument)",
            "IssueCreateInput.priority (input)",
        ],
        drift.SPEC_ONLY_VALUES: ["IssueFilter.state: 'TRIAGE'"],
        drift.SELECTED_GONE: ["issue_create.issueCreate.success"],
        drift.SELECTED_DEPRECATED: [
            "issues_list.issues.nodes.title: Use name.",
            "issue_create.issueCreate.issue.title: Use name.",
        ],
        # Sent, it still works, as a deprecated selection does: in either form.
        drift.SENT_DEPRECATED: ["StringComparator.eq (input)", "IssueCreateInput.teamId (input)"],
    }


def test_what_the_schema_describes_as_internal_is_not_reported():
    """Linear marks some 900 fields `[Internal]` in their descriptions, not with a
    directive. Reported as new, they were half of its 227 findings, and none is a
    field a pack can rely on."""
    changed = (
        _GRAPHQL_SCHEMA.replace(
            "type Query { issues", 'type Query { "[Internal] For staff." staffIssues: Issue issues'
        )
        .replace(
            "teamId: String! }",
            'teamId: String!, "[Internal] As Prosemirror." titleData: String,'
            ' "[DEPRECATED] Ignored." private: Boolean }',
        )
        .replace("filter: IssueFilter)", 'filter: IssueFilter, "[INTERNAL] Sorted." sort: String)')
        .replace("{ OPEN CLOSED }", '{ OPEN CLOSED "[Internal] Staff only." HIDDEN }')
    )
    assert _graphql_report(changed).findings == {}


def test_a_graphql_root_field_the_schema_no_longer_has_is_unmatched():
    report = _graphql_report(_GRAPHQL_SCHEMA.replace("issueCreate(", "createIssue("))
    assert report.findings[drift.UNMATCHED] == ["issue_create: mutation issueCreate"]
    assert report.findings[drift.NEW_OPERATIONS] == ["mutation createIssue"]


# ------------------------------------------------------------------
# What the pack states beside the spec: its defaults, its own descriptions
# ------------------------------------------------------------------


def test_a_default_the_spec_changes_is_reported_and_the_draft_states_it_as_data(packs_dir):
    spec = copy.deepcopy(SHOP)
    spec["paths"]["/orders"]["get"]["parameters"][0]["schema"]["default"] = "open"
    source = _draft(packs_dir, "gendefault", spec)
    drafted = (packs_dir / "gendefault" / "types").rglob("*.py")
    assert any("ServerDefault('open')" in f.read_text() for f in drafted)
    assert drift.compare("gendefault", str(source)).findings == {}

    spec["paths"]["/orders"]["get"]["parameters"][0]["schema"]["default"] = "closed"
    assert _against(packs_dir, "gendefault", spec).findings == {
        drift.DEFAULTS: ["list_orders.status: pack 'open', spec 'closed'"]
    }


def test_a_graphql_field_the_pack_describes_or_defaults_is_checked_against_the_schema():
    """A pack's description of a field the API left blank should go once the API
    writes its own; a default the pack states should be the one the API applies."""
    from typing import Annotated as A

    from pydantic import Field

    from charter import Tool
    from charter.types import Body, ServerDefault, Undocumented

    class IssueFilter(BaseModel):
        title: A[Optional[str], Field(None), Undocumented("Matches the title.")] = None
        limit: A[Optional[int], Field(None), ServerDefault(50)] = None

    class Variables(BaseModel):
        filter: Optional[IssueFilter] = None

    class Request(BaseModel):
        variables: A[Variables, Field(...), Body(envelop=True)]

    tool = Tool(
        name="issues_list",
        method="POST",
        url_template="graphql",
        args_schema=Request,
        base_url="https://api.x.test/",
        static_body={"query": "query I($filter: IssueFilter) { issues(filter: $filter) { id } }"},
        api_key_headers={"Authorization": "test"},
    )
    schema = gql_module().parse_sdl(
        """
        type Query { issues(filter: IssueFilter): [Issue!]! }
        type Issue { id: ID! }
        input IssueFilter { "The title." title: String, limit: Int = 25 }
        """
    )
    report = drift.Report("gengraphql", "schema.graphql", None)
    drift.compare_graphql(report, [tool], schema)
    assert report.findings == {
        drift.DEFAULTS: ["IssueFilter.limit: pack '50', spec '25'"],
        drift.DESCRIBED: ["IssueFilter.title (input)"],
    }


def gql_module():
    return sys.modules.get("graphql_schema") or _load("graphql_schema")
