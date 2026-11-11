# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

from typing import Annotated, List, Literal, Optional, Union

from pydantic import Field

from charter.packs.firecrawl.types.common import ScrapeOptionsNested, ThreatProtectionOverride
from charter.types import Body, ConflictsWith, Gloss, Path, ServerDefault, Undocumented, WireName
from charter.types.model import PackModel

__all__ = [
    "SearchSource",
    "SearchCategory",
    "SearchRequest",
    "ValuableSource",
    "ValuableResult",
    "MissingContent",
    "SearchFeedbackRequest",
]


class SearchSource(PackModel):
    """A source to search. Determines which result arrays appear in the response.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/search
    """

    type_: Literal["web", "images", "news", "alexandria"] = Field(
        ..., alias="type", description="The source type to search."
    )
    tbs: Optional[str] = Field(
        None,
        description=(
            "Time-based search parameter. Supports predefined time ranges (`qdr:h`,"
            " `qdr:d`, `qdr:w`, `qdr:m`, `qdr:y`), custom date ranges "
            "(`cdr:1,cd_min:MM/DD/YYYY,cd_max:MM/DD/YYYY`), and sort by date "
            "(`sbd:1`). Values can be combined, e.g."
        ),
    )
    location: Optional[str] = Field(
        None,
        description=(
            "Location parameter for search results (e.g. `San "
            "Francisco,California,United States`). For best results, set both this "
            "and the `country` parameter."
        ),
    )


class SearchCategory(PackModel):
    """A category to filter search results by.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/search
    """

    type_: Literal["developer", "gov", "research", "pdf"] = Field(
        ..., alias="type", description="The category type to filter results by."
    )


class SearchRequest(PackModel):
    """Search the web using Firecrawl's /search endpoint.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/search
    """

    query: Annotated[
        str,
        Field(..., max_length=500, description="The search query"),
        Body(),
    ]
    limit: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "Maximum number of results to return (per source type when using multiple sources)"
            ),
        ),
        Body(),
        ServerDefault(10),
    ]
    sources: Annotated[
        Optional[List[Union[Literal["web", "images", "news", "alexandria"], SearchSource]]],
        Field(
            None,
            description=(
                "Sources to search. Will determine the arrays available in the "
                "response. Defaults to ['web']. The plain string form (e.g. `[\"web\", "
                '"alexandria"]`) is also accepted. The `alexandria` source returns tool'
                " contracts discovered from the Alexandria catalogue in `data.tools` "
                "instead of search results; it is free and is never counted in "
                "`creditsUsed`. Requires the team's Alexandria access to be enabled "
                "(403 otherwise)."
            ),
        ),
        Body(),
        Gloss("Objects add source-specific options such as tbs and location."),
    ] = None
    categories: Annotated[
        Optional[List[Union[Literal["developer", "gov", "research", "pdf"], SearchCategory]]],
        Field(
            None,
            description=(
                "Categories to filter results by. Pass either an array of category "
                'names, such as `["research", "pdf"]`, or an array of objects, such as '
                '`[{"type": "research"}]`; one array cannot mix the two forms.'
            ),
        ),
        Body(),
    ]
    include_domains: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Restricts search results to the specified domains. Domains should be "
                "hostnames only, without protocol or path. Cannot be used with "
                "excludeDomains."
            ),
        ),
        Body(),
        ConflictsWith(
            "exclude_domains", reason="Drop excludeDomains to restrict to includeDomains."
        ),
    ]
    exclude_domains: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Excludes search results from the specified domains. Domains should be "
                "hostnames only, without protocol or path. Cannot be used with "
                "includeDomains."
            ),
        ),
        Body(),
        ConflictsWith("include_domains", reason="Drop includeDomains to exclude domains."),
    ]
    tbs: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Time-based search parameter. Supports predefined time ranges "
                "(qdr:h, qdr:d, qdr:w, qdr:m, qdr:y), custom date ranges "
                "(cdr:1,cd_min:MM/DD/YYYY,cd_max:MM/DD/YYYY), and sort by date (sbd:1)."
            ),
        ),
        Body(),
    ]
    location: Annotated[
        Optional[str],
        Field(
            None,
            description="Location parameter for search results (e.g. San Francisco,California,United States).",
        ),
        Body(),
    ]
    country: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ISO country code for geo-targeting search results (e.g. `US`). For "
                "best results, set both this and the `location` parameter."
            ),
        ),
        Body(),
        ServerDefault("US"),
    ]
    safe: Annotated[
        Optional[bool],
        Field(
            None,
            description="When true, filters explicit content from search results (SafeSearch).",
        ),
        Body(),
    ]
    timeout: Annotated[
        Optional[int],
        Field(
            None,
            description="Timeout in milliseconds",
        ),
        Gloss("Milliseconds, not seconds: 30000 is thirty seconds, and 30 fails instantly."),
        Body(),
        ServerDefault(60000),
    ]
    ignore_invalid_urls: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Excludes URLs from the search results that are invalid for other "
                "Firecrawl endpoints. This helps reduce errors if you are piping data "
                "from search into other Firecrawl API endpoints."
            ),
        ),
        Body(),
        WireName("ignoreInvalidURLs"),
    ]
    domain_tools: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Include tool contracts whose provider matches the domains of the returned "
                "web results. Defaults to on when `alexandria` is among the sources; set "
                "`false` to disable, or `true` alone to add domain-matched tools beside "
                "ordinary web results. Free."
            ),
        ),
        Body(),
    ]
    tool_detail: Annotated[
        Optional[Literal["compact", "summary", "full"]],
        Field(
            None,
            description=(
                "How much of each tool contract to return in `data.tools`. `compact` returns "
                "only `provider`, `capability`, and `description`. `summary` returns the "
                "full tool entry without `options` and `response`. `full` also returns "
                "`options`, `response`, and `examples`."
            ),
        ),
        Body(),
    ]
    highlights: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Generate query-relevant highlights for search results. Set to false to"
                " return provider descriptions or snippets without highlighting."
            ),
        ),
        Body(),
        ServerDefault(True),
    ]
    enterprise: Annotated[
        Optional[List[Literal["anon", "zdr"]]],
        Field(
            None,
            description=(
                'Enterprise search options for Zero Data Retention (ZDR). Use `["zdr"]`'
                ' for end-to-end ZDR (10 credits / 10 results) or `["anon"]` for '
                "anonymized ZDR (2 credits / 10 results)."
            ),
        ),
        Body(),
    ]
    scrape_options: Annotated[
        Optional[ScrapeOptionsNested],
        Field(None, description="Options for scraping search results"),
        Body(),
    ]
    threat_protection: Annotated[
        Optional[ThreatProtectionOverride],
        Field(None, description="Per-request threat protection override. Enterprise feature."),
        Body(),
    ]


class ValuableSource(PackModel):
    """A search result source marked as valuable in feedback."""

    url: str = Field(..., description="URL of the valuable source.")
    reason: Optional[str] = Field(
        None, max_length=1000, description="Why this source was valuable."
    )


class ValuableResult(PackModel):
    """A useful result, addressed by the group it appears in and its position there."""

    source: Annotated[
        Literal["web", "images", "news"],
        Field(...),
        Undocumented("The `data` group the result appears in."),
    ]
    position: Annotated[
        int,
        Field(..., ge=1, le=100),
        Undocumented("The result's 1-indexed position within its group."),
    ]
    reason: Annotated[
        Optional[str],
        Field(None, max_length=1000),
        Undocumented("Why it was useful."),
    ] = None


class MissingContent(PackModel):
    """Content the search results failed to cover."""

    topic: str = Field(
        ..., min_length=1, max_length=200, description="Topic that was missing from the results."
    )
    description: Optional[str] = Field(
        None, max_length=2000, description="Additional detail about what was missing."
    )


class SearchFeedbackRequest(PackModel):
    """Submit feedback for a search job.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/search-feedback
    """

    job_id: Annotated[str, Field(..., description="Search job id returned by /search."), Path()]
    rating: Annotated[
        Literal["good", "partial", "bad"],
        Field(..., description="Overall rating for the search results."),
        Body(),
    ]
    valuable_sources: Annotated[
        Optional[List[ValuableSource]],
        Field(None, max_length=50, description="Sources that were especially useful."),
        Body(),
    ]
    valuable_results: Annotated[
        Optional[List[ValuableResult]],
        Field(
            None,
            max_length=50,
            description=(
                "Results that were useful, each addressed by the `data` group it appears in "
                "and its 1-indexed position within that group. Results are returned grouped "
                "(`data.web`, `data.images`, `data.news`) and each group is numbered from 1 "
                "independently, so `source` is required. List every useful result; unlisted "
                "results are treated as not useful. Positions beyond what the group actually "
                "returned are ignored."
            ),
        ),
        Body(),
    ]
    missing_content: Annotated[
        Optional[List[MissingContent]],
        Field(None, max_length=20, description="Topics or content missing from the results."),
        Body(),
    ]
    query_suggestions: Annotated[
        Optional[str],
        Field(None, max_length=2000, description="Suggested alternative queries."),
        Body(),
    ]
    origin: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Origin label for the feedback. The server applies 'api' when this is absent."
            ),
        ),
        Body(),
    ]
    integration: Annotated[
        Optional[str],
        Field(None, description="Optional integration identifier."),
        Body(),
    ]
