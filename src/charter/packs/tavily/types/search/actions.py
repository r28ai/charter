# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schema for Tavily POST /search.

API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/search
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field, model_validator

from charter.packs.tavily.types.common import (
    Country,
    IncludeAnswer,
    IncludeDomainsMode,
    IncludeRawContent,
    SearchDepth,
    TimeRange,
    Topic,
)
from charter.types import Body, Gloss, ServerDefault
from charter.types.model import PackModel

__all__ = ["SearchRequest"]


class SearchRequest(PackModel):
    """Execute a real-time web search optimized for AI agents.

    API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/search
    """

    query: Annotated[
        str,
        Field(..., description="Search query to execute."),
        Body(),
    ]
    search_depth: Annotated[
        Optional[SearchDepth],
        Field(
            None,
            description=(
                "Controls the latency vs. relevance tradeoff and how "
                "`results[].content` is generated:\n- `advanced`: Highest relevance with"
                " increased latency. Best for detailed, high-precision queries."
            ),
        ),
        Body(),
        ServerDefault("basic"),
    ]
    chunks_per_source: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=3,
            description=(
                "Chunks are short content snippets (about 500 characters each for "
                "`basic` and `fast`, 800 for `advanced`) pulled directly from the "
                "source. Use `chunks_per_source` to define the maximum number of "
                "relevant chunks returned per source and to control the `content` "
                "length."
            ),
        ),
        Body(),
        ServerDefault(3),
    ]
    max_results: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            le=20,
            description="The maximum number of search results to return.",
        ),
        Body(),
        ServerDefault(10),
    ]
    max_age_hours: Annotated[
        Optional[int],
        Field(
            None,
            ge=-1,
            le=720,
            description=(
                "The maximum age in hours of Tavily's cached copy of each result. Unset "
                "(default): Tavily serves cached copies and fetches pages live as "
                "needed. `1` to `720` (30 days): only return a cached copy fetched within "
                "that many hours. `0`: always fetch the page live. `-1`: never fetch live. "
                "Lower values do not cost more credits, but fetching live adds latency. "
                "Results whose cached copy is too old and can't be fetched live are left "
                "out, so you may get fewer than `max_results`. On non-paying plans, live "
                "fetching is best-effort. While Tavily is under heavy load, requests that "
                "set `max_age_hours` may be refused with `434 Flex tier capacity exceeded`."
            ),
        ),
        Body(),
    ]
    topic: Annotated[
        Optional[Topic],
        Field(
            None,
            description=(
                "The category of the search.`news` is useful for retrieving real-time "
                "updates, particularly about politics, sports, and major current events"
                " covered by mainstream media sources."
            ),
        ),
        Body(),
        Gloss(
            "The server applies `general` when this is absent. `news` automatically"
            " enables `include_published_date`."
        ),
    ]
    time_range: Annotated[
        Optional[TimeRange],
        Field(
            None,
            description=(
                "The time range back from the current date to filter results by publish"
                " date. Continuously updated pages, such as weather forecasts and "
                "prices, keep old publish dates and get filtered out."
            ),
        ),
        Body(),
    ]
    start_date: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Will return all results after the specified start date based on "
                "publish date. Required to be written in the format YYYY-MM-DD."
            ),
        ),
        Body(),
    ]
    end_date: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Will return all results before the specified end date based on publish"
                " date. Required to be written in the format YYYY-MM-DD."
            ),
        ),
        Body(),
    ]
    include_published_date: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Include a `published_date` field in each result. The date is Tavily's "
                "best estimate of when the source was published or last updated, so it "
                "can be later than the original publish date."
            ),
        ),
        Body(),
    ]
    filter_by_published_date: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Remove results whose published date falls outside the `time_range`, "
                "`start_date`, or `end_date` window. Results with no detectable "
                "published date are also removed."
            ),
        ),
        Body(),
    ]
    include_answer: Annotated[
        Optional[IncludeAnswer],
        Field(
            None,
            description=(
                "Include an LLM-generated answer to the provided query. `basic` or "
                "`true` returns a quick answer. `advanced` returns a more detailed "
                "answer."
            ),
        ),
        Body(),
        ServerDefault("false"),
    ]
    include_raw_content: Annotated[
        Optional[IncludeRawContent],
        Field(
            None,
            description=(
                "Include the cleaned and parsed HTML content of each search result. "
                "`markdown` or `true` returns search result content in markdown format."
                " `text` returns the plain text from the results and may increase "
                "latency."
            ),
        ),
        Body(),
        ServerDefault("false"),
    ]
    include_images: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Include images in the response. Returns both a top-level `images` list"
                " of query-related images and an `images` array inside each result "
                "object with images extracted from that specific source."
            ),
        ),
        Body(),
    ]
    include_image_descriptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When `include_images` is `true`, also add a descriptive text for each image."
            ),
        ),
        Body(),
    ]
    include_favicon: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to include the favicon URL for each result.",
        ),
        Body(),
    ]
    include_domains: Annotated[
        Optional[List[str]],
        Field(
            None,
            max_length=300,
            description=(
                "A list of domains to specifically include in the search results. "
                "Maximum 300 domains."
            ),
        ),
        Body(),
    ]
    exclude_domains: Annotated[
        Optional[List[str]],
        Field(
            None,
            max_length=150,
            description=(
                "A list of domains to specifically exclude from the search results. "
                "Maximum 150 domains."
            ),
        ),
        Body(),
    ]
    include_domains_mode: Annotated[
        Optional[IncludeDomainsMode],
        Field(
            None,
            description=(
                "Controls how `include_domains` is applied. `restrict` limits results to only "
                "the listed domains. `prefer` also searches the rest of the web, so results "
                "outside `include_domains` can still surface, rather than excluding them. "
                "Defaults to `restrict`, so `include_domains` acts as a hard filter unless set "
                "to `prefer`. Setting it without `include_domains` returns a 400 error."
            ),
        ),
        Body(),
    ]
    country: Annotated[
        Optional[Country],
        Field(
            None,
            description=(
                "Boost search results from a specific country. This will prioritize "
                "content from the selected country in the search results. Available "
                "only if topic is `general`."
            ),
        ),
        Body(),
        Gloss(
            "Boost results from a country using Tavily's lowercase English country "
            "name (for example `united states`)."
        ),
    ]
    language: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Boost search results in a specific language. Accepts an ISO 639-1 code"
                " (e.g. `en`, `fr`, `zh-cn`) or an English language name (e.g. "
                "`english`, `french`)."
            ),
        ),
        Body(),
    ]
    filter_by_language: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Strictly filter out search results that don't match the `language` "
                "parameter, instead of only boosting them in ranking. Requires "
                "`language` to be set; returns a 400 error otherwise."
            ),
        ),
        Body(),
    ]
    auto_parameters: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When `auto_parameters` is enabled, Tavily automatically configures "
                "search parameters based on your query's content and intent. You can "
                "still set other parameters manually, and your explicit values will "
                "override the automatic ones."
            ),
        ),
        Body(),
    ]
    exact_match: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Ensure that only search results containing the exact quoted phrase(s) "
                "in the query are returned, bypassing synonyms or semantic variations. "
                "Wrap target phrases in quotes within your query (e.g."
            ),
        ),
        Body(),
    ]
    include_usage: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to include credit usage information in the response.",
        ),
        Body(),
    ]
    safe_search: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to filter out adult or unsafe content from results. Not "
                "supported for `fast` or `ultra-fast` search depths."
            ),
        ),
        Body(),
    ]

    @model_validator(mode="after")
    def _cross_field_rules(self) -> SearchRequest:
        if self.include_domains_mode is not None and not self.include_domains:
            raise ValueError("include_domains_mode requires include_domains.")
        if self.filter_by_language and not self.language:
            raise ValueError("filter_by_language requires language.")
        if self.country is not None and self.topic not in (None, "general"):
            raise ValueError("country is available only when topic is general.")
        if self.chunks_per_source is not None and self.search_depth in ("ultra-fast",):
            raise ValueError("chunks_per_source is unavailable when search_depth is ultra-fast.")
        if self.safe_search and self.search_depth in ("fast", "ultra-fast"):
            raise ValueError(
                "safe_search is not supported when search_depth is fast or ultra-fast."
            )
        return self
