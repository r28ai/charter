# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
``charter draft``: a pack drafted from an API's own description, word for word.

Two drafters, chosen by the source:

- :mod:`charter.draft.openapi` reads an OpenAPI 3.0 or 3.1, Swagger 2.0 or Google
  discovery document, and writes one tool per operation.
- :mod:`charter.draft.graphql` reads a GraphQL schema (a ``.graphql`` file, a saved
  introspection result, or the endpoint itself, which it introspects), and writes
  one tool per root field, each sending a fixed document.

Neither uses a model, and fetching the source is the only network call either
makes. Each prints what it cannot decide, for the review that edits the draft.
"""

from __future__ import annotations

import sys
from typing import List, Optional, Set

from charter.draft import graphql, openapi
from charter.draft.graphql_schema import is_graphql_source

__all__ = ["main"]

_GRAPHQL_HELP = (
    "A GraphQL schema is drafted one tool per root field: a .graphql file or its URL, "
    "a saved introspection result (.json), or the endpoint itself; pass --graphql for "
    "an endpoint whose URL does not say graphql. Its own flags, --endpoint (where the "
    "tools POST, for a schema file) and --only (root fields), are listed by "
    "`charter draft <schema> --help`."
)


def _value_flags() -> Set[str]:
    """Every flag of either drafter that takes a value, so the source is not one."""
    flags: Set[str] = set()
    for parser in (openapi.build_parser(), graphql.build_parser()):
        for action in parser._actions:
            if action.option_strings and action.nargs != 0:
                flags.update(action.option_strings)
    return flags


def source_of(argv: List[str]) -> Optional[str]:
    """The positional argument of a ``charter draft`` command line, if it has one."""
    takes_value = _value_flags()
    tokens = iter(argv)
    for token in tokens:
        if token == "--":
            return next(tokens, None)
        if token.startswith("-"):
            if "=" not in token and token in takes_value:
                next(tokens, None)
            continue
        return token
    return None


def _warn_if_shipped(argv: List[str]) -> None:
    """A draft named as a shipped pack is shadowed by it in ``charter <name>``."""
    from charter.mcp import PACKS

    name = None
    for i, token in enumerate(argv):
        if token == "--pack" and i + 1 < len(argv):
            name = argv[i + 1]
        elif token.startswith("--pack="):
            name = token.split("=", 1)[1]
    if name in PACKS:
        print(
            f"charter: {name} is also a shipped pack, which `charter {name}` calls before "
            "this draft. Give the draft another --pack to call it from the command line.",
            file=sys.stderr,
        )


def main(
    argv: Optional[List[str]] = None, *, repo: bool = False, prog: str = "charter draft"
) -> int:
    """Draft with whichever drafter reads the source; the OpenAPI one when unsure."""
    args = list(argv or [])
    # An endpoint is GraphQL by its path when it says so; `--graphql` for one that
    # does not (`https://api.example.com/v1/query`), which no request can settle.
    forced = "--graphql" in args
    args = [a for a in args if a != "--graphql"]
    source = source_of(args)
    if not repo:
        _warn_if_shipped(args)
    if source is not None and (forced or is_graphql_source(source)):
        return graphql.main(args, repo=repo, prog=prog)
    if source is None:
        # `charter draft --help`, or no source at all: the OpenAPI drafter's usage,
        # which says how to reach the GraphQL one.
        parser = openapi.build_parser(repo=repo, prog=prog)
        parser.epilog = _GRAPHQL_HELP
        parser.parse_args(args)
    return openapi.main(args, repo=repo, prog=prog)
