# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs requests operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyListApiRequestsV1WorkspaceAnalyticsRequestsPostSort,
    ColumnFilter,
)
from charter.types import Body, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "RequestsGetRequest",
]


class RequestsGetRequest(PackModel):
    """List Api Requests

    Returns a list of API requests. Supports filtering by time range, column filters, and
    search terms. At least one of start_time or end_time must be provided. An optional sort
    parameter controls timestamp ordering. Results are ordered by timestamp. Descending if
    end_time is used, ascending if start_time is used. The response is a tabular structure
    with columns, column_types, column_units, and rows.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    start_time: Annotated[
        Optional[int],
        Field(
            None,
            ge=1577836800000,
            description="Start of the time range as a Unix timestamp in milliseconds.",
        ),
        Body(),
    ]
    end_time: Annotated[
        Optional[int],
        Field(
            None,
            ge=1577836800000,
            description="End of the time range as a Unix timestamp in milliseconds.",
        ),
        Body(),
    ]
    limit: Annotated[
        Optional[int],
        Field(None, ge=1, le=1000),
        Body(),
        ServerDefault(100),
    ]
    sort: Annotated[
        Optional[BodyListApiRequestsV1WorkspaceAnalyticsRequestsPostSort],
        Field(
            None,
            description=(
                "Optional timestamp sort direction. If omitted, defaults to desc when "
                "end_time is provided, otherwise asc."
            ),
        ),
        Body(),
    ]
    filters: Annotated[
        Optional[List[ColumnFilter]],
        Field(None),
        Body(),
        Undocumented("Column filters, each a column, an operation and its values."),
    ]
    search: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented("Free text to search the requests for."),
    ]
