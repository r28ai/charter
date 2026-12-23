# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
``charter <pack> <tool> --field value``: any pack's tools as commands.

One command for every pack, the way ``charter-mcp`` serves every pack over MCP, so
a new pack has its commands as soon as it has its tools. A command's arguments are
the tool's, as the model sees them: the same names, the same validation, and no
way to set a field the pack withholds from the model. Each flag is one top-level
argument, read as the schema types it: text for a string, JSON for anything else,
repeated for a list. ``--json`` takes the whole object, for anything nested.

What the host decides for a call is given beside the arguments, never as one:
``-H 'Name: value'`` a header, ``-F key=path`` a file the tool takes from its
context (an upload), ``-C key=value`` any other context value.

The result is printed as JSON on stdout, and an error is printed on stderr, as
the model would read it, with exit status 1.
"""

from __future__ import annotations

import asyncio
import difflib
import importlib
import json
import mimetypes
import re
import shutil
import sys
import textwrap
import typing
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional, Set, Tuple

from charter.tool import Tool
from charter.types.errors import CharterError
from charter.types.markers import context_fields
from charter.types.upload import Upload

__all__ = ["Call", "drafted_pack", "load_tools", "parse_arguments", "run"]


class Call(NamedTuple):
    """A command line read: the model's arguments, and what the host decides."""

    arguments: Dict[str, Any]
    headers: Dict[str, str]
    context: Dict[str, Any]


_MODULE = re.compile(r"[a-z_][a-z0-9_]*(\.[a-z_][a-z0-9_]*)*$")


class UsageError(Exception):
    """A command line that does not say what to call. Exit status 2."""


def drafted_pack(name: str) -> Optional[Path]:
    """The directory of a pack in this folder, or None where there is none.

    A pack in this folder is a package directory (``./wise/__init__.py``, or a dotted
    path to one) with a ``TOOLS`` list, as ``charter draft`` writes. Nothing
    installed elsewhere is found by name: ``charter os`` is an unknown command,
    not an import of the standard library.
    """
    if not _MODULE.match(name):
        return None
    directory = Path.cwd().joinpath(*name.split("."))
    return directory if (directory / "__init__.py").is_file() else None


def load_tools(name: str) -> List[Tool]:
    """A shipped pack's tools, or those of a :func:`drafted_pack`."""
    from charter.mcp import PACKS, load_pack

    if name in PACKS:
        return load_pack(name)
    directory = drafted_pack(name)
    if directory is None:
        raise UsageError(
            f"Unknown command or pack {name!r}. Packs: {', '.join(PACKS)}, or a pack "
            "drafted into this folder. Run `charter --help` for the commands."
        )
    # Only while the pack is imported: a server goes on to import its own libraries,
    # and a project's `mcp/` or `email/` package would be found before them.
    here = str(Path.cwd())
    sys.path.insert(0, here)
    try:
        module = importlib.import_module(name)
    finally:
        sys.path.remove(here)
    tools = getattr(module, "TOOLS", None)
    if not tools:
        raise UsageError(f"{directory} is not a Charter pack: it has no TOOLS.")
    return list(tools)


def run(name: str, argv: List[str]) -> int:
    """``charter <name> ...``: list the pack's tools, explain one, or call it."""
    try:
        tools = load_tools(name)
        if not argv or argv[0] in ("-h", "--help"):
            print(_listing(name, tools))
            return 0
        tool = _find(name, tools, argv[0])
        rest = argv[1:]
        if "-h" in rest or "--help" in rest:
            print(_help(name, tool))
            return 0
        call = parse_arguments(tool, rest)
    except UsageError as exc:
        print(f"charter: {exc}", file=sys.stderr)
        return 2

    try:
        result = asyncio.run(
            tool.ainvoke(call.arguments, headers=call.headers or None, context=call.context or None)
        )
    except CharterError as exc:
        print(f"charter: {exc}", file=sys.stderr)
        return 1
    print(_render(result))
    return 0


def _render(result: Any) -> str:
    if isinstance(result, str):
        return result
    # Escaped where the output cannot hold the text itself (a Windows pipe, LANG=C):
    # `\u00e9` is the same JSON, where a replaced character would be a changed value.
    encoding = (getattr(sys.stdout, "encoding", None) or "").lower().replace("-", "")
    try:
        return json.dumps(result, indent=2, ensure_ascii=encoding != "utf8", default=str)
    except (TypeError, ValueError):
        return str(result)


def _find(pack: str, tools: List[Tool], wanted: str) -> Tool:
    """The tool named ``wanted``, by its own name or as ``<pack>_<tool>``."""
    by_name = {tool.name: tool for tool in tools}
    prefix = f"{pack.rsplit('.', 1)[-1]}_"
    tool = by_name.get(wanted) or by_name.get(wanted.removeprefix(prefix))
    if tool is not None:
        return tool
    close = difflib.get_close_matches(wanted, list(by_name), n=3)
    hint = f" Did you mean {', '.join(close)}?" if close else ""
    raise UsageError(f"{pack} has no tool {wanted!r}.{hint} Run `charter {pack}` to list them.")


# -----------------------------------------------------
# Arguments
# -----------------------------------------------------


def _resolve(node: Any, defs: Dict[str, Any]) -> Dict[str, Any]:
    seen: Set[str] = set()
    while isinstance(node, dict) and isinstance(node.get("$ref"), str):
        ref = node["$ref"]
        if ref in seen:
            break
        seen.add(ref)
        node = defs.get(ref.rsplit("/", 1)[-1], {})
    return node if isinstance(node, dict) else {}


def _kinds(node: Any, defs: Dict[str, Any]) -> Set[str]:
    """The JSON types a schema admits, through references and unions."""
    node = _resolve(node, defs)
    kinds: Set[str] = set()
    declared = node.get("type")
    if isinstance(declared, str):
        kinds.add(declared)
    elif isinstance(declared, list):
        kinds.update(t for t in declared if isinstance(t, str))
    if "enum" in node or "const" in node:
        values = node.get("enum", [node.get("const")])
        kinds.update(
            "string" if isinstance(v, str) else "boolean" if isinstance(v, bool) else "number"
            for v in values
            if v is not None
        )
    for key in ("anyOf", "oneOf", "allOf"):
        for member in node.get(key) or []:
            kinds |= _kinds(member, defs)
    return kinds


def _text_only(kinds: Set[str]) -> bool:
    return bool(kinds) and kinds <= {"string", "null"}


def _value(raw: str, kinds: Set[str]) -> Any:
    """``raw`` as the schema types it: as given for a string, else read as JSON."""
    if _text_only(kinds):
        return raw
    try:
        return json.loads(raw)
    except ValueError:
        return raw


def _items(node: Any, defs: Dict[str, Any]) -> Set[str]:
    node = _resolve(node, defs)
    kinds: Set[str] = set()
    if "items" in node:
        kinds |= _kinds(node["items"], defs)
    for key in ("anyOf", "oneOf"):
        for member in node.get(key) or []:
            kinds |= _items(member, defs)
    return kinds


def _key(name: str) -> str:
    return name.replace("-", "").replace("_", "").lower()


def _surface(schema: Dict[str, Any]) -> Tuple[Dict[str, Any], Set[str], Optional[str]]:
    """The properties a command takes as flags, those required, and the one key they
    sit under, if any.

    A tool whose arguments are one object, as every GraphQL tool's are its
    ``variables``, takes that object's fields as flags, and they are sent under it:
    ``--first 2`` is ``{"variables": {"first": 2}}``. The model's schema is the same
    either way; the command spares typing the wrapper.
    """
    properties: Dict[str, Any] = schema.get("properties") or {}
    required = set(schema.get("required") or [])
    defs: Dict[str, Any] = schema.get("$defs") or {}
    if len(properties) == 1:
        ((only, node),) = properties.items()
        inner = _resolve(node, defs)
        for member in inner.get("anyOf") or []:
            if _resolve(member, defs).get("properties"):
                inner = _resolve(member, defs)
        if inner.get("properties"):
            return dict(inner["properties"]), set(inner.get("required") or []), only
    return properties, required, None


def _hosted(tool: Tool) -> Dict[str, Tuple[str, bool, bool]]:
    """The context keys the tool reads, each with its field, whether it holds a
    file, and whether it takes a list of them."""
    found: Dict[str, Tuple[str, bool, bool]] = {}
    for field, key in context_fields(tool.args_schema).items():
        annotation = tool.args_schema.model_fields[field].annotation
        while typing.get_origin(annotation) is typing.Union:
            members = [a for a in typing.get_args(annotation) if a is not type(None)]
            annotation = members[0] if len(members) == 1 else annotation
            if len(members) != 1:
                break
        many = typing.get_origin(annotation) in (list, List, tuple)
        inner = (
            typing.get_args(annotation)[0] if many and typing.get_args(annotation) else annotation
        )
        found[key] = (field, inner is Upload, many)
    return found


def _upload(path: str) -> Upload:
    file = Path(path).expanduser()
    try:
        content = file.read_bytes()
    except OSError as exc:
        raise UsageError(f"-F cannot read {path}: {exc.strerror or exc}") from None
    media_type = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
    return Upload(content=content, filename=file.name, media_type=media_type)


def parse_arguments(tool: Tool, argv: List[str]) -> Call:
    """``--field value`` pairs, ``--json``, ``-H``, ``-F`` and ``-C`` into a :class:`Call`.

    A flag is a property's name as the schema spells it, or with ``-`` for ``_``
    and in any case: ``--starting-after`` and ``--max-results`` find
    ``starting_after`` and ``maxResults``. A flag with no value is ``true``, for
    a boolean. ``-F key=path`` and ``-C key=value`` fill the tool's context: a
    file read from ``path``, repeated for a tool that takes several, and a value
    read as JSON where it is JSON.
    """
    schema = tool.to_json_schema()["parameters"]
    properties, _, wrapper = _surface(schema)
    defs: Dict[str, Any] = schema.get("$defs") or {}
    folded: Dict[str, List[str]] = {}
    for prop in properties:
        folded.setdefault(_key(prop), []).append(prop)

    whole: Dict[str, Any] = {}
    arguments: Dict[str, Any] = {}
    headers: Dict[str, str] = {}
    context: Dict[str, Any] = {}
    hosted = _hosted(tool)
    lists: Set[str] = set()
    tokens = list(argv)
    while tokens:
        token = tokens.pop(0)
        if token in ("-F", "-C"):
            if not tokens:
                raise UsageError(f"{token} needs key=value")
            key, sep, value = tokens.pop(0).partition("=")
            if not sep or key not in hosted:
                offered = ", ".join(hosted) or "none"
                raise UsageError(
                    f"{token} names {key!r}, which {tool.name} does not take from its "
                    f"context. It takes: {offered}."
                )
            _, is_file, many = hosted[key]
            if token == "-F":
                if not is_file:
                    raise UsageError(f"{key!r} is not a file: give it with -C {key}=value")
                upload = _upload(value)
                if many:
                    context.setdefault(key, []).append(upload)
                else:
                    context[key] = upload
            else:
                if is_file:
                    raise UsageError(f"{key!r} is a file: give it with -F {key}=path")
                context[key] = _value(value, set())
            continue
        if token == "-H":
            if not tokens:
                raise UsageError("-H needs a header: -H 'Idempotency-Key: abc'")
            name, sep, value = tokens.pop(0).partition(":")
            if not sep or not name.strip():
                raise UsageError("-H takes 'Name: value', as curl's does")
            headers[name.strip()] = value.strip()
            continue
        if not token.startswith("--") or token == "--":
            raise UsageError(
                f"Unexpected {token!r}. Arguments are flags, --name value; run "
                f"`charter <pack> {tool.name} --help` for this tool's."
            )
        flag, has_value, value = token[2:].partition("=")
        given: Optional[str] = value if has_value else None
        if (
            given is None
            and tokens
            and not tokens[0].startswith("--")
            and tokens[0] not in ("-H", "-F", "-C")
        ):
            given = tokens.pop(0)

        if flag == "json":
            if given is None:
                raise UsageError("--json needs a JSON object, or - to read one from stdin")
            text = sys.stdin.read() if given == "-" else given
            try:
                whole = json.loads(text)
            except ValueError as exc:
                raise UsageError(f"--json is not JSON: {exc}") from None
            if not isinstance(whole, dict):
                raise UsageError("--json must be a JSON object, one key per argument")
            continue

        if wrapper is not None and flag == wrapper and flag not in properties:
            # The wrapper given whole, as JSON.
            whole = {**whole, wrapper: _value(given or "", set())}
            continue

        prop = flag if flag in properties else None
        if prop is None:
            matches = folded.get(_key(flag), [])
            if len(matches) > 1:
                raise UsageError(f"--{flag} could be {' or '.join(matches)}; spell it exactly")
            prop = matches[0] if matches else None
        if prop is None:
            close = difflib.get_close_matches(flag, list(properties), n=3)
            hint = f" Did you mean {', '.join('--' + c for c in close)}?" if close else ""
            raise UsageError(f"{tool.name} takes no --{flag}.{hint}")

        kinds = _kinds(properties[prop], defs)
        if given is None:
            if "boolean" not in kinds:
                raise UsageError(f"--{flag} needs a value")
            arguments[prop] = True
        elif "array" in kinds:
            if prop not in lists:
                arguments[prop] = []
                lists.add(prop)
            whole_list = _value(given, set())
            if isinstance(whole_list, list):
                arguments[prop].extend(whole_list)
            elif _text_only(_items(properties[prop], defs)):
                arguments[prop].append(given)
            else:
                arguments[prop].append(whole_list)
        else:
            arguments[prop] = _value(given, kinds)
    # A flag wins over the same key in --json, wherever each was given.
    if wrapper is None:
        return Call({**whole, **arguments}, headers, context)
    inner = whole.get(wrapper)
    merged = {**(inner if isinstance(inner, dict) else {}), **arguments}
    nested = {**whole, wrapper: merged} if merged or wrapper in whole else whole
    return Call(nested, headers, context)


# -----------------------------------------------------
# Help
# -----------------------------------------------------


def _first_sentence(text: str) -> str:
    text = " ".join((text or "").split())
    match = re.match(r"(.+?[.!?])(\s|$)", text)
    return match.group(1) if match else text


def _listing(pack: str, tools: List[Tool]) -> str:
    width = shutil.get_terminal_size((100, 20)).columns
    name_width = min(max((len(t.name) for t in tools), default=0), 40)
    lines = [
        f"{pack}: {len(tools)} tools. `charter {pack} <tool> --help` shows one's arguments.",
        "",
    ]
    for tool in tools:
        summary = _first_sentence(tool.description)
        room = max(width - name_width - 4, 20)
        if len(summary) > room:
            summary = summary[: room - 1].rstrip() + "…"
        lines.append(f"  {tool.name.ljust(name_width)}  {summary}")
    return "\n".join(lines)


def _label(node: Any, defs: Dict[str, Any]) -> str:
    resolved = _resolve(node, defs)
    values = resolved.get("enum")
    if values is None:
        for member in resolved.get("anyOf") or []:
            values = _resolve(member, defs).get("enum") or values
    if values:
        shown = "|".join(str(v) for v in values[:6])
        return shown + ("|…" if len(values) > 6 else "")
    kinds = sorted(_kinds(node, defs) - {"null"})
    if kinds == ["array"]:
        items = sorted(_items(node, defs) - {"null"})
        return f"list of {'/'.join(items) or 'any'} (repeat the flag)"
    return "/".join(kinds) or "any"


def _help(pack: str, tool: Tool) -> str:
    schema = tool.to_json_schema()["parameters"]
    properties, required, wrapper = _surface(schema)
    defs: Dict[str, Any] = schema.get("$defs") or {}
    width = min(shutil.get_terminal_size((100, 20)).columns, 100)

    lines = [
        f"usage: charter {pack} {tool.name} [--ARGUMENT VALUE ...] [--json OBJECT] [-H HEADER]"
    ]
    lines += ["", *textwrap.wrap(" ".join(tool.description.split()), width), ""]
    if not properties:
        lines.append("It takes no arguments.")
    else:
        under = f", sent under {wrapper}" if wrapper else ""
        lines.append(f"Arguments (* required{under}):")
        for prop, node in properties.items():
            star = "*" if prop in required else " "
            lines.append(f" {star}--{prop}  {_label(node, defs)}")
            description = _resolve(node, defs).get("description") or node.get("description")
            if description:
                lines += textwrap.wrap(
                    " ".join(str(description).split()),
                    width,
                    initial_indent="      ",
                    subsequent_indent="      ",
                )
    hosted = _hosted(tool)
    if hosted:
        lines += ["", "From the host, not the model (* required):"]
        for key, (field, is_file, many) in hosted.items():
            star = "*" if tool.args_schema.model_fields[field].is_required() else " "
            if is_file:
                more = ", repeat it for each" if many else ""
                lines.append(f" {star}-F {key}=PATH  a file{more}")
            else:
                lines.append(f" {star}-C {key}=VALUE")
    lines += [
        "",
        "--json takes the whole argument object (- reads it from stdin), and a flag",
        "overrides its key. -H 'Name: value' sends a header the host decides, such as",
        "an Idempotency-Key.",
    ]
    return "\n".join(lines)
