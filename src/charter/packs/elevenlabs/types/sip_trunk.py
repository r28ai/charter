# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs sip trunk operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    ConversationInitiationClientDataRequestInput,
    TelephonyCallConfigInput,
)
from charter.types import Body, Undocumented
from charter.types.model import PackModel

__all__ = [
    "SipTrunkOutboundCallRequest",
]


class SipTrunkOutboundCallRequest(PackModel):
    """Handle An Outbound Call Via Sip Trunk

    Handle an outbound call via SIP trunk

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The id of an agent. This is returned on agent creation."),
    ]
    agent_phone_number_id: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The phone number to call from, by the ID `phone_numbers_list` returns."),
    ]
    to_number: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The phone number to call."),
    ]
    conversation_initiation_client_data: Annotated[
        Optional[ConversationInitiationClientDataRequestInput],
        Field(None),
        Body(),
        Undocumented(
            "Dynamic variables for the conversation, and the agent branch and "
            "environment to run it on."
        ),
    ]
    telephony_call_config: Annotated[
        Optional[TelephonyCallConfigInput],
        Field(None),
        Body(),
        Undocumented(
            "How the call is placed: how long it rings, call recording, answering "
            "machine detection."
        ),
    ]
