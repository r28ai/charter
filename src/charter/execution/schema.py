# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
The LLM's view of a schema.

One schema describes the API exactly; the model should not see all of it. This
module derives the LLM-facing view from the wire schema:

- fields marked ``Mode("response_only")`` / ``Mode("disabled")`` are dropped,
  and modes cascade into nested models;
- fields named in ``prune`` are dropped by dotted path, which is how a deployer
  narrows a tool it did not declare (see :mod:`charter.derive`);
- fields marked ``Format(...)`` are retyped to the transform's *semantic* type,
  so the model fills in an ``EmailContent``, not a base64 MIME blob;
- fields marked ``Gloss(...)``, ``ServerDefault(...)`` or ``Undocumented(...)`` gain
  that text in their description,
  which is what lets the wire schema's description stay the API's own words;
- every generated model accepts snake_case, camelCase and PascalCase keys
  interchangeably, and repairs a nested object handed over as a JSON string.

HTTP markers are preserved on the generated model, so the result is still a
valid input to :func:`charter.execution.http.call_api`.
"""

from __future__ import annotations

import contextlib
import copy
import inspect
import json
import sys
import threading
from typing import (
    Annotated,
    Any,
    ClassVar,
    Dict,
    ForwardRef,
    FrozenSet,
    Iterable,
    List,
    Mapping,
    Optional,
    Tuple,
    Type,
    Union,
    cast,
    get_args,
    get_origin,
)

from pydantic import (
    AliasChoices,
    AliasGenerator,
    BaseModel,
    ConfigDict,
    Field,
    ValidationInfo,
    create_model,
    field_validator,
    model_serializer,
    model_validator,
)
from pydantic.alias_generators import to_camel, to_pascal, to_snake
from pydantic_core import PydanticUndefined

from charter.transforms import get_transform
from charter.types.errors import DeclarationError
from charter.types.markers import (
    ConflictsWith,
    Format,
    FromContext,
    Gloss,
    Mode,
    ServerDefault,
    Undocumented,
    WireName,
    raw_body_exclusions,
    refuse_nested_context,
)

__all__ = [
    "LLMBase",
    "SchemaStore",
    "create_llm_schema",
    "llm_json_schema",
    "partial_of",
    "should_include_field",
    "in_force",
    "ModeLabels",
]


# Config keys carried from the wire schema onto its LLM view. Only the ones that
# decide whether a wrong input is *rejected* — never the alias machinery, which
# LLMBase owns and which the LLM view depends on.
_CARRIED_CONFIG_KEYS = ("extra", "strict")


def _api_name(field_name: str, field_info: Any) -> str:
    """What the API calls a field, for a message a model has to act on.

    A :class:`~charter.types.markers.WireName` is the API's own spelling and
    absolute, so it wins. Otherwise the published name is used, which is what the
    model was given and therefore what it recognises — the wire spelling depends
    on the factory's casing, which is not knowable here.
    """
    for marker in getattr(field_info, "metadata", []):
        if isinstance(marker, WireName) and not marker.wire_only:
            return marker.name
    return to_camel(to_snake(field_name))


def _refuse_shared_names(model_name: str, named: Iterable[Tuple[str, Any]]) -> None:
    """Refuse two fields the model would see under one name.

    ``named`` is ``(field name, name the model sees)``. A JSON schema holds one
    property per name, so the second silently stopped existing: a path ``parent``
    beside a body field spelled ``parent`` on the wire left the model filling the
    body and the URL empty. The API keeps the two apart, so the tool must too.
    """
    published: Dict[str, str] = {}
    for field_name, name in named:
        first = published.setdefault(str(name), field_name)
        if first != field_name:
            raise DeclarationError(
                f"{model_name}.{first} and .{field_name} would both reach the model as "
                f"{name!r}, and a schema holds one property per name, so one of them could "
                f"never be filled. If the API takes both, mark one WireName({name!r}, "
                f"wire_only=True): it is sent as {name!r} and shown to the model under its "
                f"own field name.",
                docs="reference/markers#wirename",
            )


def check_shown_names(schema: Type[BaseModel]) -> None:
    """The same refusal, made when a tool is built rather than when its view is.

    Over the top-level fields the model is shown whatever the tool's modes: no
    ``Mode`` that can withhold them and no ``FromContext()``. Anything less certain,
    and every nested model, is checked when the view is built, where what is shown
    is known.
    """

    def shown(field: Any) -> bool:
        for marker in field.metadata:
            if isinstance(marker, FromContext):
                return False
            if isinstance(marker, Mode) and marker.modes - {"request_only"}:
                return False
        return True

    def name(field_name: str, field: Any) -> str:
        wire = next(
            (m.name for m in field.metadata if isinstance(m, WireName) and not m.wire_only),
            None,
        )
        return str(wire or field.alias or _spellings(field_name).choices[0])

    _refuse_shared_names(
        schema.__name__,
        ((n, name(n, f)) for n, f in schema.model_fields.items() if shown(f)),
    )


def _gloss_text(field_info: Any) -> str:
    """What the model is told about one field beyond its documented description.

    In this order: the pack's description of a field the API leaves undescribed
    (:class:`~charter.types.markers.Undocumented`), the API's default
    (:class:`~charter.types.markers.ServerDefault`), then every
    :class:`~charter.types.markers.Gloss`. Joined rather than first-wins: two
    glosses on a field is a pack author saying two things, and dropping one
    silently is the failure a reader cannot see.
    """
    metadata = getattr(field_info, "metadata", [])
    parts = [m.text for m in metadata if isinstance(m, Undocumented)]
    parts += [m.text for m in metadata if isinstance(m, ServerDefault)]
    parts += [m.text for m in metadata if isinstance(m, Gloss)]
    return " ".join(parts)


def _conflict_validator(
    fields: Dict[str, Any], source: Optional[Type[BaseModel]] = None
) -> Optional[Any]:
    """Build the check that :class:`~charter.types.markers.ConflictsWith` declares.

    Synthesised rather than written by the pack author, so the rule has exactly
    one home: the field it is about. A list of field names beside a hand-written
    validator is a second place to keep in step, and nothing notices when it
    stops matching.

    A ``Body(media_type=...)`` field contributes a rule of its own: it is the
    whole request body, so it excludes every other body field. Derived here from
    the marker, for the same reason ``ConflictsWith`` is — a list beside it would
    forget the next body field added.

    The markers are read off ``source`` — the author's schema — for the fields
    the view keeps, when it is given. The view's own ``FieldInfo`` is not where
    they live for every field: a ``Format`` field's markers move onto its
    retyped annotation, and a rule declared there was invisible here.

    Returns ``None`` when no field declares a conflict, so a schema without one
    gains no validator and no cost.
    """
    declared = {
        name: (source.model_fields[name] if source and name in source.model_fields else info)
        for name, (_, info) in fields.items()
    }
    rules: List[tuple] = []
    for name, info in declared.items():
        for marker in getattr(info, "metadata", []):
            if isinstance(marker, ConflictsWith):
                rules.append((name, marker.fields, marker.reason))
    rules.extend(raw_body_exclusions(declared))
    if not rules:
        return None

    names = {n: _api_name(n, info) for n, (_, info) in fields.items()}

    def _check(self: Any) -> Any:
        # Grouped by what was excluded, and reported in one go. Raising on the
        # first conflict makes a model fix one parameter, retry, and meet the
        # next — the round trips are the cost the local check exists to avoid.
        grouped: Dict[str, tuple] = {}
        for field, excluded, reason in rules:
            if getattr(self, field, None) is None:
                continue
            for other in excluded:
                if getattr(self, other, None) is None:
                    continue
                offenders, _ = grouped.setdefault(other, (set(), reason))
                offenders.add(names.get(field, field))
        if not grouped:
            return self
        parts = []
        for other, (offenders, reason) in grouped.items():
            clause = (
                f"{', '.join(sorted(offenders))} cannot be combined with {names.get(other, other)}."
            )
            parts.append(f"{clause} {reason}".strip())
        raise ValueError(" ".join(parts))

    return model_validator(mode="after")(_check)


def _spellings(name: str) -> AliasChoices:
    """Every spelling of one field name that validation accepts.

    camelCase, PascalCase and snake_case, in that order — the first is what
    names the field in the generated JSON schema, so the advertised spelling
    does not change. Models mix conventions freely inside nested objects, and a
    pack author may have written the field in either convention (Stripe's
    schemas are snake_case, Gmail's are camelCase), so both directions have to
    resolve.

    Listing them explicitly is what makes ``extra="forbid"`` safe: with extras
    refused, the accepted spellings are exactly the declared aliases, and a
    spelling that is merely "also allowed" by ``populate_by_name`` is not one.
    Deduplicated because for a single-word field they collapse to one string,
    and pydantic rejects a repeated choice.
    """
    # Normalise to snake first: pydantic's to_pascal expects snake input, so
    # to_pascal("userId") is "Userid" rather than "UserId" — which would leave a
    # camelCase-authored field without a working PascalCase spelling.
    snake = to_snake(name)
    seen: List[str] = []
    for spelling in (to_camel(snake), to_pascal(snake), snake, name):
        if spelling not in seen:
            seen.append(spelling)
    return AliasChoices(*seen)


class LLMBase(BaseModel):
    """Base class for every generated ``_LLM`` schema.

    ``charter_declared_name`` carries the name of the schema the author actually
    wrote. Errors raised while a request is assembled hold a generated instance,
    and reporting ``SendEmail_LLM`` sends someone looking for a class that
    exists nowhere in their code.

    Two behaviours are inherited by all of them:

    1. ``model_config`` accepts camelCase aliases (``dateTime``), PascalCase
       aliases (``DateTime``), AND snake_case field names (``date_time``)
       interchangeably. LLMs freely mix conventions inside nested objects;
       without this, non-snake keys are silently dropped by Pydantic, leaving
       fields ``None`` and causing a confusing 400 from the API rather than a
       local validation error.

    2. ``model_validator(mode="before")`` coerces JSON-string values into
       dicts/lists for ``BaseModel``/``list``/``dict``-typed fields before field
       validation, which heads off the common mistake of passing a body as a
       JSON string instead of a parsed object. When the string *looks* like JSON
       but will not parse, it raises a syntax-specific message: told only that
       the type is wrong, a model retries with different content and the same
       broken syntax, forever.
    """

    # ClassVar, so pydantic treats it as class data rather than a field the
    # model would then demand on every call.
    charter_declared_name: ClassVar[str] = ""
    # The schema the author wrote, which this view was generated from.
    charter_source: ClassVar[Optional[Type[BaseModel]]] = None
    # Fields this view lacks that the call will carry: a tool's pins and the
    # host's `FromContext` values. Set by the tool that built the view.
    charter_pending: ClassVar[FrozenSet[str]] = frozenset()

    def __getattr__(self, name: str) -> Any:
        """A field the author declared and this view lacks reads as what is sent.

        Rules are written against the author's model and read its fields by name,
        at any depth, while a view can lack some of them: cut by a projection or
        withheld by ``Mode``. Such a field is never sent, so it reads as its
        default, which is what the API receives. Before this, reading one raised
        ``AttributeError`` on every call: cut ``time_max`` from Calendar's
        ``events_list``, or pin its ``order_by``, and its own rules made the tool
        uncallable. Anything else, pydantic's private attributes included, is
        pydantic's to resolve.
        """
        source = type(self).charter_source
        if source is not None and not name.startswith("_"):
            field = source.model_fields.get(name)
            if field is not None and name not in type(self).model_fields:
                return _default_as_sent(field, self.__dict__)
        return super().__getattr__(name)  # type: ignore[misc]

    model_config = ConfigDict(
        alias_generator=AliasGenerator(
            # The field's own name is listed explicitly rather than left to
            # populate_by_name. With extra="forbid" the accepted spellings are
            # exactly the declared aliases, so a name that is merely "also
            # allowed" is not enough — `user_id` has to *be* an alias, or the
            # snake_case spelling this docstring promises becomes an error.
            # It goes *last*: the first choice is the one that names the field
            # in the generated JSON schema, and that stays camelCase.
            validation_alias=lambda name: _spellings(name),
        ),
        populate_by_name=True,
        # 3. An argument the schema does not declare is refused rather than
        #    dropped. Pydantic's default is to ignore extras, and for a
        #    tool-calling boundary that is the worst available behaviour: a
        #    model that invents `created` on a list endpoint, or types `emails`
        #    for `email`, gets HTTP 200 and a page of *unfiltered* results with
        #    nothing anywhere saying the filter was discarded. That is not a
        #    failure the agent can see, it is a wrong answer it will trust.
        #    Forbidding extras turns it into a ToolValidationError the model can
        #    read and correct, and makes `additionalProperties: false` appear in
        #    the JSON schema so it mostly does not happen in the first place.
        extra="forbid",
    )

    @model_validator(mode="before")
    @classmethod
    def _coerce_json_string_fields(cls, values: Any) -> Any:
        if not isinstance(values, dict):
            return values
        for field_name, field_info in cls.model_fields.items():
            # Looked up under every spelling validation accepts, not the field's
            # own name alone: that is snake_case, and the schema advertises
            # camelCase, so a list sent as `itemIds: "[...]"` was refused while
            # `item_ids: "[...]"` was repaired (τ²-bench retail, 2026-10-24).
            alias = field_info.validation_alias
            keys: List[Any] = [field_name]
            if isinstance(alias, AliasChoices):
                keys = [*alias.choices, field_name]
            elif isinstance(alias, str):
                keys = [alias, field_name]
            key = next((k for k in keys if isinstance(k, str) and k in values), None)
            if key is None:
                continue
            value = values[key]
            if not isinstance(value, str):
                continue
            stripped = value.strip()
            if not (stripped.startswith("{") or stripped.startswith("[")):
                continue
            # Unwrap Optional[X] -> X
            field_type = field_info.annotation
            if get_origin(field_type) is Union:
                args = get_args(field_type)
                non_none = [a for a in args if a is not type(None)]
                if non_none:
                    field_type = non_none[0]
            origin = get_origin(field_type)
            is_model = isinstance(field_type, type) and issubclass(field_type, BaseModel)
            if origin in (list, dict) or field_type in (list, dict) or is_model:
                try:
                    values[key] = json.loads(stripped)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"'{field_name}' looks like JSON but is malformed — "
                        f"fix the syntax and retry. Detail: {exc}"
                    ) from exc
        return values


# A label, several labels, or none. `Optional[str]` members are allowed inside
# the iterable because the commonest caller is a pair of axes that may each be
# unset — `in_force` drops them, which is what "contributes nothing" means.
ModeLabels = Union[str, Iterable[Optional[str]], None]


def in_force(mode: ModeLabels) -> FrozenSet[str]:
    """The labels a view is filtered against, as a set.

    A view is resolved against however many labels are in force at once, not one.
    There are two ends of ``Mode`` and they answer different questions: the pack
    author's ``mode=`` says *which operation this tool is* — ``create`` replaces
    and ``update`` merges, and no deployment changes that — while a deployment's
    label says *which surface this conversation is*, a tier or a region or a
    scope. Collapsing them onto one slot made the second silently destroy the
    first: a session at ``"pro"`` turned ``forms_create`` into a tool resolved at
    ``pro``, and the fields that make it a *create* went with it.

    So both are in force together, and this is the one place that says what
    "together" means. ``None`` contributes nothing, and an empty set means no
    partition is in force at all — the widest view, where every custom label is
    inert. That last rule is why a first label narrows (from everything to the
    unlabelled plus its own) while a second one only ever widens (it adds the
    fields carrying it). Both readings fall out of one sentence rather than
    being two rules to remember.

    Accepts a single label as well as a set of them, so every caller that holds
    one string keeps working and reads the same.
    """
    if mode is None:
        return frozenset()
    if isinstance(mode, str):
        return frozenset((mode,)) if mode else frozenset()
    return frozenset(label for label in mode if label)


def should_include_field(
    field_info: Any, mode: ModeLabels, parent_modes: Optional[set] = None
) -> bool:
    """Whether a field belongs in the LLM view, given the modes and any cascade.

    ``mode`` is the label in force, or the labels — see :func:`in_force`, which
    is what "or" means here. A field carrying a custom ``Mode`` is offered when
    any label in force names it, so a tool declared ``mode="create"`` and
    resolved by a deployment at ``"pro"`` keeps its ``create`` fields and gains
    its ``pro`` ones.

    Special modes, always enforced whatever is in force:

    - ``disabled``: always exclude
    - ``response_only``: always exclude (output-only fields)
    - ``request_only``: always include (input-only fields)
    """
    labels = in_force(mode)

    # Check for Mode marker on this field
    mode_marker = None
    for metadata in field_info.metadata:
        if isinstance(metadata, Mode):
            mode_marker = metadata
            break

    # If field has explicit mode marker, use it
    if mode_marker:
        # Always exclude: disabled or response_only
        if "disabled" in mode_marker.modes or "response_only" in mode_marker.modes:
            return False

        # Always include: request_only
        if "request_only" in mode_marker.modes:
            return True

        # Otherwise: keep it when a label in force names it. With nothing in
        # force there is no partition, so every custom label is inert.
        if labels and mode_marker.modes:
            return bool(labels & mode_marker.modes)

    # If no explicit mode marker, check parent modes (cascading)
    elif parent_modes:
        # Field inherits parent modes
        if "disabled" in parent_modes or "response_only" in parent_modes:
            return False
        if "request_only" in parent_modes:
            return True
        if labels:
            return bool(labels & parent_modes)
        # If no mode specified, include if parent has any non-special modes
        return bool(parent_modes - {"response_only", "disabled", "request_only"})

    # No mode restrictions - include by default
    return True


def _prune_reaches(prune: Optional[FrozenSet[str]], path: str) -> bool:
    """Whether any prune path still lands inside the subtree rooted at ``path``.

    A list of models is addressed without its brackets — ``body.requests`` is a
    ``List[Request]`` and its members are ``body.requests.insert_text`` — because
    the path is a name a person types, and the index is never the thing being
    narrowed.
    """
    if not prune:
        return False
    prefix = f"{path}." if path else ""
    return any(p.startswith(prefix) for p in prune)


def _get_field_modes(field_info: Any) -> set:
    """Extract the modes from a field's ``Mode`` marker."""
    for metadata in field_info.metadata:
        if isinstance(metadata, Mode):
            return metadata.modes
    return set()


def _unbind(func: Any) -> Any:
    """A bound classmethod -> the plain function underneath it.

    Pydantic stores a ``@classmethod`` validator already bound to the class that
    declared it. Re-registering the bound object hands Pydantic a signature with
    ``cls`` already filled in, which it then mis-reads; the underlying function
    is what the decorator wants.
    """
    return getattr(func, "__func__", func)


def _pydantic_decorators(schema: Type[BaseModel]) -> Any:
    """The one private Pydantic attribute Charter reads, reached from one place.

    ``__pydantic_decorators__`` is how a schema's validators are recovered so
    ``_carry_validators`` can put them back on the generated LLM view. Pydantic
    exposes no public equivalent, and this is load-bearing: the alternative to
    reading it is every pack's cross-field rules silently ceasing to apply to
    the input that needs checking.

    It is reached through this function so that a Pydantic release which moves
    or renames it fails here, loudly and once, naming the version — rather than
    returning nothing and leaving ~20 ``oneof`` constraints quietly unenforced.
    """
    decorators = getattr(schema, "__pydantic_decorators__", None)
    if decorators is None:
        from pydantic import VERSION

        raise RuntimeError(
            f"pydantic {VERSION} does not expose __pydantic_decorators__ on "
            f"{schema.__name__}. Charter reads it to carry validators onto the "
            "LLM view; without it every cross-field rule would be dropped "
            "silently. Pin pydantic<3 and open an issue."
        )
    return decorators


def _carry_validators(original_schema: Type[BaseModel], kept_fields: set) -> dict:
    """Re-register ``original_schema``'s validators and serializers for its LLM view.

    ``create_model`` builds a genuinely new class, and neither validators nor
    serializers are fields — so without this they are silently dropped, and
    every cross-field rule a pack author wrote (Google Docs alone declares ~20
    ``oneof`` constraints) stops being enforced on exactly the input that needs
    checking: the model's.

    Field validators whose target fields were filtered out by ``Mode`` are
    skipped rather than carried, since Pydantic rejects a validator that names a
    field the model does not have.

    A **model serializer** is carried for the same reason and costs more when it
    is not: the LLM view is the instance the runtime dumps, so a serializer left
    behind changes the bytes on the wire rather than a check. That is how a
    field Python will not let you name — Notion's compound filter is
    ``{"and": [...]}``, and ``and`` is a keyword — reaches the API under its own
    spelling. ``WireName`` cannot do it, since key conversion carries per-field
    markers at the top level of a body only, and this one is nested inside a
    filter. See ``test_a_nested_serializer_reaches_the_wire``.
    """
    carried: dict = {}
    decorators = _pydantic_decorators(original_schema)

    for name, decorator in decorators.model_serializers.items():
        carried[name] = model_serializer(mode=decorator.info.mode)(_unbind(decorator.func))

    # Fields the original declares and this view does not have: cut by a
    # projection, pinned, filled by the host, or withheld by `Mode`.
    hidden = frozenset(original_schema.model_fields) - frozenset(kept_fields)

    for name, decorator in decorators.model_validators.items():
        func = _unbind(decorator.func)
        if decorator.info.mode == "after":
            # An after-validator takes ``self``. The LLM view carries the same
            # field names, and one it lacks reads as its default through
            # `LLMBase.__getattr__`, so it is duck-compatible with the original.
            # A view lacking a pin or a host value cannot be checked at all: see
            # `_not_while_pending`.
            carried[name] = model_validator(mode="after")(
                _not_while_pending(func, hidden) if hidden else func
            )
        else:
            carried[name] = model_validator(mode=decorator.info.mode)(classmethod(func))

    for name, decorator in decorators.field_validators.items():
        targets = tuple(f for f in decorator.info.fields if f in kept_fields)
        if not targets:
            continue
        # cast: info.mode is the same literal set field_validator accepts, but
        # Pydantic types the two independently.
        mode = cast(Any, decorator.info.mode)
        carried[name] = field_validator(*targets, mode=mode)(classmethod(_unbind(decorator.func)))

    return carried


def _takes_info(func: Any) -> bool:
    """Whether an after-validator takes ``(self, info)`` rather than ``(self)``."""
    positional = [
        p
        for p in inspect.signature(func).parameters.values()
        if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
    ]
    return len(positional) >= 2


def _default_as_sent(field: Any, values: Mapping[str, Any]) -> Any:
    """What a field the view lacks carries on the wire: its default, or ``None``.

    A ``default_factory`` may take the validated data, and is handed the values
    the view holds. ``None`` for a field with no default
    at all, which only a pinned or host field can be on a view, and a rule on the
    whole call does not run on the view that lacks those.
    """
    if field.is_required():
        return None
    return field.get_default(call_default_factory=True, validated_data=dict(values))


def _not_while_pending(func: Any, hidden: frozenset) -> Any:
    """``func``, held back on a view that lacks a value the call will carry.

    A pinned field, or one the host fills in with ``FromContext``, is absent from
    the view the model fills in and present in the one the runtime executes. On
    the first, a rule reading it would read its default, which is not what is
    sent, and refuse a call the pin makes valid. So it does not run there: it
    runs on the view the runtime executes, once, on the call as it is sent.

    Which hidden fields those are is marked on the view itself, as
    ``charter_pending``, by the tool that built it, and not passed in the
    validation context: code outside Charter validates the model's view too. The
    LangChain adapter hands it to LangChain as the tool's ``args_schema``, which
    validates every call before Charter sees it, with no context at all. A root
    view with anything pruned is built for one tool alone, so the mark cannot
    reach another tool's view.
    """
    takes_info = _takes_info(func)

    def check(self: Any, info: ValidationInfo) -> Any:
        if hidden & getattr(type(self), "charter_pending", frozenset()):
            return self
        return func(self, info) if takes_info else func(self)

    check.__name__ = getattr(func, "__name__", "check")
    check.__qualname__ = getattr(func, "__qualname__", check.__name__)
    check.__doc__ = getattr(func, "__doc__", None)
    return check


def _resolve_annotation_ref(name: str, owner: Type[BaseModel], parked: str) -> Any:
    """A string annotation -> the model it names, or the parked name for a self-reference.

    Pydantic leaves an unresolved forward reference as a plain string on the
    field. A reference to the model currently being built cannot be resolved to
    a class yet — that class does not exist until this call returns — so it
    resolves to the name ``_rebuild_generated`` will bind later.
    """
    if name == owner.__name__:
        return parked
    module = sys.modules.get(owner.__module__)
    resolved = getattr(module, name, None) if module else None
    if isinstance(resolved, type) and issubclass(resolved, BaseModel):
        return resolved
    return None


def _llm_type(annotation: Any, build: Any, owner: Type[BaseModel], parked: str) -> Any:
    """The LLM view of one field's annotation, container layers and all.

    Returns ``None`` when the annotation is not something this walk rewrites — a
    scalar, an unresolvable forward reference, a container of either — and the
    caller then keeps the author's own annotation.

    **Recursive over the containers, not just the outermost one.** That is the
    whole of it: ``List[List[RichText]]`` is two layers above a model whose
    ``Mode`` markers still apply, and rewriting only the outer layer left the
    inner annotation pointing at the wire model. Notion's table cells are that
    shape, and `RichText.plain_text` and `.href` — both ``response_only`` — were
    handed to the model on three tools while :func:`~charter.egress.egress_map`,
    which unwraps containers all the way down, reported them withheld. A hole
    the audit artifact said was closed is worse than one it admits to, so the
    two walks peel containers the same way or neither can be trusted.
    """
    origin = get_origin(annotation)

    if origin is Union:
        args = get_args(annotation)
        non_none = [a for a in args if a is not type(None)]
        optional = len(args) > len(non_none)

        if len(non_none) == 1:
            inner = _llm_type(non_none[0], build, owner, parked)
            if inner is None:
                return None
            return Optional[inner] if optional else inner

        # Every member, each rewritten in its own right. Taking the first —
        # which is what this did, via `next(arg for arg in args ...)` — dropped
        # the rest from the type the model is offered: `Optional[Union[A, B]]`
        # came out as `Optional[A_LLM]` and B was simply gone. Keeping the union
        # whole and unrewritten is the other wrong answer, because then no
        # member's `Mode` markers filter anything. Members that rewrite to
        # nothing (a `bool` beside a model, which Firecrawl's `redact_pii` is)
        # keep the author's annotation, so a union of a scalar and a model comes
        # out as the scalar beside that model's view.
        rewritten = [_llm_type(m, build, owner, parked) for m in non_none]
        if all(r is None for r in rewritten):
            return None
        members = tuple(m if r is None else r for m, r in zip(non_none, rewritten, strict=True))
        union: Any = Union[members]
        return Optional[union] if optional else union

    if origin is list:
        args = get_args(annotation)
        if not args:
            return None
        inner = _llm_type(args[0], build, owner, parked)
        return None if inner is None else List[inner]  # type: ignore[valid-type]

    if origin is dict:
        args = get_args(annotation)
        if len(args) != 2:
            return None
        inner = _llm_type(args[1], build, owner, parked)
        if inner is None:
            return None
        # A cycle under the value type parks a forward reference to a generated
        # class, and this used to hand back the author's annotation rather than
        # emit one — those classes live in no module namespace, so the reference
        # resolved nowhere. `_rebuild_generated` resolves them now, against a
        # namespace of every model the walk touched, which is what the list
        # branch has always relied on. Keeping the bail-out meant the raw wire
        # model was embedded instead: Tavily's self-referential
        # `OutputSchemaProperty` reached the model unfiltered, and the map named
        # four fields fewer than it was offered, because the two walks closed the
        # same cycle at different depths. The protobuf `Struct`/`Value` pair is
        # not this case — it is held verbatim by `Format`, one branch up.
        return Dict[args[0], inner]  # type: ignore[valid-type]

    if isinstance(annotation, str):
        target = _resolve_annotation_ref(annotation, owner, parked)
        if target is None:
            return None
        return ForwardRef(target) if isinstance(target, str) else build(target)

    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        built = build(annotation)
        return ForwardRef(built) if isinstance(built, str) else built

    return None


def _rebuild_generated(seen: dict) -> None:
    """Resolve the forward refs between generated ``_LLM`` models.

    These classes are built by ``create_model`` and bound in no module, so a ref
    to one resolves only where pydantic already has the class in scope. Pydantic
    keeps the classes it is *currently building* in scope, which is enough for a
    cycle that closes inside one model's own build — ``A`` optional-``B``,
    ``B`` optional-``A`` leaves ``A_LLM`` complete — and it is why a two-model
    test looks like it passes. It does not reach the model one level in:
    ``B_LLM`` is left undefined, and a graph whose refs close outside any one
    build leaves the root undefined too. Linear's collection filters are that
    graph, and 17 of its 128 tools could not emit a JSON schema at all.

    So the root call rebuilds every generated model against a namespace of all
    of them. Nothing else here needs them individually complete, but validating
    through the root does, which is why rebuilding the root alone is not enough.
    """
    namespace = {
        model.__name__: model
        for model in seen.values()
        if isinstance(model, type) and issubclass(model, BaseModel)
    }
    for model in namespace.values():
        if getattr(model, "__pydantic_complete__", False):
            continue
        try:
            model.model_rebuild(_types_namespace=namespace)
        except RecursionError:
            # A cycle too deep for the caller's stack, as Elasticsearch's 156
            # query models are: rebuilt where it fits.
            from charter.types.model import in_room

            in_room(lambda m=model: m.model_rebuild(_types_namespace=namespace))


class SchemaStore(dict):
    """A :func:`create_llm_schema` ``cache`` that several threads may share.

    A plain dict was enough while the only sharer was :func:`~charter.derive.path_costs`,
    which fills one and drops it inside a single call. A pack factory's store is
    the other thing entirely: it outlives the import that made it, every tool in
    the pack reads it, and since the view is derived on first use the readers are
    whichever threads reach those tools — which for a synchronous ``Tool.invoke``
    is a WSGI worker pool, or a sync agent on an executor.

    The lock is held across a whole root walk rather than around each read and
    write, because the hazard is not a torn entry. Two walks that interleave each
    build their own copy of a shared subtree and then read each other's, so the
    graph that comes out is spliced from two generations of the same models: on
    ``linear.custom_view_create`` that turned 80 definitions into 136 and a 193KB
    schema into 382KB, on some cold starts and not others. Fireworks refuses a
    Linear tool past a depth of 50 and the refusal takes every other tool in the
    request with it, so a schema that is twice the size on a process which
    happened to start busy is not a slow path — it is an outage that does not
    reproduce.

    Serialising the walks is also *faster*, which is the part worth stating
    plainly: 145 Linear tools first-touched by eight threads take 21.1-22.4s
    without the lock and 7.8-9.2s with it, because the second thread stops
    rebuilding what the first is already building and waits for the memo. Where
    waiting gains nothing — every thread wanting every tool — it is 3.7s either
    way, so there is no shape that pays for this.
    """

    __slots__ = ("lock", "verified")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.lock = threading.RLock()
        # Source models already checked resolvable, by the same owner and for the
        # same lifetime as the generated ones. Keyed by id and holding the class,
        # so the id cannot be recycled underneath the entry — the rule the store
        # itself follows. Sound to keep forever because
        # `__pydantic_complete__` only ever goes False to True: a model that
        # resolved once cannot stop.
        self.verified: Dict[int, Any] = {}

    def __deepcopy__(self, memo: dict) -> SchemaStore:
        """Shared, not copied.

        The store is a memo from a source class to the view it generates, which
        is a fact about those classes rather than state belonging to whoever
        holds it — a factory already shares one across every tool it builds. And
        a lock cannot be deep-copied at all, so copying is what would break
        ``copy.deepcopy(tool)``.
        """
        return self


# One lock for every caller-supplied plain dict, which is coarse on purpose.
# A `dict` cannot carry a lock and cannot be weak-referenced, so there is nowhere
# to keep a per-store one that does not outlive the store or collide after an id
# is recycled. Charter's own stores are `SchemaStore`s and never reach this;
# what does is a dict handed in by a caller, where correctness matters and
# contention does not.
_SHARED_DICT_LOCK = threading.RLock()


def _store_guard(cache: Optional[dict]) -> Any:
    """The lock protecting ``cache`` for the duration of one root walk."""
    if cache is None:
        return contextlib.nullcontext()
    lock = getattr(cache, "lock", None)
    return lock if lock is not None else _SHARED_DICT_LOCK


def create_llm_schema(
    original_schema: Type[BaseModel],
    mode: ModeLabels = None,
    parent_modes: Optional[set] = None,
    prune: Optional[FrozenSet[str]] = None,
    cache: Optional[dict] = None,
    _seen_types: Optional[dict] = None,
    _root_mode: Optional[FrozenSet[str]] = None,
    _path: str = "",
    _pending: Optional[dict] = None,
) -> Type[BaseModel]:
    """Build the LLM-facing view of ``original_schema``.

    See :func:`_create_llm_schema` for what the walk does. This wrapper exists
    only to hold ``cache``'s lock around a root walk, so that two threads sharing
    a store take turns rather than interleaving two builds of one type graph.
    Nested calls go straight to the walk: they are already inside the guard, on
    the thread that took it.
    """
    if _seen_types is not None:
        return _create_llm_schema(
            original_schema,
            mode=mode,
            parent_modes=parent_modes,
            prune=prune,
            cache=cache,
            _seen_types=_seen_types,
            _root_mode=_root_mode,
            _path=_path,
            _pending=_pending,
        )

    def root() -> Type[BaseModel]:
        with _store_guard(cache) if cache is not None else contextlib.nullcontext():
            return _create_llm_schema(
                original_schema,
                mode=mode,
                parent_modes=parent_modes,
                prune=prune,
                cache=cache,
                _root_mode=_root_mode,
                _path=_path,
                _pending=_pending,
            )

    try:
        return root()
    except RecursionError:
        # A chain of models longer than the caller's stack allows: the walk is
        # recursive, one level a model. A root walk publishes nothing until it
        # completes, so it is run again, where it fits.
        from charter.types.model import in_room

        return in_room(root)


def _auto_title(name: str) -> str:
    """Pydantic's own derivation of a title from a key.

    Mirrors ``GenerateJsonSchema.get_title_from_name``. Kept as a copy rather
    than imported because it is a method on a class that has to be instantiated,
    and because a change to it upstream should make titles survive here rather
    than make this raise.
    """
    return name.title().replace("_", " ").strip()


def llm_json_schema(model: Type[BaseModel]) -> Dict[str, Any]:
    """``model``'s JSON schema, without the titles Pydantic wrote itself.

    Pydantic titles every field and every model whether or not anyone asked:
    ``max_results`` gains ``"title": "Max Results"``, and a generated view class
    gains ``"title": "ListMessages_LLM"``. Nothing consumes them. OpenAI,
    Anthropic and MCP all ignore ``title`` in a parameter schema, and the model
    reading it already has the key itself one line above. Across the shipped
    packs they are 8,476 strings and 52,061 tokens — 510,250 down to 458,189,
    10.2% of the whole surface spent restating property names to a reader that
    can see them.

    So they are dropped, but only where Pydantic is demonstrably the author: a
    title is removed when it equals what Pydantic would have generated for the
    key it hangs on, and kept otherwise. A pack that writes
    ``Field(title="RFC 3339 timestamp")`` keeps it; the 8,476 that say "Max
    Results" above a field named ``maxResults`` do not. That test is what makes
    this safe to apply to a stranger's pack, which is the only reason it can run
    inside the runtime rather than being advice in a style guide.
    """
    # The root is titled with the class name verbatim, the same way a `$defs`
    # entry is, so it is compared against `__name__` rather than a derivation.
    try:
        schema = model.model_json_schema()
    except RecursionError:
        # Generated depth-first, as the model was built: a chain of models longer
        # than the caller's stack allows is generated where it fits.
        from charter.types.model import in_room

        schema = in_room(model.model_json_schema)
    return _prune_auto_titles(schema, model.__name__)


def _prune_auto_titles(node: Any, auto: Optional[str] = None) -> Any:
    """Strip ``title`` from ``node`` and below wherever Pydantic generated it.

    ``auto`` is the title Pydantic would have written for this node, which only
    the parent knows: under ``properties`` it is derived from the field's key,
    under ``$defs`` it is the definition's name, and anywhere else — an
    ``items``, an ``anyOf`` member — there is no derivation to compare against,
    so a title found there is someone's own and survives.
    """
    if isinstance(node, list):
        return [_prune_auto_titles(item) for item in node]
    if not isinstance(node, dict):
        return node

    out: Dict[str, Any] = {}
    for key, value in node.items():
        if key == "title":
            if not (isinstance(value, str) and auto is not None and value == auto):
                out[key] = value
        elif key == "properties" and isinstance(value, dict):
            out[key] = {
                name: _prune_auto_titles(sub, _auto_title(name)) for name, sub in value.items()
            }
        elif key == "$defs" and isinstance(value, dict):
            # A definition's key is the class name, and Pydantic titles the
            # definition with it verbatim — no `_auto_title` pass, which would
            # turn `ListMessages_LLM` into `Listmessages Llm` and match nothing.
            out[key] = {name: _prune_auto_titles(sub, name) for name, sub in value.items()}
        else:
            out[key] = _prune_auto_titles(value)
    return out


def _create_llm_schema(
    original_schema: Type[BaseModel],
    mode: ModeLabels = None,
    parent_modes: Optional[set] = None,
    prune: Optional[FrozenSet[str]] = None,
    cache: Optional[dict] = None,
    _seen_types: Optional[dict] = None,
    _root_mode: Optional[FrozenSet[str]] = None,
    _path: str = "",
    _pending: Optional[dict] = None,
) -> Type[BaseModel]:
    """Build the LLM-facing view of ``original_schema``.

    Walks the schema and:

    1. filters out fields based on ``Mode`` markers, cascading from the parent;
    2. finds fields with ``Format`` markers;
    3. replaces their types with the semantic type from the transform registry;
    4. appends each ``Gloss`` to the description the model reads;
    5. preserves all field metadata, including the HTTP markers.

    Args:
        original_schema: The schema matching the API documentation.
        mode: Optional mode to filter fields by (e.g. ``"create"``, ``"update"``).
        parent_modes: Modes inherited from a parent field (for cascading).
        prune: Dotted paths to drop, relative to the root — ``"body.requests.
            insert_table"``. Where ``Mode`` filters by a label the author
            declared on the field, this filters by path, so it reaches a field
            nobody thought to label. The two are independent and compose.
        cache: A caller-owned store for the generated models a prune cannot
            reach, shared across several calls that differ only in ``prune``.
            Pricing a level with :func:`~charter.derive.path_costs` builds the
            same schema once per path, and on a schema whose types refer to each
            other almost all of it is the same every time: pruning
            ``variables.filter`` changes the models at ``""`` and ``variables``
            and leaves the other seventy-odd identical. Only entries whose
            ``prune_scope`` is None are eligible, which is exactly the condition
            that says no prune path reaches that subtree, so a shared model is
            the model this call would have built. Owned by the caller rather
            than held in module state: it lives as long as the caller wants it
            to, and nothing accumulates between unrelated calls. Written once,
            at the end of the root call: a caller may read the store from another
            thread, and until the walk has resolved its forward references the
            models in it cannot validate anything. A store several threads share
            should be a :class:`SchemaStore`, whose lock keeps two root walks
            from interleaving; a plain dict falls back to one process-wide lock.
        _seen_types: Internal — tracks visited types to handle cycles.
        _root_mode: Internal — the mode from the initial call, kept for nesting.
        _path: Internal — this model's dotted path from the root, for ``prune``.
        _pending: Internal — what this walk will publish into ``cache``, held
            back until the root has completed every model.
    """
    # Initialize seen types dict on first call (maps original type to LLM type)
    is_root = _seen_types is None
    if _seen_types is None:
        _seen_types = {}
        # Staged rather than published as it is built. A generated model is not
        # usable until `_rebuild_generated` has resolved its forward references,
        # which happens once, at the end of the root call — mid-walk, 49 of the
        # 78 models a Linear filter graph produces are still incomplete. A cache
        # the caller keeps outlives this call, so anything published early is
        # visible to whoever holds it: another thread reading the store between
        # those two points, or any later call if this one raises before the
        # rebuild. Either one hands back a model that cannot validate and is
        # memoised as if it could.
        _pending = {} if cache is not None else None

    # Preserve the root mode for all nested types. Normalised to a set once,
    # here, so the cache key is hashable and every nested call filters against
    # the same labels rather than re-deriving them. `is None` rather than
    # falsiness: an empty set is "no partition in force", which is an answer.
    if _root_mode is None:
        _root_mode = in_force(mode)

    # Always use the root mode for nested types so every model in $defs gets the
    # same filtering applied.
    effective_mode = _root_mode

    # A pruned subtree cannot share a cached model with an unpruned one: `Location`
    # sits under nearly every Docs request, and pruning it in one must not reach
    # the others. The path only joins the key while a prune path can still reach
    # this subtree — past that depth the models are identical again, and keeping
    # the path in the key forever would stop a self-referential type terminating.
    prune_scope = _path if _prune_reaches(prune, _path) else None
    cache_key = (
        id(original_schema),
        effective_mode,
        tuple(sorted(parent_modes)) if parent_modes else None,
        prune_scope,
    )
    if cache_key in _seen_types:
        # Return the already-created LLM schema to avoid duplicates and handle cycles
        return _seen_types[cache_key]

    # A host's value is merged in at the top level of the request model, the way
    # a pin is. Below it a `FromContext` field would be an ordinary field the
    # model fills in, which is the one thing the marker exists to prevent. Checked
    # before the shared cache, which keys on the model and not on where it was
    # reached from.
    if _path:
        for nested_name, nested_field in original_schema.model_fields.items():
            refuse_nested_context(f"{_path}.{nested_name}", nested_field)

    # A model no prune path reaches is the same model on every call, so a caller
    # pricing a level can hand the same one back instead of rebuilding it. It
    # still has to join `_seen_types`: `_rebuild_generated` resolves forward refs
    # against a namespace of everything the walk touched, and a model missing
    # from it is a ref that will not resolve.
    if prune_scope is None and cache is not None and cache_key in cache:
        _source, shared = cache[cache_key]
        _seen_types[cache_key] = shared
        return shared

    # For self-referential types we park a forward reference string here and
    # replace it with the real model once it exists.
    llm_model_name = f"{original_schema.__name__}_LLM"
    _seen_types[cache_key] = llm_model_name

    fields = {}

    for field_name, field_info in original_schema.model_fields.items():
        field_path = f"{_path}.{field_name}" if _path else field_name
        if prune and field_path in prune:
            continue
        if not should_include_field(field_info, effective_mode, parent_modes):
            continue

        # Get this field's modes for cascading to nested types
        field_modes = _get_field_modes(field_info)
        if not field_modes and parent_modes:
            # Inherit parent modes if field has no explicit modes
            field_modes = parent_modes

        format_marker = None
        for metadata in field_info.metadata:
            if isinstance(metadata, Format):
                format_marker = metadata
                break

        if format_marker:
            transform_spec = get_transform(format_marker.transform)

            if transform_spec and transform_spec.semantic_type is not BaseModel:
                # Replace the wire type with the concrete semantic type.
                # Skipped when semantic_type is the abstract BaseModel itself (the
                # catch-all for transforms like proto_json that accept many types);
                # there the original Pydantic type already handles LLM input
                # correctly (e.g. via Value.coerce_primitive), so it is preserved.
                is_optional = get_origin(field_info.annotation) is Union and type(None) in get_args(
                    field_info.annotation
                )

                semantic_type = transform_spec.semantic_type
                if is_optional:
                    semantic_type = Optional[semantic_type]

                # Preserve ALL metadata including Path/Query/Body markers
                preserved_metadata = list(getattr(field_info, "metadata", []))

                default_value = field_info.default
                if default_value is PydanticUndefined:
                    default_value = ...  # Pydantic's required field marker

                annotated_semantic_type = Annotated[(semantic_type, *preserved_metadata)]

                fields[field_name] = (
                    annotated_semantic_type,
                    Field(
                        default=default_value,
                        # The transform's own description, when it has one, is
                        # about the semantic value and outranks the field's,
                        # which was written for the wire; see TransformSpec.
                        description=transform_spec.llm_description or field_info.description,
                        title=getattr(field_info, "title", None),
                        examples=getattr(field_info, "examples", None),
                    ),
                )
            else:
                # No transform found, or semantic_type is abstract BaseModel — keep original.
                fields[field_name] = (field_info.annotation, field_info)
        else:
            # No Format marker. The annotation may hold a model at any depth
            # under its containers, and every one of them still carries the
            # `Mode` markers and prune paths this walk exists to apply.
            def build(
                nested: Type[BaseModel],
                _modes: Any = field_modes,
                _path_: str = field_path,
            ) -> Any:
                return _create_llm_schema(
                    nested,
                    mode=effective_mode,
                    parent_modes=_modes,
                    prune=prune,
                    cache=cache,
                    _seen_types=_seen_types,
                    _root_mode=_root_mode,
                    # Container layers do not deepen the path: a `List[Request]`
                    # at `body.requests` has its members at
                    # `body.requests.insert_text`, because the path is a name a
                    # person types and the index is never the thing being
                    # narrowed. See `_prune_reaches`.
                    _path=_path_,
                    _pending=_pending,
                )

            rewritten = _llm_type(field_info.annotation, build, original_schema, llm_model_name)
            if rewritten is None:
                fields[field_name] = (field_info.annotation, field_info)
            else:
                fields[field_name] = (rewritten, field_info)

    # A WireName names the field for the model as well as for the wire, unless it
    # is `wire_only`: then another field holds that name for the model.
    #
    # The description is the API's own text and refers to the field by the API's
    # own name, so publishing a different one asks the model to read `iCalUID`
    # everywhere and send `iCalUid`. The alias is set explicitly, which pydantic
    # gives priority over the generator on LLMBase, and the API's name goes first
    # so it is the one in the JSON schema. The conventional spellings stay
    # accepted, because a model that guesses them should still be understood.
    #
    # Read off the declared field, as the gloss pass below is: a `Format` field's
    # markers have moved onto its annotation by now, so on the FieldInfo in hand a
    # field with both `Format` and `WireName` had no wire name and reached the
    # model under its Python name, while the documentation published the API's.
    for field_name, (annotation, field_info) in list(fields.items()):
        declared = original_schema.model_fields.get(field_name)
        wire = next(
            (
                m.name
                for m in getattr(declared, "metadata", [])
                if isinstance(m, WireName) and not m.wire_only
            ),
            None,
        )
        if wire is None:
            continue
        # Copied first. `fields` holds the author's own FieldInfo objects, and
        # setting an alias on one reaches back into the schema they declared —
        # which create_llm_schema must never do, and which the mutation test
        # beside it did not catch because it compared field names only.
        field_info = copy.deepcopy(field_info)
        spellings = [wire] + [c for c in _spellings(field_name).choices if c != wire]
        field_info.validation_alias = AliasChoices(*spellings)
        field_info.serialization_alias = wire
        field_info.alias = wire
        if get_origin(annotation) is Annotated:
            # The `Format` branch's annotation carries the markers, and pydantic
            # rebuilds a field declared that way from the arguments its FieldInfos
            # were constructed with: an alias assigned afterwards is dropped. Given
            # as a Field in the annotation, it is one of them.
            annotation = Annotated[
                (
                    annotation,
                    Field(
                        validation_alias=AliasChoices(*spellings),
                        serialization_alias=wire,
                        alias=wire,
                    ),
                )
            ]
        fields[field_name] = (annotation, field_info)

    # Two fields the model would see under one name. The JSON schema can hold one
    # property per name, so the other silently stops existing: a path `parent`
    # beside a body field spelled `parent` on the wire left the model filling the
    # body and the URL with nothing in it. The API keeps the two apart, so the
    # tool must too: one of them takes `WireName(..., wire_only=True)` and reaches
    # the model under its own field name. Withheld fields are gone by now, so a
    # body `id` the model is never shown does not clash with a path `id`.
    _refuse_shared_names(
        original_schema.__name__,
        (
            (field_name, field_info.alias or _spellings(field_name).choices[0])
            for field_name, (_, field_info) in fields.items()
        ),
    )

    # A Gloss is the pack's own sentence, and this view is the only place it goes.
    #
    # `description` holds the API's words, which is what makes it checkable
    # against the reference page. Appending there would leave the pack's
    # sentence and the API's indistinguishable, and the next regeneration from
    # the docs would take the help away without anyone seeing it go.
    #
    # Glosses are read off the author's schema, not off `fields`: a `Format`
    # field's markers moved onto its annotation above and are no longer on the
    # FieldInfo this loop sees. And the description is passed as the assignment
    # rather than set on the FieldInfo, because pydantic builds a fresh
    # FieldInfo from the one it is handed and keeps a plain attribute assignment
    # only for the instances it marks final. The author's is final and the
    # Format branch's is not, so assigning worked for most fields and silently
    # did nothing for a retyped one. Demoting the FieldInfo into the annotation
    # puts the description in the slot that always wins, copies nothing, and
    # leaves every other attribute on it in force. It runs after the alias pass
    # because that one reads markers off the FieldInfo this one demotes.
    for field_name, (annotation, field_info) in list(fields.items()):
        source_field = original_schema.model_fields[field_name]
        gloss = _gloss_text(source_field)
        if not gloss:
            continue
        documented = (field_info.description or "").strip()
        if documented and any(isinstance(m, Undocumented) for m in source_field.metadata):
            raise DeclarationError(
                f"{original_schema.__name__}.{field_name} declares Undocumented beside "
                "the API's own description. Undocumented is the pack's description of "
                "a field the API does not describe; beside one, the pack's sentence is "
                "a Gloss, or nothing."
            )
        fields[field_name] = (
            Annotated[(annotation, field_info)],
            Field(description=f"{documented} {gloss}" if documented else gloss),
        )

    # Validators are not fields, so create_model would drop them. A schema's
    # cross-field rules are part of its contract — carry them across.
    validators = dict(_carry_validators(original_schema, set(fields)))
    conflicts = _conflict_validator(fields, original_schema)
    if conflicts is not None:
        validators["_charter_conflicts"] = conflicts
    new_model = create_model(
        llm_model_name,
        __base__=LLMBase,
        __validators__=validators,
        **fields,
    )
    new_model.charter_declared_name = original_schema.__name__
    new_model.charter_source = original_schema

    # Same for the strictness half of model_config. LLMBase owns the alias
    # machinery, so only the keys that decide whether a wrong input is rejected
    # are carried, and they are applied on top rather than replacing the config.
    source_config: Dict[str, Any] = dict(original_schema.model_config)
    carried_config = {
        key: source_config[key] for key in _CARRIED_CONFIG_KEYS if key in source_config
    }
    if carried_config:
        merged: Dict[str, Any] = {**dict(new_model.model_config), **carried_config}
        new_model.model_config = cast(ConfigDict, merged)
        new_model.model_rebuild(force=True)

    # Carry the schema-level case override across to the LLM view; call_api reads
    # it off the instance's class, which is this generated model.
    schema_case = getattr(original_schema, "__case__", None)
    if schema_case is not None:
        new_model.__case__ = schema_case  # type: ignore[attr-defined]

    _seen_types[cache_key] = new_model
    if prune_scope is None and _pending is not None:
        # The source class is stored beside the model it generated, and only to
        # keep it alive. Part of the key is `id(original_schema)`, which is sound
        # for `_seen_types` because the schema graph is alive for that one call,
        # and would not be for a store the caller keeps: let the source be
        # collected and CPython is free to hand its address to an unrelated
        # class, which would then read a model built from something else.
        _pending[cache_key] = (original_schema, new_model)

    # Every parked name is a ForwardRef by the time it reaches `fields`, and a
    # ref resolves against the whole walk rather than this one model, so the
    # self-reference case is no longer special: `_rebuild_generated` is the only
    # place forward references are resolved.
    if is_root:
        _rebuild_generated(_seen_types)
        if cache is not None and _pending:
            # Published here and nowhere else, because this is the first moment
            # a generated model is usable: until `_rebuild_generated` returns,
            # most of a recursive graph still holds unresolved forward refs.
            # Publishing as each model was built put those in the caller's store,
            # where a concurrent reader took one for finished — short-circuiting
            # the walk that would have built its children, then either raising
            # `PydanticUndefinedAnnotation` or memoising a view that raises
            # `not fully defined` on every call the tool is ever given. A walk
            # that raised before the rebuild left the same wreckage behind with
            # no second thread involved.
            #
            # `__pydantic_complete__` is checked rather than assumed: the dict
            # branch above tolerates a model the rebuild cannot finish, and one
            # of those is exactly what must not be shared onward.
            for key, entry in _pending.items():
                if getattr(entry[1], "__pydantic_complete__", False):
                    cache[key] = entry

    return new_model


# -----------------------------------------------------
# Deriving one operation's view of a resource
# -----------------------------------------------------
#
# `partial_of` builds its result with `create_model`, and a class built at
# runtime is invisible to a static checker. So every use site pays one
# suppression to name the derived model in a type expression:
#
#     body: Annotated[
#         PatchLabelRequest,  # type: ignore[valid-type]
#         Field(..., description="The fields to change on the label."),
#         Body(),
#     ]
#
# That is the price of deriving rather than declaring, and it is worth knowing
# there is a shape that avoids it. Relax per *field* instead of per model:
#
#     def relaxed(model: Type[BaseModel], field: str) -> Any:
#         """`model`'s field, with its default set to None."""
#
#     class PatchLabelRequest(BaseModel):
#         name: Optional[str] = relaxed(Label, "name")
#         color: Optional[Color] = relaxed(Label, "color")
#
# A real class, so no suppression and full IDE completion, while the
# descriptions and constraints still have one home on `Label`. It typechecks
# because `relaxed` returns `Any`, the same trick `Field()` uses. The cost is
# restating each field name and annotation, which is arguably right for a patch
# body: it makes the writable surface explicit rather than "whatever the
# resource happens to have".
#
# Not built, because there are two PATCH bodies in the whole corpus and a second
# mechanism for two call sites is worse than one suppression. **The trigger to
# revisit is the suppression count.** Past roughly a dozen derived bodies,
# `relaxed` becomes the better default and `partial_of` becomes the shorthand
# for the simple cases. `grep -rn "type: ignore" src/charter/packs/` is the
# measurement.


def partial_of(
    model: Type[BaseModel],
    *,
    name: Optional[str] = None,
    doc: Optional[str] = None,
) -> Type[BaseModel]:
    """``model`` with every top-level field optional. The body of a PATCH.

    One resource routinely serves create, update and patch, and the operations
    disagree about what is mandatory: Gmail's ``Label`` needs a ``name`` to be
    created or replaced, and needs nothing to be patched. Writing the patch body
    out by hand copies every description into a second place that nothing keeps
    in sync, so it is derived instead::

        PatchLabelRequest = partial_of(Label, name="PatchLabelRequest")

    Descriptions, constraints, ``Field`` metadata and the ``Path``/``Query``/
    ``Body``/``Mode``/``Format`` markers all come across, so the derived model
    routes and validates exactly as its source does — it only stops demanding.

    **Nested models are left alone.** Relaxing a whole tree would quietly drop
    constraints the API still enforces several levels down, and the two patch
    conventions disagree about nesting anyway: JSON Merge Patch (RFC 7396)
    merges a nested object, while Google's replaces it wholesale. Only the
    fields this model declares are relaxed; call ``partial_of`` again on a
    nested model if that one really is partial too.

    Two things a caller should know:

    - Validators come across via the same path ``create_llm_schema`` uses, so a
      cross-field rule survives. A rule of the form "``a`` is required when
      ``b`` is set" therefore still applies — being partial does not mean being
      unconstrained.
    - Charter dumps bodies with ``exclude_none=True``, so an unset field is
      *omitted*, never sent as ``null``. That matches Google-style patch, where
      absent means unchanged. It cannot express RFC 7396's ``null``-means-delete.
    """
    fields: Dict[str, Any] = {}

    for field_name, field_info in model.model_fields.items():
        annotation = field_info.annotation
        already_optional = get_origin(annotation) is Union and type(None) in get_args(annotation)
        if not already_optional:
            annotation = Optional[annotation]

        # The markers and the constraints both live in `metadata`, and both have
        # to survive: dropping Query() would move the field into the body, and
        # dropping Le(500) would let a value through that the API rejects.
        preserved = list(getattr(field_info, "metadata", []))
        fields[field_name] = (
            Annotated[(annotation, *preserved)] if preserved else annotation,
            Field(
                default=None,
                description=field_info.description,
                title=getattr(field_info, "title", None),
                examples=getattr(field_info, "examples", None),
            ),
        )

    # create_model reads the calling frame for __module__, which would be this
    # one: a pack's model would report charter.execution.schema as its home.
    caller = sys._getframe(1).f_globals.get("__name__", model.__module__)
    # A partial of a pack's model is built on first use, as the model is, rather
    # than at the import that declares it.
    from charter.types.model import PackModel

    base = PackModel if issubclass(model, PackModel) else None

    return create_model(
        name or f"Partial{model.__name__}",
        __base__=base,
        __doc__=doc or f"{model.__name__}, with every field optional.",
        __module__=caller,
        __validators__=_carry_validators(model, set(fields)),
        **fields,
    )
