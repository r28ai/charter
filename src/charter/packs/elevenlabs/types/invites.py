# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs invites operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import SeatType
from charter.types import Body, Mode
from charter.types.model import PackModel

__all__ = [
    "InvitesCreateRequest",
    "InvitesCreateBatchRequest",
    "InvitesDeleteRequest",
]


class InvitesCreateRequest(PackModel):
    """Invite user

    Sends an email invitation to join your workspace to the provided email. If the user
    doesn't have an account they will be prompted to create one. If the user accepts this
    invite they will be added as a user to your workspace and your subscription using one of
    your seats. This endpoint may only be called by workspace members with the
    WORKSPACE_MEMBERS_INVITE permission. If the user is already in the workspace a 400 error
    will be returned.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    email: Annotated[
        str,
        Field(..., description="The email of the customer"),
        Body(),
    ]
    workspace_permission: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The workspace permission of the user. This is deprecated, use `seat_type` instead."
            ),
        ),
        Mode("disabled"),
        Body(),
    ]
    seat_type: Annotated[
        Optional[SeatType],
        Field(None, description="The seat type of the user"),
        Body(),
    ]
    group_ids: Annotated[
        Optional[List[str]],
        Field(None, description="The group ids of the user"),
        Body(),
    ]
    usage_limit: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            description=(
                "Monthly credit usage limit for the invitee. Omit or set to null for no custom cap."
            ),
        ),
        Body(),
    ]


class InvitesCreateBatchRequest(PackModel):
    """Invite Multiple Users

    Sends email invitations to join your workspace to the provided emails. Requires all
    email addresses to be part of a verified domain. If the users don't have an account they
    will be prompted to create one. If the users accept these invites they will be added as
    users to your workspace and your subscription using one of your seats. This endpoint may
    only be called by workspace members with the WORKSPACE_MEMBERS_INVITE permission.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    emails: Annotated[
        List[str],
        Field(..., description="The email of the customer"),
        Body(),
    ]
    seat_type: Annotated[
        Optional[SeatType],
        Field(None, description="The seat type of the user"),
        Body(),
    ]
    group_ids: Annotated[
        Optional[List[str]],
        Field(None, description="The group ids of the user"),
        Body(),
    ]
    usage_limit: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            description=(
                "Monthly credit usage limit for the invitee. Omit or set to null for no custom cap."
            ),
        ),
        Body(),
    ]


class InvitesDeleteRequest(PackModel):
    """Delete invite

    Invalidates an existing email invitation. The invitation will still show up in the inbox
    it has been delivered to, but activating it to join the workspace won't work. This
    endpoint may only be called by workspace members with the WORKSPACE_MEMBERS_INVITE
    permission.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    email: Annotated[
        str,
        Field(..., description="The email of the customer"),
        Body(envelop=True),
    ]
