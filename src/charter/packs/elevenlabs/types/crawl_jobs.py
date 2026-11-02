# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs crawl jobs operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.types import Body, Gloss, Mode, Path, Query
from charter.types.model import PackModel

__all__ = [
    "CrawlJobsListRequest",
    "CrawlJobsCreateRequest",
    "CrawlJobsGetRequest",
    "CrawlJobsCancelRequest",
]


class CrawlJobsListRequest(PackModel):
    """List Ongoing And Recent Crawl Jobs Created By A User

    Get a list of ongoing and recent crawl jobs for the user.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    include_job_ids: Annotated[
        Optional[List[str]],
        Field(None, description="Ids of additional crawl jobs to retrieve"),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many documents to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class CrawlJobsCreateRequest(PackModel):
    """Create Crawl Job

    Create a crawl job to crawl the given URL with specified depth and page limits.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    url: Annotated[
        str,
        Field(
            ...,
            description=(
                "URL to a page of documentation that the agent will have access to in "
                "order to interact with users."
            ),
        ),
        Body(),
    ]
    max_depth: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Deprecated - this field is a no-op and will be removed in a future version."
            ),
        ),
        Mode("disabled"),
        Body(),
        Gloss("Defaults to `3` when omitted."),
    ]
    max_pages: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=10000,
            description="Maximum number of pages to crawl (1-10,000), defaults to 1000.",
        ),
        Body(),
    ]
    pattern: Annotated[
        Optional[str],
        Field(
            None,
            max_length=2048,
            description="If set, only URLs that match this pattern are included.",
        ),
        Body(),
    ]
    exclude_patterns: Annotated[
        Optional[List[Annotated[str, Field(max_length=2048)]]],
        Field(
            None,
            description=(
                "If set, URLs that match any of these patterns are skipped, even if "
                "they match `pattern`."
            ),
        ),
        Body(),
    ]
    sitemap_urls: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "List of URLs to crawl from sitemap (optional, overrides automatic URL discovery)."
            ),
        ),
        Body(),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If set, the created document or folder will be placed inside the given folder."
            ),
        ),
        Body(),
    ]
    enable_auto_sync: Annotated[
        Optional[bool],
        Field(None, description="Whether to enable auto-sync for this URL document."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    auto_remove: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to automatically remove the document if the URL becomes "
                "unavailable. Only applicable when auto-sync is enabled."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    auto_discover: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Automatically discover and add new pages linked from already-crawled "
                "pages during auto-sync. Requires enable_auto_sync=true."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    minimum_frequency_days: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=180,
            description=(
                "Minimum frequency (in days) at which the underlying eligible documents"
                " are refreshed. The actual interval may be shorter, never longer. "
                "Defaults to 7, tightened to the parent folder's frequency if that is "
                "stricter. Only applicable when auto-sync is enabled."
            ),
        ),
        Body(),
    ]


class CrawlJobsGetRequest(PackModel):
    """Get Crawl Job Details

    Get details about a specific crawl job including status and progress.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    crawl_job_id: Annotated[
        str,
        Field(..., description="The id of the crawl job to retrieve"),
        Path(),
    ]


class CrawlJobsCancelRequest(PackModel):
    """Cancel Crawl Job

    Cancel a crawl job and delete all associated documents and folders.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    crawl_job_id: Annotated[
        str,
        Field(..., description="The id of the crawl job to retrieve"),
        Path(),
    ]
