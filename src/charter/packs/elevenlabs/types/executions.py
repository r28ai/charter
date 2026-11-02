# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs executions operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Path, Query
from charter.types.model import PackModel

__all__ = [
    "ExecutionsGetRequest",
]


class ExecutionsGetRequest(PackModel):
    """Get Tool Executions

    Get paginated list of tool executions for a specific tool.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    tool_id: Annotated[
        str,
        Field(..., description="ID of the requested tool."),
        Path(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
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
    is_error: Annotated[
        Optional[bool],
        Field(None, description="Filter by error status. If not provided, returns all executions."),
        Query(),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(None, description="Filter by agent ID."),
        Query(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="Filter by agent branch ID."),
        Query(),
    ]
    start_time: Annotated[
        Optional[float],
        Field(None, description="Filter executions from this Unix timestamp (inclusive)."),
        Query(),
    ]
    end_time: Annotated[
        Optional[float],
        Field(None, description="Filter executions until this Unix timestamp (inclusive)."),
        Query(),
    ]
