# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs audit logs operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import AuditActivityName, AuditClassName
from charter.types import Gloss, Query
from charter.types.model import PackModel

__all__ = [
    "AuditLogsListRequest",
]


class AuditLogsListRequest(PackModel):
    """Get Workspace Audit Logs

    Returns the audit log for the workspace. Requires enterprise tier and the audit_log_read
    permission.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    limit: Annotated[
        Optional[int],
        Field(None, ge=1, le=100, description="Maximum number of entries per page"),
        Query(),
        Gloss("Defaults to `50` when omitted."),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Cursor for the next page (from previous response)"),
        Query(),
    ]
    time_from_unix_ms: Annotated[
        Optional[int],
        Field(None, description="Only include entries at or after this time (ms since epoch)"),
        Query(),
    ]
    time_to_unix_ms: Annotated[
        Optional[int],
        Field(None, description="Only include entries at or before this time (ms since epoch)"),
        Query(),
    ]
    actor_uid: Annotated[
        Optional[str],
        Field(None, description="Filter by actor user ID"),
        Query(),
    ]
    class_name: Annotated[
        Optional[AuditClassName],
        Field(None, description="Filter by OCSF event class name"),
        Query(),
    ]
    activity_name: Annotated[
        Optional[AuditActivityName],
        Field(None, description="Filter by audit activity name"),
        Query(),
    ]
