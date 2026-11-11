# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs whatsapp accounts operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Body, Path, Query, Undocumented
from charter.types.model import PackModel

__all__ = [
    "WhatsappAccountsListRequest",
    "WhatsappAccountsGetRequest",
    "WhatsappAccountsUpdateRequest",
    "WhatsappAccountsDeleteRequest",
]


class WhatsappAccountsListRequest(PackModel):
    """List Whatsapp Accounts

    List all WhatsApp accounts

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        Optional[str],
        Field(None, description="Filter by assigned agent ID"),
        Query(),
    ]


class WhatsappAccountsGetRequest(PackModel):
    """Get Whatsapp Account

    Get a WhatsApp account

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    phone_number_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The WhatsApp phone number ID of the account, as `whatsapp_accounts_list` returns it."
        ),
    ]


class WhatsappAccountsUpdateRequest(PackModel):
    """Update Whatsapp Account

    Update a WhatsApp account

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    phone_number_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The WhatsApp phone number ID of the account, as `whatsapp_accounts_list` returns it."
        ),
    ]
    assigned_agent_id: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented(
            "The agent to assign to this WhatsApp account. The id of an agent. This"
            " is returned on agent creation."
        ),
    ]
    enable_messaging: Annotated[
        Optional[bool],
        Field(None),
        Body(),
        Undocumented(
            "Whether the agent responds to messages. Turn it off to let ElevenLabs "
            "handle only calls while your own application handles messages."
        ),
    ]
    enable_audio_message_response: Annotated[
        Optional[bool],
        Field(None),
        Body(),
        Undocumented(
            "When on (the default), the agent answers voice notes with voice notes;"
            " when off, it always replies with text."
        ),
    ]
    enable_typing_indicator: Annotated[
        Optional[bool],
        Field(None),
        Body(),
        Undocumented(
            "When on (the default), the agent marks incoming messages as read and "
            "shows a typing indicator while composing its response."
        ),
    ]


class WhatsappAccountsDeleteRequest(PackModel):
    """Delete Whatsapp Account

    Delete a WhatsApp account

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    phone_number_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The WhatsApp phone number ID of the account, as `whatsapp_accounts_list` returns it."
        ),
    ]
