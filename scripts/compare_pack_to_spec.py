#!/usr/bin/env python
"""Compare a pack with the spec of the version it declares, and say what moved.

A pack is reviewed by hand once it is drafted, so it is never regenerated; it is
compared. This reads the pack's ``SPEC_URL`` — the source of exactly the
``API_VERSION`` it declares — drafts that spec into a scratch package with
``openapi_to_pack.py``, and compares the two tool by tool, as the runtime sees
them: what reaches the wire, under which name and in which location, whether it
is required, and every enum value, at every depth of the request.

What it reports, in the order a reviewer acts on it:

* **Version.** The spec says it describes another version than the pack declares
  (Notion's names one in ``Notion-Version``, Stripe's in ``info.version``, a
  discovery document in ``version``). Every other difference is then a change
  between versions: an upgrade to decide, not drift.
* **New in the spec**: parameters and nested fields the pack does not have.
* **Enum values**, both ways: the ones the spec allows and the pack refuses, and
  the ones the pack allows and the spec does not list. Neither side is right by
  default. Stripe's spec lists values its prose rules out for one operation, and
  a ``Literal`` copied from a stale source refuses a valid call. Settle each
  against the operation's reference page.
* **Required** and **location** differences. Against a discovery document, only a
  field the spec requires and the pack does not: Google marks a body field required
  on the few methods it annotates, so its "optional" says nothing.
* **Only in the pack**: parameters the spec does not have — renamed, removed, or
  never in the spec.
* **Operations** the spec has and the pack does not, and pack tools that no
  operation matches: an endpoint removed or moved, or a route written differently.

A GraphQL pack (Linear's, Shopify's) is compared with its schema instead, read by
``graphql_schema.py``: each tool's fixed document is matched by the root field it
selects, then its arguments, the variables the pack's model sends, every input
object and enum below them, and every field it selects, of which one the schema
no longer has makes the whole query fail. What the schema deprecates is reported
where the pack selects or sends it, and is never reported as new; so is what its
descriptions call ``[Internal]``, as Linear's do for some 900 fields. A
``SPEC_URL`` that is an endpoint is sent the introspection query.

What it does not do: compare descriptions, or call the API. A spec is the vendor's own statement of its API,
and it is wrong in places (``FINDING-THE-SOURCE.md`` lists the known ones), so the
report is a list to review, never a list to apply.

Findings come in three kinds, by what they do to a call:

* **What can make a call fail** (a field the spec requires and the pack leaves
  out or optional, one the pack sends that the spec lacks, a type, a location, a
  selected field gone, something deprecated): accepted only with the reason
  written beside it in the baseline, since the vendor's spec is wrong in places.
* **What the review decided** (a value the pack refuses, a field it requires
  that the spec leaves optional): recorded, and reported again only if it moves.
* **What the vendor offers beyond the pack** (an optional field, an operation):
  printed, never recorded, never a failure. A pack is a chosen subset.

``--baseline`` compares the findings with ``scripts/drift_baseline.json`` and
prints only what is new since, what is no longer found, and what can break a
call and has no reason yet. ``--accept`` records the current findings, keeps the
reasons already written, and exits 1 while one is missing.

Usage::

    uv run python scripts/compare_pack_to_spec.py granola tavily
    uv run python scripts/compare_pack_to_spec.py --all
    uv run python scripts/compare_pack_to_spec.py --all --baseline
    uv run python scripts/compare_pack_to_spec.py luma --baseline --accept
    uv run python scripts/compare_pack_to_spec.py notion --spec ./notion.json

Exits 1 when anything to act on differs (with ``--baseline``, anything new, no
longer found, or without its reason), so a scheduled job can say so, and 2 when a
pack could not be compared.
"""

from __future__ import annotations

import argparse
import importlib
import json
import pkgutil
import re
import shutil
import sys
import tempfile
import time
import typing
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

from pydantic import BaseModel

import charter.packs
from charter.tool import Tool
from charter.types import (
    Body,
    FromContext,
    Header,
    Mode,
    Query,
    ServerDefault,
    Undocumented,
    WireName,
)
from charter.types import Path as PathMarker
from charter.types.markers import locations as field_locations

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graphql_schema  # noqa: E402
import openapi_to_pack  # noqa: E402


def _graphql_literal(text: str) -> Any:
    """A schema's default as a value: `50` and `true` parse; an enum member stays its name."""
    try:
        return json.loads(text)
    except ValueError:
        return text


# The sections of a report, in the order they are printed: what can make a call
# fail, then what the review decided, then what the pack could add.
VERSION = "Version"
NEW_REQUIRED = "Required by the spec, absent from the pack"
REQUIRED_BY_SPEC = "Required by the spec, optional in the pack"
PACK_ONLY = "Only in the pack"
PACK_ONLY_VALUES = "Enum values the pack allows and the spec does not list"
TYPES = "Types differ"
LOCATION = "Location differs"
SPELLING = "Lists spelled another way on the wire"
SELECTED_GONE = "Selected fields the spec does not have"
SELECTED_DEPRECATED = "Selected fields the spec deprecates"
SENT_DEPRECATED = "Sent fields the spec deprecates"
UNMATCHED = "Tools no operation in the spec matches"
SPEC_ONLY_VALUES = "Enum values the spec allows and the pack refuses"
REQUIRED_BY_PACK = "Required by the pack, optional in the spec"
DEFAULTS = "Defaults that differ"
DESCRIBED = "Fields the pack calls undocumented that the spec describes"
NEW = "New in the spec"
NEW_OPERATIONS = "Operations the pack does not have"
SECTIONS = (
    VERSION,
    NEW_REQUIRED,
    REQUIRED_BY_SPEC,
    PACK_ONLY,
    PACK_ONLY_VALUES,
    TYPES,
    LOCATION,
    SPELLING,
    SELECTED_GONE,
    SELECTED_DEPRECATED,
    SENT_DEPRECATED,
    UNMATCHED,
    SPEC_ONLY_VALUES,
    REQUIRED_BY_PACK,
    DEFAULTS,
    DESCRIBED,
    NEW,
    NEW_OPERATIONS,
)

# What the vendor offers and the pack does not breaks no call: a pack is a chosen
# subset. It is printed, never recorded, and never fails a run. It was 726 of the
# first baseline's 883 lines, and recording it buried the lines that matter.
INFORMATION = (NEW, NEW_OPERATIONS)
# What can make a call fail, now or once the vendor removes what it deprecated.
# The vendor's spec is wrong in places, so one can be accepted, but only with the
# reason written beside it in the baseline: accepting is then a claim a reviewer
# can check against the reference page, not a line appended unread.
CAN_BREAK = (
    NEW_REQUIRED,
    REQUIRED_BY_SPEC,
    PACK_ONLY,
    PACK_ONLY_VALUES,
    TYPES,
    LOCATION,
    SPELLING,
    SELECTED_GONE,
    SELECTED_DEPRECATED,
    SENT_DEPRECATED,
    UNMATCHED,
)
BASELINED = tuple(s for s in SECTIONS if s not in INFORMATION)
BASELINE = Path(__file__).resolve().with_name("drift_baseline.json")

_MAX_DEPTH = 8


@dataclass
class Report:
    pack: str
    spec: Optional[str]
    api_version: Optional[str]
    stated_version: Optional[str] = None
    skipped: Optional[str] = None
    tools: int = 0
    matched: int = 0
    findings: Dict[str, List[str]] = field(default_factory=dict)

    def add(self, section: str, line: str) -> None:
        entries = self.findings.setdefault(section, [])
        if line not in entries:
            entries.append(line)

    @property
    def drifted(self) -> bool:
        return any(lines for section, lines in self.findings.items() if section not in INFORMATION)


# --------------------------------------------------------------------------
# What a tool sends
# --------------------------------------------------------------------------


def _norm(name: str) -> str:
    """``userId``, ``user_id`` and ``UserID`` are one name to the comparison."""
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _strip(annotation: Any) -> Any:
    while typing.get_origin(annotation) is typing.Annotated:
        annotation = typing.get_args(annotation)[0]
    return annotation


def _parts(annotation: Any) -> Tuple[Set[str], List[type]]:
    """The literal values an annotation allows directly, and the models in it.

    Not through a model: its own fields are compared as fields, one level down.
    """
    annotation = _strip(annotation)
    if typing.get_origin(annotation) is typing.Literal:
        return {str(v) for v in typing.get_args(annotation)}, []
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return set(), [annotation]
    values: Set[str] = set()
    models: List[type] = []
    # A union with a plain `str` beside its literals takes any string, so the
    # literals do not close it: Notion's date filter is a date or `today`, and a
    # pack that takes any string was reported as missing seven values it accepts.
    open_ = False
    for arg in typing.get_args(annotation):
        open_ = open_ or _strip(arg) is str
        found, nested = _parts(arg)
        values |= found
        models += [m for m in nested if m not in models]
    return (set() if open_ else values), models


def _locations(info: Any) -> List[str]:
    """Every place a field is sent, by :func:`charter.types.markers.locations`:
    usually one, and two for one value the API wants in two places (Cloud Storage's
    ``bucket``, marked ``Path(), Body()``)."""
    names = {PathMarker: "path", Query: "query", Header: "header", Body: "body"}
    return [names[type(marker)] for marker in field_locations(info)]


def _wire(name: str, info: Any) -> str:
    for marker in info.metadata:
        if isinstance(marker, (WireName, Header)):
            return marker.name
    return info.alias or name


def _withheld(info: Any) -> bool:
    return any(
        isinstance(m, Mode) and m.modes & {"response_only", "disabled"} for m in info.metadata
    ) or any(isinstance(m, FromContext) for m in info.metadata)


@dataclass
class Arg:
    wire: str
    where: str
    required: bool
    values: Set[str]
    models: List[type]
    withheld: bool
    # Sent as a copy of a value the model gave once (the body's `bucket`, from the
    # path's): always present, so its requiredness is the other place's.
    copy: bool = False
    # The ServerDefault, as the model reads it; whether the pack wrote the
    # description (Undocumented); whether the field carries a description at all.
    default: Optional[str] = None
    undocumented: bool = False
    described: bool = False
    # Has a value of its own when the model gives none, so it is sent on every
    # call: Gmail's `userId` is `me`, and the spec requiring it is met. Not the
    # ServerDefault above, which the server applies to what is not sent.
    always_sent: bool = False
    # The tool's whole body, one of ``models`` on the wire.
    whole_body: bool = False


def _arg(name: str, info: Any, where: str, required: bool) -> Arg:
    values, models = _parts(info.annotation)
    metadata = getattr(info, "metadata", [])
    default = next((m.rendered for m in metadata if isinstance(m, ServerDefault)), None)
    return Arg(
        _wire(name, info),
        where,
        required,
        values,
        models,
        _withheld(info),
        default=default,
        undocumented=any(isinstance(m, Undocumented) for m in metadata),
        described=bool((info.description or "").strip()),
        always_sent=(
            not info.is_required() and info.get_default(call_default_factory=True) is not None
        ),
    )


_PRIORITY = {"path": 0, "query": 1, "header": 2, "body": 3}


def _holds_list(annotation: Any) -> bool:
    annotation = _strip(annotation)
    if typing.get_origin(annotation) in (list, tuple, set):
        return True
    return any(_holds_list(arg) for arg in typing.get_args(annotation))


def sends_a_list(tool: Tool) -> bool:
    """Whether ``array_format`` decides anything this tool sends: a list in its
    query, or in a form or multipart body."""
    for info in tool.args_schema.model_fields.values():
        places = _locations(info)
        reads = "query" in places or (
            "body" in places and tool.body_format in ("form", "multipart")
        )
        if reads and not _withheld(info) and _holds_list(info.annotation):
            return True
    return False


def tool_args(tool: Tool) -> Dict[str, Arg]:
    """Normalised wire name -> what the tool sends under it.

    A lone ``Body()`` model is the body, as the runtime sends it, so a pack's
    ``body: Message`` and a draft's flat ``raw``, ``thread_id`` compare field for
    field. What the tool sends on its own (static query, headers and body) is
    present, so the spec's constants are not reported as missing.
    """
    fields = tool.args_schema.model_fields

    def raw(info: Any) -> bool:
        return any(isinstance(m, Body) and m.media_type for m in info.metadata)

    # A body in another media type is the alternative to the JSON one, never beside
    # it (Graph's MIME `sendMail`), so it does not stop the JSON model unwrapping.
    bodies = [n for n, f in fields.items() if "body" in _locations(f) and not raw(f)]
    collected: List[Arg] = []
    put = collected.append

    for name, info in fields.items():
        places = _locations(info)
        if not places:
            continue
        marker = next((m for m in info.metadata if isinstance(m, Body)), None)
        values, models = _parts(info.annotation)
        if (
            places == ["body"]
            and len(bodies) == 1
            and models
            and not values
            and marker is not None
            and not marker.envelop
            and not marker.media_type
        ):
            if len(models) > 1:
                # A union is one of its members on the wire: kept whole, to be
                # compared member by member with the other side's, or with its
                # fields merged where that side spreads one shape out (Outlook's
                # `attachment`, a file or an item attachment).
                arg = _arg(name, info, "body", info.is_required())
                arg.wire, arg.whole_body = "body", True
                put(arg)
                continue
            for arg in _fields_of(models[0]).values():
                arg.required = info.is_required() and arg.required
                put(arg)
            continue
        # One field sent to several places is, on the wire, the same as one field
        # per place: a pack that declares Cloud Storage's `bucket` once and a draft
        # that has it twice compare equal.
        for i, place in enumerate(places):
            arg = _arg(name, info, place, info.is_required())
            arg.copy = i > 0
            put(arg)
    # One name in two places is two inputs (a path `name` and a body `name`, the
    # body's `wire_only`). The first location keeps the plain key, the others are
    # keyed by where they go, by the same order the generator renames them in, so
    # a pack that declares its body field first still pairs with the draft.
    out: Dict[str, Arg] = {}
    for arg in sorted(collected, key=lambda a: _PRIORITY.get(a.where, len(_PRIORITY))):
        key = _norm(arg.wire)
        if key in out and out[key].where != arg.where:
            key = f"{key}@{arg.where}"
        out.setdefault(key, arg)
    sent = [tool.static_query, tool.static_headers, tool.static_body]
    for key in [k for constants in sent if constants for k in constants]:
        out.setdefault(_norm(key), Arg(key, "static", False, set(), [], True))
    if tool.token_header:
        out.setdefault(
            _norm(tool.token_header), Arg(tool.token_header, "static", False, set(), [], True)
        )
    return out


# --------------------------------------------------------------------------
# Matching tools to operations
# --------------------------------------------------------------------------


def routes(tool: Tool) -> List[str]:
    """Each URL the tool calls, with every placeholder as ``{}``.

    Graph spells a function call ``delta()``, and the parentheses go: a route
    is matched on its segments.
    """
    base = tool.base_url if isinstance(tool.base_url, str) else ""
    base_path = re.sub(r"^https?://[^/]+", "", base)
    out = []
    for template in tool.url_templates:
        full = (base_path.rstrip("/") + "/" + template.lstrip("/")).rstrip("/")
        full = re.sub(r"\{[^}]*\}", "{}", full)
        full = re.sub(r"\(\)(?=/|$)", "", re.sub(r"/+", "/", full))
        out.append(full.lower())
    return out


def _segments(route: str) -> List[str]:
    return route.strip("/").split("/")


def _path_patterns(tool: Tool) -> Dict[str, str]:
    """Each path field's pattern: how Google tells apart the methods it serves at
    one template (`v1/{+name}` is a space's get when `name` is `^spaces/[^/]+$`)."""
    out = {}
    for name, info in tool.args_schema.model_fields.items():
        if "path" not in _locations(info):
            continue
        pattern = next(
            (getattr(m, "pattern", None) for m in info.metadata if getattr(m, "pattern", None)),
            None,
        )
        out[_norm(_wire(name, info))] = str(pattern or "")
    return out


def _pick(tool: Tool, candidates: List[Tool]) -> Tool:
    """Of the draft tools at one route, the one this tool is: the same name, else
    the same path patterns, else the first."""
    if len(candidates) == 1:
        return candidates[0]
    for candidate in candidates:
        if candidate.name == tool.name:
            return candidate
    mine = _path_patterns(tool)
    for candidate in candidates:
        if mine and _path_patterns(candidate) == mine:
            return candidate
    return candidates[0]


def match(tool: Tool, operations: Dict[Tuple[str, str], List[Tool]]) -> List[Tool]:
    """The draft tools for the same method and each of the tool's routes.

    One tool can call several routes, most specific first (Graph's
    ``/me/mailFolders/{id}/messages`` and ``/me/messages``), and each is an
    operation it covers; the first is the one its arguments are compared with.
    Exact first; then a route where one side fixes a segment the other leaves
    open (`users/me` against `users/{}`, `/zip` against `/{archive_format}`),
    preferring the candidate with the most segments spelled the same.
    """
    found: List[Tool] = []
    for own in routes(tool):
        exact = operations.get((tool.method, own))
        if exact:
            found.append(_pick(tool, exact))
            continue
        segments = _segments(own)
        best: Optional[Tool] = None
        best_score = -1
        for (method, route), candidates in operations.items():
            theirs = _segments(route)
            if method != tool.method or len(segments) != len(theirs):
                continue
            if all(a == b or "{}" in (a, b) for a, b in zip(segments, theirs, strict=True)):
                score = sum(a == b for a, b in zip(segments, theirs, strict=True))
                if score > best_score:
                    best, best_score = _pick(tool, candidates), score
        if best is not None:
            found.append(best)
    return list(dict.fromkeys(found))


# --------------------------------------------------------------------------
# Comparing
# --------------------------------------------------------------------------


def _tags(model: type) -> Set[str]:
    """What tells a union's members apart: their single-value literal fields."""
    tags: Set[str] = set()
    for info in model.model_fields.values():
        values, _ = _parts(info.annotation)
        if len(values) == 1:
            tags |= values
    return tags


def _pairs(mine: List[type], theirs: List[type]) -> Iterable[Tuple[type, type]]:
    """Each of the pack's union members with the spec's member it stands for.

    The one sharing the most tags, ties going to the closer set: Luma's
    registration answers include two `select` members, one with `multiple: true`.
    Then the most field names in common, since Notion's filter conditions all carry
    the tag `True` and differ only in being `is_empty` or `is_not_empty`; then the
    name. A member that shares none of these with any other is left unpaired.
    """
    for own in mine:
        own_tags, own_keys = _tags(own), set(_fields_of(own))
        best: Optional[type] = None
        best_score: Tuple[int, int, int, int, int] = (0, 0, 0, 0, 0)
        for other in theirs:
            other_tags, other_keys = _tags(other), set(_fields_of(other))
            score = (
                len(own_tags & other_tags),
                -len(own_tags ^ other_tags),
                len(own_keys & other_keys),
                -len(own_keys ^ other_keys),
                int(_norm(own.__name__) == _norm(other.__name__)),
            )
            evidence = score[0] or score[2] or score[4]
            if evidence and (best is None or score > best_score):
                best, best_score = other, score
        if best is not None:
            yield own, best


def _fields_of(model: type) -> Dict[str, Arg]:
    return {
        _norm(_wire(n, f)): _arg(n, f, "body", f.is_required())
        for n, f in model.model_fields.items()
    }


def _merged(models: List[type]) -> Dict[str, Arg]:
    """A union's members as one object: what a pack that flattens the union has.

    Firecrawl's actions are one member per `type` in the spec and one `Action`
    with every field in the pack. A field is required only if every member has it
    and requires it; its values are every member's.
    """
    members = [_fields_of(m) for m in models]
    merged: Dict[str, Arg] = {}
    for fields in members:
        for key, arg in fields.items():
            seen = merged.get(key)
            if seen is None:
                merged[key] = Arg(
                    arg.wire,
                    arg.where,
                    arg.required,
                    set(arg.values),
                    list(arg.models),
                    arg.withheld,
                    always_sent=arg.always_sent,
                )
                continue
            seen.values |= arg.values
            seen.models += [m for m in arg.models if m not in seen.models]
            seen.required = seen.required and arg.required
            seen.withheld = seen.withheld and arg.withheld
            seen.always_sent = seen.always_sent and arg.always_sent
    for key, arg in merged.items():
        everywhere = all(key in fields for fields in members)
        arg.required = arg.required and everywhere
        arg.always_sent = arg.always_sent and everywhere
    return merged


class Comparison:
    """One pack against one draft.

    Each pair of models is compared once, at the first place it is reached. What a
    model lacks does not depend on the route to it, so a second route only repeats
    the finding, and on a recursive schema the routes are exponential: guarded per
    path, Graph's comparison had not finished after twenty minutes. This is a
    question about definitions, which one visited set answers (AGENTS.md, "Recursive
    schemas"); a field several tools share is reported under the first tool.
    """

    def __init__(
        self, report: Report, system: Iterable[str] = (), marks_required: bool = True
    ) -> None:
        self.report = report
        self.seen: Set[Tuple[Tuple[type, ...], Tuple[type, ...]]] = set()
        # Parameters the spec lists apart from the operations (Google's `alt`,
        # `fields`): a pack that offers one has a reason, so it is named as such.
        self.system = {_norm(name) for name in system}
        # A discovery document marks a body field required only on the few methods
        # Google annotates, so its "optional" says nothing: Sheets' reference page
        # calls `valueInputOption` required and its discovery document does not.
        self.marks_required = marks_required

    def fields(self, path: str, mine: Dict[str, Arg], theirs: Dict[str, Arg], depth: int) -> None:
        # By name, not in the spec's order: Google serves a discovery document's
        # properties in a different order on every fetch, and a model several fields
        # share is reported under the first one reached, so the same finding moved
        # from `update_text_style.range` to `create_paragraph_bullets.range` between
        # two runs and a baseline could never settle.
        theirs = dict(sorted(theirs.items()))
        mine = dict(sorted(mine.items()))
        for key, other in theirs.items():
            own = mine.get(key)
            where = f"{path}.{other.wire}"
            if own is None:
                if not other.withheld:
                    section = NEW_REQUIRED if other.required else NEW
                    self.report.add(section, f"{where} ({other.where})")
                continue
            self.field(where, own, other, depth)
        for key, own in mine.items():
            # One the spec lists apart from the operations (Google's `fields`, `alt`)
            # is one the API takes, so offering it can break no call.
            if key in self.system:
                continue
            if key not in theirs and own.where != "static" and not own.withheld:
                self.report.add(PACK_ONLY, f"{path}.{own.wire} ({own.where})")

    def field(self, where: str, own: Arg, other: Arg, depth: int) -> None:
        if own.withheld or other.withheld:
            return
        if "static" in (own.where, other.where):
            return
        copied = own.copy or other.copy
        if other.required and not (own.required or own.always_sent) and not copied:
            self.report.add(REQUIRED_BY_SPEC, f"{where}: pack optional, spec required")
        elif own.required and not other.required and not copied and self.marks_required:
            self.report.add(REQUIRED_BY_PACK, f"{where}: pack required, spec optional")
        if own.where != other.where:
            self.report.add(LOCATION, f"{where}: pack {own.where}, spec {other.where}")
        # Only a default both sides state: the draft leaves one out where the spec's
        # own description already names it, so an absent one is not a change.
        if own.default is not None and other.default is not None and own.default != other.default:
            self.report.add(DEFAULTS, f"{where}: pack {own.default!r}, spec {other.default!r}")
        if own.undocumented and other.described:
            self.report.add(DESCRIBED, where)
        if own.values and other.values:
            if other.values - own.values:
                self.report.add(SPEC_ONLY_VALUES, f"{where}: {_listed(other.values - own.values)}")
            if own.values - other.values:
                self.report.add(PACK_ONLY_VALUES, f"{where}: {_listed(own.values - other.values)}")
        elif other.values and not own.values and not own.models:
            self.report.add(
                SPEC_ONLY_VALUES, f"{where}: the spec closes it to {_listed(other.values)}"
            )
        if depth >= _MAX_DEPTH or not own.models or not other.models:
            return
        if len(own.models) == 1 and len(other.models) == 1:
            self.models(where, own.models[0], other.models[0], depth + 1)
        elif len(own.models) == 1 or len(other.models) == 1:
            # One side declares the union as one object with every member's fields.
            key = (tuple(own.models), tuple(other.models))
            if key not in self.seen:
                self.seen.add(key)
                self.fields(where, _merged(own.models), _merged(other.models), depth + 1)
        else:
            self.union(where, own.models, other.models, depth + 1)

    def union(self, where: str, mine: List[type], theirs: List[type], depth: int) -> None:
        """Two unions member by member, each of the pack's with the spec's it stands
        for. A member only one side has is named by the tags that would choose it:
        ElevenLabs' `creatify-aurora-2`, a model the pack could not ask for."""
        paired_own: Set[type] = set()
        paired_other: Set[type] = set()
        for own, other in _pairs(mine, theirs):
            paired_own.add(own)
            paired_other.add(other)
            self.models(where, own, other, depth)
        for members, paired, section in (
            (theirs, paired_other, SPEC_ONLY_VALUES),
            (mine, paired_own, PACK_ONLY_VALUES),
        ):
            for model in members:
                if model in paired:
                    continue
                for name, info in model.model_fields.items():
                    values, _ = _parts(info.annotation)
                    if len(values) == 1 and not _withheld(info):
                        self.report.add(section, f"{where}.{_wire(name, info)}: {_listed(values)}")

    def models(self, path: str, mine: type, theirs: type, depth: int) -> None:
        key = ((mine,), (theirs,))
        if key in self.seen:
            return
        self.seen.add(key)
        self.fields(path, _fields_of(mine), _fields_of(theirs), depth)


def _listed(values: Set[str]) -> str:
    ordered = sorted(values)
    shown = ", ".join(repr(v) for v in ordered[:12])
    return shown + (f" and {len(ordered) - 12} more" if len(ordered) > 12 else "")


def _placeholders(template: str) -> List[str]:
    return [name.lstrip("+") for name in re.findall(r"\{([^}]*)\}", template)]


def _named_segments(tool: Tool, template: str) -> List[str]:
    """A route's segments under the tool's base path, placeholders named."""
    base = tool.base_url if isinstance(tool.base_url, str) else ""
    base_path = re.sub(r"^https?://[^/]+", "", base)
    full = re.sub(r"/+", "/", base_path.rstrip("/") + "/" + template.lstrip("/"))
    return [re.sub(r"\(\)$", "", segment) for segment in full.strip("/").split("/")]


def _same_route(own: List[str], spec: List[str]) -> bool:
    """Segment for segment, a literal matching a literal or filling a placeholder."""
    if len(own) != len(spec):
        return False
    for mine, theirs in zip(own, spec, strict=True):
        if "{" in theirs or "{" in mine:
            continue
        if mine.lower() != theirs.lower():
            return False
    return True


def _pair_path_parameters(
    tool: Tool, other: Tool, mine: Dict[str, Arg], theirs: Dict[str, Arg]
) -> None:
    """Key the draft's path parameters by the pack's names, position for position.

    A path parameter's name never reaches the wire, only its value in the URL, so
    Stripe's `{intent}` and the pack's `{payment_intent}` are one input. Keyed by
    name they were reported twice, once missing from each side: 23 pairs across
    the packs.
    """
    if not tool.url_templates or not other.url_templates:
        return
    spec_segments = _named_segments(other, other.url_templates[0])
    aligned = next(
        (
            list(zip(own, spec_segments, strict=True))
            for own in (_named_segments(tool, t) for t in tool.url_templates)
            if _same_route(own, spec_segments)
        ),
        None,
    )
    if aligned is None:
        own_names = _placeholders(tool.url_templates[0])
        spec_names = _placeholders(other.url_templates[0])
        if len(own_names) != len(spec_names):
            return
        named = list(zip(own_names, spec_names, strict=True))
    else:
        named = []
        for own_segment, spec_segment in aligned:
            own_names, spec_names = _placeholders(own_segment), _placeholders(spec_segment)
            if spec_names and not own_names:
                # The pack writes the value into the route: Outlook's rules live in
                # `inbox`, GitHub's artifact downloads as `zip`.
                for b in spec_names:
                    if theirs.get(_norm(b)) and theirs[_norm(b)].where == "path":
                        del theirs[_norm(b)]
            elif len(own_names) == len(spec_names):
                named += zip(own_names, spec_names, strict=True)
    for a, b in named:
        key_a, key_b = _norm(a), _norm(b)
        if key_a == key_b or key_a not in mine or key_b not in theirs:
            continue
        if mine[key_a].where != "path" or theirs[key_b].where != "path":
            continue
        if key_a in theirs:
            # The spec has a field of that name elsewhere (a mail folder's body
            # `parentFolderId`): keyed by its place, as `tool_args` keys a clash.
            clash = theirs.pop(key_a)
            theirs[f"{key_a}@{clash.where}"] = clash
        theirs[key_a] = theirs.pop(key_b)
    # A tool that serves several routes (Graph's `/me/mailFolders/{id}/messages` and
    # `/me/messages`) leaves the scope optional, and leaving it out picks the
    # shorter route: each route requires its own path, the tool does not.
    if len(tool.url_templates) > 1:
        for key, arg in mine.items():
            if arg.where == "path" and key in theirs and theirs[key].where == "path":
                theirs[key].required = arg.required


def compare_tools(
    report: Report,
    pack_tools: List[Tool],
    draft_tools: List[Tool],
    comparison: Optional[Comparison] = None,
) -> None:
    # Several draft tools can share a route: Google serves many methods at
    # `v1/{+name}`, told apart by what `name` must match.
    operations: Dict[Tuple[str, str], List[Tool]] = {}
    for tool in draft_tools:
        for route in routes(tool):
            operations.setdefault((tool.method, route), []).append(tool)
    used: Set[int] = set()
    comparison = comparison or Comparison(report)
    report.tools = len(pack_tools)
    for tool in pack_tools:
        found = match(tool, operations)
        if not found:
            report.add(UNMATCHED, f"{tool.name}: {tool.method} {routes(tool)[0]}")
            continue
        report.matched += 1
        used.update(id(t) for t in found)
        other = found[0]
        mine, theirs = tool_args(tool), tool_args(other)
        _pair_path_parameters(tool, other, mine, theirs)
        own_body, their_body = mine.get("body"), theirs.get("body")
        if own_body is not None and their_body is not None:
            if own_body.whole_body and their_body.whole_body:
                # Both bodies one of several shapes: each member with the one it
                # stands for, as a nested union is. Merged, ElevenLabs' video
                # request pooled seven models' resolutions, and Seedance 2.5
                # refusing the `4k` its spec allows hid behind Seedance 2's.
                del mine["body"], theirs["body"]
                comparison.union(tool.name, own_body.models, their_body.models, 0)
        # A body that is a union stays one `body` field in a draft, where a pack may
        # have spread one shape's fields out (Notion's block update): compare those
        # with the members merged rather than report a `body` the pack lacks.
        for whole, spread in ((theirs, mine), (mine, theirs)):
            body = whole.get("body")
            if (
                body is not None
                and body.where == "body"
                and len(body.models) > 1
                and "body" not in spread
                and any(a.where == "body" for a in spread.values())
            ):
                del whole["body"]
                for key, arg in _merged(body.models).items():
                    whole.setdefault(key, arg)
        comparison.fields(tool.name, mine, theirs, 0)
        if tool.array_format != other.array_format and sends_a_list(tool):
            # Stripe answers a repeated `expand` with 400 "Invalid array", and
            # Microsoft's TripPin OData service a repeated `$select` with 500.
            report.add(
                SPELLING,
                f"{tool.name}: the pack sends array_format={tool.array_format!r}, the spec "
                f"declares {other.array_format!r}",
            )
    for tool in draft_tools:
        if id(tool) not in used:
            report.add(NEW_OPERATIONS, f"{tool.method} {routes(tool)[0]}")


# --------------------------------------------------------------------------
# Drafting the spec
# --------------------------------------------------------------------------


def _fetch(source: str, into: Path, attempts: int = 3) -> Path:
    if not re.match(r"https?://", source):
        return Path(source)
    request = urllib.request.Request(source, headers={"User-Agent": "compare_pack_to_spec"})
    target = into / "spec"
    # A scheduled run fails on a pointer that no longer answers, so a connection
    # reset on the way must not read as one: three tries, then the error.
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=300) as response:  # noqa: S310
                target.write_bytes(response.read())
            return target
        except urllib.error.HTTPError as exc:
            if (exc.code < 500 and exc.code != 429) or attempt == attempts - 1:
                raise
        except OSError:
            if attempt == attempts - 1:
                raise
        time.sleep(5 * (attempt + 1))
    return target


_is_graphql = graphql_schema.is_graphql_source


# --------------------------------------------------------------------------
# GraphQL
# --------------------------------------------------------------------------


def _variables_model(tool: Tool) -> Optional[type]:
    """The model a GraphQL tool's ``variables`` body field holds, if it has one."""
    for name, info in tool.args_schema.model_fields.items():
        if _norm(_wire(name, info)) == "variables":
            _, models = _parts(info.annotation)
            return models[0] if models else None
    return None


class GraphQLComparison:
    """One GraphQL pack against its schema, tool by tool.

    A GraphQL tool is its document, so it is matched to the schema by the root
    field the document selects rather than by a route. Then: every argument the
    document passes exists and takes the variable's type; every argument the
    schema requires is passed; every variable the document declares is a field of
    the pack's ``variables`` model and the reverse; each input object and enum the
    model sends is the schema's, at every depth; and every field the document
    selects still exists, since one that does not makes the whole query fail.
    """

    def __init__(self, report: Report, schema: graphql_schema.Schema) -> None:
        self.report = report
        self.schema = schema
        self.seen: Set[Tuple[type, str]] = set()
        self.selected_seen: Set[Tuple[str, str]] = set()

    def tool(self, tool: Tool, used: Set[Tuple[str, str]]) -> None:
        document = (tool.static_body or {}).get("query")
        if not isinstance(document, str):
            self.report.add(UNMATCHED, f"{tool.name}: sends no GraphQL document")
            return
        operation = graphql_schema.parse_document(document)
        root = self.schema.root(operation.kind)
        tops = [s for _, s in graphql_schema.selected(operation.selections, operation.fragments)]
        matched = True
        for top in tops:
            spec = root.fields.get(top.name or "") if root else None
            if spec is None:
                self.report.add(UNMATCHED, f"{tool.name}: {operation.kind} {top.name}")
                matched = False
                continue
            used.add((operation.kind, spec.name))
            self.arguments(tool.name, top, spec, operation)
            self.selection(f"{tool.name}.{top.alias or top.name}", spec, top, operation)
        if matched:
            self.report.matched += 1
        self.variables(tool, operation)

    def arguments(
        self,
        where: str,
        sent: graphql_schema.Selection,
        spec: graphql_schema.OutputField,
        operation: graphql_schema.Operation,
    ) -> None:
        for name, arg in sorted(spec.args.items()):
            if name in sent.args or not arg.offered:
                continue
            self.report.add(NEW_REQUIRED if arg.required else NEW, f"{where}.{name} (argument)")
        for name, value in sent.args.items():
            arg = spec.args.get(name)
            if arg is None:
                self.report.add(PACK_ONLY, f"{where}.{name} (argument)")
                continue
            if arg.retiring:
                self.report.add(SENT_DEPRECATED, f"{where}.{name} (argument)")
            if not value.startswith("$") or value[1:] not in operation.variables:
                continue
            declared, default = operation.variables[value[1:]]
            if declared.named != arg.type.named or declared.is_list != arg.type.is_list:
                self.report.add(TYPES, f"{where}.{name}: pack {declared}, spec {arg.type}")
            elif arg.type.non_null and not declared.non_null and default is None:
                self.report.add(REQUIRED_BY_SPEC, f"{where}.{name}: pack optional, spec required")

    def selection(
        self,
        where: str,
        spec: graphql_schema.OutputField,
        sent: graphql_schema.Selection,
        operation: graphql_schema.Operation,
    ) -> None:
        owner = spec.type.named
        key = (owner, where.split(".", 1)[-1])
        if key in self.selected_seen:
            return
        self.selected_seen.add(key)
        for on, item in graphql_schema.selected(sent.children, operation.fragments):
            parent = on or owner
            if parent not in self.schema.types:
                self.report.add(SELECTED_GONE, f"{where}: the type {parent}")
                continue
            if self.schema.types[parent].kind == "UNION" and item.name != "__typename":
                continue
            found = self.schema.field_of(parent, item.name or "")
            path = f"{where}.{item.alias or item.name}"
            if found is None:
                self.report.add(SELECTED_GONE, path)
                continue
            if found.deprecated:
                reason = f": {found.deprecation_reason}" if found.deprecation_reason else ""
                self.report.add(SELECTED_DEPRECATED, f"{path}{reason}")
            for name in item.args:
                if name not in found.args:
                    self.report.add(PACK_ONLY, f"{path}.{name} (argument)")
            if item.children:
                self.selection(path, found, item, operation)

    def variables(self, tool: Tool, operation: graphql_schema.Operation) -> None:
        model = _variables_model(tool)
        mine = _fields_of(model) if model else {}
        # A field with a default is sent on every call, so it is as good as required:
        # Shopify's `first` defaults to a page size the document then requires.
        defaulted = {
            _norm(_wire(n, f))
            for n, f in (model.model_fields.items() if model else ())
            if f.default is not None and not f.is_required()
        }
        declared = {
            _norm(name): (name, ref, default)
            for name, (ref, default) in operation.variables.items()
        }
        for key, (name, ref, default) in declared.items():
            own = mine.get(key)
            where = f"{tool.name}.variables.{name}"
            if own is None or own.withheld:
                if ref.non_null and default is None:
                    self.report.add(NEW_REQUIRED, f"{where} (variable)")
                continue
            sent = own.required or key in defaulted
            if sent != (ref.non_null and default is None) and not (sent and not ref.non_null):
                self.report.add(REQUIRED_BY_SPEC, f"{where}: pack optional, spec required")
            self.value(where, own, ref, 0)
        for key, own in mine.items():
            if key not in declared and not own.withheld:
                self.report.add(PACK_ONLY, f"{tool.name}.variables.{own.wire} (variable)")

    def value(self, where: str, own: Arg, ref: graphql_schema.TypeRef, depth: int) -> None:
        """A value the pack sends against the schema type that receives it."""
        spec = self.schema.types.get(ref.named)
        if spec is None:
            self.report.add(TYPES, f"{where}: the spec has no type {ref.named}")
            return
        if spec.kind == "ENUM":
            values = set(spec.enum_values)
            current = set(spec.offered_values)
            if own.values:
                if current - own.values:
                    self.report.add(SPEC_ONLY_VALUES, f"{where}: {_listed(current - own.values)}")
                if own.values - values:
                    self.report.add(PACK_ONLY_VALUES, f"{where}: {_listed(own.values - values)}")
            elif not own.models:
                self.report.add(
                    SPEC_ONLY_VALUES, f"{where}: the spec closes it to {_listed(current)}"
                )
            return
        if spec.kind != "INPUT_OBJECT" or depth >= _MAX_DEPTH or not own.models:
            return
        # An input object is named in the schema and reached from many places, so a
        # finding inside one is named by its type (`IssueFilter.ageTime`), not by
        # the first route to it, which for Linear's filters was six levels deep.
        for model in own.models:
            if (model, spec.name) in self.seen:
                continue
            self.seen.add((model, spec.name))
            mine = _fields_of(model)
            for name, spec_field in sorted(spec.input_fields.items()):
                key = _norm(name)
                arg = mine.get(key)
                path = f"{spec.name}.{name}"
                if arg is None:
                    if spec_field.offered:
                        required = spec_field.required and not spec.one_of
                        self.report.add(NEW_REQUIRED if required else NEW, f"{path} (input)")
                    continue
                if arg.withheld:
                    continue
                if spec_field.retiring:
                    self.report.add(SENT_DEPRECATED, f"{path} (input)")
                if arg.default is not None and spec_field.default is not None:
                    theirs = ServerDefault(_graphql_literal(spec_field.default)).rendered
                    if arg.default != theirs:
                        self.report.add(DEFAULTS, f"{path}: pack {arg.default!r}, spec {theirs!r}")
                if arg.undocumented and spec_field.description.strip():
                    self.report.add(DESCRIBED, f"{path} (input)")
                # In a @oneOf input every field is optional and one is required.
                if not spec.one_of:
                    if spec_field.required and not (arg.required or arg.always_sent):
                        self.report.add(REQUIRED_BY_SPEC, f"{path}: pack optional, spec required")
                    elif arg.required and not spec_field.required:
                        self.report.add(REQUIRED_BY_PACK, f"{path}: pack required, spec optional")
                self.value(path, arg, spec_field.type, depth + 1)
            known = {_norm(n) for n in spec.input_fields}
            for key, arg in sorted(mine.items()):
                if key not in known and not arg.withheld:
                    self.report.add(PACK_ONLY, f"{spec.name}.{arg.wire} (input)")


def compare_graphql(report: Report, tools: List[Tool], schema: graphql_schema.Schema) -> None:
    """Every tool against ``schema``, and the root fields no tool reaches."""
    comparison = GraphQLComparison(report, schema)
    used: Set[Tuple[str, str]] = set()
    report.tools = len(tools)
    for tool in tools:
        comparison.tool(tool, used)
    for kind in ("query", "mutation"):
        root = schema.root(kind)
        for name, spec in (root.fields if root else {}).items():
            if (kind, name) not in used and spec.offered:
                report.add(NEW_OPERATIONS, f"{kind} {name}")


def _load_schema(source: str, attempts: int = 3) -> graphql_schema.Schema:
    for attempt in range(attempts):
        try:
            return graphql_schema.load_schema(source)
        except (urllib.error.URLError, OSError):
            if attempt == attempts - 1:
                raise
            time.sleep(5 * (attempt + 1))
    raise AssertionError("unreachable")


def compare(
    pack_name: str, spec_source: Optional[str] = None, base: Optional[str] = None
) -> Report:
    """The report for one pack, against ``spec_source`` or the pack's ``SPEC_URL``;
    ``base`` is where a saved ``spec_source`` was published, which the files it
    refers to are read relative to."""
    pack = importlib.import_module(f"charter.packs.{pack_name}")
    source = spec_source or getattr(pack, "SPEC_URL", None)
    report = Report(pack_name, source, getattr(pack, "API_VERSION", None))
    if source is None:
        report.skipped = "no machine-readable spec (the comment on SPEC_URL says why)"
        return report
    if _is_graphql(source):
        compare_graphql(report, list(pack.TOOLS), _load_schema(source))
        return report

    scratch = Path(tempfile.mkdtemp(prefix="compare_pack_to_spec_"))
    draft_name = f"drift{pack_name}"
    charter.packs.__path__.append(str(scratch))
    try:
        spec = openapi_to_pack.read_spec(str(_fetch(source, scratch)), base=base or source)
        report.stated_version = openapi_to_pack.stated_version(spec)
        if report.api_version and report.stated_version not in (None, report.api_version):
            report.add(
                VERSION,
                f"the spec describes {report.stated_version}; the pack declares "
                f"{report.api_version}. What follows is a change between versions — an "
                f"upgrade to decide, not drift. Compare against {report.api_version}'s spec "
                f"to see drift.",
            )
        argv = [source, "--pack", draft_name, "--out", str(scratch / draft_name), "--no-format"]
        token_headers = {t.token_header for t in pack.TOOLS if t.token_header}
        if len(token_headers) == 1:
            argv += ["--token-header", token_headers.pop()]
        args = openapi_to_pack.build_parser().parse_args(argv)
        openapi_to_pack.generate(args, scratch / draft_name, spec=spec)
        importlib.invalidate_caches()
        draft = importlib.import_module(f"charter.packs.{draft_name}")
        notes = spec.get("x-draft-notes") or {}
        system = [
            name
            for section, lines in notes.items()
            if section.startswith("Google system parameters")
            for line in lines
            for name in line.split(", ")
        ]
        discovery = (spec.get("info") or {}).get("x-source-format") == "google-discovery"
        comparison = Comparison(report, system, marks_required=not discovery)
        compare_tools(report, list(pack.TOOLS), list(draft.TOOLS), comparison)
    finally:
        charter.packs.__path__.remove(str(scratch))
        for name in [m for m in sys.modules if m.startswith(f"charter.packs.{draft_name}")]:
            del sys.modules[name]
        shutil.rmtree(scratch, ignore_errors=True)
    return report


# --------------------------------------------------------------------------
# The command
# --------------------------------------------------------------------------


def all_packs() -> List[str]:
    return sorted(
        info.name
        for info in pkgutil.iter_modules(charter.packs.__path__)
        if info.ispkg and not info.name.startswith("_")
    )


def render(report: Report, limit: Optional[int]) -> str:
    head = f"{report.pack}: "
    if report.skipped:
        return head + f"skipped, {report.skipped}"
    version = report.api_version or "unversioned"
    lines = [
        head + f"{report.matched} of {report.tools} tools matched in the spec for {version} "
        f"({report.spec})"
    ]
    if not any(report.findings.values()):
        lines.append("  nothing differs")
    elif not report.drifted:
        lines.append("  nothing to act on: below is only what the vendor offers beyond the pack")
    for section in SECTIONS:
        entries = report.findings.get(section) or []
        if not entries:
            continue
        lines.append(f"  {section} ({len(entries)}):")
        shown = entries if limit is None else entries[:limit]
        lines += [f"    - {entry}" for entry in shown]
        if len(shown) < len(entries):
            lines.append(f"    ... and {len(entries) - len(shown)} more (--full shows them)")
    return "\n".join(lines)


Seen = Dict[str, Dict[str, List[str]]]


def load_baseline(path: Path) -> Dict[str, Any]:
    """Pack -> section -> the findings already seen, or nothing for a missing file.

    A section where a call can fail maps each finding to the reason it is
    accepted; every other section is a list.
    """
    if not path.exists():
        return {}
    return json.loads(path.read_text())["packs"]


def _lines(entries: Any) -> List[str]:
    return list(entries) if isinstance(entries, dict) else list(entries or [])


def seen_in(report: Report, previous: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """What a baseline records of a report, keeping the reasons ``previous`` gave."""
    previous = previous or {}
    out: Dict[str, Any] = {}
    for section in BASELINED:
        found = sorted(report.findings.get(section) or [])
        if not found:
            continue
        if section in CAN_BREAK:
            reasons = previous.get(section)
            reasons = reasons if isinstance(reasons, dict) else {}
            out[section] = {line: reasons.get(line, "") for line in found}
        else:
            out[section] = found
    return out


def since(report: Report, seen: Dict[str, Any]) -> Tuple[Seen, Seen]:
    """The findings not in ``seen``, and those in it no longer found, by section."""
    now = seen_in(report)
    new: Seen = {}
    gone: Seen = {}
    for section in BASELINED:
        found, before = _lines(now.get(section)), _lines(seen.get(section))
        found_set, before_set = set(found), set(before)
        added = [x for x in found if x not in before_set]
        removed = [x for x in before if x not in found_set]
        if added:
            new[section] = added
        if removed:
            gone[section] = removed
    return new, gone


def unreasoned(seen: Dict[str, Any]) -> Seen:
    """The findings that can make a call fail and were recorded with no reason."""
    out: Seen = {}
    for section in CAN_BREAK:
        entries = seen.get(section)
        missing = [line for line, why in (entries or {}).items() if not str(why).strip()]
        if missing:
            out[section] = missing
    return out


def write_baseline(path: Path, reports: List[Report], previous: Dict[str, Any]) -> None:
    """Record the compared packs' findings, keeping every other pack's as it was."""
    packs = dict(previous)
    for report in reports:
        if report.skipped:
            packs.pop(report.pack, None)
            continue
        packs[report.pack] = seen_in(report, previous.get(report.pack))
    document = {
        "about": (
            "Findings of scripts/compare_pack_to_spec.py already seen for each pack, "
            "so --baseline prints only what moved since. A line here has been seen, "
            "not approved, except in the sections where a call can fail: there each "
            "line carries the reason it is accepted, written by the reviewer, and "
            "--baseline fails while one is empty. Record with --baseline --accept."
        ),
        "packs": {name: packs[name] for name in sorted(packs) if packs[name]},
    }
    path.write_text(json.dumps(document, indent=1, ensure_ascii=False) + "\n")


def render_since(report: Report, new: Seen, gone: Seen, missing: Optional[Seen] = None) -> str:
    head = f"{report.pack}: "
    if report.skipped:
        return head + f"skipped, {report.skipped}"
    missing = missing or {}
    if not new and not gone and not missing:
        return head + "nothing new since the baseline"
    lines = [head + f"{report.matched} of {report.tools} tools matched ({report.spec})"]
    found_in = (
        ("New since the baseline", new),
        ("No longer found", gone),
        ("Recorded without a reason", missing),
    )
    for title, found in found_in:
        for section in BASELINED:
            for entry in found.get(section, []):
                lines.append(f"  {title}, {section}: {entry}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("packs", nargs="*", help="Packs to compare, e.g. granola tavily.")
    parser.add_argument("--all", action="store_true", help="Compare every pack.")
    parser.add_argument("--spec", help="Compare against this file or URL instead of SPEC_URL.")
    parser.add_argument("--json", help="Also write every finding to this file.")
    parser.add_argument("--full", action="store_true", help="Print every entry, not the first 20.")
    parser.add_argument(
        "--baseline",
        nargs="?",
        const=str(BASELINE),
        help="Print only what is new since the findings in this file, and what it holds "
        f"that is no longer found (default {BASELINE.name}).",
    )
    parser.add_argument(
        "--accept",
        action="store_true",
        help="With --baseline: record the current findings of the packs compared.",
    )
    args = parser.parse_args(argv)
    names = all_packs() if args.all else args.packs
    if not names:
        parser.error("name a pack, or pass --all")
    if args.spec and len(names) != 1:
        parser.error("--spec compares one pack")
    if args.accept and not args.baseline:
        parser.error("--accept records into a baseline: pass --baseline too")
    if args.accept and args.spec:
        parser.error("--accept records the pack's own SPEC_URL, not --spec")

    baseline = Path(args.baseline) if args.baseline else None
    seen = load_baseline(baseline) if baseline else {}
    reports: List[Report] = []
    failed = False
    moved = False
    for name in names:
        try:
            report = compare(name, args.spec)
        except (Exception, SystemExit) as exc:  # one pack must not stop the rest
            print(f"{name}: could not be compared: {type(exc).__name__}: {exc}")
            failed = True
            continue
        reports.append(report)
        if baseline is None or args.accept:
            print(render(report, None if args.full else 20))
            moved = moved or report.drifted
            continue
        recorded = seen.get(name, {})
        new, gone = since(report, recorded)
        missing = {
            section: kept
            for section, lines in unreasoned(recorded).items()
            if (kept := [x for x in lines if x not in gone.get(section, [])])
        }
        print(render_since(report, new, gone, missing))
        moved = moved or bool(new or gone or missing)
    if args.json:
        Path(args.json).write_text(
            json.dumps([r.__dict__ for r in reports], indent=1, default=sorted) + "\n"
        )
    if failed:
        return 2
    if baseline is not None and args.accept:
        write_baseline(baseline, reports, seen)
        print(f"\nRecorded the findings of {len(reports)} packs in {baseline}.")
        written = load_baseline(baseline)
        missing = {r.pack: m for r in reports if (m := unreasoned(written.get(r.pack, {})))}
        if missing:
            count = sum(len(lines) for m in missing.values() for lines in m.values())
            print(
                f"\n{count} of them can make a call fail and have no reason. Fix the pack, "
                f"or write in {baseline.name} why the spec is wrong there:"
            )
            for pack, sections in missing.items():
                for section, lines in sections.items():
                    for line in lines:
                        print(f"  {pack}, {section}: {line}")
            return 1
        return 0
    return 1 if moved else 0


if __name__ == "__main__":
    sys.exit(main())
