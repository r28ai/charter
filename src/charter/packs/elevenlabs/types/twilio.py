# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs twilio operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    ConversationInitiationClientDataRequestInput,
    TelephonyCallConfigInput,
    TelephonyDirection,
)
from charter.types import Body, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "TwilioOutboundCallRequest",
    "TwilioRegisterCallRequest",
]


class TwilioOutboundCallRequest(PackModel):
    """Handle An Outbound Call Via Twilio

    Handle an outbound call via Twilio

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
    call_recording_enabled: Annotated[
        Optional[bool],
        Field(None, description="Whether let Twilio record the call."),
        Body(),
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


class TwilioRegisterCallRequest(PackModel):
    """Register A Twilio Call And Return Twiml

    Register a Twilio call and return TwiML to connect the call

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The id of an agent. This is returned on agent creation."),
    ]
    from_number: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The number the call is from."),
    ]
    to_number: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The number the call is to."),
    ]
    direction: Annotated[
        Optional[TelephonyDirection],
        Field(None),
        Body(),
        ServerDefault("inbound"),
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
