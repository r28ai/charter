# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for Firecrawl research paper index endpoints.

API Reference: https://docs.firecrawl.dev/api-reference/endpoint/research-search-papers
"""

from __future__ import annotations

from typing import Annotated, Literal, Optional

from pydantic import Field

from charter.types import Path, Query, ServerDefault, WireName
from charter.types.model import PackModel

__all__ = [
    "ResearchPapersSearchRequest",
    "ResearchPaperGetRequest",
    "ResearchSimilarPapersRequest",
]

ResearchSimilarMode = Literal["similar", "citers", "references"]


class ResearchPapersSearchRequest(PackModel):
    """Search the research paper index.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/research-search-papers
    """

    query: Annotated[
        str, Field(..., min_length=1, description="Natural-language paper search query."), Query()
    ]
    k: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=500,
            description="Maximum number of ranked papers to return.",
        ),
        Query(),
        ServerDefault(40),
    ]
    authors: Annotated[
        Optional[str],
        Field(None, description="Author substring filter. Repeat or pass a comma-separated value."),
        Query(),
    ]
    categories: Annotated[
        Optional[str],
        Field(None, description="Paper category filter. Repeat or pass a comma-separated value."),
        Query(),
    ]
    from_: Annotated[
        Optional[str],
        Field(None, description="Inclusive lower bound on created/updated date."),
        Query(),
        WireName("from"),
    ]
    to: Annotated[
        Optional[str],
        Field(None, description="Inclusive upper bound on created/updated date."),
        Query(),
    ]
    sort: Annotated[
        Optional[Literal["relevance", "date_desc"]],
        Field(
            None,
            description=(
                "Result order. `relevance` (default) returns the most relevant papers "
                "first. `date_desc` returns the newest papers among the most relevant "
                "matches, newest first by created date, with undated papers last. It "
                "does not list every paper in a date range; use `from` and `to` for "
                "that."
            ),
        ),
        Query(),
    ]


class ResearchPaperGetRequest(PackModel):
    """Inspect or read a paper from the research index.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/research-get-paper
    """

    id: Annotated[
        str,
        Field(
            ..., description="Paper reference: a canonical paperId or source-specific primaryId."
        ),
        Path(),
    ]
    query: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            description=(
                "When present, returns the top matching full-text passages for this "
                "question. Omit it to inspect metadata only."
            ),
        ),
        Query(),
    ]
    k: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=50,
            description="Passage count for read mode. Only valid when query is present.",
        ),
        Query(),
        ServerDefault(4),
    ]


class ResearchSimilarPapersRequest(PackModel):
    """Find related papers from the research index.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/research-related-papers
    """

    id: Annotated[str, Field(..., description="Primary seed paper reference."), Path()]
    intent: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            description="Natural-language ranking/filtering intent used for semantic ranking.",
        ),
        Query(),
    ]
    mode: Annotated[
        Optional[ResearchSimilarMode],
        Field(
            None,
            description="Structural expansion mode.",
        ),
        Query(),
        ServerDefault("similar"),
    ]
    k: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=500,
            description="Maximum number of related papers to return.",
        ),
        Query(),
        ServerDefault(40),
    ]
    rerank: Annotated[
        Optional[bool],
        Field(None, description="Apply an additional rerank over fused candidates."),
        Query(),
    ]
    anchor: Annotated[
        Optional[str],
        Field(
            None,
            description="Additional seed paper reference. Repeat this parameter for multiple anchors.",
        ),
        Query(),
    ]
