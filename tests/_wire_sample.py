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

import functools
import json
import math
import re
import typing
from email.parser import BytesParser
from email.policy import HTTP
from typing import Annotated, Any, Callable, Dict, Iterator, List, Optional, Sequence, Set, Tuple
from urllib.parse import parse_qsl, unquote

import httpx
import respx

try:  # Python's regular-expression parser, to build a value a pattern matches
    from re import _parser as _sre  # type: ignore[attr-defined]  # 3.11+
except ImportError:  # pragma: no cover - 3.10
    import sre_parse as _sre  # type: ignore[no-redef]

from charter import Upload
from charter.tool import Tool
from charter.types.errors import ContextError, ToolValidationError
from charter.types.markers import FromContext, Header

# A value that is Python's text for something else. Anchored, and read one value
# at a time, so `(a OR b)` in a search or JSON in a parameter is not mistaken for it.
_PYTHON_TEXT = re.compile(
    r"\A(?:True|False|None)\Z|\A[\[{(]'|\A(?:frozen)?set\(|<[\w.]+ object at 0x"
)


# Inputs a tool falls back to when no full one (every field filled, the choice-th
# member of each union and value of each enum) reached it: only the required
# fields, then the required ones and one optional field, chosen in turn, at every
# level. They are for a tool whose own rules refuse a full input: Stripe's two
# cursors are exclusive, a Docs request holds exactly one kind, Calendar wants
# timeMin before timeMax. A tool none of them reaches is reported, so a check of
# what a tool sends never passes one that sent nothing.
_INPUTS = (("required", 0), ("sparse", 0), ("sparse", 1), ("sparse", 2))

# Values for the formats a schema names, each one pydantic accepts.
_FORMATS = {
    "date-time": "2026-01-01T00:00:00Z",
    "date": "2026-01-01",
    "time": "00:00:00",
    "duration": "P1D",
    "email": "a@example.com",
    "idn-email": "a@example.com",
    "uri": "https://example.com/x",
    "url": "https://example.com/x",
    "iri": "https://example.com/x",
    "uri-reference": "https://example.com/x",
    "iri-reference": "https://example.com/x",
    "uri-template": "https://example.com/x",
    "uuid": "00000000-0000-4000-8000-000000000000",
    "ipv4": "192.0.2.1",
    "ipv6": "2001:db8::1",
    "hostname": "example.com",
    "idn-hostname": "example.com",
    "byte": "eA==",
    "base64": "eA==",
    "json-pointer": "/x",
}

# Deeper than this, a full input gives an object only what it requires: a value
# stays valid and a recursive schema finite. A sparse one, one field an object,
# cannot multiply, so it goes deeper: capped at the full input's depth, it gave
# Aave's amounts, ten levels down and each exactly one of `native` or `erc20`,
# neither. Its own cap keeps a chain of distinct models (PokeAPI has 754) inside
# Python's recursion limit.
_FULL_DEPTH = 8
_SPARSE_DEPTH = 64


def sample(
    schema: Dict[str, Any], root: Dict[str, Any], choice: int = 0, fill: str = "full"
) -> Any:
    """A value for ``schema`` that its constraints accept: every optional field
    filled (``fill="full"``), none (``"required"``) or one per object, the
    ``choice``-th (``"sparse"``); and the ``choice``-th member of each union and
    value of each enum, wrapping round."""
    return _Sampler(root, choice, fill).value(schema, 0, (), False)


class _Sampler:
    def __init__(self, root: Dict[str, Any], choice: int, fill: str) -> None:
        self.root, self.choice, self.fill = root, choice, fill
        # The models a full input has already filled whole. Whether each field sends
        # is a question about definitions, which one route to a model answers; at
        # every route, PokeAPI's filters (754 models, each naming a dozen others)
        # made billions of values, and the check ran out of memory.
        self.filled: Set[str] = set()

    def value(self, schema: Any, depth: int, seen: Tuple[str, ...], minimal: bool) -> Any:
        if not isinstance(schema, dict):
            return None
        minimal = minimal or depth > (_FULL_DEPTH if self.fill == "full" else _SPARSE_DEPTH)
        if "$ref" in schema:
            ref = schema["$ref"].split("/")[-1]
            if seen.count(ref) > 1:
                return None
            # Once round a cycle, or filled whole elsewhere, a model gets only
            # what it requires.
            again = ref in seen or (self.fill == "full" and ref in self.filled)
            if self.fill == "full" and not (minimal or again):
                self.filled.add(ref)
            target = (self.root.get("$defs") or {}).get(ref, {})
            return self.value(target, depth + 1, (*seen, ref), minimal or again)
        for key in ("anyOf", "oneOf"):
            if key in schema:
                options = [s for s in schema[key] if s.get("type") != "null"]
                if not options:
                    return None
                if minimal:
                    # The cheapest member ends a cycle soonest.
                    plain = [o for o in options if "$ref" not in o and o.get("type") != "object"]
                    options = plain or options
                return self.value(options[self.choice % len(options)], depth + 1, seen, minimal)
        if "allOf" in schema:
            return self.value(self._merged(schema), depth + 1, seen, minimal)
        if "const" in schema:
            return schema["const"]
        if "enum" in schema:
            return schema["enum"][self.choice % len(schema["enum"])]
        kind = schema.get("type")
        if isinstance(kind, list):
            kind = next((k for k in kind if k != "null"), "string")
        if kind == "object" or "properties" in schema:
            return self._object(schema, depth, seen, minimal)
        if kind == "array":
            return self._array(schema, depth, seen, minimal)
        if kind in ("integer", "number"):
            return _number(schema, kind == "integer")
        if kind == "boolean":
            return self.choice % 2 == 0
        return _string(schema)

    def _merged(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        merged: Dict[str, Any] = {k: v for k, v in schema.items() if k != "allOf"}
        for member in schema["allOf"]:
            while isinstance(member, dict) and "$ref" in member:
                member = (self.root.get("$defs") or {}).get(member["$ref"].split("/")[-1], {})
            if not isinstance(member, dict):
                continue
            if "allOf" in member:
                member = self._merged(member)
            for key, value in member.items():
                if key == "properties":
                    merged["properties"] = {**merged.get("properties", {}), **value}
                elif key == "required":
                    merged["required"] = [*merged.get("required", []), *value]
                else:
                    merged.setdefault(key, value)
        return merged

    def _object(self, schema: Dict[str, Any], depth: int, seen: Tuple[str, ...], minimal: bool):
        properties = schema.get("properties", {})
        required = [k for k in properties if k in set(schema.get("required", []))]
        optional = [k for k in properties if k not in required]
        if minimal or self.fill == "required":
            keys = required
        elif self.fill == "sparse":
            keys = required + optional[self.choice % len(optional) :][:1] if optional else required
        else:
            keys = list(properties)
        out = {}
        for key in keys:
            value = self.value(properties[key], depth + 1, seen, minimal)
            if value is not None:
                out[key] = value
        extra = schema.get("additionalProperties")
        if isinstance(extra, dict) and not properties and not minimal:
            value = self.value(extra, depth + 1, seen, minimal)
            if value is not None:
                out["k"] = value
        return out

    def _array(self, schema: Dict[str, Any], depth: int, seen: Tuple[str, ...], minimal: bool):
        least = schema.get("minItems", 0)
        count = least if minimal or self.fill == "required" else max(least, 1)
        count = min(count, schema.get("maxItems", count))
        items = schema.get("items", {})
        values = []
        for i in range(count):
            value = self.value(items, depth + 1, seen, minimal)
            enum = (items or {}).get("enum") if isinstance(items, dict) else None
            if schema.get("uniqueItems") and enum:
                value = enum[(self.choice + i) % len(enum)]
            if value is None:
                return [] if not least else None
            values.append(value)
        return values


def _number(schema: Dict[str, Any], integer: bool) -> Any:
    low, high = schema.get("minimum"), schema.get("maximum")
    above, below = schema.get("exclusiveMinimum"), schema.get("exclusiveMaximum")
    step = schema.get("multipleOf")

    def fits(v: float) -> bool:
        return (
            (low is None or v >= low)
            and (high is None or v <= high)
            and (above is None or v > above)
            and (below is None or v < below)
            and (not step or abs(v / step - round(v / step)) < 1e-9)
        )

    starts: List[float] = [1]
    for bound, nudge in ((low, 0), (above, 1), (above, 0.5), (high, 0), (below, -1), (below, -0.5)):
        if bound is not None:
            starts.append(bound + nudge)
    if above is not None and below is not None:
        starts.append((above + below) / 2)
    for start in [*starts, 0]:
        for v in (
            [math.ceil(start / step) * step, math.floor(start / step) * step] if step else [start]
        ):
            v = (
                math.ceil(v)
                if integer and not fits(math.floor(v))
                else (math.floor(v) if integer else v)
            )
            if fits(v):
                return int(v) if integer else float(v)
    return 1 if integer else 1.0


def _string(schema: Dict[str, Any]) -> str:
    least, most = schema.get("minLength", 0), schema.get("maxLength")
    pattern = schema.get("pattern")
    if pattern:
        value = _matching(pattern, least, most)
        if value is not None:
            return value
    fmt = schema.get("format")
    if fmt in _FORMATS:
        return _FORMATS[fmt]
    size = max(1, least) if most is None else min(max(1, least), most)
    return "x" * size


# --------------------------------------------------------------------------
# A value a pattern matches
# --------------------------------------------------------------------------


@functools.cache
def _matching(pattern: str, least: int, most: Optional[int]) -> Optional[str]:
    """A string ``pattern`` matches, ``least`` to ``most`` long, or None.

    Built from the pattern's own parse tree, and accepted only where pydantic's
    engine, which checks the tool's input, matches it: a guess Python's ``re``
    likes proves nothing about Rust's.
    """
    accepts = _acceptor(pattern)
    if accepts is None:
        return None
    for candidate in _candidates(pattern, least):
        if least <= len(candidate) <= (most if most is not None else len(candidate)):
            if accepts(candidate):
                return candidate
    for candidate in ("x" * max(1, least), "a1", "A", "0"):
        if least <= len(candidate) <= (most if most is not None else len(candidate)):
            if accepts(candidate):
                return candidate
    return None


def _acceptor(pattern: str) -> Optional[Callable[[str], bool]]:
    from pydantic import Field, TypeAdapter
    from pydantic import ValidationError as PydanticValidationError

    try:
        adapter = TypeAdapter(Annotated[str, Field(pattern=pattern)])
    except Exception:  # noqa: BLE001 - a pattern pydantic refuses has no matching value
        return None

    def accepts(value: str) -> bool:
        try:
            adapter.validate_python(value)
        except PydanticValidationError:
            return False
        return True

    return accepts


def _candidates(pattern: str, least: int = 0) -> Iterator[str]:
    try:
        tree = _sre.parse(_python_spelling(pattern))
    except Exception:  # noqa: BLE001 - a syntax only Rust's engine reads
        return
    # Each open repeat taken this many more times than it must: few first, and up
    # to what a minimum length asks (Increase's nine-digit routing number).
    for extra in dict.fromkeys((1, 2, 0, *range(3, least + 1), 32)):
        for branch in range(4):
            try:
                yield _emit(list(tree), branch, extra, {})
            except _Unsupported:
                return


def _python_spelling(pattern: str) -> str:
    """``pattern`` in the syntax Python's parser reads, for building a value only:
    Rust's `(?<name>...)`, `\\p{L}`, `[[:alpha:]]` and `\\z`."""
    pattern = re.sub(r"\(\?<(?![=!])", "(?P<", pattern)
    pattern = re.sub(r"\\[pP]\{[^}]*\}|\\[pP][A-Za-z]", r"\\w", pattern)
    for name, chars in _POSIX.items():
        pattern = pattern.replace(f"[:{name}:]", chars)
    return pattern.replace("\\z", "\\Z")


_POSIX = {
    "alpha": "a-zA-Z",
    "digit": "0-9",
    "alnum": "a-zA-Z0-9",
    "upper": "A-Z",
    "lower": "a-z",
    "space": " ",
    "xdigit": "0-9a-fA-F",
    "punct": "!-",
    "word": "a-zA-Z0-9_",
}


class _Unsupported(Exception):
    pass


def _name(constant: Any) -> str:
    return str(getattr(constant, "name", constant))


def _emit(items: List[Any], branch: int, extra: int, groups: Dict[int, str]) -> str:
    out = []
    for op, av in items:
        if op is _sre.LITERAL:
            out.append(chr(av))
        elif op is _sre.NOT_LITERAL:
            out.append("b" if av == ord("a") else "a")
        elif op is _sre.ANY:
            out.append("a")
        elif op is _sre.IN:
            out.append(_member(av))
        elif op in _REPEATS:
            least, most, sub = av
            count = least + extra if most is _sre.MAXREPEAT else min(most, least + extra)
            out.append("".join(_emit(list(sub), branch, extra, groups) for _ in range(count)))
        elif op is _sre.SUBPATTERN:
            group, sub = av[0], av[-1]
            text = _emit(list(sub), branch, extra, groups)
            if group:
                groups[group] = text
            out.append(text)
        elif op is _sre.BRANCH:
            alternatives = av[1]
            out.append(_emit(list(alternatives[branch % len(alternatives)]), branch, extra, groups))
        elif op is _sre.GROUPREF:
            out.append(groups.get(av, ""))
        elif op is _sre.GROUPREF_EXISTS:
            out.append(_emit(list(av[1]), branch, extra, groups))
        elif op is _sre.CATEGORY:
            out.append(_CATEGORY_CHARS.get(_name(av), "a"))
        elif op in (_sre.AT, _sre.ASSERT, _sre.ASSERT_NOT):
            # An anchor or a lookaround takes no characters; pydantic says whether
            # what is left holds.
            continue
        elif op is getattr(_sre, "ATOMIC_GROUP", None):
            out.append(_emit(list(av), branch, extra, groups))
        else:
            raise _Unsupported(op)
    return "".join(out)


def _member(items: List[Any]) -> str:
    """A character in a character class: its first, or one it does not exclude."""
    if any(op is _sre.NEGATE for op, _ in items):
        for char in "aA0_-x.: ":
            if not _in_class(char, items):
                return char
        raise _Unsupported("a class that excludes every candidate")
    op, av = items[0]
    if op is _sre.LITERAL:
        return chr(av)
    if op is _sre.RANGE:
        return chr(av[0])
    if op is _sre.CATEGORY:
        return _CATEGORY_CHARS.get(_name(av), "a")
    raise _Unsupported(op)


def _in_class(char: str, items: List[Any]) -> bool:
    for op, av in items:
        if op is _sre.LITERAL and chr(av) == char:
            return True
        if op is _sre.RANGE and av[0] <= ord(char) <= av[1]:
            return True
        if op is _sre.CATEGORY and _CATEGORY_TEST.get(_name(av), lambda c: False)(char):
            return True
    return False


_CATEGORY_CHARS = {
    "CATEGORY_DIGIT": "0",
    "CATEGORY_NOT_DIGIT": "a",
    "CATEGORY_SPACE": " ",
    "CATEGORY_NOT_SPACE": "a",
    "CATEGORY_WORD": "a",
    "CATEGORY_NOT_WORD": "-",
    "CATEGORY_LINEBREAK": "\n",
    "CATEGORY_NOT_LINEBREAK": "a",
}
_CATEGORY_TEST: Dict[str, Callable[[str], bool]] = {
    "CATEGORY_DIGIT": str.isdigit,
    "CATEGORY_NOT_DIGIT": lambda c: not c.isdigit(),
    "CATEGORY_SPACE": str.isspace,
    "CATEGORY_NOT_SPACE": lambda c: not c.isspace(),
    "CATEGORY_WORD": lambda c: c.isalnum() or c == "_",
    "CATEGORY_NOT_WORD": lambda c: not (c.isalnum() or c == "_"),
}
_REPEATS = tuple(
    op
    for op in (
        _sre.MAX_REPEAT,
        _sre.MIN_REPEAT,
        getattr(_sre, "POSSESSIVE_REPEAT", None),
    )
    if op is not None
)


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


async def call_everything(
    tool: Tool, choices: int = 2, inputs: Sequence[Dict[str, Any]] = ()
) -> Tuple[int, List[str]]:
    """Call ``tool`` once per distinct input, up to ``choices`` full ones, and with
    each of ``inputs``, valid ones written for a tool whose own rules no generated
    input meets; report what it sent.

    Returns how many requests went out and every problem: a value sent as
    Python's text, an error raised before the request that is not the tool's own
    rule refusing the input (a ``ToolValidationError`` or ``ContextError``, which
    a naive input is entitled to meet), or no request at all from any input tried.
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
    sent, problems, tried, refusals = 0, [], set(), []
    # One client for the calls, without the certificates: a client of its own per
    # call loads them each time, 40 ms of a 60 ms call, and nothing here is TLS.
    async with httpx.AsyncClient(verify=False) as client:
        full = [(f"full {c}", sample(params, params, c)) for c in range(choices)]
        given = [(f"given {i}", dict(args)) for i, args in enumerate(inputs)]
        fallback = [(f"{f} {c}", (f, c)) for f, c in _INPUTS if f != "full"]
        for label, args in [*full, *given, *fallback]:
            if isinstance(args, tuple):
                if sent:
                    break
                args = sample(params, params, args[1], args[0])
            key = json.dumps(args, sort_keys=True, default=str)
            if key in tried:
                continue
            tried.add(key)
            sent_one, found, refused = await _call(tool, args, context, headers, client, declared)
            sent += sent_one
            problems += [f"[{label}] {p}" for p in found]
            if refused:
                refusals.append(refused)
    if not sent:
        why = refusals[0] if refusals else "no input reached the request"
        problems.append(f"never sent: {why}"[:400])
    return sent, problems


async def _call(
    tool: Tool,
    args: Any,
    context: Dict[str, Any],
    headers: Tuple[str, ...],
    client: httpx.AsyncClient,
    declared: Set[str] = frozenset(),
) -> Tuple[int, List[str], Optional[str]]:
    """What one call sent: a request or not, the problems in it, and the refusal
    that stopped it."""
    with respx.mock(assert_all_called=False) as router:
        route = router.route().mock(return_value=httpx.Response(200, json={}))
        try:
            await tool.ainvoke(args, context=context or None, client=client)
        except (ToolValidationError, ContextError) as exc:
            return 0, [], " ".join(str(exc).split())
        except Exception as exc:  # noqa: BLE001 - reported, not swallowed
            if not route.called:
                return 0, [f"raised before sending: {type(exc).__name__}: {exc}"[:240]], None
        if not route.called:
            return 0, [], "the call returned without a request"
        return 1, python_text(route.calls[0].request, headers, declared), None


def selected_paths(document: str) -> Set[str]:
    """The dotted response paths a GraphQL ``document`` selects below the one root
    field it calls (``pageInfo.endCursor``), each under its alias where it has one;
    an inline fragment adds no step."""
    text = re.sub(r'"(?:\\.|[^"\\])*"|#[^\n]*', " ", document)
    while True:  # argument lists and variable definitions, innermost first
        stripped = re.sub(r"\([^()]*\)", " ", text)
        if stripped == text:
            break
        text = stripped
    tokens = re.findall(r"\.\.\.|[A-Za-z_]\w*|[{}:]", text)
    paths: Set[str] = set()
    stack: List[Optional[str]] = []
    last: Optional[str] = None
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if token == "{":
            stack.append(last)
            last = None
        elif token == "}":
            stack.pop()
            last = None
        elif token == "...":
            # `... on Type {`: transparent; the type is no response key.
            if i + 1 < len(tokens) and tokens[i + 1] == "on":
                i += 2
            last = None
        elif token == ":":
            i += 1  # `alias: field`: the response key is the alias, already taken
        else:
            last = token
            # Under the operation and its root field: [operation, root, ...].
            if len(stack) >= 2:
                paths.add(".".join([*(n for n in stack[2:] if n), token]))
        i += 1
    return paths


def listed(problems: List[str], limit: int = 5) -> str:
    """The problems, one per line, for an assertion message."""
    shown = problems[:limit]
    more = f"\n  ... and {len(problems) - limit} more" if len(problems) > limit else ""
    return "\n  ".join(["", *shown]) + more
