# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Draft a Charter pack from a GraphQL schema, one tool per root field.

The GraphQL half of ``charter draft``, which hands it a schema file (``.graphql``),
a saved introspection result or an endpoint. A GraphQL API is one URL that
takes any document, and a tool that let the model write the document would be a
shell, not an integration; so each tool here sends one fixed document, declared
as ``static_body``, and the model fills only its variables. That is how the
Linear and Shopify packs are built, and what this writes:

* ``types/common.py`` — every input object and enum a variable reaches, with the
  schema's descriptions verbatim. Not non-null means ``Optional[...] = None``; a
  default is a ``ServerDefault``, told to the model and never copied onto the field;
  ``@deprecated`` is ``Mode("disabled")``, and a field whose description opens
  ``[Internal]`` or ``[Deprecated]``, as some 900 of Linear's do, is not drafted;
  ``@oneOf`` is a validator.
* ``types/operations.py`` — per root field, a ``<Name>Variables`` model of its
  arguments and a ``<Name>Request`` holding it under ``variables``.
* ``queries.py`` — per root field, the document: the field called with every
  argument as a variable, but a deprecated one, and a selection set.
* ``__init__.py`` — the credential, ``configure()``, the factory (the endpoint,
  GraphQL's ``errors`` array as the ``Envelope``, the casing the arguments use)
  and one tool per root field. A field taking ``after`` and returning a Relay
  connection pages by its cursor.

**The selection set is the one choice the schema does not make**: what a tool
returns. The draft selects the return type's scalar and enum fields; a Relay
connection's ``nodes``, or its ``edges { node }`` where it has no ``nodes``, and
its ``pageInfo``; one level of a mutation payload's objects; a union's
``__typename`` and each member's ``id``. Fields that need an argument are left
out. Narrow or widen each in review: a GraphQL API that charges
by complexity (Linear, Shopify) charges for every field selected.

Not decided here, and listed in the report: kinds of credential and scopes, an
API that answers 200 with a failure inside ``data`` (Linear's ``success: false``,
Shopify's ``userErrors``), and custom scalars, drafted as strings.

As :mod:`charter.draft.openapi` does, it writes into ``./<pack>/`` with relative
imports, or, run as ``scripts/graphql_to_pack.py`` in Charter's repository, into
``src/charter/packs/<pack>/`` as a shipped pack. There
``scripts/compare_pack_to_spec.py`` checks the result against the schema later,
as it does an OpenAPI pack.

Usage::

    charter draft \\
        https://raw.githubusercontent.com/linear/linear/master/packages/sdk/src/schema.graphql \\
        --pack lineardraft --endpoint https://api.linear.app/graphql --only issues,issueCreate
    charter draft https://api.example.com/graphql --pack example
"""

from __future__ import annotations

import argparse
import json
import keyword
import re
import sys
import urllib.parse
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

from charter.draft import graphql_schema as gql
from charter.draft.openapi import (
    HEADER,
    FieldDef,
    ModelDef,
    _header,
    _imports,
    format_output,
    order,
    pascal,
    py_str,
    python_name,
    render_model,
    snake,
    wire_case,
)


def _drafted_by(args: argparse.Namespace) -> str:
    return "scripts/graphql_to_pack.py" if getattr(args, "repo", True) else "charter draft"


SCALARS = {"String": "str", "ID": "str", "Int": "int", "Float": "float", "Boolean": "bool"}

# How many leaf fields a drafted selection takes from one type, and which first.
# Linear's `Issue` has 52 scalars; selected whole, a list of 50 issues is costly
# against a complexity budget, and the review would only cut it back.
MAX_SELECTED = 15
_FIRST = ("id", "name", "title", "identifier", "key", "handle", "slug", "email", "url")
_THEN = ("state", "status", "description", "createdAt", "updatedAt")
_RESERVED = {
    "Annotated",
    "Any",
    "Body",
    "Dict",
    "Field",
    "Gloss",
    "List",
    "Literal",
    "Mode",
    "ServerDefault",
    "Undocumented",
}


def _literal(text: str) -> object:
    """A schema's default as a value: `50`, `true` and `"x"` parse, and an enum
    member such as `OPEN` stays its name."""
    try:
        return json.loads(text)
    except ValueError:
        return text


_RESERVED |= {"Optional", "PackModel", "Union", "WireName"}


class Drafter:
    def __init__(self, schema: gql.Schema, args: argparse.Namespace) -> None:
        self.schema = schema
        self.args = args
        self.models: Dict[str, ModelDef] = {}
        self.one_of: Set[str] = set()
        self.enums: Dict[str, str] = {}
        self.report: Dict[str, List[str]] = {}
        self.tools: List[Dict[str, object]] = []
        self.names: Dict[str, str] = {}
        wires = [
            n for t in schema.types.values() if t.kind == "INPUT_OBJECT" for n in t.input_fields
        ]
        for kind in ("query", "mutation"):
            root = schema.root(kind)
            for f in root.fields.values() if root else []:
                wires += list(f.args)
        self.case = wire_case(wires)
        # The names the schema's inputs and enums take, which a tool's own models
        # never do: Lens names its inputs `<Operation>Request`, and the tool's
        # request model took the input's place, its fields and all.
        self.schema_classes = {
            self.class_name(t.name)
            for t in schema.types.values()
            if t.kind in ("INPUT_OBJECT", "ENUM")
        }

    def note(self, section: str, line: str) -> None:
        entries = self.report.setdefault(section, [])
        if line not in entries:
            entries.append(line)

    def class_name(self, graphql_name: str, suffix: str = "") -> str:
        """A Python class name for a GraphQL type, never one the module imports."""
        base = pascal(graphql_name) + suffix
        return base + "Type" if base in _RESERVED else base

    def tool_class(self, tool: str, suffix: str) -> str:
        """A class name for one of a tool's own models, never a schema type's."""
        name, n = self.class_name(tool, suffix), 1
        while name in self.schema_classes or name in self.models:
            name = self.class_name(tool, f"Tool{n if n > 1 else ''}{suffix}")
            n += 1
        return name

    # ---------- inputs ----------

    def annotation(self, ref: gql.TypeRef, deps: Set[str], where: str) -> str:
        """The Python type for ``ref``, without its own ``Optional``."""
        if ref.non_null and ref.of is not None:
            return self.annotation(ref.of, deps, where)
        if ref.kind == "LIST" and ref.of is not None:
            inner = self.annotation(ref.of, deps, where)
            return f"List[{inner if ref.of.non_null else f'Optional[{inner}]'}]"
        name = ref.named
        if name in SCALARS:
            return SCALARS[name]
        found = self.schema.types.get(name)
        if found is None:
            self.note("Not expressed", f"{where}: names {name}, which the schema does not define")
            return "Any"
        if found.kind == "ENUM":
            alias = self.class_name(name)
            if alias not in self.enums:
                values = ", ".join(json.dumps(v) for v in found.offered_values or found.enum_values)
                self.enums[alias] = f"Literal[{values}]"
            deps.add(alias)
            return alias
        if found.kind == "INPUT_OBJECT":
            cls = self.input_object(found)
            deps.add(cls)
            return cls
        if found.kind == "SCALAR":
            self.note("Custom scalars (drafted as strings; check the format)", name)
            return "Dict[str, Any]" if "json" in name.lower() else "str"
        self.note("Not expressed", f"{where}: an output type {name} in an input position")
        return "Any"

    def published(
        self, values: Iterable[gql.InputValue], where: str, arguments: bool = False
    ) -> List[gql.InputValue]:
        """``values`` less those the schema describes as internal, unless required.

        Of ``arguments``, a deprecated one is left out too: the document names every
        argument it drafts, so a withheld one would still be in what is sent.
        """
        out = []
        for value in values:
            if value.required:
                out.append(value)
            elif gql.unpublished(value.description):
                self.note(
                    "Described as internal or deprecated (not drafted)", f"{where}.{value.name}"
                )
            elif arguments and value.deprecated:
                self.note("Deprecated arguments (not drafted)", f"{where}.{value.name}")
            else:
                out.append(value)
        return out

    def input_value(self, value: gql.InputValue, deps: Set[str], where: str) -> FieldDef:
        name, wire = python_name(value.name, self.case)
        annotation = self.annotation(value.type, deps, f"{where}.{value.name}")
        required = value.required
        markers: List[str] = []
        if wire:
            markers.append(f"WireName({json.dumps(wire)})")
        # `null` and an empty string say there is no default to tell.
        if value.default is not None and _literal(value.default) not in (None, ""):
            markers.append(f"ServerDefault({_literal(value.default)!r})")
        if value.deprecated:
            markers.append('Mode("disabled")')
            required = False
            self.note('Deprecated (withheld with Mode("disabled"))', f"{where}.{value.name}")
        if not required:
            annotation = f"Optional[{annotation}]"
        if not value.description:
            self.note(
                "Undescribed (the model fills these blind; add an Undocumented)",
                f"{where}.{value.name}",
            )
        return FieldDef(
            name, annotation, required, value.description or None, markers=markers, wire=value.name
        )

    def input_object(self, found: gql.TypeDef) -> str:
        name = self.class_name(found.name)
        if name in self.models:
            return name
        model = ModelDef(
            name, found.description or f"``{found.name}`` in the schema.", [], "common"
        )
        self.models[name] = model
        deps: Set[str] = set()
        model.fields = [
            self.input_value(v, deps, found.name)
            for v in self.published(found.input_fields.values(), found.name)
        ]
        model.deps = deps
        if found.one_of:
            self.one_of.add(name)
        return name

    # ---------- documents ----------

    def is_leaf(self, ref: gql.TypeRef) -> bool:
        found = self.schema.types.get(ref.named)
        return ref.named in SCALARS or (found is not None and found.kind in ("SCALAR", "ENUM"))

    def relay_page(self, ref: gql.TypeRef) -> bool:
        """Whether ``ref`` is a Relay page: a cursor to go on from and whether to."""
        return all(self.schema.field_of(ref.named, n) for n in ("hasNextPage", "endCursor"))

    def connection_items(self, usable: Dict[str, gql.OutputField]) -> Optional[str]:
        """A Relay connection's items, selected: its ``nodes`` (Linear's,
        Shopify's), or its ``edges { node }`` where it has no such list (Saleor's,
        Braintree's, 1,242 of Atlassian's). None for another kind of page."""
        if "nodes" in usable:
            return "nodes " + self.selection(usable["nodes"].type, 1, False)
        edges = usable.get("edges")
        node = self.schema.field_of(edges.type.named, "node") if edges is not None else None
        if node is not None:
            return "edges { node " + self.selection(node.type, 1, False) + " }"
        return None

    def page_info(self, ref: gql.TypeRef) -> str:
        """A page's ``pageInfo``, selected: Relay's cursor and whether there is more,
        or, for a page type of its own (Atlassian's analytics counts, where a
        document naming `endCursor` is refused), its own fields."""
        return (
            "{ hasNextPage endCursor }" if self.relay_page(ref) else self.selection(ref, 1, False)
        )

    def selection(self, ref: gql.TypeRef, depth: int, mutation: bool) -> str:
        if self.is_leaf(ref):
            return ""
        found = self.schema.types.get(ref.named)
        if found is None:
            return "{ __typename }"
        if found.kind == "UNION":
            parts = ["__typename"] + [
                f"... on {member} {{ id }}"
                for member in found.possible_types
                if self.schema.field_of(member, "id")
            ]
            return "{ " + " ".join(parts) + " }"
        usable = {
            n: f
            for n, f in found.fields.items()
            if f.offered and not any(a.required for a in f.args.values())
        }
        # A page: what a list returns, its items with the cursor it goes on from.
        page = depth == 0 and "pageInfo" in usable and not self.is_leaf(usable["pageInfo"].type)
        items = self.connection_items(usable) if page else None
        if items is not None:
            return f"{{ {items} pageInfo {self.page_info(usable['pageInfo'].type)} }}"
        leaves = [n for n, f in usable.items() if self.is_leaf(f.type)]
        ranked = sorted(
            leaves,
            key=lambda n: (
                _FIRST.index(n)
                if n in _FIRST
                else len(_FIRST) + (_THEN.index(n) if n in _THEN else len(_THEN)),
            ),
        )
        parts = ranked[:MAX_SELECTED]
        if len(leaves) > MAX_SELECTED:
            self.note(
                f"Selections cut to {MAX_SELECTED} fields (add what the tool should return)",
                f"{found.name}: {len(leaves) - MAX_SELECTED} of {len(leaves)} left out",
            )
        if (mutation or page) and depth == 0:
            # A mutation's payload, and a page whose items are named for what they
            # are (Atlassian's `services`, `rows`, `queryResult`): one level of
            # each object, where a page's items are.
            for n, f in usable.items():
                if n != "pageInfo" and not self.is_leaf(f.type):
                    inner = self.selection(f.type, depth + 1, False)
                    if inner and inner != "{ __typename }":
                        parts.append(f"{n} {inner}")
        if page:
            parts.append(f"pageInfo {self.page_info(usable['pageInfo'].type)}")
        return "{ " + " ".join(parts or ["__typename"]) + " }"

    def operation(self, kind: str, spec: gql.OutputField) -> None:
        tool = snake(spec.name)
        if keyword.iskeyword(tool):
            # Shopify has a root query called `return`.
            tool += "_"
        if tool in self.names:
            tool = f"{tool}_{kind}"
        self.names[tool] = spec.name
        # Named from the tool, which is unique, not the field: Linear has a query
        # and a mutation both called `initiativeUpdate`.
        request = self.tool_class(tool, "Request")
        variables_name = self.tool_class(tool, "Variables")
        args = self.published(spec.args.values(), spec.name, arguments=True)
        deps: Set[str] = set()
        fields = [self.input_value(a, deps, spec.name) for a in args]
        model_fields: List[FieldDef] = []
        if fields:
            self.models[variables_name] = ModelDef(
                variables_name, f"The arguments of ``{spec.name}``.", fields, "operations", deps
            )
            required = any(f.required for f in fields)
            model_fields.append(
                FieldDef(
                    "variables",
                    variables_name if required else f"Optional[{variables_name}]",
                    required,
                    f"The arguments of ``{spec.name}``.",
                    markers=["Body(envelop=True)"],
                )
            )
        doc = spec.description or f"``{spec.name}`` in the schema."
        self.models[request] = ModelDef(
            request, doc, model_fields, "operations", {variables_name} if fields else set()
        )
        signature = ", ".join(
            f"${a.name}: {a.type}" + (f" = {a.default}" if a.default is not None else "")
            for a in args
        )
        call = ", ".join(f"{a.name}: ${a.name}" for a in args)
        selection = self.selection(spec.type, 0, kind == "mutation")
        document = _indent(
            f"{kind} {pascal(spec.name)}{f'({signature})' if signature else ''} "
            f"{{ {spec.name}{f'({call})' if call else ''} {selection} }}"
        )
        returned = self.schema.types.get(spec.type.named)
        paginates = (
            "after" in spec.args
            and returned is not None
            and "pageInfo" in returned.fields
            and self.relay_page(returned.fields["pageInfo"].type)
        )
        if not spec.description:
            self.note("Operations with no description (write one)", spec.name)
        self.tools.append(
            {
                "name": tool,
                "request": request,
                "constant": tool.upper(),
                "document": document,
                "operation": spec.name,
                "description": spec.description or f"Call `{spec.name}`.",
                "label": f"{'Changes' if kind == 'mutation' else 'Reads'} {spec.name}.",
                "paginates": paginates,
            }
        )

    def build(self) -> None:
        only = {n.strip() for n in (self.args.only or "").split(",") if n.strip()}
        for kind in ("query", "mutation"):
            root = self.schema.root(kind)
            for spec in root.fields.values() if root else []:
                if only and spec.name not in only:
                    continue
                if not spec.offered:
                    self.note(
                        "Deprecated or internal operations (not drafted)", f"{kind} {spec.name}"
                    )
                    continue
                self.operation(kind, spec)
        missing = only - set(self.names.values())
        if missing:
            self.note("Review", f"--only names no root field: {', '.join(sorted(missing))}")


# --------------------------------------------------------------------------
# Writing
# --------------------------------------------------------------------------


def _indent(document: str) -> str:
    """A one-line document laid out one field per line, two spaces a level.

    A keyword stays with what follows it (``query Issues``, ``... on Issue``), and an
    argument list with its field.
    """
    joiners = {"query", "mutation", "subscription", "...", "on"}
    lines: List[str] = []
    words: List[str] = []
    depth = 0
    for token in re.findall(r"\{|\}|\([^)]*\)|[^\s{}()]+", document):
        if token == "{":
            lines.append("  " * depth + " ".join(words + ["{"]))
            words, depth = [], depth + 1
        elif token == "}":
            if words:
                lines.append("  " * depth + " ".join(words))
            words, depth = [], depth - 1
            lines.append("  " * depth + "}")
        elif token.startswith("(") and words:
            words[-1] += token
        elif words and words[-1] not in joiners:
            lines.append("  " * depth + " ".join(words))
            words = [token]
        else:
            words.append(token)
    return "\n".join(lines) + "\n"


def _one_of_validator(model: ModelDef) -> str:
    names = ", ".join(json.dumps(f.name) for f in model.fields)
    return (
        '\n    @model_validator(mode="after")\n'
        "    def _exactly_one(self):\n"
        '        """``@oneOf`` in the schema: exactly one field is set."""\n'
        f"        present = [n for n in ({names},) if getattr(self, n) is not None]\n"
        "        if len(present) != 1:\n"
        f'            raise ValueError("{model.name} takes exactly one of its fields, got " '
        '+ (", ".join(present) or "none"))\n'
        "        return self\n"
    )


def _module(drafter: Drafter, module: str, pack: str) -> Tuple[str, Set[str]]:
    models = {n: m for n, m in drafter.models.items() if m.module == module}
    aliases = {}
    if module == "common":
        from charter.draft.openapi import AliasDef

        aliases = {n: AliasDef(n, s, "common") for n, s in drafter.enums.items()}
    sequence = order(models, aliases)
    body = ""
    defined: Set[str] = set()
    forward: List[str] = []
    for name in sequence:
        if name in aliases:
            body += f"\n\n{name} = {aliases[name].source}\n"
        else:
            model = models[name]
            if any(d not in defined and d in models for d in model.deps) or name in model.deps:
                forward.append(name)
            text = render_model(model)
            if name in drafter.one_of:
                text += _one_of_validator(model)
            body += text
        defined.add(name)
    if forward:
        body += "\n\nresolve_forward_refs(" + ", ".join(forward) + ")\n"
    return body, set(sequence)


def _validator_import(imports: str, body: str) -> str:
    """``imports``, with pydantic's ``model_validator`` where ``body`` uses it."""
    if "model_validator" not in body:
        return imports
    return imports.replace(
        "from pydantic import Field", "from pydantic import Field, model_validator"
    )


def write_pack(drafter: Drafter, out: Path, args: argparse.Namespace) -> List[Path]:
    types_dir = out / "types"
    types_dir.mkdir(parents=True, exist_ok=True)
    written: List[Path] = []
    source_line = f"Drafted from {args.source} by {_drafted_by(args)}."

    common_body, common_names = _module(drafter, "common", args.pack)
    common = (
        _header(args)
        + f'"""\nThe input objects and enums the {args.pack} operations take.\n\n{source_line}\n"""\n\n'
    )
    common += _validator_import(_imports(common_body, set()), common_body)
    common += "\n__all__ = [\n" + "".join(f'    "{n}",\n' for n in sorted(common_names)) + "]\n"
    (types_dir / "common.py").write_text(common + common_body)
    written.append(types_dir / "common.py")

    ops_body, ops_names = _module(drafter, "operations", args.pack)
    shared = sorted(n for n in common_names if re.search(rf"\b{re.escape(n)}\b", ops_body))
    ops = (
        _header(args)
        + f'"""\nThe variables of each {args.pack} operation.\n\n{source_line}\n"""\n\n'
    )
    ops += _validator_import(_imports(ops_body, set()), ops_body)
    if shared:
        ops += "\nfrom .common import (\n"
        ops += "".join(f"    {n},\n" for n in shared) + ")\n"
    ops += "\n__all__ = [\n" + "".join(f'    "{n}",\n' for n in sorted(ops_names)) + "]\n"
    (types_dir / "operations.py").write_text(ops + ops_body)
    written.append(types_dir / "operations.py")

    (types_dir / "__init__.py").write_text(
        _header(args) + f'"""The request schemas of the {args.pack} pack."""\n\n'
        "from .common import *\nfrom .operations import *\n"
    )
    written.append(types_dir / "__init__.py")

    queries = _header(args) + (
        f'"""\nThe documents the {args.pack} tools send, one per tool and fixed: the model\n'
        "fills the variables and never the document.\n\n"
        f'{source_line} Review each selection set: it is what the tool returns.\n"""\n\n'
    )
    for tool in drafter.tools:
        queries += f'{tool["constant"]} = """\n{tool["document"]}"""\n\n\n'

    (out / "queries.py").write_text(queries)
    written.append(out / "queries.py")

    (out / "response_handlers.py").write_text(
        _header(args)
        + '"""Strip ``data`` and the operation name from a response, keeping ``pageInfo``."""\n\n'
        "from __future__ import annotations\n\nfrom typing import Any, Callable\n\n\n"
        "def unwrap(operation: str) -> Callable[[Any], Any]:\n"
        "    async def handler(response: Any) -> Any:\n"
        '        if isinstance(response, dict) and isinstance(response.get("data"), dict):\n'
        '            return response["data"].get(operation)\n'
        "        return response\n\n"
        "    return handler\n"
    )
    written.append(out / "response_handlers.py")

    (out / "__init__.py").write_text(render_init(drafter, args))
    written.append(out / "__init__.py")
    return written


def render_init(drafter: Drafter, args: argparse.Namespace) -> str:
    endpoint = args.endpoint or args.source
    parts = urllib.parse.urlsplit(endpoint)
    base = f"{parts.scheme}://{parts.netloc}/"
    path = parts.path.lstrip("/")
    env = args.env_var or f"{args.pack.upper()}_API_KEY"
    repo = getattr(args, "repo", True)
    login = "" if repo else f" On the command line, ``charter login {args.pack}`` stores the key."
    lines = [
        *([HEADER] if repo else []),
        f'"""\nThe {args.pack} pack: {len(drafter.tools)} tools over a GraphQL API.\n\n'
        f"Drafted from {args.source} by {_drafted_by(args)}. Each tool sends one fixed\n"
        "document and the model fills its variables. Review the selection sets in\n"
        "``queries.py``, the descriptions, and whether the API reports failure inside\n"
        "``data`` as well as in ``errors``: then declare it on the ``Envelope``.\n\n"
        f'``configure()`` is optional if ``${env}`` is set.{login}\n"""\n',
        "from __future__ import annotations\n",
        "from typing import Optional\n",
        "from charter.auth import CredentialProvider",
        "from charter.factories import oauth_tool_factory",
        "from charter.packs import DeferredCredentialProvider, configure_key_or_provider",
        "from charter.tool import Tool",
        "from charter.types.envelope import Envelope",
        "from charter.types.pagination import Pagination\n",
        "from . import queries, types",
        "from .response_handlers import unwrap\n",
        f"API_VERSION = None\nSPEC_URL = {json.dumps(args.source)}\n",
        f"BASE_URL = {json.dumps(base)}\nGRAPHQL_PATH = {json.dumps(path)}\n",
        "# GraphQL's own failure: a document the server would not run answers 200 with an",
        "# `errors` array. A failure the API reports inside `data` is the review's to add.",
        'ENVELOPE = Envelope(errors_field="errors")\n',
        "# Relay: the cursor comes back under the connection and goes out in `variables`.",
        "PAGINATION = Pagination(",
        '    cursor_field="pageInfo.endCursor",',
        '    cursor_param="variables.after",',
        '    more_field="pageInfo.hasNextPage",',
        ")\n",
        f'_credentials = DeferredCredentialProvider("{args.pack}", env_var="{env}", module=__name__)\n\n',
        "def configure(",
        "    api_key: Optional[str] = None,",
        "    *,",
        "    credential_provider: Optional[CredentialProvider] = None,",
        ") -> None:",
        '    """Supply an API key, or a provider of one credential per call."""',
        "    configure_key_or_provider(_credentials, api_key, credential_provider)\n\n",
        f"_{args.pack} = oauth_tool_factory(",
        f'    pack="{args.pack}",',
        "    base_url=BASE_URL,",
        f'    provider="{args.pack}",',
        "    credential_provider=_credentials,",
        f'    body_case="{drafter.case}",',
        "    envelope=ENVELOPE,",
        ")\n\n",
        "def _tool(name, schema, document, operation, description, action_label, *, paginates=False):",
        '    """One root field as a tool: the same POST, told apart by its document."""',
        f"    return _{args.pack}(",
        "        name=name,",
        "        args_schema=schema,",
        '        method="POST",',
        "        url_template=GRAPHQL_PATH,",
        "        description=description,",
        "        action_label=action_label,",
        '        static_body={"query": document},',
        "        response_handler=unwrap(operation),",
        "        pagination_override=PAGINATION if paginates else None,",
        "    )\n\n",
    ]
    for tool in drafter.tools:
        lines.append(
            f"{tool['name']} = _tool(\n"
            f"    {json.dumps(tool['name'])},\n"
            f"    types.{tool['request']},\n"
            f"    queries.{tool['constant']},\n"
            f"    {json.dumps(tool['operation'])},\n"
            f"    {py_str(str(tool['description']), indent=4)},\n"
            f"    {json.dumps(tool['label'])},\n"
            + ("    paginates=True,\n" if tool["paginates"] else "")
            + ")\n"
        )
    lines.append(
        "\nTOOLS: list[Tool] = [\n" + "".join(f"    {t['name']},\n" for t in drafter.tools) + "]\n"
    )
    return "\n".join(lines)


def build_parser(*, repo: bool = True, prog: Optional[str] = None) -> argparse.ArgumentParser:
    """The drafter's arguments; ``repo`` as :func:`charter.draft.openapi.build_parser`'s."""
    parser = argparse.ArgumentParser(
        prog=prog,
        description="Draft a Charter pack from a GraphQL schema, one tool per root field.",
    )
    parser.set_defaults(repo=repo)
    parser.add_argument(
        "source",
        help="A schema file (.graphql) or its URL, a saved introspection result (.json), or "
        "the GraphQL endpoint itself, which is sent the introspection query.",
    )
    parser.add_argument("--pack", required=True, help="The pack's name, e.g. linear.")
    parser.add_argument(
        "--endpoint", help="The URL the tools POST to (default: the source, when it is one)."
    )
    parser.add_argument(
        "--out",
        help="Output directory (default "
        + ("src/charter/packs/<pack>" if repo else "./<pack>, a package you import as <pack>")
        + ").",
    )
    parser.add_argument("--env-var", help="Credential variable (default <PACK>_API_KEY).")
    parser.add_argument(
        "--only", help="Root fields to draft, comma-separated (default: every one)."
    )
    parser.add_argument("--force", action="store_true", help="Overwrite an existing pack.")
    parser.add_argument("--no-format", action="store_true", help="Leave the draft unformatted.")
    return parser


def main(argv: Optional[List[str]] = None, *, repo: bool = True, prog: Optional[str] = None) -> int:
    parser = build_parser(repo=repo, prog=prog)
    args = parser.parse_args(argv)
    if not re.match(r"[a-z][a-z0-9]*$", args.pack):
        parser.error("--pack must be lowercase letters and digits, e.g. linear")
    if not args.endpoint and not re.match(r"https?://", args.source):
        parser.error("--endpoint is needed when the schema is a local file")
    if not args.endpoint and args.source.lower().split("?")[0].endswith(
        (".graphql", ".gql", ".json")
    ):
        parser.error("--endpoint is needed when the schema is a file, not the API")
    out = Path(args.out or (f"src/charter/packs/{args.pack}" if repo else args.pack))
    if (out / "__init__.py").exists() and not args.force:
        sys.exit(
            f"{out} already holds a pack. To see what the schema changed, run "
            "scripts/compare_pack_to_spec.py; --force overwrites it."
            if repo
            else f"{out} already holds a pack, and a draft over it would erase its "
            "review. Draft into another --out and compare; --force overwrites it."
        )
    drafter = Drafter(gql.load_schema(args.source), args)
    drafter.build()
    if not drafter.tools:
        withheld = drafter.report.get("Deprecated or internal operations (not drafted)")
        if withheld:
            # Mattermost's Playbooks deprecates every field of its GraphQL API, for REST.
            which = "--only names is" if args.only else "of the schema is"
            sys.exit(
                f"Every root field {which} deprecated or internal ({len(withheld)}): "
                "nothing to draft."
            )
        sys.exit("The schema has no root fields to draft.")
    written = write_pack(drafter, out, args)
    if not args.no_format:
        format_output(written)
    print(f"Wrote {len(drafter.tools)} tools and {len(drafter.models)} models to {out}")
    print(f"Casing: body_case={drafter.case!r}")
    print("\nFor review (the drafter does not decide these):")
    for section, entries in drafter.report.items():
        print(f"\n  {section} ({len(entries)}):")
        for entry in entries[:40]:
            print(f"    - {entry}")
        if len(entries) > 40:
            print(f"    ... and {len(entries) - 40} more")
    print(
        "\n  Always: the selection sets in queries.py, failure inside `data` (an Envelope),"
        + (
            "\n  kinds of credential, then add it to PACK_NAMES and write its tests."
            if repo
            else "\n  kinds of credential. Then call it from here:"
            f"\n  charter login {args.pack}, and charter {args.pack} to list its tools."
        )
    )
    return 0
