# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for Tavily usage and enterprise endpoints.

API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/usage
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.tavily.types.common import LogEndpoint, OrgUsageDepth
from charter.types import Body, ServerDefault
from charter.types.model import PackModel

__all__ = ["UsageGetRequest", "LogsRequest", "OrgUsageRequest"]


class UsageGetRequest(PackModel):
    """Get API key and account usage for the current billing cycle.

    API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/usage
    """


class LogsRequest(PackModel):
    """Retrieve per-request usage logs for API keys under your account.

    Requires an active paid plan or pay-as-you-go enabled. Log entries never
    include request input or output.

    API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/logs
    """

    limit: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=10000,
            description="Maximum number of logs to return, most recent first.",
        ),
        Body(),
        ServerDefault(10),
    ]
    start_date: Annotated[
        Optional[str],
        Field(None, description="Inclusive start of the log window (YYYY-MM-DD)."),
        Body(),
    ]
    end_date: Annotated[
        Optional[str],
        Field(None, description="Inclusive end of the log window (YYYY-MM-DD)."),
        Body(),
    ]
    endpoints: Annotated[
        Optional[List[LogEndpoint]],
        Field(
            None,
            description=(
                "Only return logs for these endpoints. By default, logs for all "
                "endpoints are returned."
            ),
        ),
        Body(),
    ]
    project_id: Annotated[
        Optional[str],
        Field(None, description="Only return logs for a single project."),
        Body(),
    ]
    filter_by_api_key: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When `true`, return only logs for the API key provided in the "
                "Authorization header. When `false` (default), logs for all API keys "
                "under your account or organization are returned."
            ),
        ),
        Body(),
    ]


class OrgUsageRequest(PackModel):
    """Retrieve organization-wide usage, PayGo cost, and request counts.

    Authenticate with the organization owner's personal API key, not an
    organization or enterprise key.

    API Reference: https://docs.tavily.com/documentation/enterprise/org-usage
    """

    organization_name: Annotated[
        str,
        Field(
            ...,
            description=(
                "Exact organization name (case-sensitive). You must be the owner of "
                "this organization."
            ),
        ),
        Body(),
    ]
    start_date: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Inclusive start of the usage window (YYYY-MM-DD). Defaults to the "
                "start of the current billing cycle."
            ),
        ),
        Body(),
    ]
    end_date: Annotated[
        Optional[str],
        Field(
            None,
            description="Inclusive end of the usage window (YYYY-MM-DD). Defaults to today.",
        ),
        Body(),
        ServerDefault("today"),
    ]
    project_id: Annotated[
        Optional[str],
        Field(None, description="Scope usage to a single project."),
        Body(),
    ]
    depth: Annotated[
        Optional[OrgUsageDepth],
        Field(None, description="Scope usage to a single request depth."),
        Body(),
    ]
