# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs whatsapp operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItems,
    ConversationInitiationClientDataRequestInput,
)
from charter.types import Body, Undocumented
from charter.types.model import PackModel

__all__ = [
    "WhatsappOutboundCallRequest",
    "WhatsappOutboundMessageRequest",
]


class WhatsappOutboundCallRequest(PackModel):
    """Make An Outbound Call Via Whatsapp

    Make an outbound call via WhatsApp

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    whatsapp_phone_number_id: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented(
            "The WhatsApp phone number ID to send from, as `whatsapp_accounts_list` returns it."
        ),
    ]
    whatsapp_user_id: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented(
            "Digits only: the country code followed by the number, with no `+`, "
            "spaces, or dashes — `14155552671`, not `+1 (415) 555-2671`. If the "
            "user has messaged before, use the ID from that conversation, since in "
            "some countries it differs from the dialed number."
        ),
    ]
    whatsapp_call_permission_request_template_name: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented(
            "A message template with a call permission request component, sent when"
            " the user has not yet granted permission; the call is placed once they"
            " approve."
        ),
    ]
    whatsapp_call_permission_request_template_language_code: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The language code of that template, such as `en`."),
    ]
    agent_id: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The id of an agent. This is returned on agent creation."),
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


class WhatsappOutboundMessageRequest(PackModel):
    """Send An Outbound Message Via Whatsapp

    Send an outbound message via WhatsApp

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    whatsapp_phone_number_id: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented(
            "The WhatsApp phone number ID to send from, as `whatsapp_accounts_list` returns it."
        ),
    ]
    whatsapp_user_id: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented(
            "Digits only: the country code followed by the number, with no `+`, "
            "spaces, or dashes — `14155552671`, not `+1 (415) 555-2671`. If the "
            "user has messaged before, use the ID from that conversation, since in "
            "some countries it differs from the dialed number."
        ),
    ]
    template_name: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented(
            "The approved message template to send. The template is the first "
            "message, and the agent stays silent until the user replies."
        ),
    ]
    template_language_code: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The template's language code, such as `en`."),
    ]
    template_params: Annotated[
        List[
            BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItems
        ],
        Field(...),
        Body(),
        Undocumented(
            "One component object per template component that has parameters — "
            '`{"type": "body", "parameters": [{"type": "text", "text": '
            '"Daniele"}]}` — with `parameter_name` on each value for a template '
            "with named parameters. A bare value without its component is rejected."
            " The agent does not see these: pass a value it needs again in dynamic "
            "variables."
        ),
    ]
    agent_id: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The id of an agent. This is returned on agent creation."),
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
