# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
``PackModel``, the base of every model a pack declares: built on first use.

Pydantic builds a model's validator when its class statement runs, so importing
a pack built every model in it, used or not. That was most of a pack's import
time — 5.2s of the 5.9s the engineering family took to serve its first tool
list, for 59 of the 550 tools the packs declare — and an MCP client that starts
its turn while servers are still starting (Codex does) saw no tools at all.

Deferred, a class statement only collects its fields, and the validator is built
the first time anything validates, serializes or asks for a JSON schema. What a
model *declares* is unchanged; only when pydantic does the work moves.

Deferral needs pydantic to say whether a model's fields resolved without
building it, which ``__pydantic_fields_complete__`` does from 2.11. On an older
pydantic models build eagerly, as before.

A forward reference still has to be resolved once every class it names exists,
and :func:`resolve_forward_refs` is the call for that: it rebuilds only a model
whose fields did not resolve, where ``model_rebuild()`` on a deferred model would
build it in full. That difference is the point in a recursive module. Linear's
filters rebuilt 61 models, each regenerating the whole cycle; 40 of them need it.
"""

from __future__ import annotations

import re
import sys
import threading
import typing
from typing import Any, Callable, Dict, List, Optional, Sequence, Set

from pydantic import BaseModel, ConfigDict

__all__ = ["DEFERRED", "PackModel", "fields_resolved", "resolve_forward_refs"]

# Whether this pydantic can report resolved fields apart from a built model.
DEFERRED: bool = hasattr(BaseModel, "__pydantic_fields_complete__")


class PackModel(BaseModel):
    """A pack's model: fields collected at definition, validator built on first use."""

    model_config = ConfigDict(defer_build=DEFERRED)

    @classmethod
    def model_rebuild(
        cls,
        *,
        force: bool = False,
        raise_errors: bool = True,
        _parent_namespace_depth: int = 2,
        _types_namespace: Any = None,
    ) -> Optional[bool]:
        """Pydantic's rebuild, run where it fits when a cycle is too deep for the
        caller's stack: pydantic calls this for a deferred model's first use too.

        One frame deeper than pydantic's own, so the caller it reads names from is
        one further up; and in room, on another thread, those names are passed.
        """
        try:
            return super().model_rebuild(
                force=force,
                raise_errors=raise_errors,
                # 0 is "no caller's names", which one frame more must not change.
                _parent_namespace_depth=_parent_namespace_depth + 1
                if _parent_namespace_depth
                else 0,
                _types_namespace=_types_namespace,
            )
        except RecursionError:
            namespace = _types_namespace
            if namespace is None:
                module = sys.modules.get(cls.__module__)
                namespace = dict(vars(module)) if module else {}
                if _parent_namespace_depth:
                    namespace.update(sys._getframe(_parent_namespace_depth - 1).f_locals)
            rebuild = super().model_rebuild
            return in_room(
                lambda: rebuild(force=force, raise_errors=raise_errors, _types_namespace=namespace)
            )


def fields_resolved(model: Any) -> bool:
    """Whether every annotation ``model`` declares names something in scope.

    A built model has resolved fields by definition; a deferred one says so
    itself. Both only ever go from False to True.
    """
    return bool(
        getattr(model, "__pydantic_complete__", True)
        or getattr(model, "__pydantic_fields_complete__", False)
    )


def resolve_forward_refs(*models: type[BaseModel]) -> None:
    """Resolve each model's forward references, now that what they name exists.

    For a module whose models refer to classes defined after them — the call
    that would otherwise be ``model_rebuild()``. Pass every model at once. A
    model whose fields already resolved is left deferred, and the rest are
    rebuilt dependencies first: a rebuild reuses the models already built and
    regenerates the ones that are not, so the order is the cost. Sheets' 57
    unresolved models took 0.94s rebuilt in the module's alphabetical order and
    0.22s this way. Only models passed here are ever rebuilt.

    Names resolve where this is called from, as they would for a direct
    ``model_rebuild()``: the caller's namespace is passed to pydantic, which
    would otherwise read this function's.

    A cycle large enough is rebuilt where it fits (:func:`in_room`): pydantic
    builds a cycle depth-first, some seven frames a model, and Elasticsearch's
    156 mutually referring models need more than Python's 1,000.
    """
    caller = sys._getframe(1)
    namespace = {**caller.f_globals, **caller.f_locals}
    for model in _dependencies_first(models):
        if not fields_resolved(model):
            try:
                model.model_rebuild(_types_namespace=namespace)
            except RecursionError:
                in_room(lambda m=model: m.model_rebuild(_types_namespace=namespace))


# Where a recursion too deep for the caller runs instead: a thread of its own, with
# a stack this large (address space, reserved rather than used) and this limit.
_ROOM_STACK = 256 * 1024 * 1024
_ROOM_LIMIT = 100_000
_ROOM = threading.local()
# The limit is the process's, so it is raised for the first build in room and put
# back after the last; no lock is held while one runs, since a build may wait on a
# lock its caller's caller holds (a schema store's, during a walk).
_ROOM_STATE = threading.Lock()
_room_users = 0
_room_previous = 0


def in_room(build: Callable[[], Any]) -> Any:
    """``build()``, run where a deep recursion fits.

    Raising the recursion limit alone is not enough: on Python 3.10 each frame
    also takes C stack, and a thread other than the main one may have little. So
    the build runs on a thread with a large stack, and the limit is raised only
    while builds run in room, then put back. Only a build that has already failed
    for depth comes here.
    """
    global _room_users, _room_previous
    if getattr(_ROOM, "inside", False):
        # Already in room: a view built inside a walk that needed it.
        return build()
    outcome: Dict[str, Any] = {}

    def run() -> None:
        _ROOM.inside = True
        try:
            outcome["value"] = build()
        except BaseException as exc:  # noqa: BLE001 - re-raised on the caller's thread
            outcome["error"] = exc

    with _ROOM_STATE:
        if _room_users == 0:
            _room_previous = sys.getrecursionlimit()
            sys.setrecursionlimit(max(_room_previous, _ROOM_LIMIT))
        _room_users += 1
        previous_stack = threading.stack_size()
        try:
            threading.stack_size(_ROOM_STACK)
        except (ValueError, RuntimeError):  # a platform that refuses the size
            pass
        try:
            worker = threading.Thread(target=run, name="charter-deep-build")
        finally:
            threading.stack_size(previous_stack)
    try:
        worker.start()
        worker.join()
    finally:
        with _ROOM_STATE:
            _room_users -= 1
            if _room_users == 0:
                sys.setrecursionlimit(_room_previous)
    if "error" in outcome:
        raise outcome["error"]
    return outcome.get("value")


def _dependencies_first(models: Sequence[type[BaseModel]]) -> List[type[BaseModel]]:
    """``models``, each after the ones among them its fields name.

    Only the order is decided here, so a name it misreads costs time and never
    correctness: pydantic still resolves every annotation itself. An unresolved
    field is a ``ForwardRef`` whose text is searched for the models' names; a
    resolved one is walked for the classes it holds. In a cycle, any order.
    """
    by_name: Dict[str, type[BaseModel]] = {model.__name__: model for model in models}
    word = re.compile(r"[A-Za-z_]\w*")

    def named_by(model: type[BaseModel]) -> Set[type[BaseModel]]:
        found: Set[type[BaseModel]] = set()
        for field in model.model_fields.values():
            stack: List[Any] = [field.annotation]
            while stack:
                annotation = stack.pop()
                if isinstance(annotation, (str, typing.ForwardRef)):
                    text = annotation if isinstance(annotation, str) else annotation.__forward_arg__
                    found.update(by_name[n] for n in word.findall(text) if n in by_name)
                elif (
                    isinstance(annotation, type) and by_name.get(annotation.__name__) is annotation
                ):
                    found.add(annotation)
                else:
                    stack.extend(typing.get_args(annotation))
        found.discard(model)
        return found

    ordered: List[type[BaseModel]] = []
    seen: Set[type[BaseModel]] = set()
    for root in models:
        if root in seen:
            continue
        # Iterative post-order, so a deep graph cannot reach the recursion limit.
        seen.add(root)
        stack = [(root, iter(named_by(root)))]
        while stack:
            model, pending = stack[-1]
            child = next(pending, None)
            if child is None:
                stack.pop()
                ordered.append(model)
            elif child not in seen:
                seen.add(child)
                stack.append((child, iter(named_by(child))))
    return ordered
