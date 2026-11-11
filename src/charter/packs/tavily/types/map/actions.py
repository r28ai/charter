# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schema for Tavily POST /map.

API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/map
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.types import Body, ServerDefault
from charter.types.model import PackModel

__all__ = ["MapRequest"]


class MapRequest(PackModel):
    """Traverse a site like a graph to generate a comprehensive site map.

    API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/map
    """

    url: Annotated[
        str,
        Field(..., description="Root URL to begin mapping."),
        Body(),
    ]
    instructions: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Natural language instructions for the crawler. When specified, the "
                "cost increases to 2 API credits per 10 successful pages instead of 1 "
                "API credit per 10 pages."
            ),
        ),
        Body(),
    ]
    max_depth: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=5,
            description=(
                "Max depth of the mapping. Defines how far from the base URL the "
                "crawler can explore. Maximum mapping depth."
            ),
        ),
        Body(),
        ServerDefault(1),
    ]
    max_breadth: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=500,
            description="Max number of links to follow per level of the tree (i.e., per page).",
        ),
        Body(),
        ServerDefault(20),
    ]
    limit: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            description="Total number of links the crawler will process before stopping.",
        ),
        Body(),
        ServerDefault(50),
    ]
    select_paths: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Regex patterns to select only URLs with specific path patterns (e.g., "
                "`/docs/.*`, `/api/v1.*`)."
            ),
        ),
        Body(),
    ]
    select_domains: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Regex patterns to select crawling to specific domains or subdomains "
                "(e.g., `^docs\\.example\\.com$`)."
            ),
        ),
        Body(),
    ]
    exclude_paths: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Regex patterns to exclude URLs with specific path patterns (e.g., "
                "`/private/.*`, `/admin/.*`)."
            ),
        ),
        Body(),
    ]
    exclude_domains: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Regex patterns to exclude specific domains or subdomains from crawling"
                " (e.g., `^private\\.example\\.com$`)."
            ),
        ),
        Body(),
    ]
    allow_external: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to include external domain links in the final results list.",
        ),
        Body(),
        ServerDefault(True),
    ]
    timeout: Annotated[
        Optional[float],
        Field(
            None,
            ge=10.0,
            le=150.0,
            description=(
                "Maximum time in seconds to wait for the map operation before timing "
                "out. Must be between 10 and 150 seconds."
            ),
        ),
        Body(),
        ServerDefault(150),
    ]
    include_usage: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to include credit usage information in the response.`NOTE:`The"
                " value may be 0 if the total successful pages mapped has not yet "
                "reached 10 calls."
            ),
        ),
        Body(),
    ]
