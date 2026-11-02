# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs groups operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Query
from charter.types.model import PackModel

__all__ = [
    "GroupsListRequest",
    "GroupsSearchRequest",
]


class GroupsListRequest(PackModel):
    """List workspace groups

    Get all groups in the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class GroupsSearchRequest(PackModel):
    """Search user group

    Searches for user groups in the workspace. Multiple or no groups may be returned.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(..., description="Name of the target group."),
        Query(),
    ]
