#!/usr/bin/env python
"""Draft a Charter pack from an OpenAPI document, word for word.

Most of declaring a pack is transcription: every parameter, every body field,
every enum member and every description, copied out of the provider's spec into
``Annotated`` fields. Done by a model it is slow, expensive, and lossy in the
one way that matters — a dropped enum member is a 400 nobody can reproduce. A
spec is already a complete machine-readable list of those facts, so this reads
it and writes them out mechanically, and the reviewer's time goes on what a
spec cannot say.

What it writes, under ``src/charter/packs/<pack>/`` by default:

* ``types/common.py`` — every model a request reaches: the component schemas,
  the inline objects (deduplicated by shape, so an object the spec repeats
  inline is one class), discriminated unions, and the enums worth a name.
* ``types/<tag>.py`` — one ``<Tool>Request`` per operation, grouped by the
  operation's first tag. Parameters and body properties are flattened onto it,
  each marked ``Path``/``Query``/``Header``/``Body``.
* ``__init__.py`` — the credential, ``configure()``, the factory and one tool
  per operation, built from the servers, the security scheme, the casing the
  spec uses and the pagination you name on the command line.

What it decides mechanically, and why each rule is the skill's rule:

* Descriptions are the spec's, verbatim. Nothing of the script's own is mixed
  in: a documented server default is a ``ServerDefault``, which Charter renders
  for the model, and a parameter the spec leaves undescribed is listed for the
  review to give an ``Undocumented``.
* Not required means ``Optional[...] = None``. A documented ``default`` is
  never copied onto the field, because a default on the schema goes out on
  every call.
* ``enum``/``const`` become ``Literal`` with every member. Constraints become
  ``ge``/``le``/``min_length``/``max_length``/``pattern``.
* ``readOnly`` is ``Mode("response_only")``; ``deprecated`` is
  ``Mode("disabled")``; ``format: byte`` is ``Format("base64")``.
* A wire name the casing convention cannot produce gets ``WireName``.
* A parameter and a body field of one name are one value or two, by
  ``--same-value``: one for a Google discovery document, which binds path
  variables to the request's fields, and two for any other spec unless named. One
  value is one field sent to both places, ``Path(), Body()``; see
  :meth:`Generator.same_value`.
* Inputs the model would see under one name (GitHub's variable update takes
  ``name`` in the path and a new ``name`` in the body) are all offered: the path
  keeps the name, then the query, a header, the body, and each other becomes
  ``<location>_<name>`` with ``WireName(..., wire_only=True)`` and a ``Gloss``
  saying which is which. See :meth:`Generator.apart`.
* A list is spelled as the spec's ``style`` says, once for the pack: an
  exploded ``form``, OpenAPI's default, is the repeated key; ``deepObject`` is
  ``array_format="bracket"`` (Stripe's ``expand[0]=a``); and an unexploded
  ``form``, ``spaceDelimited`` or ``pipeDelimited`` is ``"comma"`` (Graph's
  ``$select=id,subject``), ``"space"`` or ``"pipe"``. ``--array-format``
  overrides it; a spelling Charter cannot send is reported.
* A ``multipart/form-data`` body is ``body_format="multipart"``, and a
  ``format: binary`` field is an ``Upload`` marked ``FromContext()``: a model
  cannot hold a file, so the host passes it per call.
* A parameter named like a credential (an ``Authorization`` or ``token``
  header, an ``access_token`` or ``api_key`` query) is dropped, and what the spec
  declares on every operation is reported for ``--drop-param``: a third party's
  OpenAPI conversion of a Google API puts ``alt``, ``fields`` and ``key`` on every
  one. Google's own discovery document needs no flag: it lists those apart.
* The credential is never a tool argument. A spec that declares its API key as a
  header parameter of every operation, rather than as a security scheme
  (ElevenLabs' ``xi-api-key``), names it with ``--token-header`` and the
  parameter is dropped.

What it does not decide, and lists in the report it prints for the reviewer:
kinds of credential and scopes beyond what the spec's ``security`` names, an
``Envelope`` for an API that answers 200 on failure, cross-field rules written in
prose, fields whose description says to send ``null`` (Charter omits unset
fields and never sends ``null``), undescribed parameters the model would fill
blind, and anything the script could not express. The report is the review
checklist; the skill's steps are the rest of it.

The output is a draft, and the review edits it directly: from then on the pack
is maintained like any other, and the script refuses to write over it. To see what
the vendor has changed since, ``scripts/compare_pack_to_spec.py <pack>`` compares
the pack with the spec of the version it declares (``API_VERSION`` and
``SPEC_URL``, which the draft sets).

The source is the spec itself, a path or a URL. Finding it is a coding agent's
work, with ``skills/declaring-charter-tools/FINDING-THE-SOURCE.md``; so is building
the pack from the prose when the vendor publishes none.

Supports OpenAPI 3.0 and 3.1, and Swagger 2.0 and Google discovery documents by
converting them to the 3.0 shape first (see :func:`discovery_to_openapi3` for
what a discovery document's conversion decides). Local ``$ref`` only. The output is formatted with ``ruff`` when it is
installed.

Usage::

    uv run python scripts/openapi_to_pack.py https://public-api.luma.com/openapi.json \\
        --pack luma --cursor-param pagination_cursor --cursor-field next_cursor \\
        --more-field has_more \\
        --reference-url 'https://docs.luma.com/reference/{method}_{slug}'

    uv run python scripts/openapi_to_pack.py \\
        'https://gmail.googleapis.com/$discovery/rest?version=v1' --pack gmail
"""

from __future__ import annotations

import argparse
import copy
import functools
import json
import keyword
import os
import re
import sys
import textwrap
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Annotated, Any, Callable, Dict, Iterable, List, Optional, Set, Tuple

from pydantic import BaseModel
from pydantic.alias_generators import to_camel as _model_camel
from pydantic.alias_generators import to_snake as _model_snake

METHODS = ("get", "post", "put", "patch", "delete")
_SKIPPED_METHODS = ("head", "options", "trace")

# Names a model already answers to, its class's and its metaclass's: a field by
# one of these shadows it, and Infisical's `register` (ABCMeta's) became the
# field's default, a bound method. `model_` names are refused below as a prefix.
_BASEMODEL_NAMES = {
    name
    for name in [*dir(BaseModel), *dir(type(BaseModel))]
    if not name.startswith(("_", "model_"))
} | {"fields"}
# The names a drafted types module may import (`_imports`), and so the names no
# model of the spec's may take: one would shadow the import. A spec model by one of
# them is renamed (`Upload` drafts as `UploadModel`, its docstring keeping the
# spec's name). One list for both, since a name imported and not reserved is the
# bug: Vimeo's and GitLab's specs each name a model `Upload`, which took the place
# of Charter's file type while the reserved names, a list kept by hand, lacked it.
_TYPING_NAMES = ("Annotated", "Any", "Dict", "List", "Literal", "Optional", "Union")
_MARKER_NAMES = (
    "Body",
    "ConflictsWith",
    "Format",
    "FromContext",
    "Gloss",
    "Header",
    "Mode",
    "Path",
    "Query",
    "ServerDefault",
    "Undocumented",
    "WireName",
)
# Pydantic's `Field`, the base every model takes, and Charter's file type.
_OTHER_IMPORTS = ("Field", "PackModel", "Upload")
# And the keywords a class name can look like, which no class can take: a model
# named `False` drafted `class False(PackModel)`.
_CLASS_KEYWORDS = {word for word in keyword.kwlist if word[:1].isupper()}
_RESERVED_CLASS_NAMES = {*_TYPING_NAMES, *_MARKER_NAMES, *_OTHER_IMPORTS, *_CLASS_KEYWORDS}

_NULL_HINT = re.compile(r"\bnull\b|\bnil\b", re.I)
# A sentence that says only that the field is the server's: "Output only.",
# "[Output Only]", "Read-only.", "This field is read-only." Not "whether to set the
# branch as read-only" (a field you write), nor "read-only except on create".
_OUTPUT_ONLY = re.compile(
    r"(?:^|[.!?]\s+)(?:\[\s*)?(?:this (?:field|property|value) is )?"
    r"(?:output|read)[ -]only(?:\s*\]|\.)",
    re.I,
)
_READ_ONLY = re.compile(r"\bread[ -]only\b|\boutput[ -]only\b", re.I)


# --------------------------------------------------------------------------
# Loading and normalising
# --------------------------------------------------------------------------


def _fetch_text(url: str, timeout: int = 60) -> str:
    # urllib's own User-Agent is refused by some documentation hosts (ElevenLabs'
    # answers 403), so the request names the script instead.
    request = urllib.request.Request(url, headers={"User-Agent": "openapi_to_pack"})
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
        return response.read().decode("utf-8")


@functools.lru_cache(maxsize=512)
def _fetch_shared(url: str, attempts: int = 3) -> str:
    """A file a spec refers to, read once per process: a draft and its comparison
    read the same files, and Directus's spec names 139 of them. Three tries, as
    the drift check's own fetch makes: of 139, one timing out is a matter of
    time, and a file that is not there (a 404) is not tried again."""
    for attempt in range(attempts):
        try:
            return _fetch_text(url)
        except urllib.error.HTTPError as exc:
            if (exc.code < 500 and exc.code != 429) or attempt == attempts - 1:
                raise
        except OSError:
            if attempt == attempts - 1:
                raise
        time.sleep(2 * (attempt + 1))
    raise AssertionError("unreachable")


def load_spec(source: str) -> Dict[str, Any]:
    if re.match(r"https?://", source):
        text = _fetch_text(source)
    else:
        text = Path(source).read_text(encoding="utf-8")
    return parse_spec(text)


# --------------------------------------------------------------------------
# References to other files
# --------------------------------------------------------------------------

# Where a reference sits says what it names: a schema, parameter, response or
# request body is brought into the spec's own components, under its own name, and
# anything else (a path item, a header) is put where the reference was.
_SECTIONS = {
    "openapi": {
        "schema": ("components", "schemas"),
        "parameter": ("components", "parameters"),
        "response": ("components", "responses"),
        "requestBody": ("components", "requestBodies"),
    },
    "swagger": {
        "schema": ("definitions",),
        "parameter": ("parameters",),
        "response": ("responses",),
    },
}
_SCHEMA_KEYS = {"schema", "items", "additionalProperties", "not", "contains", "propertyNames"}
_SCHEMA_PARENTS = {"properties", "patternProperties", "allOf", "oneOf", "anyOf", "prefixItems"}
_SCHEMA_PARENTS |= {"definitions", "$defs", "dependentSchemas"}


def bundle(spec: Any, base: str) -> Any:
    """``spec`` with every reference it makes to another file brought into it.

    A spec may be published as the files a bundler reads: Splitwise's `paths` is a
    reference to `./paths/index.yaml`, Directus keeps each path in a file of its
    own, Grist its SCIM paths, Snowflake its parameters in a `common.yaml`, and
    Strava its models in one file per resource. Each file is read relative to the
    one that names it, ``base`` being where ``spec`` itself was published. A path
    item a reference names inside the spec is put in its place too: the generator
    reads a path's operations, and a reference there hid them.

    References inside an example or an `x-` extension are left alone: Cohere's
    name TypeScript snippets, Square's sit in examples, and none of them is read.
    A Google discovery document's `$ref` names a schema, not a file.
    """
    if not isinstance(spec, dict) or spec.get("kind") == "discovery#restDescription":
        return spec
    if not re.match(r"https?://", base):
        base = str(Path(base).expanduser().resolve())
    return _Bundler(spec, base).run()


class _Missing(Exception):
    """A file, or a place in one, that a reference names and that is not there."""


# What a reference to a path item that is not there becomes: no path at all.
_DROP = object()


class _Bundler:
    def __init__(self, root: Dict[str, Any], base: str) -> None:
        self.root, self.base = root, base
        flavour = "swagger" if str(root.get("swagger", "")).startswith("2") else "openapi"
        self.sections = _SECTIONS[flavour]
        self.docs: Dict[str, Any] = {base: root}
        self.anchors: Dict[str, Dict[str, str]] = {}
        # Each target brought in, by (file, pointer): the local reference it became.
        self.brought: Dict[Tuple[str, str], str] = {}
        self.inlining: Set[Tuple[str, str]] = set()
        # References to what is not there, each left as written, for the review.
        self.missing: List[str] = []
        # Where each schema brought in came from, as the published spec names it.
        self.origins: Dict[str, str] = {}

    def run(self) -> Dict[str, Any]:
        paths = self.root.get("paths")
        if isinstance(paths, dict) and isinstance(paths.get("$ref"), str):
            self.root["paths"] = self.reference(paths, self.base, ("paths",))
        self.walk(self.root, self.base, ())
        if self.missing:
            notes = dict(self.root.get("x-draft-notes") or {})
            section = "References to what is not there (left as written: Any, or not drafted)"
            notes[section] = self.missing
            self.root["x-draft-notes"] = notes
        if self.origins:
            # For a declaration the draft keeps whole: its references then name what
            # the published spec names, not a schema only the bundled copy has.
            self.root["x-bundled-from"] = self.origins
        return self.root

    def left(self, ref: str, location: str, why: _Missing) -> None:
        self.missing.append(f"{ref}, in {location}: {why}")

    def walk(self, node: Any, location: str, path: Tuple[Any, ...]) -> None:
        named = bool(path) and path[-1] in ("properties", "patternProperties")
        # A map of schemas by name, where `discriminator` would be a schema's name.
        schemas = path[-2:] == ("components", "schemas") or (
            path[-1:] in (("definitions",), ("$defs",)) and path[-2:-1] != ("properties",)
        )
        if (
            not named
            and not schemas
            and isinstance(node, dict)
            and isinstance(node.get("discriminator"), dict)
        ):
            self.mapping(node["discriminator"], location, path)
        items = list(node.items()) if isinstance(node, dict) else list(enumerate(node))
        for key, child in items:
            if (
                not named
                and isinstance(key, str)
                and (key.startswith("x-") or key in ("example", "examples"))
            ):
                continue
            here = (*path, key)
            if isinstance(child, dict) and isinstance(child.get("$ref"), str):
                replaced = self.reference(child, location, here)
                if replaced is _DROP:
                    del node[key]
                    continue
                if replaced is not child:
                    node[key] = replaced
                    continue
            if isinstance(child, (dict, list)):
                self.walk(child, location, here)

    def reference(self, node: Dict[str, Any], location: str, path: Tuple[Any, ...]) -> Any:
        ref = node["$ref"]
        file, _, fragment = ref.partition("#")
        path_item = path == ("paths",) or (len(path) == 2 and path[0] == "paths")
        if not file and location == self.base and not path_item:
            return node
        where = self.locate(location, file) if file else location
        try:
            if path and path[-1] in ("description", "summary") and file:
                # A text kept in a file of its own: Dropbox Sign's tag descriptions
                # are `$ref: ./markdown/en/tags/oauth-tag-description.md`, which
                # Redocly reads as the text itself.
                return self.text(where, ref, location)
            pointer, target = self.target(where, urllib.parse.unquote(fragment), ref, location)
        except _Missing as why:
            if path == ("paths",):
                sys.exit(
                    f"The spec's paths are in {where}, which {location} names: {why}. If "
                    "the spec is a saved copy, --base says where it was published, which "
                    "its references resolve from."
                )
            self.left(ref, location, why)
            if path and path[-1] in ("description", "summary"):
                return ""
            # A path item not there is no path; anything else stays the reference
            # it was, which the draft types as Any and names for the review.
            return _DROP if path_item else node
        siblings = {k: v for k, v in node.items() if k != "$ref"}
        kind = _position(path)
        section = self.sections.get(kind) if kind else None
        if section is not None:
            local = self.bring(section, where, pointer, target, path)
            if path == (*section, path[-1]) and local == _local_ref((*section, path[-1])):
                # A component that was only a reference: it is now the target itself.
                return self.root_at(section)[path[-1]]
            out = {"$ref": local, **siblings}
            self.walk(out, location, path)
            return out
        key = (where, pointer)
        if key in self.inlining:
            sys.exit(f"{ref}, in {location}, refers back to itself through other files.")
        self.inlining.add(key)
        try:
            copy_ = copy.deepcopy(target)
            if isinstance(copy_, dict) and isinstance(copy_.get("$ref"), str):
                copy_ = self.reference(copy_, where, path)
            elif isinstance(copy_, (dict, list)):
                self.walk(copy_, where, path)
        finally:
            self.inlining.discard(key)
        if siblings and isinstance(copy_, dict):
            self.walk(siblings, location, path)
            copy_ = {**copy_, **siblings}
        return copy_

    def mapping(self, discriminator: Dict[str, Any], location: str, path: Tuple[Any, ...]) -> None:
        """A discriminator's ``mapping`` values, each a schema they name brought in.

        A value is a reference (`./cat.yaml`, `#/components/schemas/Cat`) or a bare
        schema name, which names a schema of the file it is in. Either, naming a
        schema outside the spec itself, is brought in as a ``$ref`` would be.
        """
        mapping = discriminator.get("mapping")
        if not isinstance(mapping, dict):
            return
        section = self.sections["schema"]
        for value, target in list(mapping.items()):
            if not isinstance(target, str):
                continue
            if "#" in target or "/" in target or target.endswith((".json", ".yaml", ".yml")):
                file, _, fragment = target.partition("#")
            elif target in self.defined(section):
                # A bare name: OpenAPI recommends reading it in the entry document's
                # components, where it stays as written.
                continue
            else:
                # Not there: a schema of the file the mapping is in.
                file, fragment = "", "/" + "/".join(map(_pointer_escape, (*section, target)))
            if not file and location == self.base:
                continue
            where = self.locate(location, file) if file else location
            try:
                pointer, found = self.target(
                    where, urllib.parse.unquote(fragment), target, location
                )
            except _Missing as why:
                # Linode's bundled spec keeps its source tree's mapping
                # (`../schemas/payment-method-credit-card.yaml`) beside members
                # inlined: the value is not used, and named for the review.
                self.left(target, location, why)
                continue
            mapping[value] = self.bring(section, where, pointer, found, (*path, "discriminator"))

    def bring(
        self,
        section: Tuple[str, ...],
        where: str,
        pointer: str,
        target: Any,
        path: Tuple[Any, ...],
    ) -> str:
        """The local reference ``target`` is reachable by, in ``section``."""
        key = (where, pointer)
        if key in self.brought:
            return self.brought[key]
        if where == self.base:
            # Another file naming one of the entry document's own schemas.
            return "#" + pointer
        container = self.root_at(section)
        here = container.get(path[-1]) if path == (*section, path[-1]) else None
        if isinstance(here, dict) and "$ref" in here:
            # A component defined as a reference to another file takes the
            # target's place under its own name.
            name = str(path[-1])
        else:
            stem = pointer.rstrip("/").rsplit("/", 1)[-1] if pointer.strip("/") else ""
            stem = stem.replace("~1", "/").replace("~0", "~") or _file_stem(where)
            name, n = stem, 2
            while name in container:
                name, n = f"{stem}_{n}", n + 1
        local = _local_ref((*section, name))
        self.brought[key] = local
        self.origins[local] = self.published(where) + (f"#{pointer}" if pointer else "")
        copy_ = copy.deepcopy(target)
        container[name] = copy_
        if isinstance(copy_, dict) and isinstance(copy_.get("$ref"), str):
            container[name] = self.reference(copy_, where, (*section, name))
        elif isinstance(copy_, (dict, list)):
            self.walk(copy_, where, (*section, name))
        return local

    def published(self, where: str) -> str:
        """``where`` as the entry document would refer to it: relative to it when
        beside it or below, else in full."""
        if re.match(r"https?://", self.base):
            folder = self.base.rsplit("/", 1)[0] + "/"
        else:
            folder = str(Path(self.base).parent) + os.sep
        return where[len(folder) :] if where.startswith(folder) else where

    def defined(self, section: Tuple[str, ...]) -> Dict[str, Any]:
        """What the spec itself defines in ``section``, without adding it."""
        node: Any = self.root
        for part in section:
            node = node.get(part) if isinstance(node, dict) else None
        return node if isinstance(node, dict) else {}

    def root_at(self, section: Tuple[str, ...]) -> Dict[str, Any]:
        node = self.root
        for part in section:
            node = node.setdefault(part, {})
        return node

    def locate(self, location: str, file: str) -> str:
        if re.match(r"https?://", file):
            return file
        if re.match(r"https?://", location):
            return urllib.parse.urljoin(location, file)
        return str((Path(location).parent / file).resolve())

    def read(self, where: str, ref: str, location: str) -> str:
        """The text at ``where``. A file that is not there is the spec's to say
        (`_Missing`); one that did not come, a timeout or a 5xx after three tries,
        is the run's, and stops it: nothing it says about the spec would hold."""
        try:
            if re.match(r"https?://", where):
                return _fetch_shared(where)
            return Path(where).read_text(encoding="utf-8")
        except urllib.error.HTTPError as exc:
            if exc.code in (404, 410):
                raise _Missing(f"{where} is not there ({exc.code})") from exc
            failure: Exception = exc
        except (FileNotFoundError, IsADirectoryError) as exc:
            raise _Missing(f"{where} is not there") from exc
        except Exception as exc:  # a timeout, a reset connection
            failure = exc
        sys.exit(
            f"Could not read {where}, which {location} refers to as {ref!r} "
            f"({type(failure).__name__}: {failure}). If the spec is a saved copy, "
            "--base says where it was published, which its references resolve from."
        )

    def text(self, where: str, ref: str, location: str) -> str:
        return self.read(where, ref, location)

    def load(self, where: str, ref: str, location: str) -> Any:
        if where not in self.docs:
            text = self.read(where, ref, location)
            try:
                self.docs[where] = parse_spec(text)
            except Exception as exc:  # a file that is not JSON or YAML
                raise _Missing(f"{where} is not JSON or YAML ({type(exc).__name__})") from exc
        return self.docs[where]

    def target(self, where: str, fragment: str, ref: str, location: str) -> Tuple[str, Any]:
        doc = self.load(where, ref, location)
        pointer = fragment
        if fragment and not fragment.startswith("/"):
            # A named anchor (`$anchor`, or an `$id` that is a fragment), as
            # Square's `common.json#squareup.common.String`.
            pointer = self.anchor(where, doc).get(fragment, "")
            if not pointer:
                raise _Missing(f"{where} defines no anchor {fragment!r}")
        node = doc
        try:
            for part in [p for p in pointer.split("/")[1:]]:
                part = part.replace("~1", "/").replace("~0", "~")
                node = node[int(part)] if isinstance(node, list) else node[part]
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            raise _Missing(f"{where} has nothing at #{pointer}") from exc
        return pointer, node

    def anchor(self, where: str, doc: Any) -> Dict[str, str]:
        if where not in self.anchors:
            found: Dict[str, str] = {}

            def visit(node: Any, pointer: str) -> None:
                if isinstance(node, dict):
                    for key in ("$anchor", "$id", "id"):
                        value = node.get(key)
                        if isinstance(value, str) and (key == "$anchor" or value.startswith("#")):
                            found.setdefault(value.lstrip("#"), pointer)
                    for key, child in node.items():
                        escaped = str(key).replace("~", "~0").replace("/", "~1")
                        visit(child, f"{pointer}/{escaped}")
                elif isinstance(node, list):
                    for i, child in enumerate(node):
                        visit(child, f"{pointer}/{i}")

            visit(doc, "")
            self.anchors[where] = found
        return self.anchors[where]


def _position(path: Tuple[Any, ...]) -> Optional[str]:
    """What a reference at ``path`` names, where the spec says: a schema, a
    parameter, a response or a request body; None for anything else."""
    if not path:
        return None
    last, parent = path[-1], (path[-2] if len(path) > 1 else None)
    if parent == "parameters":
        return "parameter"
    if parent in ("responses",):
        return "response"
    if last == "requestBody" or parent == "requestBodies":
        return "requestBody"
    if last in _SCHEMA_KEYS or parent in _SCHEMA_PARENTS:
        return "schema"
    if path[-3:-1] == ("components", "schemas"):
        return "schema"
    return None


def _local_ref(path: Tuple[Any, ...]) -> str:
    return "#/" + "/".join(str(p).replace("~", "~0").replace("/", "~1") for p in path)


def _file_stem(where: str) -> str:
    name = urllib.parse.urlparse(where).path.rstrip("/").rsplit("/", 1)[-1]
    return name.split(".")[0] or "Shared"


def parse_spec(text: str) -> Any:
    """A document's text as JSON, or as YAML 1.2 when it is not JSON."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError:
            sys.exit("The spec is not JSON, and PyYAML is not installed to read it as YAML.")
        # The C loader when PyYAML was built with it: Microsoft Graph's spec is 44MB
        # of YAML, minutes in the pure-Python one.
        base = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

        class Loader(base):  # type: ignore[misc, valid-type]
            pass

        # PyYAML reads YAML 1.1, where an unquoted `on`, `off`, `yes` or `no` is a
        # boolean: Graph has a property named `on`, and `enum: [on, off]` would
        # become [True, False]. OpenAPI is YAML 1.2, where only true and false are.
        # And `=` is YAML 1.1's value tag, which the safe loader cannot construct:
        # Zendesk's spec has `change: =` in an example, 53,000 lines in. Nor has
        # YAML 1.2 a timestamp: Canva's `version: 2024-06-18` is text, and Mollie's
        # and DataForSEO's examples hold dates no calendar has, which raised. And
        # numbers are YAML 1.2's: Marqeta's `9.9999999999999E11` is a float though
        # its exponent has no sign, and `10:30` is text, not 630 in base 60.
        dropped = ("bool", "value", "timestamp", "int", "float")
        Loader.yaml_implicit_resolvers = {
            first: [
                (tag, rx)
                for tag, rx in resolvers
                if tag not in tuple(f"tag:yaml.org,2002:{name}" for name in dropped)
            ]
            for first, resolvers in base.yaml_implicit_resolvers.items()
        }
        Loader.add_implicit_resolver(
            "tag:yaml.org,2002:bool",
            re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$"),
            list("tTfF"),
        )
        Loader.add_implicit_resolver(
            "tag:yaml.org,2002:int",
            re.compile(r"^(?:[-+]?[0-9]+|0o[0-7]+|0x[0-9a-fA-F]+)$"),
            list("-+0123456789"),
        )
        Loader.add_implicit_resolver(
            "tag:yaml.org,2002:float",
            re.compile(
                r"^(?:[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?"
                r"|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN))$"
            ),
            list("-+0123456789."),
        )
        # YAML 1.1 reads `010` as octal 8; YAML 1.2's core schema reads it as 10.
        Loader.add_constructor("tag:yaml.org,2002:int", _yaml_int)
        # And a key is a name: `200:` loads as the integer 200, which a lookup of
        # the response "200" never finds.
        return _string_keys(yaml.load(text, Loader=Loader))  # noqa: S506 - a safe loader


# What a schema says only of an object, and so nothing of a string or a number.
_OBJECT_ONLY = ("properties", "required", "additionalProperties", "patternProperties")


def _names_upload(source: str) -> bool:
    """Whether a type's source names ``Upload``, outside the values it quotes:
    Zuora's `ActionType` lists `"Upload::FTP"`, and its tasks were the host's."""
    return bool(re.search(r"\bUpload\b", re.sub(r'"(?:[^"\\]|\\.)*"', "", source)))


def _yaml_int(loader: Any, node: Any) -> int:
    text = loader.construct_scalar(node)
    bases = {"0o": 8, "0x": 16, "0b": 2}
    try:
        if text[:2] in bases:
            return int(text[2:], bases[text[:2]])
        return int(text, 10)
    except ValueError:
        # An explicit `!!int` in a spelling only YAML 1.1 has: PyYAML's own reading.
        from yaml.constructor import SafeConstructor

        return SafeConstructor.construct_yaml_int(loader, node)


def _string_keys(node: Any) -> Any:
    if isinstance(node, dict):
        return {str(key): _string_keys(value) for key, value in node.items()}
    if isinstance(node, list):
        return [_string_keys(item) for item in node]
    return node


# Charter's spellings of a list (`array_format`), the default first; and the
# OpenAPI styles that spell one as a single value when not exploded.
ARRAY_FORMATS = ("repeat", "bracket", "comma", "space", "pipe")
_JOINED_STYLES = {"form": "comma", "spaceDelimited": "space", "pipeDelimited": "pipe"}

# Swagger 2.0's `collectionFormat`, as the 3.0 `style` and `explode` that replaced
# it. An array that names none is `csv`: comma-joined, not a repeated key.
_COLLECTION_STYLES: Dict[str, Dict[str, Any]] = {
    "csv": {"style": "form", "explode": False},
    "ssv": {"style": "spaceDelimited", "explode": False},
    "pipes": {"style": "pipeDelimited", "explode": False},
    "multi": {"style": "form", "explode": True},
}


def _collection_style(param: Dict[str, Any]) -> Dict[str, Any]:
    fmt = param.get("collectionFormat") or "csv"
    # `tsv` has no 3.0 spelling; kept as it was, it reaches the review as it is.
    return _COLLECTION_STYLES.get(fmt, {"style": f"collectionFormat={fmt}", "explode": False})


def swagger2_to_openapi3(spec: Dict[str, Any]) -> Dict[str, Any]:
    """The 3.0 shape of a Swagger 2.0 document, for the parts this script reads."""

    def fix_refs(node: Any) -> Any:
        if isinstance(node, dict):
            out = {}
            for key, value in node.items():
                if key == "$ref" and isinstance(value, str):
                    value = value.replace("#/definitions/", "#/components/schemas/")
                    value = value.replace("#/parameters/", "#/components/parameters/")
                    value = value.replace("#/responses/", "#/components/responses/")
                out[key] = fix_refs(value)
            if out.get("x-nullable") is True:
                out["nullable"] = True
            return out
        if isinstance(node, list):
            return [fix_refs(item) for item in node]
        return node

    spec = fix_refs(spec)
    scheme = (spec.get("schemes") or ["https"])[0]
    servers = []
    if spec.get("host"):
        servers.append({"url": f"{scheme}://{spec['host']}{spec.get('basePath', '')}"})
    consumes = spec.get("consumes") or ["application/json"]

    def convert_params(params: List[Dict[str, Any]], op_consumes: List[str]):
        kept, body, form = [], None, {}
        encoding: Dict[str, Any] = {}
        required_form: List[str] = []
        for param in params:
            if "$ref" in param:
                kept.append(param)
                continue
            where = param.get("in")
            if where == "body":
                body = {
                    "required": param.get("required", False),
                    "content": {op_consumes[0]: {"schema": param.get("schema", {})}},
                }
                if param.get("description"):
                    body["description"] = param["description"]
            elif where == "formData":
                schema = {
                    k: v
                    for k, v in param.items()
                    if k not in ("name", "in", "required", "collectionFormat")
                }
                if schema.get("type") == "array":
                    encoding[param["name"]] = _collection_style(param)
                if schema.get("type") == "file":
                    schema = {
                        "type": "string",
                        "format": "binary",
                        **{k: v for k, v in schema.items() if k == "description"},
                    }
                form[param["name"]] = schema
                if param.get("required"):
                    required_form.append(param["name"])
            else:
                schema_keys = (
                    "type",
                    "format",
                    "items",
                    "enum",
                    "default",
                    "minimum",
                    "maximum",
                    "exclusiveMinimum",
                    "exclusiveMaximum",
                    "minLength",
                    "maxLength",
                    "pattern",
                    "minItems",
                    "maxItems",
                )
                schema = {k: param[k] for k in schema_keys if k in param}
                converted = {
                    k: v
                    for k, v in param.items()
                    if k not in schema_keys and k != "collectionFormat"
                }
                converted["schema"] = schema
                if where == "query" and param.get("type") == "array":
                    converted.update(_collection_style(param))
                kept.append(converted)
        if form:
            media = next(
                (m for m in op_consumes if "form" in m), "application/x-www-form-urlencoded"
            )
            content: Dict[str, Any] = {
                "schema": {"type": "object", "properties": form, "required": required_form}
            }
            if encoding:
                content["encoding"] = encoding
            body = {"required": bool(required_form), "content": {media: content}}
        return kept, body

    paths: Dict[str, Any] = {}
    for path, item in (spec.get("paths") or {}).items():
        new_item: Dict[str, Any] = {}
        shared, _ = convert_params(item.get("parameters", []), consumes)
        if shared:
            new_item["parameters"] = shared
        for method, op in item.items():
            if method not in METHODS + _SKIPPED_METHODS:
                continue
            op = dict(op)
            params, body = convert_params(op.get("parameters", []), op.get("consumes") or consumes)
            op["parameters"] = params
            if body:
                op["requestBody"] = body
            responses = {}
            for status, response in (op.get("responses") or {}).items():
                response = dict(response)
                if "schema" in response:
                    response["content"] = {"application/json": {"schema": response.pop("schema")}}
                responses[status] = response
            op["responses"] = responses
            new_item[method] = op
        paths[path] = new_item

    security_schemes = {}
    for name, scheme_def in (spec.get("securityDefinitions") or {}).items():
        scheme_def = dict(scheme_def)
        if scheme_def.get("type") == "basic":
            scheme_def = {"type": "http", "scheme": "basic"}
        elif scheme_def.get("type") == "oauth2":
            flow = scheme_def.get("flow", "accessCode")
            flow_name = {"accessCode": "authorizationCode", "application": "clientCredentials"}.get(
                flow, flow
            )
            scheme_def = {
                "type": "oauth2",
                "flows": {
                    flow_name: {
                        "authorizationUrl": scheme_def.get("authorizationUrl", ""),
                        "tokenUrl": scheme_def.get("tokenUrl", ""),
                        "scopes": scheme_def.get("scopes", {}),
                    }
                },
            }
        security_schemes[name] = scheme_def

    return {
        "openapi": "3.0.0",
        "info": spec.get("info", {}),
        "servers": servers,
        "paths": paths,
        "security": spec.get("security", []),
        "components": {
            "schemas": spec.get("definitions", {}),
            "parameters": {
                name: convert_params([p], consumes)[0][0]
                for name, p in (spec.get("parameters") or {}).items()
                if p.get("in") not in ("body", "formData")
            },
            "securitySchemes": security_schemes,
        },
    }


# A discovery document's own keys that are not schema keywords OpenAPI shares.
_DISCOVERY_SCHEMA_KEYS = (
    "type",
    "format",
    "description",
    "enum",
    "pattern",
    "readOnly",
    "deprecated",
)


def discovery_to_openapi3(doc: Dict[str, Any]) -> Dict[str, Any]:
    """The OpenAPI 3.0 shape of a Google discovery document.

    Google publishes no OpenAPI for its APIs. Its machine-readable source is the
    discovery document, served live for each API and version at
    ``https://<api>.googleapis.com/$discovery/rest?version=<v>`` (and listed at
    ``https://www.googleapis.com/discovery/v1/apis``), which its own client
    libraries are generated from. Third-party conversions go stale: APIs.guru's were
    last updated in April 2023, when Drive's had 48 of today's 64 methods.

    What the conversion decides:

    * The document's own ``parameters`` are Google's system parameters (``alt``,
      ``fields``, ``key``, ``prettyPrint``, ``quotaUser``...), accepted by every
      method and never an argument. They are left out.
    * ``enumDescriptions`` has no OpenAPI keyword, so each member's description is
      appended to the field's, in Google's order, as "`value`: text".
    * ``annotations.required`` names the methods a property is required on:
      Calendar's ``Event.start`` is required by ``insert``, ``import`` and
      ``update``, and by nothing else that takes an ``Event``. Those methods get
      ``allOf: [<schema>, {"required": [...]}]``, which the body flattening reads.
    * ``{+name}`` is reserved expansion: the value keeps its slashes
      (``projects/p/locations/l``). It becomes ``{name}`` with ``allowReserved``,
      drafted as ``Path(allow_slash=True)``.
    * ``repeated`` is an array of the parameter's type, sent as repeated keys.
    * ``$ref`` names a schema (``Message``) and becomes a component reference.
    * A media upload goes to another path in ``multipart/related``, which Charter
      does not send. The method is drafted on its own path, which takes the JSON
      metadata, and the upload path is listed for review. So is a media download
      (``alt=media``): the draft returns the JSON resource.

    Notes for the review travel in ``x-draft-notes``, which :func:`generate` hands
    to the generator's report.
    """
    notes: Dict[str, List[str]] = {}
    schemas_in = doc.get("schemas") or {}

    def note(section: str, line: str) -> None:
        notes.setdefault(section, []).append(line)

    def number(value: Any, kind: Optional[str]) -> Any:
        # Discovery writes every bound and default as a string: "0", "500", "true".
        if not isinstance(value, str):
            return value
        try:
            if kind == "integer":
                return int(value)
            if kind == "number":
                return float(value)
        except ValueError:
            return value
        if kind == "boolean" and value in ("true", "false"):
            return value == "true"
        return value

    def schema_of(node: Dict[str, Any]) -> Dict[str, Any]:
        if "$ref" in node:
            out: Dict[str, Any] = {"$ref": f"#/components/schemas/{node['$ref']}"}
            if node.get("description"):
                out["description"] = node["description"]
            return out
        out = {k: node[k] for k in _DISCOVERY_SCHEMA_KEYS if k in node}
        if out.get("type") == "any":
            del out["type"]
        kind = node.get("type")
        for key in ("minimum", "maximum", "default"):
            if key in node:
                out[key] = number(node[key], kind)
        labels = node.get("enumDescriptions") or []
        deprecated = node.get("enumDeprecated") or []
        if node.get("enum") and any(labels):
            described = []
            for i, value in enumerate(node["enum"]):
                text = labels[i] if i < len(labels) else ""
                if i < len(deprecated) and deprecated[i]:
                    text = f"{text} (deprecated)".strip()
                if text:
                    described.append(f"`{value}`: {text}")
            joined = " ".join(described)
            out["description"] = (
                f"{out['description']} {joined}" if out.get("description") else joined
            )
        if "items" in node:
            out["items"] = schema_of(node["items"])
        if "properties" in node:
            out["properties"] = {name: schema_of(p) for name, p in node["properties"].items()}
        if isinstance(node.get("additionalProperties"), dict):
            out["additionalProperties"] = schema_of(node["additionalProperties"])
        return out

    def methods(
        node: Dict[str, Any], trail: Tuple[str, ...]
    ) -> Iterable[Tuple[Tuple[str, ...], Dict[str, Any]]]:
        for method in (node.get("methods") or {}).values():
            yield trail, method
        for name, resource in (node.get("resources") or {}).items():
            yield from methods(resource, (*trail, name))

    prefix = f"{doc.get('name')}."
    paths: Dict[str, Dict[str, Any]] = {}
    for trail, method in methods(doc, ()):
        method_id = method.get("id", "")
        path = "/" + method["path"].lstrip("/")
        reserved = set(re.findall(r"\{\+([^}]+)\}", path))
        path = re.sub(r"\{\+([^}]+)\}", r"{\1}", path)
        declared = method.get("parameters") or {}
        order = [*(method.get("parameterOrder") or []), *declared]
        parameters = []
        for name in dict.fromkeys(order):
            param = declared.get(name)
            if param is None:
                continue
            schema = schema_of({k: v for k, v in param.items() if k != "description"})
            converted: Dict[str, Any] = {
                "name": name,
                "in": param.get("location", "query"),
                "required": bool(param.get("required")),
                "schema": {"type": "array", "items": schema} if param.get("repeated") else schema,
            }
            # The enum descriptions went into the schema's; the parameter's own
            # description leads.
            enum_text = schema.pop("description", None)
            description = " ".join(t for t in (param.get("description"), enum_text) if t)
            if description:
                converted["description"] = description
            if param.get("repeated"):
                converted.update(style="form", explode=True)
            if param.get("deprecated"):
                converted["deprecated"] = True
            if name in reserved:
                converted["allowReserved"] = True
            parameters.append(converted)
        op: Dict[str, Any] = {
            "operationId": method_id[len(prefix) :] if method_id.startswith(prefix) else method_id,
            "description": method.get("description", ""),
            "tags": [trail[-1]] if trail else [],
            "parameters": parameters,
            "responses": {"200": {"description": "Successful response"}},
        }
        if method.get("deprecated"):
            op["deprecated"] = True
        request = (method.get("request") or {}).get("$ref")
        if request:
            body: Dict[str, Any] = {"$ref": f"#/components/schemas/{request}"}
            properties = (schemas_in.get(request) or {}).get("properties") or {}
            required = [
                name
                for name, prop in properties.items()
                if method_id in ((prop.get("annotations") or {}).get("required") or [])
            ]
            if required:
                body = {"allOf": [body, {"required": required}]}
            op["requestBody"] = {"content": {"application/json": {"schema": body}}}
        response = (method.get("response") or {}).get("$ref")
        if response:
            op["responses"]["200"]["content"] = {
                "application/json": {"schema": {"$ref": f"#/components/schemas/{response}"}}
            }
        if method.get("scopes"):
            op["security"] = [{"Oauth2": [scope]} for scope in method["scopes"]]
        upload = ((method.get("mediaUpload") or {}).get("protocols") or {}).get("simple") or {}
        if upload.get("path"):
            note(
                "Media uploads (multipart/related, which Charter does not send; drafted on the "
                "metadata path)",
                f"{op['operationId']}: {upload['path']}",
            )
        if method.get("supportsMediaDownload"):
            note(
                "Media downloads (alt=media is not drafted; the tool returns the JSON resource)",
                op["operationId"],
            )
        # Keyed by `flatPath`, which is one per method, and called at `path`.
        # `v1/{+name}` is the get of a Chat space, member and message alike, told
        # apart only by the pattern `name` must match: keyed by it, each method
        # replaced the one before, and Chat drafted 34 of its 55.
        op["x-url"] = path
        key = "/" + (method.get("flatPath") or method["path"]).lstrip("/")
        paths.setdefault(key, {})[method["httpMethod"].lower()] = op

    # Required on a method, but inside a nested object: a shared model cannot say
    # "required here and nowhere else", so the reviewer decides.
    requests = {(m.get("request") or {}).get("$ref") for _, m in methods(doc, ())}
    for schema_name, schema in schemas_in.items():
        for prop_name, prop in (schema.get("properties") or {}).items():
            on = (prop.get("annotations") or {}).get("required")
            if on and schema_name not in requests:
                note(
                    "Required by some methods on a nested object (not expressed)",
                    f"{schema_name}.{prop_name}: {', '.join(on)}",
                )
    if doc.get("parameters"):
        note("Google system parameters (left out of every tool)", ", ".join(doc["parameters"]))

    scopes = (((doc.get("auth") or {}).get("oauth2") or {}).get("scopes")) or {}
    security_schemes = {}
    if scopes:
        security_schemes["Oauth2"] = {
            "type": "oauth2",
            "flows": {
                "authorizationCode": {
                    "authorizationUrl": "https://accounts.google.com/o/oauth2/auth",
                    "tokenUrl": "https://oauth2.googleapis.com/token",
                    "scopes": {k: (v or {}).get("description", "") for k, v in scopes.items()},
                }
            },
        }
    return {
        "openapi": "3.0.0",
        "info": {
            "title": doc.get("title", doc.get("name", "")),
            "version": doc.get("version", ""),
            "description": doc.get("description", ""),
            "x-revision": doc.get("revision", ""),
            "x-api-version": doc.get("version", ""),
            "x-source-format": "google-discovery",
        },
        "servers": [{"url": doc.get("rootUrl", "") + doc.get("servicePath", "")}],
        "paths": paths,
        "components": {
            "schemas": {name: schema_of(s) for name, s in schemas_in.items()},
            "securitySchemes": security_schemes,
        },
        "x-draft-notes": notes,
    }


_DATED_VERSION = re.compile(r"^\d{4}-\d{2}(-\d{2})?([.\w-]*)$")


def stated_version(spec: Dict[str, Any]) -> Optional[str]:
    """The API version a spec says it describes, when it says one.

    Three ways a spec names it: a discovery document's ``version`` (``v1``), which
    the conversion keeps as ``info.x-api-version``; a version header that allows
    exactly one value (Notion's spec offers ``Notion-Version: 2026-03-11`` and
    nothing else); or an ``info.version`` that is a date (Stripe's
    ``2026-08-26.dahlia``). Anything else in ``info.version`` (``1.0.0``) is the
    document's own revision, which says nothing about the API's.
    """
    info = spec.get("info") or {}
    if info.get("x-api-version"):
        return str(info["x-api-version"])
    components = (spec.get("components") or {}).get("parameters") or {}
    params = list(components.values())
    for item in (spec.get("paths") or {}).values():
        params += item.get("parameters", [])
        params += [p for m in METHODS for p in (item.get(m) or {}).get("parameters", [])]
    for param in params:
        if not isinstance(param, dict) or "$ref" in param or param.get("in") != "header":
            continue
        if not str(param.get("name", "")).lower().endswith("version"):
            continue
        value = _single_value(param.get("schema") or {})
        if value is not None:
            return value
    version = str(info.get("version", ""))
    return version if _DATED_VERSION.match(version) else None


# --------------------------------------------------------------------------
# Names
# --------------------------------------------------------------------------


def snake(name: str) -> str:
    """``eventId``/``EventID``/``event-id``/``$event.id`` -> ``event_id``."""
    name = re.sub(r"[^0-9A-Za-z]+", "_", name)
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    name = re.sub(r"_+", "_", name).strip("_").lower()
    return name or "field"


def pascal(name: str) -> str:
    parts = [p for p in re.split(r"[^0-9A-Za-z]+", name) if p]
    out = "".join(p[0].upper() + p[1:] for p in parts)
    if not out:
        return "Model"
    if out[0].isdigit():
        out = "N" + out
    return out


def singular(name: str) -> str:
    if name.endswith("ies") and len(name) > 4:
        return name[:-3] + "y"
    if name.endswith(("ses", "xes", "ches", "shes")):
        return name[:-2]
    if name.endswith("s") and not name.endswith("ss") and len(name) > 3:
        return name[:-1]
    return name + "Item"


def to_camel(snake_name: str) -> str:
    """The runtime's snake -> camel conversion, so a WireName is added exactly when needed."""
    parts = snake_name.split("_")
    return parts[0] + "".join(p.capitalize() for p in parts[1:])


def wire_case(names: Iterable[str]) -> str:
    """The convention most of these wire names follow: ``snake`` or ``camel``."""
    camel = sum(1 for n in names if re.search(r"[a-z][A-Z]", n))
    snake_count = sum(1 for n in names if "_" in n)
    return "camel" if camel > snake_count else "snake"


def python_name(wire: str, case: str) -> Tuple[str, Optional[str]]:
    """The field name for a wire name, and the ``WireName`` it needs, if any."""
    name = snake(wire)
    if name[0].isdigit():
        # Jira's avatar sizes (`16x16`) and Cloudflare's status codes (`600`): a
        # Python name cannot start with a digit, and the wire keeps its own.
        name = "n" + name
    if keyword.iskeyword(name) or name in _BASEMODEL_NAMES or name.startswith("model_"):
        name += "_"
    produced = name if case == "snake" else to_camel(name)
    return name, (None if produced == wire else wire)


# --------------------------------------------------------------------------
# Source text
# --------------------------------------------------------------------------


def py_str(text: str, indent: int = 0, width: int = 88) -> str:
    """A string literal, split into implicitly concatenated pieces when long."""
    text = text.strip()
    if len(text) + indent < width - 4 and "\n" not in text:
        return json.dumps(text, ensure_ascii=False)
    pieces: List[str] = []
    for i, line in enumerate(text.split("\n")):
        last = i == len(text.split("\n")) - 1
        suffix = "" if last else "\n"
        wrapped = textwrap.wrap(
            line,
            width=max(30, width - indent - 6),
            drop_whitespace=False,
            replace_whitespace=False,
            break_long_words=False,
            break_on_hyphens=False,
            expand_tabs=False,
        ) or [""]
        for j, chunk in enumerate(wrapped):
            pieces.append(chunk + (suffix if j == len(wrapped) - 1 else ""))
    pad = " " * (indent + 4)
    body = "\n".join(pad + json.dumps(p, ensure_ascii=False) for p in pieces if p != "")
    return "(\n" + body + "\n" + " " * indent + ")"


def call(name: str, text: str, indent: int = 8) -> str:
    """``Name("text")``, the literal's own parentheses dropped when it has some."""
    literal = py_str(text, indent=indent)
    if literal.startswith("(\n"):
        literal = literal[1:-1].rstrip() + "\n" + " " * indent
    return f"{name}({literal})"


def docstring(text: str, indent: int = 4) -> str:
    text = text.strip().replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
    # A NUL is refused in source, and a lone carriage return ends the line.
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", lambda m: f"\\x{ord(m.group()):02x}", text)
    pad = " " * indent
    lines = text.split("\n")
    if len(lines) == 1 and len(lines[0]) + indent + 6 <= 100:
        # Closed on the same line, a text ending in a quote would close early:
        # Open Collective's `Scope: "account"`, Aptos's `table "..."`.
        line = lines[0][:-1] + '\\"' if lines[0].endswith('"') else lines[0]
        return f'{pad}"""{line}"""\n'
    out = [f'{pad}"""{lines[0]}']
    for line in lines[1:]:
        if not line.strip():
            out.append("")
            continue
        lead = re.match(r"\s*(?:[-*] |\d+\. )?", line).group(0)  # type: ignore[union-attr]
        out += textwrap.wrap(
            line,
            width=96 - indent,
            initial_indent=pad,
            subsequent_indent=pad + " " * len(lead),
            break_long_words=False,
            break_on_hyphens=False,
        ) or [pad + line]
    out.append(f'{pad}"""')
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# The schema graph
# --------------------------------------------------------------------------


@dataclass
class FieldDef:
    name: str
    annotation: str
    required: bool
    description: Optional[str]
    constraints: Dict[str, Any] = field(default_factory=dict)
    markers: List[str] = field(default_factory=list)
    # The key the API documents and where it goes: what Generator.apart reads.
    wire: Optional[str] = None
    location: Optional[str] = None


@dataclass
class ModelDef:
    name: str
    doc: str
    fields: List[FieldDef]
    module: str
    deps: Set[str] = field(default_factory=set)
    # What the spec declares and the draft could not place, for the review.
    held: List[str] = field(default_factory=list)


@dataclass
class AliasDef:
    """A module-level ``Name = <annotation>``: a named enum or a discriminated union."""

    name: str
    source: str
    module: str
    deps: Set[str] = field(default_factory=set)


@dataclass
class ToolDef:
    name: str
    request: str
    module: str
    method: str
    url: str
    description: str
    action_label: str
    paginated: bool
    body_format: Optional[str]
    scopes: Optional[List[List[str]]]
    reference: str
    static_query: Optional[Dict[str, str]] = None


class Generator:
    def __init__(self, spec: Dict[str, Any], args: argparse.Namespace) -> None:
        self.spec = spec
        self.args = args
        # Whether the body being drafted is multipart, the one place a file goes.
        self.multipart_now = False
        self.components: Dict[str, Any] = (spec.get("components") or {}).get("schemas") or {}
        self.models: Dict[str, ModelDef] = {}
        self.aliases: Dict[str, AliasDef] = {}
        self.by_shape: Dict[str, str] = {}  # canonical schema -> class or alias name
        # Each base its subtypes extend, as the union a value it types is (or None).
        self.polymorphs: Dict[str, Optional[Dict[str, Any]]] = {}
        self.extended_by: Optional[Dict[str, List[str]]] = None  # schema -> those extending it
        self.component_names: Dict[str, str] = {}  # component key -> class/alias name
        self.taken: Set[str] = set(_RESERVED_CLASS_NAMES)
        # A spec's component names mean those components to anyone reading its
        # docs, so an inline object never takes one, even if the component itself
        # is response-only and never generated.
        self.spec_names: Set[str] = {pascal(k) for k in self.components}
        self.own_name: Optional[str] = None  # the component being named, which may take its name
        # Parameters the reviewer named with --drop-param: a system switch is not an
        # argument, and naming it on the command line keeps a redraft in step.
        self.credentials_seen: Set[str] = set()
        self.constants: Dict[Tuple[str, str], str] = {}
        self.dropped: Set[str] = {
            name.strip()
            for given in (getattr(args, "drop_param", None) or [])
            for name in given.split(",")
            if name.strip()
        }
        self.tools: List[ToolDef] = []
        # Operations the draft cannot express as declared, kept whole for the review.
        self.held_operations: List[str] = []
        self.report: Dict[str, List[str]] = {}
        self.case = "snake"
        self.query_case = "snake"
        self.current_deps: Optional[Set[str]] = None
        # Where each list the spec spells as a repeated key or a bracketed one is,
        # and the spellings Charter has no way to send: see `spelled`.
        self.spellings: Dict[str, List[str]] = {}
        self.unsendable: Dict[Tuple[str, str, str, bool], List[str]] = {}

    # ----- reporting -----

    def note(self, section: str, line: str) -> None:
        entries = self.report.setdefault(section, [])
        if line not in entries:
            entries.append(line)

    # ----- how a list is spelled on the wire -----

    def shape(self, schema: Dict[str, Any]) -> Optional[str]:
        """``"array"`` or ``"object"`` for what a query cannot carry as it is, else None."""
        node = self.deref(schema)
        kinds = node.get("type")
        kinds = kinds if isinstance(kinds, list) else [kinds]
        if "array" in kinds:
            return "array"
        if "object" in kinds or "properties" in node or "additionalProperties" in node:
            return "object"
        # Not through a null member: Graph spells a nullable enum as `anyOf` of the
        # enum and `{type: object, nullable: true}`, which is no object.
        members = [
            self.shape(m)
            for m in _concrete(node.get("anyOf") or node.get("oneOf") or [], self.deref)
        ]
        return "array" if "array" in members else "object" if "object" in members else None

    def spelled(self, where: str, wire: str, holder: Dict[str, Any], shape: str) -> None:
        """Record the ``style`` and ``explode`` one list or object declares.

        Charter spells a list one way per API, ``array_format``, and an object
        always bracketed. Each of OpenAPI's list spellings is one of Charter's: an
        exploded ``form`` (OpenAPI's default, and Google's) the repeated key, a
        ``deepObject`` the bracketed form (Stripe's ``expand[0]=a``), and an
        unexploded ``form``, ``spaceDelimited`` and ``pipeDelimited`` one value
        joined by a comma (Graph's ``$select=id,subject``), a space or a pipe.
        :meth:`array_format` takes the one the spec declares. An object spelled
        any way but ``deepObject`` is one Charter cannot send.
        """
        style = holder.get("style") or "form"
        explode = holder.get("explode", style == "form")
        spelling: Optional[str] = None
        if style == "deepObject":
            if shape == "object":
                return
            spelling = "bracket"
        elif shape == "array" and style in _JOINED_STYLES:
            spelling = "repeat" if explode else _JOINED_STYLES[style]
        if spelling is None:
            self.unsendable.setdefault((wire, shape, style, bool(explode)), []).append(where)
        else:
            self.spellings.setdefault(spelling, []).append(f"{where}.{wire}")

    def array_format(self) -> str:
        """How the draft spells a list: the one convention the spec declares.

        The most common spelling, and of two as common, the earlier in
        ``ARRAY_FORMATS``, so a tie keeps the default.
        """
        counts = {name: len(self.spellings.get(name, [])) for name in ARRAY_FORMATS}
        chosen = getattr(self.args, "array_format", None)
        if chosen is None:
            chosen = max(ARRAY_FORMATS, key=lambda name: counts[name])
            others = [
                place
                for name in ARRAY_FORMATS
                if name != chosen
                for place in self.spellings.get(name, [])
            ]
            if others:
                self.note(
                    "Lists spelled more than one way (one array_format per pack: --array-format)",
                    f"{chosen}: {counts[chosen]}; otherwise: "
                    + ", ".join(others[:5])
                    + (f" and {len(others) - 5} more" if len(others) > 5 else ""),
                )
        for (wire, shape, style, explode), places in self.unsendable.items():
            sent = (
                ("refused" if shape == "object" else "comma-joined")
                if wire.endswith(" (path)")
                else "bracketed"
                if shape == "object" or chosen == "bracket"
                else "a repeated key"
                if chosen == "repeat"
                else f"joined ({chosen})"
            )
            self.note(
                "Spellings Charter cannot send (each drafted as noted)",
                f"{wire}: an {shape}, style={style} "
                f"explode={explode}, sent {sent}; {len(places)} operation"
                f"{'s' if len(places) != 1 else ''}, e.g. {places[0]}",
            )
        return chosen

    # ----- refs -----

    def deref(self, node: Dict[str, Any], seen: Optional[Set[str]] = None) -> Dict[str, Any]:
        """Follow ``$ref`` until a concrete node; sibling keys override (3.1 semantics)."""
        seen = seen or set()
        while isinstance(node, dict) and "$ref" in node:
            ref = node["$ref"]
            if not ref.startswith("#/"):
                self.note("Not expressed", f"external $ref {ref!r} is not followed; typed Any")
                return {}
            if ref in seen:
                return {}
            seen.add(ref)
            target: Any = self.spec
            try:
                for part in ref[2:].split("/"):
                    key = part.replace("~1", "/").replace("~0", "~")
                    # PagerDuty points into an array (`.../allOf/0`).
                    target = target[int(key)] if isinstance(target, list) else target[key]
            except (KeyError, IndexError, ValueError, TypeError):
                # Square's spec names `AppFeeAllocation` and never defines it.
                self.note("Not expressed", f"$ref {ref!r} names nothing in the spec; typed Any")
                return {}
            siblings = {k: v for k, v in node.items() if k != "$ref"}
            node = {**target, **siblings} if siblings else target
        return node

    @staticmethod
    def component_key(node: Dict[str, Any]) -> Optional[str]:
        ref = node.get("$ref", "")
        prefix = "#/components/schemas/"
        if not ref.startswith(prefix) or "/" in ref[len(prefix) :]:
            return None
        return ref[len(prefix) :].replace("~1", "/").replace("~0", "~")

    # ----- casing -----

    def survey_case(self) -> None:
        body_names: List[str] = []
        query_names: List[str] = []

        def walk(node: Any, seen: Set[int]) -> None:
            if isinstance(node, dict):
                if id(node) in seen:
                    return
                seen.add(id(node))
                properties = node.get("properties")
                if isinstance(properties, dict):
                    body_names.extend(key for key in properties if isinstance(key, str))
                for key, value in node.items():
                    # An example is a payload, not a schema: GitHub's carry a
                    # `properties` key whose value is a list of objects.
                    if key not in ("example", "examples", "default", "enum", "const"):
                        walk(value, seen)
            elif isinstance(node, list):
                for item in node:
                    walk(item, seen)

        walk(self.components, set())
        for item in (self.spec.get("paths") or {}).values():
            for method, op in item.items():
                if method not in METHODS:
                    continue
                body = (op.get("requestBody") or {}).get("content") or {}
                walk(body, set())
                for param in op.get("parameters", []) + item.get("parameters", []):
                    param = self.deref(param)
                    if param.get("in") == "query":
                        query_names.append(param.get("name", ""))
        self.case = wire_case(body_names)
        self.query_case = wire_case(query_names) if query_names else "snake"

    # ----- names -----

    def claim(self, *candidates: str) -> str:
        for candidate in candidates:
            if candidate not in self.taken:
                self.taken.add(candidate)
                return candidate
        base = candidates[-1]
        n = 2
        while f"{base}{n}" in self.taken:
            n += 1
        self.taken.add(f"{base}{n}")
        return f"{base}{n}"

    # ----- types -----

    def annotation(
        self,
        node: Dict[str, Any],
        hint: str,
        parent: str,
        module: str,
        depth: int = 0,
    ) -> Tuple[str, bool, Dict[str, Any]]:
        """``(annotation, nullable, constraints)`` for one schema.

        Constraints are returned rather than applied when they belong to the
        node itself, so the caller can put them on the field's ``Field()``; a
        nested node gets them inline as ``Annotated[..., Field(...)]``.
        """
        if not isinstance(node, dict) or not node:
            return "Any", False, {}

        key = self.component_key(node)
        if key is not None:
            resolved = self.deref(node)
            if resolved.get("type") == "string" and (
                resolved.get("format") == "binary" or resolved.get("contentMediaType")
            ):
                # A file schema with a name (Mistral's and Ramp's `File`). Typed where it
                # is used, not as an alias: the same component is an Upload in a
                # multipart part and a string anywhere else, and `field()` marks an
                # Upload FromContext() only when it can see the word.
                return self.annotation(
                    {k: v for k, v in resolved.items()}, hint, parent, module, depth
                )
            nullable = any(bool(n.get("nullable")) or _type_has_null(n) for n in (node, resolved))
            polymorph = self.polymorphic(key)
            if polymorph is not None:
                members = polymorph["oneOf"]
                return (
                    self.union(polymorph, members, key + "_variant", parent, module, depth),
                    (nullable),
                    {},
                )
            name = self.component(key)
            return name, nullable, {}

        node = self.deref(node)

        nullable = bool(node.get("nullable"))
        types = node.get("type")
        if isinstance(types, list):
            if "null" in types:
                nullable = True
            types = [t for t in types if t != "null"]
            if len(types) == 1:
                types = types[0]
            elif not types:
                return "None", True, {}
        if types == "null":
            return "None", True, {}

        if "const" in node:
            return f"Literal[{_literal(node['const'])}]", nullable, {}
        if "enum" in node:
            values = [v for v in node["enum"] if v is not None]
            if len(values) < len(node["enum"]):
                nullable = True
            if not values:
                return "None", True, {}
            return self.enum(values, hint, parent), nullable, {}

        if "allOf" in node:
            members = node["allOf"]
            if len(members) == 1 and self.component_key(members[0]) is not None:
                siblings = {k: v for k, v in node.items() if k != "allOf"}
                return self.annotation({**siblings, **members[0]}, hint, parent, module, depth)
            merged = self.merge_all_of(node)
            if merged is not None:
                return self.annotation(merged, hint, parent, module, depth)
            distributed = self.distribute_all_of(node)
            if distributed is not None:
                return self.annotation(distributed, hint, parent, module, depth)
            self.note("Not expressed", f"{parent}.{hint}: allOf of non-objects, typed Any")
            return "Any", False, {}

        for combinator in ("oneOf", "anyOf"):
            if combinator in node:
                members = node[combinator]
                concrete = _concrete(members, self.deref)
                if node.get("type") in ("string", "integer", "number", "boolean"):
                    # Checkout.com's customer `identifier` is a string, an ID or an
                    # email, and gives the email `properties`: under a string those
                    # say nothing, and a path cannot hold the object they drew.
                    concrete = [
                        m
                        if "type" in self.deref(m)
                        else {
                            **{k: v for k, v in self.deref(m).items() if k not in _OBJECT_ONLY},
                            "type": node["type"],
                        }
                        for m in concrete
                    ]
                if len(concrete) < len(members):
                    nullable = True
                if not concrete:
                    return "None", True, {}
                text = [m for m in concrete if _is_text(self.deref(m))]
                files = [m for m in concrete if _is_file(self.deref(m))]
                if text and files:
                    # Text or a file (Cloudflare's KV `value`): a model can only write
                    # the text, and a file it cannot hold, so the value is the text.
                    self.note(
                        "Text-or-file values (drafted as text; a file is the host's)",
                        f"{parent}.{hint}",
                    )
                    concrete = [m for m in concrete if m not in files]
                if len(concrete) == 1:
                    inner, inner_null, constraints = self.annotation(
                        concrete[0], hint, parent, module, depth
                    )
                    return inner, nullable or inner_null, constraints
                return self.union(node, concrete, hint, parent, module, depth), nullable, {}

        if isinstance(types, list):  # several non-null primitive types
            parts = [
                self.annotation({**node, "type": t}, hint, parent, module, depth + 1)[0]
                for t in types
            ]
            return f"Union[{', '.join(dict.fromkeys(parts))}]", nullable, {}

        if types == "array" or "items" in node:
            item_node = node.get("items") or {}
            item, item_null, item_constraints = self.annotation(
                item_node, singular(hint), parent, module, depth + 1
            )
            if item_constraints:
                item = f"Annotated[{item}, Field({_kwargs(item_constraints)})]"
            if item_null:
                item = f"Optional[{item}]"
            constraints = _constraints(node, "array")
            return f"List[{item}]", nullable, constraints

        if types == "object" or "properties" in node or "additionalProperties" in node:
            properties = node.get("properties") or {}
            if properties:
                return self.inline_model(node, hint, parent, module), nullable, {}
            extra = node.get("additionalProperties")
            if isinstance(extra, dict) and extra:
                value, value_null, value_constraints = self.annotation(
                    extra, singular(hint), parent, module, depth + 1
                )
                if value_constraints:
                    value = f"Annotated[{value}, Field({_kwargs(value_constraints)})]"
                if value_null:
                    value = f"Optional[{value}]"
                return f"Dict[str, {value}]", nullable, {}
            self.note(
                "Free-form objects (typed Dict[str, Any]; check the docs for a shape)",
                f"{parent}.{hint}",
            )
            return "Dict[str, Any]", nullable, {}

        if types == "string":
            is_file = node.get("format") == "binary" or node.get("contentMediaType")
            if is_file and self.multipart_now:
                # A file. The model cannot hold one, so the field becomes the host's
                # to fill per call: `field()` adds FromContext() beside it.
                self.note(
                    "Uploads (the host passes each in context=, as an Upload)",
                    f"{parent}.{hint}",
                )
                return "Upload", nullable, {}
            if is_file:
                # A file anywhere a multipart part cannot carry one: in a JSON or form
                # body, or nested inside an object (Resend's `attachments[].content`).
                # Those APIs take the file's bytes as text, usually base64, so it is a
                # string the reviewer checks.
                self.note(
                    "Binary fields outside a multipart part (drafted as strings; check "
                    'for Format("base64"))',
                    f"{parent}.{hint}",
                )
            constraints = _constraints(node, "string")
            if "pattern" in constraints:
                literal = _javascript_literal(constraints["pattern"])
                if literal is not None:
                    self.note(
                        "Patterns written as JavaScript literals (read as the body "
                        "and flags they spell)",
                        f"{parent}.{hint}: {constraints['pattern']} as {literal}",
                    )
                    constraints["pattern"] = literal
            if "pattern" in constraints and not _pattern_compiles(constraints["pattern"]):
                # Sentry's `^(?![0-9]+$)...` and Asana's `(,\1)*`: lookaround and
                # backreferences, which pydantic's regex engine refuses, so the tool
                # could not be built at all. Dropped, and named for a validator.
                self.note(
                    "Patterns pydantic cannot check (dropped: lookaround or a "
                    "backreference; a validator can)",
                    f"{parent}.{hint}: {constraints.pop('pattern')}",
                )
            return "str", nullable, constraints
        if types == "integer":
            return "int", nullable, _constraints(node, "number")
        if types == "number":
            return "float", nullable, _constraints(node, "number")
        if types == "boolean":
            return "bool", nullable, {}
        return "Any", nullable, {}

    def merge_all_of(self, node: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """``allOf`` of objects as one object; ``None`` if a member is not an object."""
        merged: Dict[str, Any] = {"type": "object", "properties": {}, "required": []}
        members = node["allOf"]
        for member in members:
            member = self.deref(member)
            if "allOf" in member:
                member = self.merge_all_of(member)
                if member is None:
                    return None
            if member.get("type") not in (None, "object") or any(
                k in member for k in ("oneOf", "anyOf", "enum", "const", "items")
            ):
                if len(members) == 1:
                    return {**member, **{k: v for k, v in node.items() if k != "allOf"}}
                return None
            merged["properties"].update(member.get("properties") or {})
            merged["required"] += [
                r for r in member.get("required", []) if r not in merged["required"]
            ]
            for key in ("description", "title", "additionalProperties"):
                if key in member and key not in merged:
                    merged[key] = member[key]
        outer = {k: v for k, v in node.items() if k != "allOf"}
        merged["properties"].update(outer.pop("properties", None) or {})
        merged["required"] += [r for r in outer.pop("required", []) if r not in merged["required"]]
        merged.update(outer)
        return merged

    def distribute_all_of(self, node: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Shared fields beside one ``oneOf``, as a union of complete shapes.

        Notion's markdown update is ``allOf: [{allow_async, markdown_version},
        {oneOf: [insert_content, replace_content, ...]}]``: every variant takes the
        shared fields. Distributed, each variant is an ``allOf`` of objects, which
        merges, and the union is then read like any other, tag and all.
        """
        members = node["allOf"]
        resolved = [self.deref(m) for m in members]
        choices = [i for i, m in enumerate(resolved) if m.get("oneOf") or m.get("anyOf")]
        if len(choices) != 1:
            return None
        shared = [m for i, m in enumerate(members) if i != choices[0]]
        if any(
            r.get("type") not in (None, "object")
            or any(k in r for k in ("oneOf", "anyOf", "enum", "const", "items"))
            for i, r in enumerate(resolved)
            if i != choices[0]
        ):
            return None
        choice = resolved[choices[0]]
        combinator = "oneOf" if choice.get("oneOf") else "anyOf"
        variants = [{"allOf": [*shared, variant]} for variant in choice[combinator]]
        outer = {k: v for k, v in node.items() if k != "allOf"}
        return {**outer, combinator: variants}

    def enum(self, values: List[Any], hint: str, parent: str) -> str:
        literal = f"Literal[{', '.join(_literal(v) for v in values)}]"
        if len(values) < 3:
            return literal
        shape = "enum:" + json.dumps(values)
        if shape in self.by_shape:
            name = self.by_shape[shape]
        else:
            name = self.claim(*self.candidates(hint, parent))
            self.by_shape[shape] = name
            self.aliases[name] = AliasDef(name, literal, "common")
        self.depend(name)
        return name

    def candidates(self, hint: str, parent: str) -> List[str]:
        """Names for something declared inline: its own, then qualified by its parent."""
        base = re.sub(r"Request$", "", pascal(parent))
        own = pascal(hint)
        qualified = own if own.startswith(base) else base + own
        names = [own, qualified]
        allowed = [n for n in names if n not in self.spec_names or n == self.own_name]
        return allowed or [qualified + "Inline"]

    def depend(self, name: str) -> None:
        if self.current_deps is not None:
            self.current_deps.add(name)

    def union(
        self,
        node: Dict[str, Any],
        members: List[Dict[str, Any]],
        hint: str,
        parent: str,
        module: str,
        depth: int,
    ) -> str:
        resolved = [self.deref(m) for m in members]
        resolved = [self.merge_all_of(m) or m if "allOf" in m else m for m in resolved]
        constants = [
            m.get("enum", [m.get("const")]) for m in resolved if "const" in m or "enum" in m
        ]
        if len(constants) == len(resolved):
            values = list(dict.fromkeys(v for group in constants for v in group if v is not None))
            return self.enum(values, hint, parent)
        tag = self.discriminator(node, resolved)
        # Members whose tag the spec gives in the discriminator's `mapping`, or by the
        # schema's own name, not on the member: drafted as variants pinning it.
        pinned: List[bool] = [False] * len(members)
        if tag is None:
            # A schema the union lists twice is one member: Baserow's mapping sends
            # `json` and `xml` to one schema, which its `oneOf` names once for each.
            keys = [self.component_key(m) for m in members]
            once = [i for i, key in enumerate(keys) if key is None or key not in keys[:i]]
            mapped = self.mapped_tags(node, [members[i] for i in once], [resolved[i] for i in once])
            if mapped is not None:
                members = [members[i] for i in once]
                resolved = [resolved[i] for i in once]
                tag, values, pinned = mapped
                resolved = [
                    _pin(concrete, tag, vals, self.deref) if pin else concrete
                    for concrete, vals, pin in zip(resolved, values, pinned, strict=True)
                ]
        if tag is None:
            prop = (node.get("discriminator") or {}).get("propertyName")
            if prop and not all(self.pins(m, prop) for m in resolved):
                # PagerDuty's runners each take `runner_type` from an enum of both
                # values, and map neither: which tag is whose is the spec's to say.
                self.note(
                    "Discriminators the spec does not tie to each member (a plain "
                    "union: a member may carry another's tag)",
                    f"{parent}.{hint}: {prop}",
                )
            parts = []
            labels = _labels(resolved)
            for i, (member, concrete) in enumerate(zip(members, resolved, strict=True)):
                label = labels[i] if labels else str(i + 1)
                if self.component_key(member) is None and concrete.get("properties"):
                    named = f"{hint}_{label}" if labels else hint
                    part = self.inline_model(
                        concrete,
                        named,
                        parent,
                        module,
                        preferred=None if labels else self.candidates(hint, parent)[-1],
                    )
                    part_null, constraints = False, {}
                else:
                    part, part_null, constraints = self.annotation(
                        member, hint, parent, module, depth + 1
                    )
                if constraints:
                    part = f"Annotated[{part}, Field({_kwargs(constraints)})]"
                parts.append(part)
            parts = list(dict.fromkeys(parts))
            # A constrained member beside the bare type it narrows adds nothing the
            # bare one does not already accept: `date-time | date` is a `str`.
            parts = [
                p
                for p in parts
                if not (
                    p.startswith("Annotated[") and p[len("Annotated[") :].split(",")[0] in parts
                )
            ]
            return parts[0] if len(parts) == 1 else f"Union[{', '.join(parts)}]"

        shape = "union:" + _canonical(node)
        if shape in self.by_shape:
            name = self.by_shape[shape]
            self.depend(name)
            return name
        name = self.claim(*self.candidates(hint, parent))
        self.by_shape[shape] = name
        variant_names = []
        outer = self.current_deps
        alias_deps: Set[str] = set()
        self.current_deps = alias_deps
        for member, concrete, pin in zip(members, resolved, pinned, strict=True):
            value = (concrete.get("properties") or {}).get(tag, {})
            value = self.deref(value)
            label = value.get("const", (value.get("enum") or [""])[0])
            key = self.component_key(member)
            if key is not None and not pin:
                variant_names.append(self.component(key))
            else:
                variant_names.append(
                    self.inline_model(
                        concrete,
                        f"{hint}_{label}",
                        parent,
                        module,
                        preferred=name + pascal(str(label)),
                    )
                )
        self.current_deps = outer
        # A plain Union, not Field(discriminator=...): the LLM view accepts each
        # field under its camel, Pascal and snake spellings, and pydantic refuses
        # a discriminator over aliased fields. Every variant pins the tag to its
        # own Literal, so validation still selects exactly one.
        source = f"Union[{', '.join(variant_names)}]"
        self.aliases[name] = AliasDef(name, source, "common", alias_deps | set(variant_names))
        self.depend(name)
        return name

    def mapped_tags(
        self, node: Dict[str, Any], members: List[Dict[str, Any]], resolved: List[Dict[str, Any]]
    ) -> Optional[Tuple[str, List[List[Any]], List[bool]]]:
        """The tag each member takes, where the spec gives it apart from the member.

        Checkout.com's, MongoDB's and Baserow's unions name each member's tag in
        the discriminator's `mapping` and leave the member's own property a plain
        string; a member no value maps to takes its schema's name, as OpenAPI
        says. 261 discriminated unions in the corpus drafted untagged, and a model
        could send any tag. A member that pins the tag itself keeps its
        own. None unless every member has a tag and no two share one.
        """
        discriminator = node.get("discriminator")
        if not isinstance(discriminator, dict) or not discriminator.get("propertyName"):
            return None
        prop = discriminator["propertyName"]
        by_key: Dict[str, List[Any]] = {}
        for value, target in (discriminator.get("mapping") or {}).items():
            key = _mapped_key(target)
            if key is not None:
                by_key.setdefault(key, []).append(value)
        values: List[List[Any]] = []
        pinned: List[bool] = []
        for member, concrete in zip(members, resolved, strict=True):
            if node.get("x-otherwise") is not None and (
                self.component_key(member) == node["x-otherwise"]
            ):
                values.append([])
                pinned.append(False)
                continue
            if concrete.get("type") not in (None, "object"):
                return None
            own = self.deref((concrete.get("properties") or {}).get(prop, {}))
            enum = list(own.get("enum") or [])
            if "const" in own or len(enum) == 1:
                values.append([own["const"]] if "const" in own else enum)
                pinned.append(False)
                continue
            # A property typed by an enum of every tag (a shared `PetType`) pins
            # nothing: the mapping says which of them is this member's.
            key = self.component_key(member)
            found = by_key.get(key) if key is not None else None
            if not found and key is not None:
                # OpenAPI's implicit mapping: the schema's own name, where the
                # property allows it.
                found = [key] if not enum or key in enum else enum
            found = found or enum
            if not found:
                return None
            # A mapping's keys are strings, whatever the property's type: Cloudflare's
            # error `code` is an integer its mapping spells "10016".
            found = [_tag_value(v, own) for v in found]
            if enum:
                # An enum's own value for the text that spells it: an untyped `[1, 2]`.
                found = [next((e for e in enum if str(e) == str(v)), v) for v in found]
            if any(v is _NO_TAG for v in found) or (enum and any(v not in enum for v in found)):
                # A tag the property cannot hold, or its own enum leaves out: the
                # spec contradicts itself, and the review decides.
                return None
            values.append(found)
            pinned.append(True)
        flat = [str(v) for group in values for v in group]
        if len(set(flat)) != len(flat):
            return None
        return prop, values, pinned

    def declared(self, value: Any) -> str:
        """``value``, a declaration kept whole for the review, as JSON whose
        references name what the published spec names: a schema bundling brought in
        from another file (Strava's `weight`, a `#/components/schemas/Weight` only
        the bundled copy has) is named by the file it is in."""
        origins = self.spec.get("x-bundled-from") or {}

        def restore(node: Any) -> Any:
            if isinstance(node, dict):
                return {
                    k: origins.get(v, v) if k == "$ref" and isinstance(v, str) else restore(v)
                    for k, v in node.items()
                }
            if isinstance(node, list):
                return [restore(v) for v in node]
            return node

        return json.dumps(restore(value), ensure_ascii=False)

    def polymorphic(self, key: str) -> Optional[Dict[str, Any]]:
        """The union a value typed by ``key`` is, when ``key`` is a base that other
        schemas extend with ``allOf`` and its discriminator tells apart: OpenAPI's
        inheritance. None for any other schema.

        Dropbox Sign's form fields are a `SubFormFieldsPerDocumentBase`, whose `type`
        maps to a text, a dropdown, a checkbox and seven more, each extending it.
        Drafted as the base, a model could send none of a dropdown's `options`, and
        pydantic dropped them unsent; 72 bases in the corpus typed a request field
        so. The members are the schemas the mapping names, and any other that
        extends the base and whose name the tag allows (OpenAPI's implicit mapping),
        and the base itself for values its own enum allows and no member takes.
        """
        if key in self.polymorphs:
            return self.polymorphs[key]
        self.polymorphs[key] = None
        base = self.components.get(key)
        if not isinstance(base, dict) or base.get("oneOf") or base.get("anyOf"):
            return None
        discriminator = base.get("discriminator")
        if not isinstance(discriminator, dict) or not discriminator.get("propertyName"):
            return None
        prop = discriminator["propertyName"]
        whole = self.merge_all_of(base) or base if "allOf" in base else base
        own = self.deref((whole.get("properties") or {}).get(prop) or {})
        enum = [str(v) for v in own.get("enum") or []]
        mapping = {
            str(value): mapped
            for value, target in (discriminator.get("mapping") or {}).items()
            if (mapped := _mapped_key(target)) in self.components
        }
        # How the spec spells a schema as a tag, where its mapping spells every one
        # alike: Graph's `#microsoft.graph.customTimeZone`, `#` and the name; with
        # no mapping, the name itself, as OpenAPI's implicit mapping says.
        spelling = _tag_spelling(mapping)
        members = list(dict.fromkeys(mapping.values()))
        for k in self.extending(key):
            if k in members:
                continue
            if spelling is not None:
                tag = spelling[0] + k + spelling[1]
                if not enum or tag in enum:
                    members.append(k)
                    mapping[tag] = k
            elif not enum or k in enum:
                members.append(k)
        if not [k for k in members if k != key]:
            return None
        prefix = "#/components/schemas/"

        def union(names: List[str], tags: Dict[str, str]) -> Dict[str, Any]:
            node: Dict[str, Any] = {
                "oneOf": [{"$ref": prefix + _pointer_escape(k)} for k in names],
                "discriminator": {
                    "propertyName": prop,
                    "mapping": {v: prefix + _pointer_escape(k) for v, k in tags.items()},
                },
            }
            if base.get("description"):
                node["description"] = base["description"]
            return node

        node = union(members, mapping)
        if enum and key not in members:
            resolved = [self.deref(m) for m in node["oneOf"]]
            resolved = [self.merge_all_of(m) or m if "allOf" in m else m for m in resolved]
            tagged = self.mapped_tags(node, node["oneOf"], resolved)
            taken = {str(v) for group in (tagged[1] if tagged else []) for v in group}
            rest = [v for v in enum if v not in taken]
            if tagged and rest:
                node = union([*members, key], {**mapping, **{v: key for v in rest}})
        elif key not in members and spelling is not None:
            # A tag of any text: the base is a value too (Graph's `timeZoneBase`, a
            # zone by name beside its `customTimeZone`), its tag spelled as the
            # spec spells the others'.
            own_tag = spelling[0] + key + spelling[1]
            if own_tag not in mapping:
                node = union([*members, key], {**mapping, own_tag: key})
        elif key not in members:
            # Its tag any text, and spelled nowhere: the base last, as it declares
            # its tag, for whatever no member takes. A member's own fields still
            # choose the member; which text is the base's own is the review's.
            node = union([*members, key], mapping)
            node["x-otherwise"] = key
            self.note(
                "Bases whose own tag is any text (a member last, as declared; pin its tag?)",
                f"{key}: {prop}",
            )
        self.polymorphs[key] = node
        return node

    def extending(self, key: str) -> List[str]:
        """Every schema that extends ``key`` with ``allOf``, directly or through
        another that does, in the spec's order."""
        if self.extended_by is None:
            index: Dict[str, List[str]] = {}
            for name, schema in self.components.items():
                if isinstance(schema, dict):
                    for member in schema.get("allOf") or []:
                        parent = self.component_key(member) if isinstance(member, dict) else None
                        if parent is not None and parent != name:
                            index.setdefault(parent, []).append(name)
            self.extended_by = index
        found: List[str] = []
        frontier = [key]
        while frontier:
            for child in self.extended_by.get(frontier.pop(0), []):
                if child != key and child not in found:
                    found.append(child)
                    frontier.append(child)
        order = {name: i for i, name in enumerate(self.components)}
        return sorted(found, key=order.__getitem__)

    def pins(self, member: Dict[str, Any], prop: str, depth: int = 0) -> bool:
        """Whether ``member`` takes ``prop`` from a single value, itself or in each
        member of a union it is (Coda's `syncPage`, two variants told apart by `mode`)."""
        own = self.deref((member.get("properties") or {}).get(prop, {}))
        if "const" in own or len(own.get("enum") or []) == 1:
            return True
        nested = member.get("oneOf") or member.get("anyOf")
        if not nested or depth > 8:
            return False
        return all(
            self.pins(self.merge_all_of(m) or m if "allOf" in m else m, prop, depth + 1)
            for m in map(self.deref, nested)
        )

    def discriminator(self, node: Dict[str, Any], members: List[Dict[str, Any]]) -> Optional[str]:
        declared = (node.get("discriminator") or {}).get("propertyName")
        candidates = [declared] if declared else []
        if not candidates and members:
            first = members[0].get("properties") or {}
            candidates = list(first)
        for prop in candidates:
            values = []
            for member in members:
                if member.get("type") not in (None, "object") or "properties" not in member:
                    return None
                schema = self.deref((member.get("properties") or {}).get(prop, {}))
                if prop not in member.get("required", []):
                    break
                if "const" in schema:
                    values.append(schema["const"])
                elif len(schema.get("enum") or []) == 1:
                    values.append(schema["enum"][0])
                else:
                    break
            else:
                if len(set(map(str, values))) == len(values):
                    return prop
        return None

    def component(self, key: str) -> str:
        """The class or alias for ``#/components/schemas/<key>``, generated on first use."""
        if key in self.component_names:
            name = self.component_names[key]
            self.depend(name)
            return name
        node = self.components.get(key, {})
        name = self.claim(pascal(key), pascal(key) + "Model")
        self.component_names[key] = name
        resolved = node
        if "allOf" in node:
            resolved = self.merge_all_of(node) or node
        for combinator in ("anyOf", "oneOf"):
            concrete = _concrete(node.get(combinator, []), self.deref)
            if len(concrete) == 1 and len(node[combinator]) > 1:
                only = self.deref(concrete[0])
                if only.get("properties") and self.component_key(concrete[0]) is None:
                    resolved = {
                        **only,
                        "description": node.get("description") or only.get("description"),
                    }
        is_object = (resolved.get("properties") is not None) and not any(
            c in resolved for c in ("oneOf", "anyOf")
        )
        outer = self.current_deps
        if is_object:
            self.build_model(name, resolved, "common", key)
        else:
            # Not an object: an enum, a union or a primitive, named for the reader.
            # The name is released so an enum or a union built below takes it
            # as its own, rather than claiming a second one beside it.
            deps: Set[str] = set()
            self.current_deps = deps
            self.taken.discard(name)
            self.own_name = name
            source, nullable, constraints = self.annotation(
                {k: v for k, v in node.items()}, key, key, "common"
            )
            self.own_name = None
            if source == name:
                # A discriminated union already claimed this name as its alias.
                self.current_deps = outer
                self.depend(name)
                return name
            self.taken.add(name)
            if constraints:
                source = f"Annotated[{source}, Field({_kwargs(constraints)})]"
            if nullable:
                source = f"Optional[{source}]"
            self.aliases[name] = AliasDef(name, source, "common", deps)
        self.current_deps = outer
        self.depend(name)
        return name

    def inline_model(
        self,
        node: Dict[str, Any],
        hint: str,
        parent: str,
        module: str,
        preferred: Optional[str] = None,
    ) -> str:
        shape = "model:" + _canonical(node)
        if shape in self.by_shape:
            name = self.by_shape[shape]
            self.depend(name)
            return name
        candidates = [c for c in (preferred,) if c and c not in self.spec_names]
        # The component being named keeps its name: a member of it that took the
        # name would make the component's union name itself (Notion's
        # `CheckboxPropertyFilter = Union[CheckboxPropertyFilter, ...]`).
        names = [c for c in (*candidates, *self.candidates(hint, parent)) if c != self.own_name]
        name = self.claim(*(names or [f"{self.own_name}Member"]))
        self.by_shape[shape] = name
        self.build_model(name, node, "common", None, origin=f"{parent}.{hint}")
        self.depend(name)
        return name

    def build_model(
        self,
        name: str,
        node: Dict[str, Any],
        module: str,
        component: Optional[str],
        origin: str = "",
    ) -> None:
        placeholder = ModelDef(name, "", [], module)
        self.models[name] = placeholder
        outer = self.current_deps
        deps: Set[str] = set()
        self.current_deps = deps
        # A nested object is not a multipart part, so a file inside one is not the
        # host's to pass (Jira's attachment `resource.file`): FromContext is read
        # at the top of a request only.
        multipart, self.multipart_now = self.multipart_now, False
        required = set(node.get("required") or [])
        fields = []
        for wire, prop in (node.get("properties") or {}).items():
            fdef = self.field(wire, prop, wire in required, name, module, location=None)
            fields.append(_unique(fdef, fields, wire))
        self.multipart_now = multipart
        self.current_deps = outer
        doc = (node.get("description") or node.get("title") or "").strip()
        if component:
            doc = doc or f"``{component}`` in the spec."
        placeholder.doc = doc or f"Declared inline in the spec: ``{origin}``."
        placeholder.fields = fields
        placeholder.deps = deps

    def same_value(self, tool: str, fields: List[FieldDef]) -> None:
        """A parameter and a body field of one name: one value, or two?

        No spec says. A Google discovery document implies it: Google binds path
        variables to fields of the request, so Cloud Storage's path ``bucket`` and
        the body's ``bucket`` are one value, as all 92 such pairs across fourteen
        Google APIs were. OpenAPI implies nothing, and GitHub's variable update
        takes ``name`` in the path and a new ``name`` in the body. So ``--same-value``
        decides, and the report says what it decided for every pair:

        * ``auto`` (the default): one value for a discovery document's path
          parameter, two for anything else, since taking two for one only makes the
          model copy a value, and taking one for two makes the operation impossible
          to express;
        * ``all`` or ``none``: one value, or two, for every pair;
        * names (``bucket,entity``): one value for those, two for the rest.

        One value is the parameter's field, which keeps its description and
        constraints word for word, with the body's ``Body`` marker added: the model
        fills it once and the runtime sends it to both. The body's own text is
        dropped, since "must match the bucket in the path" describes a second input
        the model no longer has. Two values are left to :meth:`apart`.
        """
        mode = str(self.args.same_value)
        named = set() if mode in ("auto", "all", "none") else set(mode.split(","))
        discovery = (self.spec.get("info") or {}).get("x-source-format") == "google-discovery"

        def shown(f: FieldDef) -> bool:
            return not any(m.startswith("Mode(") for m in f.markers)

        # The path's first, then the query's, then a header's: if two parameters
        # share the body field's name, the one the URL takes is the one it joins.
        params: Dict[str, FieldDef] = {}
        for location in _LOCATIONS:
            for f in fields:
                if f.location == location and shown(f):
                    params.setdefault(str(f.wire), f)
        for body in [f for f in fields if f.location == "Body" and shown(f)]:
            param = params.get(str(body.wire))
            if param is None:
                continue
            where = str(param.location).lower()
            if mode == "all" or body.wire in named:
                one, why = True, f"--same-value {mode}"
                self.same_value_named = getattr(self, "same_value_named", set()) | {body.wire}
            elif mode == "auto" and discovery and param.location == "Path":
                # A path variable is what Google binds to the request's field; a
                # query parameter of the same name may be the request's own field
                # beside the resource's, which the data did not cover.
                one, why = True, "a discovery document"
            else:
                one = False
                why = "--same-value none" if mode == "none" else "the spec does not say"
            if not one:
                self.note(
                    _SAME_VALUE,
                    f"{tool}.{body.wire}: two fields, {where} and body ({why}; "
                    f"--same-value {body.wire} if they are one value)",
                )
                continue
            fields.remove(body)
            if body.required and not param.required:
                # The body needs it, so the one field does: an optional query
                # parameter the body requires is required.
                param.required = True
                if param.annotation.startswith("Optional[") and param.annotation.endswith("]"):
                    param.annotation = param.annotation[len("Optional[") : -1]
            marker = next(m for m in body.markers if m.startswith("Body("))
            at = next(i for i, m in enumerate(param.markers) if m.split("(")[0] in _LOCATIONS)
            param.markers.insert(at + 1, marker)
            self.note(_SAME_VALUE, f"{tool}.{body.wire}: one field, {where} and body ({why})")

    def apart(self, tool: str, fields: List[FieldDef]) -> None:
        """Inputs the model would see under one name, each offered under its own.

        GitHub's ``PATCH .../actions/variables/{name}`` takes the variable's ``name``
        in the path and its new ``name`` in the body. A JSON schema holds one
        property per name, so of the fields the model would see under one name, the
        one in the first location keeps it — path, query, header, body, in that
        order, since a path placeholder is the URL's — and each other becomes
        ``<location>_<name>``, still sent under the API's name (``WireName(...,
        wire_only=True)``, or its ``Header``). A ``Gloss`` on each says which is which.

        Grouped by the name the model sees, not the wire name: a ``Prefer`` header
        and a ``prefer`` query parameter are two keys on the wire and one name to the
        model, and so are ``user_id`` and ``userId``. A field the model is never
        shown (server-set, deprecated) cannot clash and is left alone.
        """
        order = {"Path": 0, "Query": 1, "Header": 2, "Body": 3}
        groups: Dict[str, List[FieldDef]] = {}
        for f in fields:
            if f.wire is None or f.location not in order:
                continue
            if any(m.startswith("Mode(") for m in f.markers):
                continue
            groups.setdefault(_shown(f), []).append(f)
        taken = {f.name for f in fields}
        for shown, group in groups.items():
            if len(group) < 2:
                continue
            # Stable: within one location, the spec's order decides.
            group.sort(key=lambda f: order[str(f.location)])
            kept, renamed = group[0], group[1:]
            kept_where = str(kept.location).lower()
            for f in renamed:
                where = str(f.location).lower()
                base = f"{where}_{snake(str(f.wire))}"
                new, n = base, 2
                while new in taken:
                    new, n = f"{base}_{n}", n + 1
                taken.discard(f.name)
                taken.add(new)
                f.name = new
                f.markers = [m for m in f.markers if not m.startswith("WireName(")]
                if f.location != "Header":
                    f.markers.append(f"WireName({_quoted(f.wire)}, wire_only=True)")
                other = (
                    f"`{shown}` is the one in the {kept_where}."
                    if kept.wire == shown and kept.location != f.location
                    else f"`{shown}` sends `{kept.wire}` in the {kept_where}."
                )
                f.markers.append(call("Gloss", f"Sent as `{f.wire}` in the {where}. {other}"))
            others = "; ".join(
                f"`{_shown(f)}` is the `{f.wire}` in the {str(f.location).lower()}" for f in renamed
            )
            kept.markers.append(call("Gloss", f"The `{kept.wire}` in the {kept_where}; {others}."))
            self.note(
                "Inputs the model would see under one name (renamed for the model)",
                f"{tool}: {shown} -> {', '.join(f.name for f in renamed)}",
            )

    def field(
        self,
        wire: str,
        prop: Dict[str, Any],
        required: bool,
        parent: str,
        module: str,
        location: Optional[str],
        header: Optional[str] = None,
        description: Optional[str] = None,
    ) -> FieldDef:
        case = self.query_case if location == "Query" else self.case
        name, wire_name = python_name(wire, case)
        if location in ("Path", "Header"):
            wire_name = None  # the URL template and Header() carry those names
        resolved = self.deref(prop) if isinstance(prop, dict) else {}
        desc = description or _description(prop) or _description(resolved)
        annotation, nullable, constraints = self.annotation(prop, wire, parent, module)
        if location == "Header" and annotation.startswith("List["):
            # One value per header, and OpenAPI's `simple` style spells a list as one
            # comma-joined string (OpenAI's `OpenAI-Beta`), which is what it becomes.
            annotation, constraints = "str", {}
            self.note(
                "Headers that take a list (drafted as one comma-joined string)", f"{parent}.{wire}"
            )
        markers: List[str] = []
        deprecated = bool(prop.get("deprecated") or resolved.get("deprecated"))
        output_only = bool(desc and _OUTPUT_ONLY.search(desc))
        # A parameter is the caller's to give, whatever its schema says: GitHub's
        # `alert_number` is a shared schema marked `readOnly` because responses
        # carry it, and a Vertex AI path `name` reuses its resource field's "Output
        # only." text. Withheld, the route could never be filled. And a path
        # parameter is never withheld at all, deprecated or not: the URL needs it.
        is_parameter = location in ("Path", "Query", "Header")
        if is_parameter:
            output_only = False
        if location == "Path":
            deprecated = False
        if not is_parameter and (prop.get("readOnly") or resolved.get("readOnly") or output_only):
            # Google writes "Output only." where the spec does not mark the field
            # readOnly: a converted discovery document leaves most of them unmarked.
            markers.append('Mode("response_only")')
            required = False
            if output_only and not (prop.get("readOnly") or resolved.get("readOnly")):
                self.note("Described as output only (withheld)", f"{parent}.{wire}")
        elif desc and _READ_ONLY.search(desc):
            # Anything less certain is the reviewer's: "whether to set the branch as
            # read-only" is a field you write, and "read-only except on create" is
            # one you write once.
            self.note('Described as read-only (check: Mode("response_only")?)', f"{parent}.{wire}")
        if deprecated:
            markers.append('Mode("disabled")')
            required = False
            self.note('Deprecated (withheld with Mode("disabled"))', f"{parent}.{wire}")
        if resolved.get("format") == "byte" and annotation == "str":
            markers.append('Format("base64")')
            self.note('Base64 fields (Format("base64"): the model sends text)', f"{parent}.{wire}")
        if location:
            markers.append(
                f"Header({_quoted(header)})" if location == "Header" else f"{location}()"
            )
        if wire_name:
            markers.append(f"WireName({_quoted(wire_name)})")
        alias = self.aliases.get(annotation)
        if _names_upload(annotation) or (alias and _names_upload(alias.source)):
            # A file is never the model's to fill in: the host passes it, whether
            # the field names `Upload` or an alias that holds one.
            markers.append("FromContext()")
        # The spec's default, told to the model rather than sent: a ServerDefault,
        # the spec's own value, so the description stays the spec's own words.
        # An empty string is not worth a sentence: "Defaults to `` when omitted".
        default = prop.get("default", resolved.get("default"))
        if default not in (None, "") and not required and not (desc and "default" in desc.lower()):
            markers.append(f"ServerDefault({default!r})")
        if nullable and desc and _NULL_HINT.search(desc) and not required:
            self.note(
                "Says to send null, which Charter never sends (unset fields are omitted)",
                f"{parent}.{wire}",
            )
        if nullable and required:
            self.note("Required but nullable (sent as required, never null)", f"{parent}.{wire}")
        if location and not (desc or "").strip() and "$ref" not in prop:
            self.note(
                "Undescribed parameters (the model fills these blind; add an Undocumented)",
                f"{parent}.{wire}",
            )
        if desc and re.search(
            r"\bnot be (used|combined) with\b|can't be combined|"
            r"cannot be used with|mutually exclusive|only one of",
            desc,
            re.I,
        ):
            self.note(
                "Cross-field rules in prose (ConflictsWith or a validator)",
                f"{parent}.{wire}: {desc[:110]}",
            )
        if not required and annotation != "None":
            annotation = f"Optional[{annotation}]"
        return FieldDef(
            name, annotation, required, desc, constraints, markers, wire=wire, location=location
        )

    # ----- operations -----

    def operations(self) -> Iterable[Tuple[str, str, Dict[str, Any], Dict[str, Any]]]:
        for path, item in (self.spec.get("paths") or {}).items():
            for method, op in item.items():
                if method in _SKIPPED_METHODS:
                    self.note("Not expressed", f"{method.upper()} {path}: Charter has no {method}")
                if method in METHODS:
                    yield path, method, op, item

    def tool_name(self, path: str, method: str, op: Dict[str, Any]) -> str:
        if op.get("operationId") and not self.args.names_from_paths:
            return snake(op["operationId"])
        trimmed = re.sub(self.args.strip_prefix, "/", path)
        segments = [s for s in trimmed.split("/") if s and not s.startswith("{")]
        return snake("_".join(segments)) or "root"

    def survey_parameters(self) -> None:
        """Report what every operation declares: a system parameter, not an argument.

        Google's converted specs put `alt`, `fields`, `prettyPrint`, `quotaUser`
        and the rest on every operation; ElevenLabs puts its key there. The
        reviewer drops them with --drop-param, which a redraft then repeats.
        """
        counts: Dict[str, int] = {}
        fixed: Dict[Tuple[str, str, str], int] = {}
        total = 0
        for _path, _method, op, item in self.operations():
            total += 1
            seen = set()
            for param in list(item.get("parameters", [])) + list(op.get("parameters", [])):
                param = self.deref(param)
                where, wire = param.get("in", ""), param.get("name", "")
                value = _single_value(self.deref(param.get("schema") or {}))
                if where in ("query", "header") and value is not None:
                    key = (where, wire, value)
                    fixed[key] = fixed.get(key, 0) + 1
                # A path parameter is the shape of the URL, and a credential is
                # dropped on its own: neither is a switch to report.
                if where in ("query", "header") and not _is_credential(where, wire):
                    seen.add(wire)
            for wire in seen:
                counts[wire] = counts.get(wire, 0) + 1
        # One value, on every operation: Notion's `Notion-Version`. A constant is the
        # factory's to send, and a field the model must fill with the only value
        # there is only spends its attention.
        for (where, wire, value), count in fixed.items():
            if count == total:
                self.constants[(where, wire)] = value
                self.note("Constants (sent on every call by the factory)", f"{wire}: {value}")
        if total < 3:
            return
        for wire, count in counts.items():
            if (
                count == total
                and wire not in self.dropped
                and wire.lower() != (self.args.token_header or "").lower()
            ):
                self.note(
                    "On every operation (a system parameter? drop it with --drop-param)", wire
                )

    def build_tools(self) -> None:
        names: Dict[str, Tuple[str, str]] = {}
        planned = []
        for path, method, op, item in self.operations():
            name = self.tool_name(path, method, op)
            if name in names:
                other_path, other_method = names[name]
                renamed = (
                    f"{name}_{method}"
                    if other_method != method
                    else snake(f"{name}_{path.strip('/').split('/')[0]}")
                )
                # The fallback can clash too (Granola's spec gave two operations the
                # same one), so it is numbered until it is free.
                n = 2
                candidate = renamed
                while candidate in names:
                    candidate = f"{renamed}_{n}"
                    n += 1
                name = candidate
                self.note("Renamed to avoid a clash", f"{method.upper()} {path} -> {name}")
            if not re.match(r"[a-z_][a-z0-9_]*$", name) or keyword.iskeyword(name):
                name = f"op_{name}" if not name[0].isalpha() else f"{name}_"
            names[name] = (path, method)
            planned.append((name, path, method, op, item))

        for name, path, method, op, item in planned:
            self.build_tool(name, path, method, op, item)

    def build_tool(
        self, name: str, path: str, method: str, op: Dict[str, Any], item: Dict[str, Any]
    ) -> None:
        self.multipart_now = False
        held = self.held_operation(name, path, method, op, item)
        if held is not None:
            # Decided before anything is drafted for it: no model, no class name
            # taken, and no note about a tool that is not there.
            self.held_operations.append(held)
            self.note("Operations not drafted (in the module, for the review)", name)
            return
        # Untagged, an operation is filed under its first segment past the version.
        trimmed = re.sub(self.args.strip_prefix, "/", path)
        segments = [p for p in trimmed.split("/") if p and not p.startswith("{")]
        tag = ((op.get("tags") or [None])[0]) or (segments[0] if segments else "operations")
        module = snake(tag)
        if module[0].isdigit():
            # DigitalOcean's `1-Click Applications`: a module cannot start with one.
            module = "n" + module
        if keyword.iskeyword(module):
            # Perplexity's `async`.
            module += "_"
        if module in ("common", "types"):
            module += "_ops"
        request = self.claim(pascal(name) + "Request")
        summary = (op.get("summary") or "").strip()
        description = (op.get("description") or "").strip()
        reference = self.reference(path, method)

        fields: List[FieldDef] = []
        held: List[str] = []
        deps: Set[str] = set()
        self.current_deps = deps
        params: Dict[Tuple[str, str], Dict[str, Any]] = {}
        for param in list(item.get("parameters", [])) + list(op.get("parameters", [])):
            param = self.deref(param)
            where, wire = param.get("in", ""), param.get("name", "")
            if where == "header":
                # A header's name is not case-sensitive: Mollie declares both
                # `Idempotency-Key` and `idempotency-key`, which are one header.
                for key in [k for k in params if k[0] == "header" and k[1].lower() == wire.lower()]:
                    del params[key]
            params[(where, wire)] = param
        # The URL the tool calls: the path, or a discovery document's own when the
        # operation is keyed by something else (see discovery_to_openapi3).
        called = str(op.get("x-url") or path)
        url = called
        for (where, wire), param in params.items():
            schema = param.get("schema") or {}
            if where == "cookie":
                self.note("Not expressed", f"{name}: cookie parameter {wire!r} is not sent")
                continue
            location = {"path": "Path", "query": "Query", "header": "Header"}.get(where)
            if location is None:
                continue
            if where == "path" and "{" + wire + "}" not in called:
                # Strava declares `weight` in the path of `PUT /athlete`, and Miro its
                # `board_id` beside a path that spells the slot another way: a Path()
                # field must fill a placeholder, or the tool is refused when built,
                # and where else it goes is the review's to say. The declaration is
                # kept whole, in the model and the report, for that.
                declared = _declaration(
                    wire, param, schema, f"the path of {method.upper()} {called}", self.declared
                )
                held.append(declared)
                self.note(
                    "Path parameters the path does not name (in the model, to place)",
                    f"{name}: {declared}",
                )
                continue
            if where == "header" and wire.lower() in _DERIVED_HEADERS:
                # The HTTP client's to set from the request it sends (Vercel declares
                # `Content-Length` as a parameter), or the credential's.
                continue
            if where == "header" and wire.lower() == (self.args.token_header or "").lower():
                # The credential, declared as a parameter rather than a scheme.
                continue
            if wire in self.dropped or (where, wire) in self.constants:
                continue
            if _is_credential(where, wire):
                # A model must never be asked for a credential. Slack's spec declares
                # `token` on every operation, and a converted Google one
                # `access_token` and `oauth_token`: each the factory's to send.
                if wire not in self.credentials_seen:
                    self.credentials_seen.add(wire)
                    self.note("Credential parameters (dropped: the factory sends it)", wire)
                continue
            if param.get("deprecated"):
                schema = {**schema, "deprecated": True}
            shape = self.shape(schema) if where in ("query", "path") else None
            items = self.shape(self.deref(schema).get("items") or {}) if shape == "array" else None
            if where == "path" and (shape == "object" or items == "object"):
                # Trello's `idOrganizations` is "an array of IDs" whose items its
                # spec types as Organization objects. A path holds text, a list of
                # it comma-joined: drafted so, the declaration kept for the review.
                held.append(
                    _object_in_path(wire, schema, self.deref, method, called, shape, self.declared)
                )
                self.note(
                    "Objects declared in a path (drafted as text, the declaration in the model)",
                    f"{name}: {wire}",
                )
                text: Dict[str, Any] = {"type": "string"}
                schema = {"type": "array", "items": text} if shape == "array" else text
                shape = "array" if shape == "array" else None
            if shape is not None and where == "query":
                self.spelled(name, wire, param, shape)
            elif shape is not None and (
                shape == "object" or param.get("style") not in (None, "simple")
            ):
                # A list in a path is comma-joined, OpenAPI's `simple` style; its
                # `label` and `matrix` styles, and an object there, are not.
                style, explode = param.get("style") or "simple", bool(param.get("explode"))
                self.unsendable.setdefault((f"{wire} (path)", shape, style, explode), []).append(
                    name
                )
            fdef = self.field(
                wire,
                schema,
                bool(param.get("required")) or where == "path",
                request,
                module,
                location,
                header=wire if where == "header" else None,
                description=param.get("description") or schema.get("description"),
            )
            fdef = _unique(fdef, fields, wire)
            if where == "path" and param.get("allowReserved"):
                # A value that keeps its slashes: Google's `{+name}`, which is
                # `projects/p/locations/l` rather than one segment.
                fdef.markers[fdef.markers.index("Path()")] = "Path(allow_slash=True)"
            if where == "path":
                url = url.replace("{" + wire + "}", "{" + fdef.name + "}")
            fields.append(fdef)

        # A placeholder the spec never declares as a parameter. The URL still needs
        # a value for it, so it is a required string, and the reviewer is told: a
        # tool whose route names something no field fills is refused when built.
        declared = {wire for (where, wire) in params if where == "path"}
        for wire in re.findall(r"\{([^}]+)\}", called):
            if wire in declared:
                continue
            fdef = _unique(
                self.field(wire, {"type": "string"}, True, request, module, "Path"), fields, wire
            )
            url = url.replace("{" + wire + "}", "{" + fdef.name + "}")
            fields.append(fdef)
            self.note(
                "Path placeholders the spec does not declare (drafted as required strings)",
                f"{name}: {{{wire}}}",
            )

        body_format = None
        body = self.deref(op.get("requestBody") or {})
        content = body.get("content") or {}
        if content:
            media, media_def = _pick_media(content)
            if len(content) > 1:
                listed = ", ".join(list(content)[:3]) + (
                    f" and {len(content) - 3} more" if len(content) > 3 else ""
                )
                self.note(
                    "Several body media types (one is declared)", f"{name}: {listed} -> {media}"
                )
            schema = media_def.get("schema") or {}
            if "form-urlencoded" in media:
                body_format = "form"
            elif "multipart" in media:
                body_format = "multipart"
            elif "json" not in media and self.deref(media_def.get("schema") or {}).get(
                "properties"
            ):
                # An object under an upload media type: a converted Google spec lists
                # only `message/rfc822` and the like for Gmail's send, each with the
                # JSON `Message` schema, which is what the non-upload route takes.
                self.note(
                    "Object schemas under a non-JSON media type (declared as JSON)",
                    f"{name}: {media}",
                )
                media = "application/json"
            self.multipart_now = body_format == "multipart"
            body_required = bool(body.get("required"))
            resolved = self.deref(schema)
            if "allOf" in resolved:
                resolved = self.merge_all_of(resolved) or resolved
            if body_format == "form":
                # A urlencoded body spells its lists as the query does, and an
                # `encoding` says how where it is not the default; multipart's
                # `style` is ignored, as OpenAPI says.
                properties = resolved.get("properties") or {}
                for prop, encoding in (media_def.get("encoding") or {}).items():
                    shape = self.shape(properties.get(prop) or {})
                    if shape is not None and ("style" in encoding or "explode" in encoding):
                        self.spelled(name, prop, encoding, shape)
            is_json = "json" in media or "form" in media
            alternatives = _required_alternatives(resolved)
            if alternatives:
                # GitHub's reviewer request: properties, plus `anyOf: [{required:
                # [reviewers]}, {required: [team_reviewers]}]`. The members only say
                # which fields must appear, so the body is the properties, and the
                # rule goes to the review.
                resolved = {k: v for k, v in resolved.items() if k not in ("anyOf", "oneOf")}
                self.note(
                    "Cross-field rules in prose (ConflictsWith or a validator)",
                    f"{name}: one of these must be sent: "
                    + "; ".join(" and ".join(group) for group in alternatives),
                )
            # A body declared with no schema at all (GitHub's `repos/get-content`
            # lists `application/json` and nothing in it) has nothing to send either.
            empty = not schema or (
                resolved.get("type") == "object"
                and not any(
                    resolved.get(k)
                    for k in ("properties", "additionalProperties", "oneOf", "anyOf")
                )
            )
            if is_json and empty:
                # An object with nothing in it (FastAPI writes one for a route whose
                # body parameters are all hidden): there is nothing for the model to send.
                self.note("Empty bodies (nothing declared, nothing sent)", name)
            elif (
                is_json
                and resolved.get("properties")
                and not any(c in resolved for c in ("oneOf", "anyOf"))
                and self.polymorphic(self.component_key(schema) or "") is None
            ):
                required = set(resolved.get("required") or [])
                if method == "patch" and required:
                    # A PATCH merges, so its body mandates nothing — the resource's
                    # required list is about creating it, not about changing it.
                    self.note(
                        "PATCH body fields made optional (a patch mandates nothing)",
                        f"{name}: {', '.join(sorted(required))}",
                    )
                    required = set()
                for wire, prop in resolved["properties"].items():
                    fdef = self.field(wire, prop, wire in required, request, module, "Body")
                    fields.append(_unique(fdef, fields, wire))
                # A lone Body() field whose value is a list or an object *becomes*
                # the body. These are named properties of an object, so the one
                # that stands alone keeps its key: {"emails": [...]}, not [...].
                lone = [f for f in fields if "Body()" in f.markers]
                if len(lone) == 1:
                    lone[0].markers[lone[0].markers.index("Body()")] = "Body(envelop=True)"
            elif is_json:
                hint = "body"
                annotation, nullable, constraints = self.annotation(
                    schema, hint, pascal(name), module
                )
                marker = "Body()"
                markers = [marker]
                fields.append(
                    FieldDef(
                        "body",
                        annotation if body_required else f"Optional[{annotation}]",
                        body_required,
                        body.get("description") or resolved.get("description"),
                        constraints,
                        markers,
                    )
                )
                described = body.get("description") or resolved.get("description")
                if not described:
                    self.note(
                        "Undescribed parameters (the model fills these blind; add an Undocumented)",
                        f"{request}.body",
                    )
            else:
                fields.append(
                    FieldDef(
                        "body",
                        "str" if body_required else "Optional[str]",
                        body_required,
                        body.get("description") or resolved.get("description"),
                        {},
                        [f"Body(media_type={_quoted(media)})"],
                    )
                )
                self.note(
                    "Raw bodies (Body(media_type=...); check what the model should send)",
                    f"{name}: {media}",
                )
        self.same_value(name, fields)
        self.apart(name, fields)
        self.current_deps = None

        doc_lines = [summary or name]
        if description and description != summary:
            doc_lines += ["", description]
        doc_lines += ["", f"API Reference: {reference}"]
        self.models[request] = ModelDef(
            request, "\n".join(doc_lines), fields, module, deps, held=held
        )

        paginated = self.paginates(op, fields)
        tool_description = description or summary or name
        if not description:
            self.note("Operations with only a summary to describe them", name)
        self.tools.append(
            ToolDef(
                name=name,
                request=request,
                module=module,
                method=method.upper(),
                url=url.lstrip("/"),
                description=tool_description,
                action_label=summary or name.replace("_", " ").capitalize(),
                paginated=paginated,
                body_format=body_format,
                scopes=self.scopes(op),
                reference=reference,
                static_query=op.get("x-static-query"),
            )
        )

    def held_operation(
        self, name: str, path: str, method: str, op: Dict[str, Any], item: Dict[str, Any]
    ) -> Optional[str]:
        """Why no tool here could send ``op`` as declared, and the declaration whole;
        None for an operation that drafts.

        Jira's attachment upload is a multipart body of `array` of MultipartFile,
        Spring's class: a list or a plain value names no part, and a tool without its
        body would send the wrong request. (An object names its parts, free-form or
        one of a union's: those send.)
        """
        body = self.deref(op.get("requestBody") or {})
        content = body.get("content") or {}
        if not content:
            return None
        media, media_def = _pick_media(content)
        if "form-urlencoded" in media or "multipart" not in media:
            return None
        schema = media_def.get("schema") or {}
        resolved = self.deref(schema)
        if "allOf" in resolved:
            resolved = self.merge_all_of(resolved) or resolved
        if _names_parts(resolved, self.deref):
            return None
        listed = _component_name(resolved.get("items"))
        described = (
            f"an array of {listed}"
            if resolved.get("type") == "array" and listed
            else self.declared(schema)
        )
        # The operation as the spec declares it, all a tool needs: its parameters,
        # the path's and its own, which replaces one of the path's by the same name
        # and place, as OpenAPI says; its body; not its responses, which no request
        # reads, nor the vendor's `x-` extensions (code samples), which no tool does.
        parameters: Dict[Tuple[str, str], Dict[str, Any]] = {}
        for param in [*item.get("parameters", []), *op.get("parameters", [])]:
            param = self.deref(param)
            parameters[(str(param.get("in")), str(param.get("name")))] = param
        declared = {k: v for k, v in op.items() if k != "responses" and not k.startswith("x-")}
        declared["parameters"] = list(parameters.values())
        declared["requestBody"] = body
        # The path the spec keys it by, query constants and all (`?beta=true`).
        called = str(op.get("x-url") or path)
        if op.get("x-static-query"):
            called += "?" + urllib.parse.urlencode(op["x-static-query"])
        return (
            f"{method.upper()} {called} ({name}): a multipart body that names no parts, "
            f"{described}. Declared: {self.declared(declared)}"
        )

    def reference(self, path: str, method: str) -> str:
        template = self.args.reference_url
        if not template:
            return self.args.source
        slug = path.strip("/").replace("/", "-").replace("{", "").replace("}", "")
        return template.format(method=method, path=path, slug=slug)

    def paginates(self, op: Dict[str, Any], fields: List[FieldDef]) -> bool:
        if not self.args.cursor_param:
            return False
        if not any(f.name == snake(self.args.cursor_param) for f in fields):
            return False
        response = self.deref((op.get("responses") or {}).get("200") or {})
        content = response.get("content") or {}
        if not content:
            return False
        _, media_def = _pick_media(content)
        schema = self.deref(media_def.get("schema") or {})
        if "allOf" in schema:
            schema = self.merge_all_of(schema) or schema
        top = self.args.cursor_field.split(".")[0]
        return top in (schema.get("properties") or {})

    def scopes(self, op: Dict[str, Any]) -> Optional[List[List[str]]]:
        requirements = op.get("security", self.spec.get("security"))
        if not requirements:
            return None
        schemes = (self.spec.get("components") or {}).get("securitySchemes") or {}
        alternatives: List[List[str]] = []
        for requirement in requirements:
            for scheme_name, scope_list in requirement.items():
                if (schemes.get(scheme_name) or {}).get("type") in ("oauth2", "openIdConnect"):
                    # Two OAuth schemes with the same scopes (Google's, converted:
                    # an implicit flow and a code flow) are one requirement, not two.
                    scopes = list(dict.fromkeys(scope_list or []))
                    if scopes not in alternatives:
                        alternatives.append(scopes)
        return alternatives or None


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


# A credential spelled as a parameter. Headers are matched by name alone, since a
# header is rarely data; a query parameter only by the unambiguous names, because
# `key` and `token` are also a sort key, a cache key and a pagination token.
# Headers a schema field may not set (`charter.types.markers`), and `accept`, which
# the runtime sends itself.
_DERIVED_HEADERS = {
    "authorization",
    "proxy-authorization",
    "cookie",
    "host",
    "content-length",
    "content-type",
    "transfer-encoding",
    "connection",
    "accept",
}
_CREDENTIAL_HEADERS = {"authorization", "token", "apikey", "xapikey", "accesstoken", "xauthtoken"}
_CREDENTIAL_QUERY = {"accesstoken", "oauthtoken", "apikey"}


def _is_credential(where: str, wire: str) -> bool:
    folded = re.sub(r"[^a-z]", "", wire.lower())
    if where == "header":
        return folded in _CREDENTIAL_HEADERS
    return where == "query" and folded in _CREDENTIAL_QUERY


def _single_value(schema: Dict[str, Any]) -> Optional[str]:
    """The only value a parameter accepts, as text, or None."""
    if "const" in schema and isinstance(schema["const"], (str, int, float)):
        return str(schema["const"])
    enum = schema.get("enum")
    if isinstance(enum, list) and len(enum) == 1 and isinstance(enum[0], (str, int, float)):
        return str(enum[0])
    return None


def _is_null(node: Dict[str, Any]) -> bool:
    return node.get("type") == "null" or node.get("enum") == [None]


# What makes an object schema more than a bare "nullable object".
_OBJECT_CONTENT = ("properties", "additionalProperties", "allOf", "anyOf", "oneOf", "enum", "const")


def _concrete(members: List[Dict[str, Any]], deref: Callable[[Any], Dict[str, Any]]) -> List[Any]:
    """A union's members that are not null.

    Graph spells "X or null" as ``anyOf`` of X and ``{type: object, nullable:
    true}``, since OpenAPI 3.0 cannot mark a ``$ref`` nullable. Beside a concrete
    member that bare object is the null: read as an object, it typed 10,659 Graph
    fields ``Union[X, Dict[str, Any]]``, and any mapping passed for X. Alone, it
    is a free-form object and stays one.
    """
    concrete = [m for m in members if not _is_null(deref(m))]

    def placeholder(node: Dict[str, Any]) -> bool:
        return (
            node.get("nullable") is True
            and node.get("type") == "object"
            and not any(k in node for k in _OBJECT_CONTENT)
        )

    kept = [m for m in concrete if not placeholder(deref(m))]
    return kept if kept else concrete


def _type_has_null(node: Dict[str, Any]) -> bool:
    types = node.get("type")
    return isinstance(types, list) and "null" in types


def _description(node: Any) -> Optional[str]:
    """A node's description, or its lone non-null member's (``anyOf: [X, null]``)."""
    if not isinstance(node, dict):
        return None
    if node.get("description"):
        return node["description"]
    for combinator in ("anyOf", "oneOf"):
        concrete = _concrete(node.get(combinator, []), lambda m: m)
        texts = [_description(m) for m in concrete]
        # Every member described, and none of them objects (whose descriptions
        # are their own classes' docstrings): the members' texts, one per line.
        if concrete and all(texts) and not any(m.get("properties") for m in concrete):
            return "\n".join(dict.fromkeys(t for t in texts if t))
    return None


_SAME_VALUE = "A parameter and a body field of one name (one value, or two?)"
_LOCATIONS = ("Path", "Query", "Header")

_WIRE_NAME = re.compile(r'^WireName\("((?:[^"\\]|\\.)*)"\)$')


def _shown(fdef: FieldDef) -> str:
    """The name the model sees a field under, by the rule ``create_llm_schema``
    applies: its ``WireName`` unless that is ``wire_only``, else its name in
    pydantic's camelCase."""
    for marker in fdef.markers:
        match = _WIRE_NAME.match(marker)
        if match:
            return match.group(1)
    return _model_camel(_model_snake(fdef.name))


def _unique(fdef: FieldDef, fields: List[FieldDef], wire: str) -> FieldDef:
    """Two wire names that snake to one field name: the second keeps its spelling."""
    taken = {f.name for f in fields}
    if fdef.name not in taken:
        return fdef
    n = 2
    while f"{fdef.name}_{n}" in taken:
        n += 1
    fdef.name = f"{fdef.name}_{n}"
    if not any(m.startswith("WireName(") for m in fdef.markers):
        fdef.markers.append(f"WireName({_quoted(wire)})")
    return fdef


def _labels(members: List[Dict[str, Any]]) -> Optional[List[str]]:
    """A name for each member of an undiscriminated union, from a constant it carries.

    The first property every member pins to a constant; two members pinned to
    the same value are numbered. ``None`` when no property does.
    """
    first = members[0].get("properties") or {}
    for prop in first:
        labels = []
        for member in members:
            schema = (member.get("properties") or {}).get(prop) or {}
            options = schema.get("anyOf") or schema.get("oneOf") or [schema]
            pinned = [o.get("const", (o.get("enum") or [None])[0]) for o in options]
            value = pinned[0] if all(v is not None for v in pinned) else None
            if value is None:
                break
            labels.append(str(value))
        else:
            seen: Dict[str, int] = {}
            out = []
            for label in labels:
                seen[label] = seen.get(label, 0) + 1
                out.append(label if seen[label] == 1 else f"{label}_{seen[label]}")
            return out
    return None


def _literal(value: Any) -> str:
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, (int, float)):
        return repr(value)
    return json.dumps(str(value), ensure_ascii=False)


def _canonical(node: Any) -> str:
    return json.dumps(node, sort_keys=True, ensure_ascii=False)


@functools.cache
def _javascript_literal(pattern: str) -> Optional[str]:
    """``pattern`` read as the JavaScript literal it is written as, or None.

    Zeplin's `/^[0-9a-f]{24}$/i` and UptimeRobot's `/^\\d{1,20}$/` are literals,
    slashes and flags, and Teable's `^[a-z_]\\w{0,62}$/i` is the closing half of
    one. Read as written, each matches nothing: a `^` after a character, or a `$`
    before one, cannot hold. So only a pattern that could match nothing is
    read this way, as its body with the `i`, `m` and `s` flags it names.
    """
    whole = re.fullmatch(r"/(\^.*|.*\$)/([dgimsuyv]*)", pattern, re.S)
    half = re.fullmatch(r"(.*\$)/([dgimsuyv]*)", pattern, re.S)
    found = whole or half
    if not found:
        return None
    body, flags = found.group(1), found.group(2)
    inline = "".join(f for f in "ims" if f in flags)
    return (f"(?{inline})" if inline else "") + body


def _pattern_compiles(pattern: str) -> bool:
    """Whether pydantic, which compiles a ``pattern`` with Rust's regex engine, takes it."""
    from pydantic import Field, TypeAdapter
    from pydantic_core import SchemaError

    try:
        TypeAdapter(Annotated[str, Field(pattern=pattern)])
    except (SchemaError, ValueError):
        return False
    return True


def _constraints(node: Dict[str, Any], kind: str) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    if kind == "string":
        if "minLength" in node:
            out["min_length"] = node["minLength"]
        if "maxLength" in node:
            out["max_length"] = node["maxLength"]
        if "pattern" in node:
            out["pattern"] = node["pattern"]
    elif kind == "array":
        if "minItems" in node:
            out["min_length"] = node["minItems"]
        if "maxItems" in node:
            out["max_length"] = node["maxItems"]
    elif kind == "number":
        for spec_key, py_key in (("minimum", "ge"), ("maximum", "le")):
            if spec_key in node and not isinstance(node[spec_key], bool):
                out[py_key] = node[spec_key]
        # 3.0 spells an exclusive bound as a boolean beside minimum/maximum.
        if node.get("exclusiveMinimum") is True and "ge" in out:
            out["gt"] = out.pop("ge")
        elif isinstance(node.get("exclusiveMinimum"), (int, float)) and not isinstance(
            node.get("exclusiveMinimum"), bool
        ):
            out["gt"] = node["exclusiveMinimum"]
        if node.get("exclusiveMaximum") is True and "le" in out:
            out["lt"] = out.pop("le")
        elif isinstance(node.get("exclusiveMaximum"), (int, float)) and not isinstance(
            node.get("exclusiveMaximum"), bool
        ):
            out["lt"] = node["exclusiveMaximum"]
    return out


def _kwargs(constraints: Dict[str, Any]) -> str:
    parts = []
    for key, value in constraints.items():
        if key == "pattern":
            parts.append(f"pattern={_raw(value)}")
        else:
            parts.append(f"{key}={value!r}")
    return ", ".join(parts)


def _raw(pattern: str) -> str:
    # Auth0's and incident.io's `^[^\\u0000]*$` holds a NUL once read, which a raw
    # string cannot escape and Python refuses in source.
    if '"' not in pattern and not pattern.endswith("\\") and pattern.isprintable():
        return f'r"{pattern}"'
    return json.dumps(pattern)


def _quoted_behind(names: Iterable[str], rendered: Dict[str, str]) -> Set[str]:
    """Every name quoted in the aliases ``names`` hold, however deep they nest."""
    quoted: Set[str] = set()
    seen: Set[str] = set()
    stack = [n for n in names if n in rendered]
    while stack:
        name = stack.pop()
        if name in seen:
            continue
        seen.add(name)
        source = rendered[name]
        quoted.update(re.findall(r'"([A-Za-z_]\w*)"', source))
        stack += [n for n in re.findall(r"[A-Za-z_]\w*", source) if n in rendered]
    return quoted


def _quoted(text: str) -> str:
    """``text`` as a Python string literal, whatever it holds: Aiven names a field
    `\\`, and quoted as it stood that ended the string early."""
    return json.dumps(text, ensure_ascii=False)


def _required_alternatives(node: Dict[str, Any]) -> Optional[List[List[str]]]:
    """The field sets of an ``anyOf``/``oneOf`` that only says which fields must
    appear, beside an object's ``properties``; None for any other combinator."""
    if not node.get("properties"):
        return None
    for combinator in ("anyOf", "oneOf"):
        members = node.get(combinator)
        if members and all(
            isinstance(m, dict) and m.get("required") and set(m) <= {"required", "description"}
            for m in members
        ):
            return [list(m["required"]) for m in members]
    return None


def _is_file(node: Dict[str, Any]) -> bool:
    return node.get("type") == "string" and bool(
        node.get("format") == "binary" or node.get("contentMediaType")
    )


def _is_text(node: Dict[str, Any]) -> bool:
    return node.get("type") == "string" and not _is_file(node) and "enum" not in node


def _pick_media(content: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    for preferred in ("application/json", "json", "form-urlencoded", "multipart"):
        for media, media_def in content.items():
            if preferred in media:
                return media, media_def or {}
    media = next(iter(content))
    return media, content[media] or {}


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

HEADER = "# SPDX-FileCopyrightText: 2026 R28 AI, Inc.\n# SPDX-License-Identifier: Apache-2.0\n"


def _names_parts(node: Dict[str, Any], deref: Callable[[Dict[str, Any]], Dict[str, Any]]) -> bool:
    """Whether a multipart body's schema is a mapping of parts: an object, its parts
    declared or free-form, or a union of objects. A list or a plain value is not."""
    kinds = node.get("type")
    kinds = set(kinds) if isinstance(kinds, list) else {kinds}
    if kinds & {"array", "string", "integer", "number", "boolean"} and "object" not in kinds:
        return False
    members = [deref(m) for m in (node.get("oneOf") or node.get("anyOf") or [])]
    if members and "properties" not in node:
        return any(_names_parts(m, deref) for m in members)
    return True


def _mapped_key(target: Any) -> Optional[str]:
    """The component a discriminator's ``mapping`` value names: a reference into
    the spec's schemas, or a bare schema name. None for anything else."""
    target = str(target)
    prefix = "#/components/schemas/"
    if target.startswith(prefix):
        key = target[len(prefix) :]
    elif "#" not in target and "/" not in target:
        key = target
    else:
        return None
    return key.replace("~1", "/").replace("~0", "~")


def _tag_spelling(mapping: Dict[str, str]) -> Optional[Tuple[str, str]]:
    """What a mapping puts before and after each schema's name to make its tag, if
    it does the same for every one: ``("#", "")`` for Graph's; ``("", "")`` for no
    mapping. None where the tags are not spelled from the names."""
    found: Set[Tuple[str, str]] = set()
    for tag, key in mapping.items():
        at = tag.find(key)
        if at < 0:
            return None
        found.add((tag[:at], tag[at + len(key) :]))
    if len(found) > 1:
        return None
    return found.pop() if found else ("", "")


def _pointer_escape(key: str) -> str:
    return key.replace("~", "~0").replace("/", "~1")


# A tag the property it pins cannot hold.
_NO_TAG = object()


def _tag_value(value: Any, prop: Dict[str, Any]) -> Any:
    """A mapping's key, which is text, as the value ``prop`` holds."""
    if not isinstance(value, str):
        return value
    kinds = prop.get("type")
    kinds = set(kinds) if isinstance(kinds, list) else {kinds}
    if kinds & {"string", None}:
        return value
    if kinds & {"integer", "number"} and re.fullmatch(r"-?\d+", value):
        return int(value)
    if "number" in kinds:
        try:
            return float(value)
        except ValueError:
            return _NO_TAG
    if "boolean" in kinds and value in ("true", "false"):
        return value == "true"
    return _NO_TAG


def _pin(
    concrete: Dict[str, Any],
    tag: str,
    values: List[Any],
    deref: Callable[[Dict[str, Any]], Dict[str, Any]],
) -> Dict[str, Any]:
    """``concrete`` with its discriminator ``tag`` required and pinned to ``values``."""
    properties = dict(concrete.get("properties") or {})
    declared = {k: v for k, v in deref(properties.get(tag) or {"type": "string"}).items()}
    declared.pop("const", None)
    properties[tag] = {**declared, "enum": list(values)}
    required = list(dict.fromkeys([*(concrete.get("required") or []), tag]))
    return {**concrete, "properties": properties, "required": required}


def _object_in_path(
    wire: str,
    schema: Dict[str, Any],
    deref: Callable[[Dict[str, Any]], Dict[str, Any]],
    method: str,
    path: str,
    shape: Optional[str],
    dump: Callable[[Any], str],
) -> str:
    """What the spec declares for a path parameter that is an object, or a list of
    them, which a path cannot hold."""
    node = deref(schema)
    target = node.get("items") if shape == "array" else schema
    named = _component_name(target) or "an object"
    what = f"a list of {named}" if shape == "array" else named
    drafted = "a list of text, comma-joined" if shape == "array" else "text"
    return (
        f"`{wire}`, in the path of {method.upper()} {path}, is declared as {what}, which "
        f"a path cannot hold: drafted as {drafted}. Declared: {dump(schema)}"
    )


def _component_name(node: Any) -> Optional[str]:
    """The component a schema names, through one ``anyOf`` or ``oneOf`` member."""
    if not isinstance(node, dict):
        return None
    for member in [node, *(node.get("anyOf") or []), *(node.get("oneOf") or [])]:
        ref = member.get("$ref") if isinstance(member, dict) else None
        if isinstance(ref, str):
            return ref.rsplit("/", 1)[-1]
    return None


def _declaration(
    wire: str,
    param: Dict[str, Any],
    schema: Dict[str, Any],
    where: str,
    dump: Callable[[Any], str],
) -> str:
    """A parameter as the spec declares it: a line to read, and the declaration
    itself, whole, for the review to place one the draft could not."""
    kind = (
        _component_name(schema)
        or schema.get("type")
        or ("one of " + ", ".join(map(str, schema["enum"])) if schema.get("enum") else "any")
    )
    if schema.get("format"):
        kind = f"{kind}, {schema['format']}"
    required = ", required" if param.get("required") else ""
    text = (param.get("description") or schema.get("description") or "").strip()
    said = f' "{" ".join(text.split())}"' if text else ""
    whole = {k: v for k, v in param.items() if k not in ("name", "in", "description")}
    return (
        f"`{wire}` ({kind}{required}), declared in {where}, which has no {{{wire}}}."
        f"{said} Declared: {dump(whole)}"
    )


def render_field(f: FieldDef) -> str:
    default = "..." if f.required else "None"
    kwargs = [default]
    if f.constraints:
        kwargs.append(_kwargs(f.constraints))
    if f.description:
        kwargs.append(f"description={py_str(f.description, indent=12)}")
    field_call = f"Field({', '.join(kwargs)})"
    parts = [f.annotation, field_call] + f.markers
    inner = ",\n".join("        " + p for p in parts)
    return f"    {f.name}: Annotated[\n{inner},\n    ]\n"


def render_model(model: ModelDef) -> str:
    out = f"\n\nclass {model.name}(PackModel):\n"
    out += docstring(model.doc)
    for held in model.held:
        out += "\n" + "".join(
            f"    # {line}\n"
            for line in textwrap.wrap(
                f"Not placed: {held}", width=84, break_long_words=False, break_on_hyphens=False
            )
        )
    if model.fields:
        out += "\n" + "".join(render_field(f) for f in model.fields)
    return out


def _imports(text: str, local: Set[str]) -> str:
    typing_names = [
        n
        for n in _TYPING_NAMES
        # `X = Any` ends its line, so a name before a newline counts too: Brevo's
        # spec has an alias of exactly that, and the module failed on import.
        if re.search(rf"\b{n}\[|\b{n}\b(?=[,\])]|[ \t]*$)", text, re.M)
    ]
    marker_names = [n for n in _MARKER_NAMES if re.search(rf"\b{n}\(", text)]
    # A type, not a marker: named in an annotation rather than called.
    if re.search(r"\bUpload\b", text):
        marker_names = sorted([*marker_names, "Upload"])
    lines = ["from __future__ import annotations", ""]
    if typing_names:
        lines.append(f"from typing import {', '.join(typing_names)}")
        lines.append("")
    lines.append("from pydantic import Field")
    lines.append("")
    if marker_names:
        lines.append(f"from charter.types import {', '.join(marker_names)}")
    lines.append(
        "from charter.types.model import PackModel"
        + (", resolve_forward_refs" if "resolve_forward_refs(" in text else "")
    )
    return "\n".join(lines) + "\n"


def order(models: Dict[str, ModelDef], aliases: Dict[str, AliasDef]) -> List[str]:
    """Dependencies first; cycles broken in declaration order."""
    deps = {n: set(m.deps) for n, m in models.items()}
    deps.update({n: set(a.deps) for n, a in aliases.items()})
    done: List[str] = []
    state: Dict[str, int] = {}

    def visit(name: str) -> None:
        if state.get(name) == 2 or name not in deps:
            return
        if state.get(name) == 1:
            return
        state[name] = 1
        for dep in sorted(deps[name]):
            if dep != name:
                visit(dep)
        state[name] = 2
        done.append(name)

    for name in deps:
        visit(name)
    return done


def _top_level(inner: str) -> List[str]:
    """The comma-separated members of ``inner``, split only at bracket depth zero."""
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(inner):
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append(inner[start:i].strip())
            start = i + 1
    parts.append(inner[start:].strip())
    return parts


def _drop_member(source: str, name: str) -> str:
    """``source`` without ``name`` as a member of its own top-level union.

    Only the union the alias *is*: ``Union[str, X]`` loses ``X``, while
    ``Dict[str, X]`` and ``List[X]`` keep theirs for :func:`_rename` to make Any.
    """
    wrapped = re.fullmatch(r"(Optional\[)?Union\[(.*)\](\])?", source, re.S)
    if not wrapped or bool(wrapped.group(1)) != bool(wrapped.group(3)):
        return source
    members = [m for m in _top_level(wrapped.group(2)) if m != name]
    if not members:
        return "Any"
    inner = members[0] if len(members) == 1 else f"Union[{', '.join(members)}]"
    return f"Optional[{inner}]" if wrapped.group(1) else inner


def _rename(source: str, name: str, replacement: str) -> str:
    """``source`` with each bare mention of ``name`` replaced, quoted ones left."""
    return re.sub(rf'(?<!["\w]){re.escape(name)}(?![\w"])', replacement, source)


def write_pack(gen: Generator, out: Path, args: argparse.Namespace) -> List[Path]:
    written: List[Path] = []
    types_dir = out / "types"
    types_dir.mkdir(parents=True, exist_ok=True)

    common_models = {n: m for n, m in gen.models.items() if m.module == "common"}
    request_models = {n: m for n, m in gen.models.items() if m.module != "common"}
    sequence = order(common_models, gen.aliases)

    body = ""
    defined: Set[str] = set()
    # Aliases that hold a quoted name: a model whose field names one has a
    # forward reference too, though every name it spells itself is defined.
    quoted: Set[str] = set()
    rendered: Dict[str, str] = {}
    forward: List[str] = []
    for name in sequence:
        if name in gen.aliases:
            alias = gen.aliases[name]
            source = alias.source
            if re.search(rf"\b{re.escape(name)}\b", source):
                # An alias naming itself, which pydantic cannot build: Algolia's
                # `FacetFilters = Union[List[FacetFilters], str]`, OpenAI's
                # `VoiceIdsShared = Union[str, VoiceIdsShared]`. A bare member that
                # is the alias adds nothing and goes; anywhere deeper is Any.
                source = _rename(_drop_member(source, name), name, "Any")
                gen.note(
                    "Not expressed", f"{name}: recursive through itself; past one level it is Any"
                )
            # An alias is evaluated when the module runs, so a class it names that
            # is not defined yet (a recursive union) has to be a string.
            for dep in sorted(alias.deps - defined - {name}):
                if dep in gen.aliases:
                    # Two aliases naming each other (a value that may be a list of
                    # values) recurse forever in pydantic, which cannot build a
                    # recursive alias. The other one is inlined, and the name that
                    # closes the cycle inside it becomes Any.
                    inner = gen.aliases[dep]
                    text = inner.source
                    for back in inner.deps - defined - {dep}:
                        text = _rename(text, back, "Any" if back in gen.aliases else f'"{back}"')
                    source = _rename(source, dep, text)
                    gen.note(
                        "Not expressed",
                        f"{name}: recursive through {dep}; past one level its values are Any",
                    )
                else:
                    source = _rename(source, dep, f'"{dep}"')
            if alias.deps - defined - {name} or alias.deps & quoted:
                quoted.add(name)
            rendered[name] = source
            body += f"\n\n{name} = {source}\n"
        else:
            model = common_models[name]
            if (
                any(d not in defined and d != name for d in model.deps)
                or name in model.deps
                or model.deps & quoted
            ):
                forward.append(name)
            body += render_model(model)
        defined.add(name)
    if forward:
        body += "\n\nresolve_forward_refs(" + ", ".join(forward) + ")\n"

    source_line = f"Drafted from {args.source} by scripts/openapi_to_pack.py."
    common_doc = (
        f'"""\nModels shared by the {args.pack} requests: the spec\'s component schemas and the\n'
        f'objects it declares inline, one class per shape.\n\n{source_line}\n"""\n'
    )
    exported = [n for n in sequence]
    common_text = HEADER + "\n" + common_doc + "\n" + _imports(body, set())
    common_text += "\n__all__ = [\n" + "".join(f'    "{n}",\n' for n in exported) + "]\n" + body
    (types_dir / "common.py").write_text(common_text)
    written.append(types_dir / "common.py")

    modules: Dict[str, List[ModelDef]] = {}
    for model in request_models.values():
        modules.setdefault(model.module, []).append(model)
    for module, models in modules.items():
        body = "".join(render_model(m) for m in models)
        shared = sorted(set().union(*(m.deps for m in models)) & set(sequence))
        shared = [n for n in shared if re.search(rf"\b{re.escape(n)}\b", body)]
        text = (
            HEADER
            + "\n"
            + (
                f'"""\nRequest schemas for the {args.pack} {module.replace("_", " ")} operations.\n\n'
                f'{source_line}\n"""\n\n'
            )
            + _imports(body, set())
        )
        # An alias that quotes a name (`SearchQuery = Union["SearchQueryAnd", ...]`)
        # is resolved where the model using it lives, so that name is imported here
        # too, though nothing in this module spells it: Close's search request failed
        # to build without it. So is one an alias it holds quotes: Auth0's
        # `FlowAction` holds `FlowActionFlow`, which quotes a condition model. Marked,
        # since a linter sees the import as unused.
        behind = sorted(_quoted_behind(shared, rendered) & set(sequence) - set(shared))
        if shared:
            text += (
                f"\nfrom charter.packs.{args.pack}.types.common import "
                + (
                    ", ".join(shared)
                    if len(shared) < 4
                    else "(\n" + "".join(f"    {n},\n" for n in shared) + ")"
                )
                + "\n"
            )
        for quoted_name in behind:
            text += (
                f"from charter.packs.{args.pack}.types.common import {quoted_name}  "
                "# noqa: F401 - a forward reference reads it\n"
            )
        text += "\n__all__ = [\n" + "".join(f'    "{m.name}",\n' for m in models) + "]\n" + body
        (types_dir / f"{module}.py").write_text(text)
        written.append(types_dir / f"{module}.py")

    init = HEADER + "\n" + f'"""Request schemas and shared models for the {args.pack} pack."""\n\n'
    init += "from .common import *\n"
    for module in sorted(modules):
        init += f"from .{module} import *\n"
    (types_dir / "__init__.py").write_text(init)
    written.append(types_dir / "__init__.py")

    (out / "__init__.py").write_text(render_init(gen, args))
    written.append(out / "__init__.py")
    return written


def _draft_docstring(
    gen: Generator, args: argparse.Namespace, title: str, env_var: str
) -> List[str]:
    """The pack docstring before review: an example the conformance suite can check."""
    example_tool = next((t for t in gen.tools if t.method == "GET"), gen.tools[0])
    example_args = ", ".join(
        f"{f.name}=..." for f in gen.models[example_tool.request].fields if f.required
    )
    return [
        f"{title} — {len(gen.tools)} tools, generated from the provider's OpenAPI document.",
        "",
        f"    from charter.packs import {args.pack}",
        "",
        f'    {args.pack}.configure(api_key="...")',
        f"    result = await {args.pack}.{example_tool.name}.ainvoke({example_args})",
        "",
        f"``configure()`` is optional if ``${env_var}`` is set.",
        "",
        f"Source: {args.source}",
        "",
        "DRAFT: written by scripts/openapi_to_pack.py and not yet reviewed. Replace this",
        "docstring with what the review found about the API.",
        '"""',
    ]


def _shared_servers(spec: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:
    """The servers every path and operation agrees on, for a spec that names none
    at the top: Open-Meteo declares its host on the path."""
    first: Set[str] = set()
    for item in (spec.get("paths") or {}).values():
        holders = [item, *(op for m, op in item.items() if m in METHODS and isinstance(op, dict))]
        for holder in holders:
            for server in (holder.get("servers") or [])[:1]:
                first.add(server.get("url", ""))
    return [{"url": first.pop()}] if len(first) == 1 else None


def render_init(gen: Generator, args: argparse.Namespace) -> str:
    spec = gen.spec
    info = spec.get("info") or {}
    title = info.get("title") or args.pack
    servers = spec.get("servers") or _shared_servers(spec) or [{"url": ""}]
    base_url = servers[0].get("url", "").rstrip("/") + "/"
    if not base_url.startswith("http"):
        gen.note("Review", f"servers[0].url is {base_url!r}; set BASE_URL by hand")
    schemes = (spec.get("components") or {}).get("securitySchemes") or {}
    token_header = None
    for scheme in schemes.values():
        kind = scheme.get("type")
        if kind == "apiKey" and scheme.get("in") == "header":
            name = str(scheme.get("name") or "")
            if re.fullmatch(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+", name):
                token_header = name
            else:
                # Voyage names its key's header `Authorization: Bearer`: a header and
                # a scheme, which is the factory's default.
                gen.note(
                    "Review",
                    f"the key's header is named {name!r}, which is no header name; "
                    "drafted as Authorization: Bearer",
                )
        elif kind == "apiKey":
            gen.note(
                "Not expressed",
                f"API key sent in {scheme.get('in')!r}; Charter sends credentials in a header",
            )
        elif kind == "http" and scheme.get("scheme", "").lower() == "basic":
            gen.note("Not expressed", "HTTP basic auth; Charter sends a bearer or a named header")
    token_header = args.token_header or token_header
    env_var = args.env_var or f"{args.pack.upper()}_API_KEY"

    paginated = [t for t in gen.tools if t.paginated]

    lines = [HEADER.rstrip("\n"), '"""']
    lines += _draft_docstring(gen, args, title, env_var)
    lines.append("")
    lines.append("from __future__ import annotations")
    lines.append("")
    lines.append("from typing import Optional")
    lines.append("")
    auth_imports = ["CredentialProvider"]
    if any(t.scopes for t in gen.tools):
        auth_imports.append("AnyOf")
    lines.append(f"from charter.auth import {', '.join(sorted(auth_imports))}")
    lines.append("from charter.factories import oauth_tool_factory")
    lines.append(
        "from charter.packs._config import DeferredCredentialProvider, configure_key_or_provider"
    )
    requests = sorted(t.request for t in gen.tools)
    lines.append(f"from charter.packs.{args.pack}.types import (")
    lines += [f"    {r}," for r in requests]
    lines.append(")")
    lines.append("from charter.tool import Tool")
    if paginated:
        lines.append("from charter.types.pagination import Pagination")
    lines.append("")
    lines.append(f'BASE_URL = "{base_url}"')
    lines.append("")
    # Which version this pack declares, and the source of exactly that version: what
    # scripts/compare_pack_to_spec.py reads, and what the conformance suite requires.
    version = stated_version(spec)
    if version is None:
        gen.note("Review", "the spec names no API version: set API_VERSION if the API has one")
    elif version == str((spec.get("info") or {}).get("version")):
        # A date in info.version is Stripe's API version, and elsewhere sometimes
        # only the day the document was written.
        gen.note(
            "Review",
            f"API_VERSION is info.version ({version}): check it is the API's version, "
            "not the document's date",
        )
    spec_url = args.source if re.match(r"https://", args.source) else None
    if spec_url is None:
        gen.note("Review", "drafted from a local file: set SPEC_URL to where it is published")
    lines.append(f"API_VERSION = {json.dumps(version) if version else 'None'}")
    lines.append(f"SPEC_URL = {json.dumps(spec_url) if spec_url else 'None'}")
    lines.append("")
    if paginated:
        more = f', more_field="{args.more_field}"' if args.more_field else ""
        lines.append(f"{args.pack.upper()}_PAGINATION = Pagination(")
        lines.append(f'    cursor_field="{args.cursor_field}",')
        lines.append(f'    cursor_param="{snake(args.cursor_param)}"{more},')
        lines.append(")")
        lines.append("")
    lines.append(f'_credentials = DeferredCredentialProvider("{args.pack}", env_var="{env_var}")')
    lines.append("")
    lines.append("")
    lines.append("def configure(")
    lines.append("    api_key: Optional[str] = None,")
    lines.append("    *,")
    lines.append("    credential_provider: Optional[CredentialProvider] = None,")
    lines.append(") -> None:")
    lines.append(
        f'    """Supply the {title} credential for this pack\'s tools, or a provider of one '
        'per call."""'
    )
    lines.append("    configure_key_or_provider(_credentials, api_key, credential_provider)")
    lines.append("")
    lines.append("")
    factory = f"_{args.pack}"
    lines.append(f"{factory} = oauth_tool_factory(")
    lines.append(f'    pack="{args.pack}",')
    lines.append("    base_url=BASE_URL,")
    lines.append(f'    provider="{args.pack}",')
    lines.append("    credential_provider=_credentials,")
    lines.append(f'    body_case="{gen.case}",')
    lines.append(f'    query_case="{gen.query_case}",')
    lines.append('    path_case="snake",')
    if token_header:
        lines.append(f"    token_header={_quoted(token_header)},")
    array_format = gen.array_format()
    if array_format != "repeat":
        lines.append(f'    array_format="{array_format}",')
    for where, argument in (("header", "static_headers"), ("query", "static_query")):
        values = {wire: value for (w, wire), value in gen.constants.items() if w == where}
        if values:
            lines.append(f"    {argument}={json.dumps(values)},")
    lines.append(")")

    for tool in gen.tools:
        lines.append("")
        lines.append(f"{tool.name} = {factory}(")
        lines.append(f'    name="{tool.name}",')
        lines.append(f"    args_schema={tool.request},")
        lines.append(f'    method="{tool.method}",')
        # A literal, not a quoted copy: GitLab's NuGet paths are spelled
        # `FindPackagesById\(\)`, a backslash Python reads as an escape.
        lines.append(f"    url_template={json.dumps(tool.url)},")
        lines.append(f"    description={py_str(tool.description, indent=4)},")
        lines.append(f"    action_label={py_str(tool.action_label, indent=4)},")
        if tool.paginated:
            lines.append(f"    pagination_override={args.pack.upper()}_PAGINATION,")
        if tool.body_format:
            lines.append(f'    body_format_override="{tool.body_format}",')
        if tool.static_query:
            lines.append(f"    static_query_extra={json.dumps(tool.static_query)},")
        if tool.scopes:
            if len(tool.scopes) == 1:
                rendered = json.dumps(tool.scopes[0])
            elif all(len(s) == 1 for s in tool.scopes):
                rendered = "[AnyOf(" + ", ".join(json.dumps(s[0]) for s in tool.scopes) + ")]"
            else:
                rendered = json.dumps(tool.scopes[0])
                gen.note("Scopes to settle by hand", f"{tool.name}: alternatives {tool.scopes}")
            lines.append(f"    scopes_override={rendered},")
        lines.append(")")
    if gen.held_operations:
        lines.append("")
        lines.append("# Not drafted, for the review: operations the spec declares in a way no")
        lines.append("# tool here could send as declared.")
        for held in gen.held_operations:
            wrapped = textwrap.wrap(held, width=86, break_long_words=False, break_on_hyphens=False)
            lines += ["#", *(f"# {line}" for line in wrapped)]
    lines.append("")
    lines.append("TOOLS: list[Tool] = [")
    lines += [f"    {t.name}," for t in gen.tools]
    lines.append("]")
    lines.append("")
    lines.append("__all__ = [")
    names = ["TOOLS", "configure", "BASE_URL", "API_VERSION", "SPEC_URL"]
    if paginated:
        names.append(f"{args.pack.upper()}_PAGINATION")
    names += [t.name for t in gen.tools]
    lines += [f'    "{n}",' for n in names]
    lines.append("]")
    return "\n".join(lines) + "\n"


def format_output(paths: List[Path]) -> None:
    """``ruff format`` and import sorting, so the draft reads like the code beside it."""
    import subprocess

    names = [str(p) for p in paths]
    for command in (
        [sys.executable, "-m", "ruff", "check", "--quiet", "--fix", "--select", "I,F401", *names],
        [sys.executable, "-m", "ruff", "format", "--quiet", *names],
    ):
        try:
            subprocess.run(command, check=False, capture_output=True)
        except OSError:
            print("ruff is not installed: the output is valid but unformatted.", file=sys.stderr)
            return


def read_spec(source: str, base: Optional[str] = None) -> Dict[str, Any]:
    """The document at ``source``, in the OpenAPI 3 shape the generator reads: its
    references to other files resolved from ``base``, where it was published
    (``source`` itself by default)."""
    return convert(bundle(load_spec(source), base or source))


def is_spec(doc: Any) -> bool:
    """An OpenAPI 3, Swagger 2.0 or Google discovery document."""
    return isinstance(doc, dict) and (
        str(doc.get("openapi", "")).startswith("3")
        or str(doc.get("swagger", "")).startswith("2")
        or doc.get("kind") == "discovery#restDescription"
    )


def convert(spec: Any) -> Dict[str, Any]:
    """A loaded document in the OpenAPI 3 shape the generator reads."""
    if isinstance(spec, dict) and spec.get("kind") == "discovery#restDescription":
        return discovery_to_openapi3(spec)
    elsewhere = _paths_elsewhere(spec)
    if elsewhere:
        # Reading a spec follows its references (`bundle`); a document handed
        # here directly has not had them followed.
        sys.exit(
            f"The spec's paths are in another file ({elsewhere}): read it with "
            "read_spec or from the command line, which follow the reference."
        )
    if isinstance(spec, dict) and str(spec.get("swagger", "")).startswith("2"):
        converted = swagger2_to_openapi3(spec)
        if spec.get("x-draft-notes"):
            # What reading the spec found (`bundle`), which conversion would drop.
            converted["x-draft-notes"] = {
                **spec["x-draft-notes"],
                **(converted.get("x-draft-notes") or {}),
            }
        if spec.get("x-bundled-from"):
            renamed = {"#/definitions/": "#/components/schemas/"}
            renamed |= {"#/parameters/": "#/components/parameters/"}
            renamed |= {"#/responses/": "#/components/responses/"}
            converted["x-bundled-from"] = {
                next(
                    (
                        new + local[len(old) :]
                        for old, new in renamed.items()
                        if local.startswith(old)
                    ),
                    local,
                ): origin
                for local, origin in spec["x-bundled-from"].items()
            }
        return _split_path_keys(converted)
    if not isinstance(spec, dict) or not str(spec.get("openapi", "")).startswith("3"):
        sys.exit("Not an OpenAPI 3.x, Swagger 2.0 or Google discovery document.")
    return _split_path_keys(spec)


def _paths_elsewhere(spec: Any) -> Optional[str]:
    """The file a spec's paths, or one path's operations, are still kept in."""
    paths = spec.get("paths") if isinstance(spec, dict) else None
    if not isinstance(paths, dict):
        return None
    refs = [paths.get("$ref"), *(i.get("$ref") for i in paths.values() if isinstance(i, dict))]
    return next((r for r in refs if isinstance(r, str) and not r.startswith("#")), None)


def _split_path_keys(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Each operation keyed by a path and a query string or a fragment, at its path.

    OneSignal keys operations as `/templates?app_id={app_id}`, OpenAI as
    `/responses?beta=true`, Box as `/oauth2/token#refresh`: the key tells two
    operations at one path apart. A fragment is never sent. A `name={placeholder}`
    pair is the query parameter of that name, unless the operation declares it
    already; a `name=value` pair is a constant this operation always sends,
    ``x-static-query``, which the tool sends and the model never sees. The key
    stays the operation's, and ``x-url`` is the path it calls, as for a discovery
    document.
    """
    paths = spec.get("paths") or {}
    if not any("?" in key or "#" in key for key in paths):
        return spec
    split: Dict[str, Any] = {}
    notes: List[str] = []
    for key, item in paths.items():
        route, _, query = key.split("#", 1)[0].partition("?")
        if route == key or not isinstance(item, dict):
            split[key] = item
            continue
        added, constants = [], {}
        for pair in filter(None, query.split("&")):
            name, equals, value = pair.partition("=")
            if not equals:
                # Browserless's `?(/*)`, which is no query at all.
                continue
            name = urllib.parse.unquote(name)
            if re.fullmatch(r"\{[^}]*\}", value):
                added.append({"name": name, "in": "query", "schema": {"type": "string"}})
            else:
                constants[name] = urllib.parse.unquote(value)
        new_item = dict(item)
        for method in (*METHODS, *_SKIPPED_METHODS):
            op = item.get(method)
            if not isinstance(op, dict):
                continue
            declared = {
                (p.get("in"), p.get("name"))
                for p in (
                    _local(spec, p)
                    for p in [*item.get("parameters", []), *op.get("parameters", [])]
                )
            }
            extra = [p for p in added if ("query", p["name"]) not in declared]
            fixed = {k: v for k, v in constants.items() if ("query", k) not in declared}
            new_item[method] = {
                **op,
                "x-url": route,
                "parameters": [*op.get("parameters", []), *extra],
                **({"x-static-query": fixed} if fixed else {}),
            }
        split[key] = new_item
        notes.append(f"{key}: calls {route}")
    spec = {**spec, "paths": split}
    drafted = dict(spec.get("x-draft-notes") or {})
    drafted["Path keys that carry a query or a fragment (called at the path)"] = notes
    spec["x-draft-notes"] = drafted
    return spec


def _local(spec: Dict[str, Any], node: Any) -> Dict[str, Any]:
    """``node``, or what its ``$ref`` names in ``spec``: ``{}`` where it names nothing."""
    ref = node.get("$ref") if isinstance(node, dict) else None
    if not isinstance(ref, str):
        return node if isinstance(node, dict) else {}
    target: Any = spec
    for part in ref.removeprefix("#/").split("/"):
        target = (
            target.get(part.replace("~1", "/").replace("~0", "~"), {})
            if isinstance(target, dict)
            else {}
        )
    return target if isinstance(target, dict) else {}


# Finding the spec is not this script's work: a guess at it found 6 of the 16
# REST packs' specs from their docs sites, and a miss read as there being none.
_WHERE_TO_LOOK = (
    "Pass the spec itself, as a path or URL: an OpenAPI 3.x, Swagger 2.0 or Google "
    "discovery document. Where vendors keep theirs is "
    "skills/declaring-charter-tools/FINDING-THE-SOURCE.md."
)


def read_source(source: str, base: Optional[str] = None) -> Any:
    """The document at ``source``, a path or a URL, refused unless it is a spec, with
    its references to other files resolved from ``base`` (``source`` by default)."""
    is_url = re.match(r"https?://", source)
    if not is_url and not Path(source).expanduser().exists():
        sys.exit(f"No such file: {source}. {_WHERE_TO_LOOK}")
    try:
        document = load_spec(source if is_url else str(Path(source).expanduser()))
    except Exception as exc:  # a 404, a timeout, a page that is neither JSON nor YAML
        sys.exit(f"Could not read {source} ({type(exc).__name__}: {exc}). {_WHERE_TO_LOOK}")
    if not is_spec(document):
        sys.exit(f"{source} is not a spec. {_WHERE_TO_LOOK}")
    return bundle(document, base or source)


def generate(
    args: argparse.Namespace, out: Path, spec: Optional[Dict[str, Any]] = None
) -> Generator:
    """Draft the pack into ``out``; ``spec`` is the one :func:`read_spec` returned,
    when the caller has read it already."""
    spec = dict(spec) if spec is not None else read_spec(args.source)
    notes = spec.pop("x-draft-notes", {})
    gen = Generator(spec, args)
    for section, lines in notes.items():
        for line in lines:
            gen.note(section, line)
    gen.survey_case()
    gen.survey_parameters()
    gen.build_tools()
    named = str(args.same_value)
    if named not in ("auto", "all", "none"):
        # A name that is no pair's: a typo would otherwise change nothing, silently.
        unknown = sorted(set(named.split(",")) - getattr(gen, "same_value_named", set()))
        if unknown:
            gen.note("Review", f"--same-value names no pair in this spec: {', '.join(unknown)}")
    if not gen.tools:
        sys.exit("The document declares no operations.")
    written = write_pack(gen, out, args)
    if not args.no_format:
        format_output(written)
    return gen


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument(
        "source",
        help="Path or URL of the OpenAPI, Swagger 2.0 or Google discovery document.",
    )
    parser.add_argument("--pack", required=True, help="The pack's name, e.g. luma.")
    parser.add_argument("--out", help="Output directory (default src/charter/packs/<pack>).")
    parser.add_argument("--env-var", help="Credential variable (default <PACK>_API_KEY).")
    parser.add_argument(
        "--token-header",
        help="The header the API key goes in, for a spec that declares it as a parameter "
        "of each operation instead of a security scheme. It is dropped from every tool.",
    )
    parser.add_argument(
        "--drop-param",
        action="append",
        help="A parameter to leave out of every tool, by wire name; repeat or comma-separate. "
        "For what the spec declares on every operation that is not an argument: Google's "
        "`alt,fields,prettyPrint,quotaUser,...`.",
    )
    parser.add_argument(
        "--strip-prefix",
        default=r"^/v\d+(\.\d+)?/",
        help="Regex removed from a path before it becomes a tool name.",
    )
    parser.add_argument(
        "--names-from-paths",
        action="store_true",
        help="Name tools from paths even where an operationId exists.",
    )
    parser.add_argument("--cursor-param", help="The request field that takes a cursor.")
    parser.add_argument("--cursor-field", help="The response field that holds the next cursor.")
    parser.add_argument("--more-field", help="The response field that says another page exists.")
    parser.add_argument(
        "--reference-url", help="Per-operation docs URL, with {method}, {path} and {slug}."
    )
    parser.add_argument(
        "--same-value",
        default="auto",
        help="A parameter and a body field of one name: one value the model fills once, or "
        "two? `auto` (one for a Google discovery document's path parameter, two otherwise), "
        "`all`, `none`, "
        "or the names that are one value, comma-separated.",
    )
    parser.add_argument(
        "--array-format",
        choices=ARRAY_FORMATS,
        help="How the API spells a list: `a=x&a=y`, `a[0]=x`, or one value joined by a "
        "comma, a space or a pipe. By default, what the spec's `style` declares.",
    )
    parser.add_argument(
        "--base",
        help="Where the spec was published, when SOURCE is a saved copy: the files it "
        "refers to are read relative to this. By default, SOURCE itself.",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite an existing pack.")
    parser.add_argument(
        "--no-format", action="store_true", help="Leave the draft unformatted (faster)."
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if bool(args.cursor_param) != bool(args.cursor_field):
        parser.error("--cursor-param and --cursor-field go together")
    if not re.match(r"[a-z][a-z0-9]*$", args.pack):
        # A module name, and a tool-name prefix: `_` is what separates a pack from
        # its tools, so it cannot appear inside one.
        parser.error("--pack must be lowercase letters and digits, e.g. luma")

    out = Path(args.out or f"src/charter/packs/{args.pack}")
    # Once drafted, a pack is reviewed by editing it, so a second draft over the
    # top would erase the review. Draft into a scratch directory and diff instead.
    if (out / "__init__.py").exists() and not args.force:
        sys.exit(
            f"{out} already holds a pack. To see what the spec changed, run "
            "scripts/compare_pack_to_spec.py; --force overwrites it."
        )

    spec = convert(read_source(args.source, args.base))
    gen = generate(args, out, spec=spec)
    print(
        f"Wrote {len(gen.tools)} tools and {len(gen.models) - len(gen.tools)} shared models "
        f"to {out}"
    )
    print(f"Casing: body_case={gen.case!r} query_case={gen.query_case!r}")
    print("\nFor review (the generator does not decide these):")
    for section, entries in gen.report.items():
        print(f"\n  {section} ({len(entries)}):")
        for entry in entries:
            print(f"    - {entry}")
    print(
        "\n  Always: does the API answer 200 on failure (Envelope)? Kinds of credential?"
        "\n  Make the review's changes in the pack itself, add it to PACK_NAMES,"
        "\n  and write its tests."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
