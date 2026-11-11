# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs usage operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyGetWorkspaceUsageV1WorkspaceAnalyticsQueryUsageByProductOverTimePostGroupByItems,
    ColumnFilter,
)
from charter.types import Body, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "UsageGetUsageByProductOverTimeRequest",
]


class UsageGetUsageByProductOverTimeRequest(PackModel):
    """Get Workspace Usage

    Returns credit usage broken down by product type over time. The response is a tabular
    structure with columns, column_types, column_units, and rows. Some id columns also get a
    display-name column, such as user_label or voice_name, appended after the existing
    columns.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    start_time: Annotated[
        int,
        Field(
            ...,
            ge=1577836800000,
            description=(
                "Start of the time range as a Unix timestamp in milliseconds. Must be "
                "at least 2020-01-01."
            ),
        ),
        Body(),
    ]
    end_time: Annotated[
        int,
        Field(
            ...,
            ge=1577836800000,
            description=(
                "End of the time range as a Unix timestamp in milliseconds. Must be at "
                "least 2020-01-01."
            ),
        ),
        Body(),
    ]
    interval_seconds: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            description=(
                "Bucket size in seconds. Each row in the response covers this many "
                "seconds of the selected time range. For example, pass 3600 for hourly "
                "buckets, 86400 for daily buckets, or 604800 for weekly buckets. "
                "Whether `time_zone` shifts bucket boundaries depends on this value: "
                "week multiples (e.g. 604800) are calendar weeks that start Monday at "
                "local midnight; whole-day multiples that are not whole weeks (e.g. "
                "86400) align to local midnight; whole-hour multiples up to 24 hours "
                "(e.g. 3600, 14400) align to local hour boundaries from midnight; "
                "sub-hour values and other sizes remain UTC-anchored regardless of "
                "`time_zone`."
            ),
        ),
        Body(),
        ServerDefault(60),
    ]
    group_by: Annotated[
        Optional[
            List[
                BodyGetWorkspaceUsageV1WorkspaceAnalyticsQueryUsageByProductOverTimePostGroupByItems
            ]
        ],
        Field(None),
        Body(),
        Undocumented("The columns to break the usage down by, beside time."),
    ]
    filters: Annotated[
        Optional[List[ColumnFilter]],
        Field(None),
        Body(),
        Undocumented("Column filters, each a column, an operation and its values."),
    ]
    time_zone: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "IANA time zone identifier (e.g. 'America/New_York', 'Europe/London', "
                "'UTC') used to align bucket boundaries for eligible `interval_seconds`"
                " values. Week multiples (e.g. 604800) are calendar weeks that start "
                "Monday at local midnight. Whole-day multiples that are not whole weeks"
                " start at local midnight; whole-hour multiples up to 24 hours align to"
                " local hour boundaries from midnight. Sub-hour intervals and other "
                "bucket sizes remain UTC-anchored regardless of this setting. Defaults "
                "to UTC."
            ),
        ),
        Body(),
    ]
