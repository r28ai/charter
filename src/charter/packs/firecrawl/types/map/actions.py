# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

from typing import Annotated, List, Literal, Optional

from pydantic import Field

from charter.packs.firecrawl.types.common import AuditMetadata, ThreatProtectionOverride
from charter.types import Body, Gloss, ServerDefault
from charter.types.model import PackModel


class MapLocation(PackModel):
    """Location settings applied to the map request.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/map
    """

    country: Annotated[
        Optional[str],
        Field(
            None,
            pattern=r"^[A-Z]{2}$",
            description="ISO 3166-1 alpha-2 country code (e.g., 'US', 'AU', 'DE', 'JP')",
        ),
        ServerDefault("US"),
    ] = None
    languages: Optional[List[str]] = Field(
        None,
        description="Preferred languages and locales for the request in order of priority.",
    )


class MapRequest(PackModel):
    """Request schema for the Firecrawl POST /map endpoint.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/map
    """

    url: Annotated[
        str,
        Field(..., description="The base URL to start crawling from."),
        Body(),
    ]
    search: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Specify a search query to order the results by relevance. "
                "Example: 'blog' will return URLs that contain the word 'blog' "
                "in the URL ordered by relevance."
            ),
        ),
        Body(),
    ]
    sitemap: Annotated[
        Optional[Literal["skip", "include", "only"]],
        Field(
            None,
            description=(
                "Sitemap mode when mapping. If you set it to `skip`, the sitemap won't "
                "be used to find URLs. If you set it to `only`, only URLs that are in "
                "the sitemap will be returned. By default (`include`), the sitemap and "
                "other methods will be used together to find URLs."
            ),
        ),
        Body(),
        ServerDefault("include"),
    ]
    include_subdomains: Annotated[
        Optional[bool],
        Field(
            None,
            description="Include subdomains of the website",
        ),
        Body(),
        ServerDefault(True),
    ]
    ignore_query_parameters: Annotated[
        Optional[bool],
        Field(
            None,
            description="Do not return URLs with query parameters",
        ),
        Body(),
        ServerDefault(True),
    ]
    ignore_cache: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Bypass the sitemap cache to retrieve fresh URLs. Sitemap data is "
                "cached for up to 7 days; use this parameter when your sitemap has "
                "been recently updated."
            ),
        ),
        Body(),
    ]
    limit: Annotated[
        Optional[int],
        Field(
            None,
            le=100000,
            description="Maximum number of links to return",
        ),
        Body(),
        ServerDefault(5000),
    ]
    timeout: Annotated[
        Optional[int],
        Field(None, description="Timeout in milliseconds. There is no timeout by default."),
        Gloss("Milliseconds, not seconds: 30000 is thirty seconds, and 30 fails instantly."),
        Body(),
    ]
    location: Annotated[
        Optional[MapLocation],
        Field(None, description="Location settings for the request."),
        Body(),
    ]
    audit_metadata: Annotated[
        Optional[AuditMetadata],
        Field(
            None,
            description=(
                "User attribution included with SIEM logging events when SIEM Logging "
                "is enabled for the organization."
            ),
        ),
        Body(),
    ]
    threat_protection: Annotated[
        Optional[ThreatProtectionOverride],
        Field(None, description="Per-request threat protection override. Enterprise feature."),
        Body(),
    ]
