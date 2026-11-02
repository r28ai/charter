# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs users operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import SortDirection, UsersSortBy
from charter.types import Query
from charter.types.model import PackModel

__all__ = [
    "UsersListRequest",
]


class UsersListRequest(PackModel):
    """Get Conversation Users

    Get distinct users from conversations with pagination.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Agent id (agent_…) or speech engine external id (seng_), resolved to "
                "the same underlying resource."
            ),
        ),
        Query(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="Filter conversations by branch ID."),
        Query(),
    ]
    call_start_before_unix: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Unix timestamp (in seconds) to filter conversations up to this start date."
            ),
        ),
        Query(),
    ]
    call_start_after_unix: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Unix timestamp (in seconds) to filter conversations after to this start date."
            ),
        ),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(None, description="Search/filter by user ID (exact match)."),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None, ge=1, le=100, description="How many users to return at maximum. Defaults to 30."
        ),
        Query(),
    ]
    sort_by: Annotated[
        Optional[UsersSortBy],
        Field(
            None,
            description="The field to sort the results by. Defaults to last_contact_unix_secs.",
        ),
        Query(),
    ]
    sort_direction: Annotated[
        Optional[SortDirection],
        Field(None, description="The direction to sort the results"),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
