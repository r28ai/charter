# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Read a GraphQL schema, and the documents a pack sends against it.

A GraphQL API publishes its schema in one of two forms: the schema definition
language (Linear's ``schema.graphql``, in its SDK) or the answer to an
introspection query (Shopify's explorer endpoint answers one without a store).
Both are read into the same :class:`Schema`. A pack's tools send fixed documents
(``static_body={"query": ...}``), and :func:`parse_document` reads one of those
into the operation it runs: its variables, its root field, the arguments it
passes, and what it selects.

Stdlib only: the lexer and the two parsers follow the GraphQL specification
(October 2021) closely enough for the schemas and documents shipped here, and
refuse what they do not understand rather than guess. Used by
:mod:`charter.draft.graphql` to draft a pack, and by ``scripts/compare_pack_to_spec.py``
in Charter's repository to check one for drift.
"""

from __future__ import annotations

import json
import re
import textwrap
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

# --------------------------------------------------------------------------
# The schema
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class TypeRef:
    """A type as written: a name, inside lists and non-null markers.

    ``kind`` is ``NAMED``, ``LIST`` or ``NON_NULL``, as introspection spells it.
    """

    kind: str
    name: Optional[str] = None
    of: Optional[TypeRef] = None

    @property
    def named(self) -> str:
        """The name at the bottom: ``Issue`` for ``[Issue!]!``."""
        ref: Optional[TypeRef] = self
        while ref is not None and ref.kind != "NAMED":
            ref = ref.of
        assert ref is not None and ref.name is not None
        return ref.name

    @property
    def non_null(self) -> bool:
        return self.kind == "NON_NULL"

    @property
    def nullable(self) -> TypeRef:
        """This type without its outer ``!``."""
        return self.of if self.non_null and self.of is not None else self

    @property
    def is_list(self) -> bool:
        return self.nullable.kind == "LIST"

    def __str__(self) -> str:
        if self.kind == "NON_NULL":
            return f"{self.of}!"
        if self.kind == "LIST":
            return f"[{self.of}]"
        return self.name or "?"


# Linear says what it does not publish in the description, not with a directive:
# "[Internal] The issue description as a Prosemirror document." Some 900 of its
# fields, arguments and values read that way, and a pack cannot rely on them.
_TAG = re.compile(r"\s*\[(internal|deprecated)\]", re.IGNORECASE)


def tag(description: str) -> Optional[str]:
    """``"internal"`` or ``"deprecated"`` where ``description`` opens with one."""
    found = _TAG.match(description)
    return found.group(1).lower() if found else None


def unpublished(description: str) -> bool:
    """Whether ``description`` marks what it describes as internal or deprecated."""
    return tag(description) is not None


@dataclass
class InputValue:
    """An argument, or a field of an input object."""

    name: str
    type: TypeRef
    description: str = ""
    default: Optional[str] = None
    deprecated: bool = False

    @property
    def required(self) -> bool:
        """Non-null and without a default: a caller must send it."""
        return self.type.non_null and self.default is None

    @property
    def offered(self) -> bool:
        """Neither deprecated nor described as internal: part of the public API."""
        return not self.deprecated and not unpublished(self.description)

    @property
    def retiring(self) -> bool:
        """Deprecated, by the directive or in the description's own words."""
        return self.deprecated or tag(self.description) == "deprecated"


@dataclass
class OutputField:
    """A field of an object or an interface."""

    name: str
    type: TypeRef
    description: str = ""
    args: Dict[str, InputValue] = field(default_factory=dict)
    deprecated: bool = False
    deprecation_reason: Optional[str] = None

    @property
    def offered(self) -> bool:
        """Neither deprecated nor described as internal: part of the public API."""
        return not self.deprecated and not unpublished(self.description)


@dataclass
class TypeDef:
    """One named type. ``kind`` as introspection spells it."""

    kind: str
    name: str
    description: str = ""
    fields: Dict[str, OutputField] = field(default_factory=dict)
    input_fields: Dict[str, InputValue] = field(default_factory=dict)
    enum_values: Dict[str, bool] = field(default_factory=dict)  # name -> deprecated
    enum_descriptions: Dict[str, str] = field(default_factory=dict)
    possible_types: List[str] = field(default_factory=list)
    interfaces: List[str] = field(default_factory=list)
    one_of: bool = False

    @property
    def offered_values(self) -> List[str]:
        """The enum's values, less those deprecated or described as internal."""
        return [
            v
            for v, gone in self.enum_values.items()
            if not gone and not unpublished(self.enum_descriptions.get(v, ""))
        ]


@dataclass
class Schema:
    types: Dict[str, TypeDef]
    query: str = "Query"
    mutation: Optional[str] = None
    subscription: Optional[str] = None

    def root(self, operation: str) -> Optional[TypeDef]:
        """The root type an operation of this kind starts from."""
        name = {"query": self.query, "mutation": self.mutation}.get(operation)
        return self.types.get(name) if name else None

    def field_of(self, type_name: str, name: str) -> Optional[OutputField]:
        """A field of an object or interface, including ``__typename``."""
        if name == "__typename":
            return OutputField("__typename", TypeRef("NON_NULL", of=TypeRef("NAMED", "String")))
        found = self.types.get(type_name)
        return found.fields.get(name) if found else None


BUILT_IN_SCALARS = ("String", "Int", "Float", "Boolean", "ID")


# --------------------------------------------------------------------------
# Lexing
# --------------------------------------------------------------------------

_PUNCTUATORS = set("!$&()[]{}:=@|")
_NAME = re.compile(r"[_A-Za-z][_0-9A-Za-z]*")
_NUMBER = re.compile(r"-?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?")


@dataclass
class Token:
    kind: str  # "punct", "name", "number", "string", "spread", "end"
    value: str
    at: int


def _block_string(raw: str) -> str:
    """A block string's value: common indentation and blank edge lines removed."""
    lines = raw.replace('\\"""', '"""').splitlines()
    if not lines:
        return ""
    rest = textwrap.dedent("\n".join(lines[1:])).split("\n") if len(lines) > 1 else []
    lines = [lines[0].strip(), *rest] if lines[0].strip() else rest
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def tokenize(text: str) -> List[Token]:
    """The tokens of ``text``; commas, whitespace and comments are not tokens."""
    tokens: List[Token] = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch in " \t\r\n,﻿":
            i += 1
        elif ch == "#":
            while i < n and text[i] not in "\r\n":
                i += 1
        elif text.startswith("...", i):
            tokens.append(Token("spread", "...", i))
            i += 3
        elif ch in _PUNCTUATORS:
            tokens.append(Token("punct", ch, i))
            i += 1
        elif text.startswith('"""', i):
            end = i + 3
            while True:
                end = text.find('"""', end)
                if end < 0:
                    raise ValueError(f"unterminated block string at {i}")
                if text[end - 1] != "\\":
                    break
                end += 3
            tokens.append(Token("string", _block_string(text[i + 3 : end]), i))
            i = end + 3
        elif ch == '"':
            end = i + 1
            while end < n and text[end] != '"':
                end += 2 if text[end] == "\\" else 1
            if end >= n:
                raise ValueError(f"unterminated string at {i}")
            tokens.append(Token("string", json.loads(text[i : end + 1]), i))
            i = end + 1
        elif ch == "-" or ch.isdigit():
            match = _NUMBER.match(text, i)
            if not match:
                raise ValueError(f"bad number at {i}")
            tokens.append(Token("number", match.group(0), i))
            i = match.end()
        else:
            match = _NAME.match(text, i)
            if not match:
                raise ValueError(f"unexpected {ch!r} at {i}")
            tokens.append(Token("name", match.group(0), i))
            i = match.end()
    tokens.append(Token("end", "", n))
    return tokens


class _Reader:
    """A cursor over tokens, shared by the two parsers."""

    def __init__(self, text: str) -> None:
        self.tokens = tokenize(text)
        self.at = 0

    def peek(self, offset: int = 0) -> Token:
        return self.tokens[min(self.at + offset, len(self.tokens) - 1)]

    def next(self) -> Token:
        token = self.peek()
        self.at += 1
        return token

    def is_(self, value: str, kind: Optional[str] = None) -> bool:
        token = self.peek()
        return token.value == value and (kind is None or token.kind == kind)

    def take(self, value: str) -> bool:
        if self.is_(value) and self.peek().kind in ("punct", "name", "spread"):
            self.at += 1
            return True
        return False

    def expect(self, value: str) -> Token:
        token = self.next()
        if token.value != value:
            raise ValueError(f"expected {value!r} at {token.at}, found {token.value!r}")
        return token

    def name(self) -> str:
        token = self.next()
        if token.kind != "name":
            raise ValueError(f"expected a name at {token.at}, found {token.value!r}")
        return token.value

    def description(self) -> str:
        return self.next().value if self.peek().kind == "string" else ""

    def type_ref(self) -> TypeRef:
        if self.take("["):
            ref = TypeRef("LIST", of=self.type_ref())
            self.expect("]")
        else:
            ref = TypeRef("NAMED", self.name())
        if self.take("!"):
            ref = TypeRef("NON_NULL", of=ref)
        return ref

    def value(self) -> str:
        """A value, as canonical text: defaults are compared, never evaluated."""
        token = self.next()
        if token.value == "$" and token.kind == "punct":
            return "$" + self.name()
        if token.kind == "string":
            return json.dumps(token.value)
        if token.kind in ("number", "name"):
            return token.value
        if token.value == "[":
            items = []
            while not self.take("]"):
                items.append(self.value())
            return "[" + ", ".join(items) + "]"
        if token.value == "{":
            pairs = []
            while not self.take("}"):
                key = self.name()
                self.expect(":")
                pairs.append(f"{key}: {self.value()}")
            return "{" + ", ".join(pairs) + "}"
        raise ValueError(f"unexpected {token.value!r} in a value at {token.at}")

    def arguments(self) -> Dict[str, str]:
        out: Dict[str, str] = {}
        if self.take("("):
            while not self.take(")"):
                key = self.name()
                self.expect(":")
                out[key] = self.value()
        return out

    def directives(self) -> Dict[str, Dict[str, str]]:
        out: Dict[str, Dict[str, str]] = {}
        while self.is_("@", "punct"):
            self.next()
            # Two statements: in `out[self.name()] = self.arguments()` Python reads
            # the arguments first, before the name they belong to.
            name = self.name()
            out[name] = self.arguments()
        return out


# --------------------------------------------------------------------------
# The schema definition language
# --------------------------------------------------------------------------


def _deprecation(directives: Dict[str, Dict[str, str]]) -> Tuple[bool, Optional[str]]:
    if "deprecated" not in directives:
        return False, None
    reason = directives["deprecated"].get("reason")
    return True, json.loads(reason) if reason and reason.startswith('"') else reason


def parse_sdl(text: str) -> Schema:
    """A schema from its definition language. ``extend`` merges into the type."""
    reader = _Reader(text)
    types: Dict[str, TypeDef] = {}
    roots: Dict[str, str] = {}

    def type_def(kind: str, name: str, description: str) -> TypeDef:
        found = types.get(name)
        if found is None:
            found = types[name] = TypeDef(kind, name, description)
        elif description and not found.description:
            found.description = description
        return found

    def input_values(closer: str) -> Dict[str, InputValue]:
        out: Dict[str, InputValue] = {}
        while not reader.take(closer):
            description = reader.description()
            name = reader.name()
            reader.expect(":")
            ref = reader.type_ref()
            default = reader.value() if reader.take("=") else None
            deprecated, _ = _deprecation(reader.directives())
            out[name] = InputValue(name, ref, description, default, deprecated)
        return out

    while reader.peek().kind != "end":
        description = reader.description()
        keyword = reader.name()
        if keyword == "extend":
            keyword = reader.name()
        if keyword == "schema":
            reader.directives()
            reader.expect("{")
            while not reader.take("}"):
                operation = reader.name()
                reader.expect(":")
                roots[operation] = reader.name()
        elif keyword == "scalar":
            name = reader.name()
            type_def("SCALAR", name, description)
            reader.directives()
        elif keyword in ("type", "interface"):
            name = reader.name()
            found = type_def("OBJECT" if keyword == "type" else "INTERFACE", name, description)
            if reader.take("implements"):
                reader.take("&")
                found.interfaces.append(reader.name())
                while reader.take("&"):
                    found.interfaces.append(reader.name())
            reader.directives()
            if reader.take("{"):
                while not reader.take("}"):
                    field_description = reader.description()
                    field_name = reader.name()
                    args = input_values(")") if reader.take("(") else {}
                    reader.expect(":")
                    ref = reader.type_ref()
                    deprecated, reason = _deprecation(reader.directives())
                    found.fields[field_name] = OutputField(
                        field_name, ref, field_description, args, deprecated, reason
                    )
        elif keyword == "union":
            name = reader.name()
            found = type_def("UNION", name, description)
            reader.directives()
            if reader.take("="):
                reader.take("|")
                found.possible_types.append(reader.name())
                while reader.take("|"):
                    found.possible_types.append(reader.name())
        elif keyword == "enum":
            name = reader.name()
            found = type_def("ENUM", name, description)
            reader.directives()
            if reader.take("{"):
                while not reader.take("}"):
                    value_description = reader.description()
                    value = reader.name()
                    deprecated, _ = _deprecation(reader.directives())
                    found.enum_values[value] = deprecated
                    found.enum_descriptions[value] = value_description
        elif keyword == "input":
            name = reader.name()
            found = type_def("INPUT_OBJECT", name, description)
            found.one_of = "oneOf" in reader.directives()
            if reader.take("{"):
                found.input_fields.update(input_values("}"))
        elif keyword == "directive":
            reader.expect("@")
            reader.name()
            if reader.take("("):
                input_values(")")
            reader.take("repeatable")
            reader.expect("on")
            reader.take("|")
            reader.name()
            while reader.take("|"):
                reader.name()
        else:
            raise ValueError(f"unexpected {keyword!r} at {reader.peek(-1).at}")
    for name in BUILT_IN_SCALARS:
        types.setdefault(name, TypeDef("SCALAR", name))
    return Schema(
        types,
        query=roots.get("query", "Query"),
        mutation=roots.get("mutation", "Mutation" if "Mutation" in types else None),
        subscription=roots.get("subscription"),
    )


# --------------------------------------------------------------------------
# Introspection
# --------------------------------------------------------------------------

INTROSPECTION_QUERY = """
query IntrospectionQuery {
  __schema {
    queryType { name }
    mutationType { name }
    subscriptionType { name }
    types { ...FullType }
  }
}
fragment FullType on __Type {
  kind
  name
  description
  fields(includeDeprecated: true) {
    name
    description
    args(includeDeprecated: true) { ...InputValue }
    type { ...TypeRef }
    isDeprecated
    deprecationReason
  }
  inputFields(includeDeprecated: true) { ...InputValue }
  interfaces { ...TypeRef }
  enumValues(includeDeprecated: true) { name description isDeprecated }
  possibleTypes { ...TypeRef }
  isOneOf
}
fragment InputValue on __InputValue {
  name
  description
  type { ...TypeRef }
  defaultValue
  isDeprecated
}
fragment TypeRef on __Type {
  kind name ofType { kind name ofType { kind name ofType { kind name ofType {
    kind name ofType { kind name ofType { kind name ofType { kind name } } } } } } }
}
"""


# The same question for a server older than the fields above, which refuses the
# whole query for one it does not know: without `isOneOf` (2024), as Snapshot,
# Apollo's platform API, Open Targets and gnomAD need, then also without deprecated
# arguments and input fields (2021), as AniList, Sourcegraph and Hasura's need.
# Each leaves out only what the server before it refused, so only what it cannot
# have: asked the oldest form, a server that deprecates arguments omits them.
WITHOUT_ONE_OF_QUERY = INTROSPECTION_QUERY.replace("  isOneOf\n", "")
OLDER_INTROSPECTION_QUERY = (
    WITHOUT_ONE_OF_QUERY.replace("args(includeDeprecated: true)", "args")
    .replace("inputFields(includeDeprecated: true)", "inputFields")
    .replace("  defaultValue\n  isDeprecated\n", "  defaultValue\n")
)


def introspect(
    endpoint: str, headers: Optional[Dict[str, str]] = None, timeout: int = 900
) -> Dict[str, Any]:
    """What ``endpoint`` answers the introspection query, asked again in each older
    form while it refuses."""
    refused: Any = None
    for query in (INTROSPECTION_QUERY, WITHOUT_ONE_OF_QUERY, OLDER_INTROSPECTION_QUERY):
        request = urllib.request.Request(
            endpoint,
            data=json.dumps({"query": query}).encode(),
            headers={
                "User-Agent": "charter-draft",
                "Content-Type": "application/json",
                **(headers or {}),
            },
        )
        try:
            # Shopify's explorer endpoint takes minutes to answer: the timeout is per read.
            with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
                text = response.read()
        except urllib.error.HTTPError as exc:
            # A GraphQL server may say why with a 400 (Coursera's, Apollo's).
            text = exc.read()
            if not text.strip().startswith(b"{"):
                raise
        try:
            answer = json.loads(text)
        except json.JSONDecodeError:
            # Hashnode's answers a page of HTML: no GraphQL server there to ask.
            raise ValueError(f"{endpoint} answered with no JSON: {text[:80]!r}") from None
        if isinstance(answer, dict) and (answer.get("data") or {}).get("__schema"):
            return answer
        refused = refused or (answer.get("errors") if isinstance(answer, dict) else answer)
    raise ValueError(f"introspection refused: {refused}")


def _ref(node: Dict[str, Any]) -> TypeRef:
    kind = node["kind"]
    if kind == "NON_NULL":
        return TypeRef("NON_NULL", of=_ref(node["ofType"]))
    if kind == "LIST":
        return TypeRef("LIST", of=_ref(node["ofType"]))
    return TypeRef("NAMED", node["name"])


def _input_value(node: Dict[str, Any]) -> InputValue:
    return InputValue(
        node["name"],
        _ref(node["type"]),
        node.get("description") or "",
        node.get("defaultValue"),
        bool(node.get("isDeprecated")),
    )


def from_introspection(document: Dict[str, Any]) -> Schema:
    """A schema from an introspection result, with or without its ``data``."""
    root = document.get("data", document).get("__schema")
    if not isinstance(root, dict):
        raise ValueError("not an introspection result: no __schema")
    types: Dict[str, TypeDef] = {}
    for node in root["types"]:
        found = TypeDef(node["kind"], node["name"], node.get("description") or "")
        for f in node.get("fields") or []:
            found.fields[f["name"]] = OutputField(
                f["name"],
                _ref(f["type"]),
                f.get("description") or "",
                {a["name"]: _input_value(a) for a in f.get("args") or []},
                bool(f.get("isDeprecated")),
                f.get("deprecationReason"),
            )
        for value in node.get("inputFields") or []:
            found.input_fields[value["name"]] = _input_value(value)
        for value in node.get("enumValues") or []:
            found.enum_values[value["name"]] = bool(value.get("isDeprecated"))
            found.enum_descriptions[value["name"]] = value.get("description") or ""
        found.possible_types = [t["name"] for t in node.get("possibleTypes") or []]
        found.interfaces = [t["name"] for t in node.get("interfaces") or []]
        found.one_of = bool(node.get("isOneOf"))
        types[found.name] = found
    return Schema(
        types,
        query=(root.get("queryType") or {}).get("name") or "Query",
        mutation=(root.get("mutationType") or {}).get("name"),
        subscription=(root.get("subscriptionType") or {}).get("name"),
    )


def is_graphql_source(source: str) -> bool:
    """A schema file (``.graphql``), or an endpoint named for GraphQL that is not a
    spec file: Shopify's ``.../admin-graphql-direct-proxy/2026-07``, but not a REST
    spec kept under ``/graphql-api/openapi.json``."""
    import urllib.parse

    path = urllib.parse.urlsplit(source).path.lower()
    if path.endswith((".graphql", ".gql", ".graphqls")):
        return True
    local = Path(source).expanduser()
    if not re.match(r"https?://", source) and path.endswith(".json") and local.is_file():
        # A saved introspection result, which reads like any JSON document by name.
        with local.open(encoding="utf-8") as handle:
            return '"__schema"' in handle.read(4096)
    is_document = re.search(r"\.(json|ya?ml)$", path) is not None
    return not is_document and any("graphql" in segment for segment in path.split("/"))


def load_schema(source: str, timeout: int = 900) -> Schema:
    """The schema at ``source``: a local ``.graphql`` or ``.json`` file, a schema
    file's URL, or an endpoint, which is sent the introspection query."""
    if not re.match(r"https?://", source):
        text = Path(source).expanduser().read_text(encoding="utf-8")
        if source.endswith(".json"):
            return from_introspection(json.loads(text))
        return parse_sdl(text)
    headers = {"User-Agent": "charter-draft", "Content-Type": "application/json"}
    lowered = source.lower().split("?")[0]
    if lowered.endswith((".graphql", ".gql", ".graphqls", ".json")):
        request = urllib.request.Request(source, headers=headers)
        with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
            text = response.read().decode("utf-8")
        return (
            from_introspection(json.loads(text)) if lowered.endswith(".json") else parse_sdl(text)
        )
    return from_introspection(introspect(source, timeout=timeout))


# --------------------------------------------------------------------------
# A pack's documents
# --------------------------------------------------------------------------


@dataclass
class Selection:
    """One field a document selects, or a fragment it spreads.

    A field has a ``name``; an inline fragment has ``on`` (or neither, for one with
    no type condition) and a named spread has ``spread``.
    """

    name: Optional[str] = None
    alias: Optional[str] = None
    args: Dict[str, str] = field(default_factory=dict)
    children: List[Selection] = field(default_factory=list)
    on: Optional[str] = None
    spread: Optional[str] = None


@dataclass
class Operation:
    kind: str  # "query", "mutation" or "subscription"
    name: Optional[str]
    variables: Dict[str, Tuple[TypeRef, Optional[str]]]
    selections: List[Selection]
    fragments: Dict[str, Tuple[str, List[Selection]]] = field(default_factory=dict)


def _selection_set(reader: _Reader) -> List[Selection]:
    out: List[Selection] = []
    reader.expect("{")
    while not reader.take("}"):
        if reader.peek().kind == "spread":
            reader.next()
            if reader.is_("on", "name"):
                reader.next()
                on = reader.name()
                reader.directives()
                out.append(Selection(on=on, children=_selection_set(reader)))
            elif reader.is_("{") or reader.is_("@"):
                reader.directives()
                out.append(Selection(children=_selection_set(reader)))
            else:
                spread = reader.name()
                reader.directives()
                out.append(Selection(spread=spread))
            continue
        name = reader.name()
        alias = None
        if reader.take(":"):
            alias, name = name, reader.name()
        args = reader.arguments()
        reader.directives()
        children = _selection_set(reader) if reader.is_("{") else []
        out.append(Selection(name=name, alias=alias, args=args, children=children))
    return out


def parse_document(text: str) -> Operation:
    """The one operation a document runs, with the fragments it defines."""
    reader = _Reader(text)
    operations: List[Operation] = []
    fragments: Dict[str, Tuple[str, List[Selection]]] = {}
    while reader.peek().kind != "end":
        if reader.is_("{"):
            operations.append(Operation("query", None, {}, _selection_set(reader)))
            continue
        keyword = reader.name()
        if keyword == "fragment":
            name = reader.name()
            reader.expect("on")
            on = reader.name()
            reader.directives()
            fragments[name] = (on, _selection_set(reader))
            continue
        if keyword not in ("query", "mutation", "subscription"):
            raise ValueError(f"unexpected {keyword!r} in a document")
        name = reader.name() if reader.peek().kind == "name" else None
        variables: Dict[str, Tuple[TypeRef, Optional[str]]] = {}
        if reader.take("("):
            while not reader.take(")"):
                reader.expect("$")
                var = reader.name()
                reader.expect(":")
                ref = reader.type_ref()
                default = reader.value() if reader.take("=") else None
                reader.directives()
                variables[var] = (ref, default)
        reader.directives()
        operations.append(Operation(keyword, name, variables, _selection_set(reader)))
    if len(operations) != 1:
        raise ValueError(f"a tool's document runs one operation, found {len(operations)}")
    operations[0].fragments = fragments
    return operations[0]


def selected(
    selections: List[Selection], fragments: Dict[str, Tuple[str, List[Selection]]]
) -> Iterator[Tuple[Optional[str], Selection]]:
    """Each field selected, with the type condition it sits under (None for the
    enclosing type), named fragments inlined."""
    for item in selections:
        if item.spread is not None:
            on, children = fragments.get(item.spread, (None, []))
            for _, inner in selected(children, fragments):
                yield on, inner
        elif item.name is None:
            for _, inner in selected(item.children, fragments):
                yield item.on, inner
        else:
            yield None, item
