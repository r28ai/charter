# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schema for Tavily POST /extract.

API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/extract
"""

from __future__ import annotations

from typing import Annotated, List, Optional, Union

from pydantic import Field, model_validator

from charter.packs.tavily.types.common import ContentFormat, ExtractDepth
from charter.types import Body, ServerDefault
from charter.types.model import PackModel

__all__ = ["ExtractRequest"]


class ExtractRequest(PackModel):
    """Extract clean content from one or more URLs.

    API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/extract
    """

    urls: Annotated[
        Union[str, List[str]],
        Field(
            ...,
            description=(
                "The URL to extract content from. A list of 1–20 URLs to extract in one request."
            ),
        ),
        Body(),
    ]
    query: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "User intent for reranking extracted content chunks. When provided, "
                "chunks are reranked based on relevance to this query."
            ),
        ),
        Body(),
    ]
    chunks_per_source: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=5,
            description=(
                "Chunks are short content snippets (about 800 characters each) pulled "
                "directly from the source."
            ),
        ),
        Body(),
        ServerDefault(3),
    ]
    extract_depth: Annotated[
        Optional[ExtractDepth],
        Field(
            None,
            description="The depth of the extraction process.",
        ),
        Body(),
        ServerDefault("basic"),
    ]
    include_images: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Include a list of images extracted from the URLs in the response. "
                "Default is false."
            ),
        ),
        Body(),
    ]
    include_favicon: Annotated[
        Optional[bool],
        Field(None, description="Whether to include the favicon URL for each result."),
        Body(),
    ]
    format: Annotated[
        Optional[ContentFormat],
        Field(
            None,
            description=(
                "The format of the extracted web page content. `markdown` returns "
                "content in markdown format. `text` returns plain text and may increase"
                " latency. Output format for extracted content."
            ),
        ),
        Body(),
        ServerDefault("markdown"),
    ]
    timeout: Annotated[
        Optional[float],
        Field(
            None,
            ge=1.0,
            le=60.0,
            description=(
                "Maximum time in seconds to wait for the URL extraction before timing "
                "out. Must be between 1.0 and 60.0 seconds."
            ),
        ),
        Body(),
    ]
    include_usage: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to include credit usage information in the response. "
                "`NOTE:`The value may be 0 if the total successful URL extractions has "
                "not yet reached 5 calls."
            ),
        ),
        Body(),
    ]

    @model_validator(mode="after")
    def _cross_field_rules(self) -> ExtractRequest:
        if self.chunks_per_source is not None and not self.query:
            raise ValueError("chunks_per_source requires query.")
        if isinstance(self.urls, list) and len(self.urls) > 20:
            raise ValueError("urls accepts at most 20 entries.")
        return self
