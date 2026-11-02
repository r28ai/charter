# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs members operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import SeatType
from charter.types import Body, Gloss, Mode, Path
from charter.types.model import PackModel

__all__ = [
    "MembersRemoveRequest",
    "MembersAddRequest",
    "MembersListRequest",
    "MembersUpdateRequest",
]


class MembersRemoveRequest(PackModel):
    """Remove member from user group

    Removes a member from the specified group. Requires `group_members_manage` permission.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    group_id: Annotated[
        str,
        Field(..., description="The ID of the target group."),
        Path(),
    ]
    email: Annotated[
        str,
        Field(..., description="The email of the target workspace member."),
        Body(envelop=True),
    ]


class MembersAddRequest(PackModel):
    """Add member to user group

    Adds a member of your workspace to the specified group. Requires `group_members_manage`
    permission.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    group_id: Annotated[
        str,
        Field(..., description="The ID of the target group."),
        Path(),
    ]
    email: Annotated[
        str,
        Field(..., description="The email of the target workspace member."),
        Body(envelop=True),
    ]


class MembersListRequest(PackModel):
    """Get Workspace Members

    Gets a list of all members of the workspace, including locked members. Service accounts
    are excluded. Requires the workspace_members_read permission.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class MembersUpdateRequest(PackModel):
    """Update member

    Updates attributes of a workspace member. Apart from the email identifier, all
    parameters will remain unchanged unless specified. This endpoint may only be called by
    workspace administrators.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    email: Annotated[
        str,
        Field(..., description="Email of the target user."),
        Body(),
    ]
    is_locked: Annotated[
        Optional[bool],
        Field(None, description="Whether to lock or unlock the user account."),
        Body(),
    ]
    workspace_role: Annotated[
        Optional[SeatType],
        Field(
            None,
            description=(
                "The workspace role of the user. This is deprecated, use "
                "`workspace_seat_type` instead."
            ),
        ),
        Mode("disabled"),
        Body(),
    ]
    workspace_seat_type: Annotated[
        Optional[SeatType],
        Field(None, description="The workspace seat type"),
        Body(),
    ]
    allow_downgrade_to_basic_seat: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When unlocking a user whose original seat type has no seats available "
                "but a basic seat is available, downgrade the user to a basic seat "
                "instead of failing."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
