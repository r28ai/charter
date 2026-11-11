# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for Firecrawl crawl endpoints.

API Reference: https://docs.firecrawl.dev/api-reference/endpoint/crawl
"""

from __future__ import annotations

from typing import Annotated, List, Literal, Optional

from pydantic import Field

from charter.packs.firecrawl.types.common import ScrapeOptionsNested, Webhook
from charter.types import Body, Path, ServerDefault, WireName
from charter.types.model import PackModel

__all__ = [
    "CrawlRequest",
    "CrawlStatusRequest",
    "CrawlCancelRequest",
    "CrawlErrorsRequest",
    "CrawlParamsPreviewRequest",
    "CrawlActiveRequest",
]


class CrawlRequest(PackModel):
    """Recursively crawl a website and scrape each page.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/crawl
    """

    url: Annotated[str, Field(..., description="The base URL to start crawling from"), Body()]
    prompt: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "A prompt to use to generate the crawler options (all the parameters "
                "below) from natural language. Explicitly set parameters will override "
                "the generated equivalents."
            ),
        ),
        Body(),
    ]
    exclude_paths: Annotated[
        Optional[List[str]],
        Field(
            None,
            max_length=1000,
            description="URL pathname regex patterns that exclude matching URLs from the crawl.",
        ),
        Body(),
    ]
    include_paths: Annotated[
        Optional[List[str]],
        Field(
            None,
            max_length=1000,
            description="URL pathname regex patterns that include matching URLs in the crawl.",
        ),
        Body(),
    ]
    max_discovery_depth: Annotated[
        Optional[int],
        Field(None, description="Maximum depth to crawl based on discovery order."),
        Body(),
    ]
    sitemap: Annotated[
        Optional[Literal["skip", "include", "only"]],
        Field(
            None,
            description=(
                "Sitemap mode when crawling. If you set it to 'skip', the crawler will "
                "ignore the website sitemap and only crawl the entered URL and discover"
                " pages from there onwards."
            ),
        ),
        Body(),
        ServerDefault("include"),
    ]
    ignore_query_parameters: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Do not re-scrape the same path with different (or none) query parameters"
            ),
        ),
        Body(),
    ]
    regex_on_full_url: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, includePaths and excludePaths regex patterns are matched "
                "against the full URL (including query parameters) instead of just the "
                "URL pathname."
            ),
        ),
        Body(),
        WireName("regexOnFullURL"),
    ]
    limit: Annotated[
        Optional[int],
        Field(
            None,
            description="Maximum number of pages to crawl. Default limit is 10000.",
        ),
        Body(),
        ServerDefault(10000),
    ]
    crawl_entire_domain: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Allows the crawler to follow internal links to sibling or parent URLs,"
                " not just child paths. false: Only crawls deeper (child) URLs. → e.g."
            ),
        ),
        Body(),
    ]
    allow_external_links: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Allows the crawler to follow links to external websites. External "
                "links are followed one hop (the links found on those external pages "
                "are not crawled)."
            ),
        ),
        Body(),
    ]
    allow_subdomains: Annotated[
        Optional[bool],
        Field(
            None, description="Allows the crawler to follow links to subdomains of the main domain."
        ),
        Body(),
    ]
    ignore_robots_txt: Annotated[
        Optional[bool],
        Field(None, description="Ignore the website's robots.txt rules. Enterprise only."),
        Body(),
    ]
    robots_user_agent: Annotated[
        Optional[str],
        Field(
            None, description="Custom User-Agent string for robots.txt evaluation. Enterprise only."
        ),
        Body(),
    ]
    delay: Annotated[
        Optional[float],
        Field(
            None,
            description="Delay in seconds between scrapes. Setting this forces concurrency to 1.",
        ),
        Body(),
    ]
    max_concurrency: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Maximum number of concurrent scrapes. This parameter allows you to set"
                " a concurrency limit for this crawl. If not specified, the crawl "
                "adheres to your team's concurrency limit."
            ),
        ),
        Body(),
    ]
    webhook: Annotated[
        Optional[Webhook], Field(None, description="A webhook specification object."), Body()
    ]
    scrape_options: Annotated[
        Optional[ScrapeOptionsNested],
        Field(None, description="Options applied when scraping each crawled page."),
        Body(),
    ]
    zero_data_retention: Annotated[
        Optional[bool],
        Field(None, description="If true, this will enable zero data retention for this crawl."),
        Body(),
    ]


class CrawlStatusRequest(PackModel):
    """Get the status of a crawl job.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/crawl-get
    """

    id: Annotated[str, Field(..., description="The ID of the crawl job"), Path()]


class CrawlCancelRequest(PackModel):
    """Cancel a crawl job.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/crawl-delete
    """

    id: Annotated[str, Field(..., description="The ID of the crawl job"), Path()]


class CrawlErrorsRequest(PackModel):
    """Get errors from a crawl job.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/crawl-get-errors
    """

    id: Annotated[str, Field(..., description="The ID of the crawl job"), Path()]


class CrawlParamsPreviewRequest(PackModel):
    """Preview crawl parameters generated from a natural language prompt.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/crawl-params-preview
    """

    url: Annotated[str, Field(..., description="The URL to crawl"), Body()]
    prompt: Annotated[
        str,
        Field(
            ...,
            max_length=10000,
            description="Natural language prompt describing what you want to crawl",
        ),
        Body(),
    ]


class CrawlActiveRequest(PackModel):
    """Get all active crawls for the authenticated team.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/crawl-active
    """
