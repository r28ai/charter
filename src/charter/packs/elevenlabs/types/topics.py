# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs topics operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import SortDirection, TopicSortBy
from charter.types import Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "TopicsGetRequest",
]


class TopicsGetRequest(PackModel):
    """Get Agent Conversation Topics

    Returns the latest topic discovery run results for a given agent.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="ID of the agent"),
        Path(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=100, description="Number of top-level topic groups to return."),
        Query(),
    ]
    sort_by: Annotated[
        Optional[TopicSortBy],
        Field(
            None,
            description=(
                "Column to rank topics by. Use conversations for volume, sentiment with"
                " sort_direction=asc for the most negative topics, and frustration with"
                " sort_direction=desc for the most frustrated ones. Topics with no "
                "score are always ranked last."
            ),
        ),
        Query(),
    ]
    sort_direction: Annotated[
        Optional[SortDirection],
        Field(None, description="Direction to sort topics."),
        Query(),
    ]
    from_unix_secs: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Start of the window to view topics for. When set with to_unix_secs, "
                "the completed daily topic-discovery runs in the range are aggregated "
                "together, so the window scopes the metrics as well as the topic set. "
                "Floored to the start of its UTC day because runs cover whole UTC days;"
                " aggregated_run_count reports how many runs were summed. Omit both "
                "bounds to get the single latest run."
            ),
        ),
        Query(),
    ]
    to_unix_secs: Annotated[
        Optional[int],
        Field(None, description="End of the window to view topics for."),
        Query(),
    ]
    include_evaluation_criteria: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Include the per-criteria evaluation breakdown on each topic's metrics."
                " Pass false to drop it: it dominates the payload and the weighted "
                "success_rate is returned either way."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
