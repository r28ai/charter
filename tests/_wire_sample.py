"""A tool called with every field filled, and what it put on the wire.

Shared by the conformance check that no shipped tool sends a value as Python's
own text, and by ``scripts/stress_generator.py``, which asks the same of a draft
of every spec in the catalogue. The inputs are built from the schema the model is
shown, so they are inputs a model could send; each tool is called once per union
member and enum value it offers (up to ``choices``), against a catch-all
``respx`` route, offline.

Python's text is what a value becomes when nothing on the way to the wire knew
how to spell it: ``{'type': 'account'}`` for a mapping in the query, ``True`` for
a ``bool`` in the path, ``{'b', 'a'}`` for a set. Each was a shipped bug, and
none raised: the API answered, and read something else.
"""

from __future__ import annotations

import json
import re
import typing
from email.parser import BytesParser
from email.policy import HTTP
from typing import Any, Dict, Iterator, List, Set, Tuple
from urllib.parse import parse_qsl, unquote

import httpx
import respx

from charter import Upload
from charter.tool import Tool
from charter.types.errors import ContextError, ToolValidationError
from charter.types.markers import FromContext, Header

# A value that is Python's text for something else. Anchored, and read one value
# at a time, so `(a OR b)` in a search or JSON in a parameter is not mistaken for it.
_PYTHON_TEXT = re.compile(
    r"\A(?:True|False|None)\Z|\A[\[{(]'|\A(?:frozen)?set\(|<[\w.]+ object at 0x"
)


def sample(schema: Dict[str, Any], root: Dict[str, Any], choice: int = 0) -> Any:
    """A value for ``schema`` with every optional field filled: the ``choice``-th
    member of each union and value of each enum, wrapping round."""
    return _sample(schema, root, 0, choice, ())


def _sample(schema: Any, root: Dict[str, Any], depth: int, choice: int, seen: Tuple[str, ...]):
    if depth > 5 or not isinstance(schema, dict):
        return None
    if "$ref" in schema:
        ref = schema["$ref"].split("/")[-1]
        if ref in seen:
            return None
        return _sample(root["$defs"][ref], root, depth + 1, choice, (*seen, ref))
    for key in ("anyOf", "oneOf"):
        if key in schema:
            options = [s for s in schema[key] if s.get("type") != "null"]
            if not options:
                return None
            return _sample(options[choice % len(options)], root, depth + 1, choice, seen)
    if "allOf" in schema:
        return _sample(schema["allOf"][0], root, depth + 1, choice, seen)
    if "const" in schema:
        return schema["const"]
    if "enum" in schema:
        return schema["enum"][choice % len(schema["enum"])]
    kind = schema.get("type")
    if isinstance(kind, list):
        kind = next((k for k in kind if k != "null"), "string")
    if kind == "object" or "properties" in schema:
        properties = schema.get("properties", {})
        out = {k: _sample(v, root, depth + 1, choice, seen) for k, v in properties.items()}
        out = {k: v for k, v in out.items() if v is not None}
        extra = schema.get("additionalProperties")
        if isinstance(extra, dict) and not properties:
            out["k"] = _sample(extra, root, depth + 1, choice, seen)
        return out
    if kind == "array":
        return [_sample(schema.get("items", {}), root, depth + 1, choice, seen)]
    if kind == "integer":
        return max(1, schema.get("minimum", 1))
    if kind == "number":
        return float(max(1, schema.get("minimum", 1)))
    if kind == "boolean":
        return choice % 2 == 0
    pattern = schema.get("pattern")
    if pattern:
        guess = re.sub(r"\[\^/\][+*]", "a", pattern.strip("^$"))
        guess = re.sub(r"\.[+*]", "a", guess).replace("\\.", ".").replace("\\-", "-")
        if re.fullmatch(pattern, guess):
            return guess
    fmt = schema.get("format", "")
    if fmt == "date-time":
        return "2026-01-01T00:00:00Z"
    if fmt == "date":
        return "2026-01-01"
    return "x" * max(1, schema.get("minLength", 1))


def host_context(tool: Tool) -> Dict[str, Any]:
    """A value for each field the host passes per call: a file where it takes one."""
    context: Dict[str, Any] = {}
    for name, field in tool.args_schema.model_fields.items():
        if not any(isinstance(m, FromContext) for m in field.metadata):
            continue
        text = str(field.annotation)
        if "Upload" not in text:
            context[name] = "ctx"
        elif any(
            typing.get_origin(arg) is list
            for arg in (field.annotation, *typing.get_args(field.annotation))
        ):
            context[name] = [Upload(b"x", "f.txt", "text/plain")]
        else:
            context[name] = Upload(b"x", "f.txt", "text/plain")
    return context


def declared_values(schema: Any) -> Set[str]:
    """Every string a schema lists as an ``enum`` member or a ``const``.

    One of these is the API's own spelling even when it reads like Python's:
    Postmark's `TrackLinks` takes `None`, `HtmlAndText`, `HtmlOnly` or `TextOnly`,
    and `None` there is a value, not a missing one.
    """
    found: Set[str] = set()
    if isinstance(schema, dict):
        for value in schema.get("enum") or []:
            if isinstance(value, str):
                found.add(value)
        if isinstance(schema.get("const"), str):
            found.add(schema["const"])
        for item in schema.values():
            found |= declared_values(item)
    elif isinstance(schema, list):
        for item in schema:
            found |= declared_values(item)
    return found


def python_text(
    request: httpx.Request, headers: Tuple[str, ...] = (), declared: Set[str] = frozenset()
) -> List[str]:
    """Every value in ``request`` that is Python's text, by where it was found.

    ``declared`` are the values the tool's schema lists itself, which are never
    Python's text whatever they look like.
    """
    found: List[str] = []

    def check(where: str, value: str) -> None:
        if value not in declared and _PYTHON_TEXT.search(value):
            found.append(f"{where}: {value[:120]}")

    for segment in request.url.raw_path.decode().split("?")[0].split("/"):
        for item in unquote(segment).split(","):
            check("path", item)
    for key, value in request.url.params.multi_items():
        check(f"query {key}", value)
    for name in headers:
        if name in request.headers:
            check(f"header {name}", request.headers[name])
    kind = request.headers.get("content-type") or ""
    content = request.content
    if content and "form-urlencoded" in kind:
        for key, value in parse_qsl(content.decode(), keep_blank_values=True):
            check(f"form {key}", value)
    elif content and "multipart" in kind:
        message = BytesParser(policy=HTTP).parsebytes(
            b"Content-Type: " + kind.encode() + b"\r\n\r\n" + content
        )
        for part in message.iter_parts():
            if part.get_filename() is None:
                check(
                    f"part {part.get_param('name', header='content-disposition')}",
                    part.get_content(),
                )
    elif content and "json" in kind:
        try:
            body = json.loads(content)
        except ValueError as exc:
            found.append(f"json: does not parse ({exc})")
        else:
            for where, value in _strings(body, "json"):
                check(where, value)
    return found


def _strings(value: Any, where: str) -> Iterator[Tuple[str, str]]:
    if isinstance(value, str):
        yield where, value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _strings(item, f"{where}.{key}")
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item, f"{where}[]")


async def call_everything(tool: Tool, choices: int = 2) -> Tuple[int, List[str]]:
    """Call ``tool`` once per distinct input, up to ``choices``; report what it sent.

    Returns how many requests went out and every problem: a value sent as
    Python's text, or an error raised before the request that is not the tool's
    own rule refusing the input (a ``ToolValidationError`` or ``ContextError``,
    which a naive input is entitled to meet).
    """
    params = tool.to_json_schema()["parameters"]
    declared = declared_values(params)
    context = host_context(tool)
    headers = tuple(
        marker.name
        for field in tool.args_schema.model_fields.values()
        for marker in field.metadata
        if isinstance(marker, Header)
    )
    sent, problems, tried = 0, [], set()
    # One client for the calls, without the certificates: a client of its own per
    # call loads them each time, 40 ms of a 60 ms call, and nothing here is TLS.
    async with httpx.AsyncClient(verify=False) as client:
        for choice in range(choices):
            args = sample(params, params, choice)
            key = json.dumps(args, sort_keys=True, default=str)
            if key in tried:
                continue
            tried.add(key)
            sent_one, found = await _call(tool, args, context, headers, client, declared)
            sent += sent_one
            problems += [f"[{choice}] {p}" for p in found]
    return sent, problems


async def _call(
    tool: Tool,
    args: Any,
    context: Dict[str, Any],
    headers: Tuple[str, ...],
    client: httpx.AsyncClient,
    declared: Set[str] = frozenset(),
) -> Tuple[int, List[str]]:
    with respx.mock(assert_all_called=False) as router:
        route = router.route().mock(return_value=httpx.Response(200, json={}))
        try:
            await tool.ainvoke(args, context=context or None, client=client)
        except (ToolValidationError, ContextError):
            return 0, []
        except Exception as exc:  # noqa: BLE001 - reported, not swallowed
            if not route.called:
                return 0, [f"raised before sending: {type(exc).__name__}: {exc}"[:240]]
        if not route.called:
            return 0, []
        return 1, python_text(route.calls[0].request, headers, declared)


def listed(problems: List[str], limit: int = 5) -> str:
    """The problems, one per line, for an assertion message."""
    shown = problems[:limit]
    more = f"\n  ... and {len(problems) - limit} more" if len(problems) > limit else ""
    return "\n  ".join(["", *shown]) + more
