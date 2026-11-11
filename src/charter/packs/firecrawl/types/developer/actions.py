# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for the Firecrawl developer index search endpoint.

API Reference: https://docs.firecrawl.dev/api-reference/endpoint/developer-search
"""

from __future__ import annotations

from typing import Annotated, List, Literal, Optional

from pydantic import Field

from charter.types import Query, ServerDefault, WireName
from charter.types.model import PackModel

__all__ = ["DeveloperSearchRequest"]

DeveloperResultType = Literal["doc", "issue", "pull_request", "readme"]


class DeveloperSearchRequest(PackModel):
    """Search the Firecrawl developer index for docs, issues, pull requests, and readmes.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/developer-search
    """

    query: Annotated[
        str,
        Field(..., min_length=1, description="Natural-language question or search phrase."),
        Query(),
    ]
    k: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description="Number of ranked results to return.",
        ),
        Query(),
        ServerDefault(10),
    ]
    types: Annotated[
        Optional[List[DeveloperResultType]],
        Field(
            None,
            description=(
                "Result kinds to search. Defaults to all four. Accepts a repeated "
                "parameter (`types=issue&types=pull_request`) or one comma-separated "
                "value (`types=issue,pull_request`)."
            ),
        ),
        Query(),
    ]
    repos: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Repository slugs to scope the repository half of the index to, such as"
                " `firecrawl/firecrawl`. Applies to the `issue`, `pull_request`, and "
                "`readme` types only."
            ),
        ),
        Query(),
    ]
    sources: Annotated[
        Optional[List[str]],
        Field(
            None,
            max_length=20,
            description=(
                "Documentation source ids to scope the documentation half to, at most "
                "20. Applies to the `doc` type only."
            ),
        ),
        Query(),
    ]
    skills: Annotated[
        Optional[Literal["only"]],
        Field(None, description="Set to 'only' to limit the search to indexed agent-skill files."),
        Query(),
    ]
    passages: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=5,
            description="Matched passages to return per result.",
        ),
        Query(),
        ServerDefault(1),
    ]
    language: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Repository primary language, such as `Rust`. Applies to repository "
                "results only; sending it with no `sources` scope returns no `doc` "
                "results."
            ),
        ),
        Query(),
    ]
    topic: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Repository topic, such as `async`. Applies to repository results only;"
                " sending it with no `sources` scope returns no `doc` results."
            ),
        ),
        Query(),
    ]
    license: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Repository license, such as `MIT`. Applies to repository results only;"
                " sending it with no `sources` scope returns no `doc` results."
            ),
        ),
        Query(),
    ]
    min_stars: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            description=(
                "Lower bound on repository stars. Applies to repository results only; "
                "sending it with no `sources` scope returns no `doc` results."
            ),
        ),
        Query(),
        WireName("min_stars"),
    ]
    max_stars: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            description=(
                "Upper bound on repository stars. Applies to repository results only; "
                "sending it with no `sources` scope returns no `doc` results."
            ),
        ),
        Query(),
        WireName("max_stars"),
    ]
    archived: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Include or exclude archived repositories. Applies to repository "
                "results only; sending it with no `sources` scope returns no `doc` "
                "results."
            ),
        ),
        Query(),
    ]
    fork: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Include or exclude forks. Applies to repository results only; sending "
                "it with no `sources` scope returns no `doc` results."
            ),
        ),
        Query(),
    ]
