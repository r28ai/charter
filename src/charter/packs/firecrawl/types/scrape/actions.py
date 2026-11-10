# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

from typing import Annotated, Literal, Optional

from pydantic import Field

from charter.packs.firecrawl.types.common import ScrapeOptionsMixin
from charter.types import Body, Path
from charter.types.model import PackModel

__all__ = ["ScrapeRequest", "ScrapeStatusRequest"]


class ScrapeRequest(ScrapeOptionsMixin):
    """Scrape a single URL and return its content in one or more formats.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/scrape
    """

    # The spec's `alexandria` body is left out on purpose. It turns this endpoint
    # into a runner for any tool in Firecrawl's provider catalogue: a provider and a
    # capability named by string, and `options` free-form per capability. No schema
    # here can say what any one of those accepts, so offering it would hand the
    # model an unchecked call to arbitrary third-party tools. A catalogued tool an
    # agent needs is declared as its own tool, with its own contract.

    url: Annotated[
        str,
        Field(..., description="The URL to scrape"),
        Body(),
    ]
    domain_tools: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true on an ordinary URL scrape, `data.tools` lists tool contracts "
                "matched to the scraped page's domain (same `DiscoveredTool` shape as "
                "search). Requires the team's Alexandria access to be enabled and no zero "
                "data retention (403 otherwise). Free."
            ),
        ),
        Body(),
    ]
    tool_detail: Annotated[
        Optional[Literal["compact", "summary", "full"]],
        Field(
            None,
            description=(
                "How much of each tool contract to return in `data.tools` when "
                "`domainTools` is true. `compact` returns only `provider`, `capability`, "
                "and `description`. `summary` returns the full tool entry without `options` "
                "and `response`. `full` also returns `options`, `response`, and `examples`. "
                "If you omit it, tools are returned as with `summary`."
            ),
        ),
        Body(),
    ]
    zero_data_retention: Annotated[
        Optional[bool],
        Field(
            None,
            description="If true, this will enable zero data retention for this scrape. To enable this feature, please contact help@firecrawl.dev",
        ),
        Body(),
    ]


class ScrapeStatusRequest(PackModel):
    """Get the status of a scrape job.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/scrape-get
    """

    job_id: Annotated[str, Field(..., description="The ID of the job"), Path()]
