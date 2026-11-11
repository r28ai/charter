# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs phone numbers operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    ConversationalAiPhoneNumbersCreateRequest,
    InboundSIPTrunkConfigRequestModel,
    LivekitStackType,
    OutboundSIPTrunkConfigRequestModel,
    PhoneNumberSortBy,
    SortDirection,
    TelephonyProvider,
)
from charter.types import Body, Path, Query, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "PhoneNumbersCreateRequest",
    "PhoneNumbersListRequest",
    "PhoneNumbersGetRequest",
    "PhoneNumbersUpdateRequest",
    "PhoneNumbersDeleteRequest",
    "PhoneNumbersGetSipMessagesRequest",
    "PhoneNumbersListV2Request",
]


class PhoneNumbersCreateRequest(PackModel):
    """Import Phone Number

    Import Phone Number from provider configuration (Twilio, Exotel, or SIP trunk)

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    body: Annotated[
        Optional[ConversationalAiPhoneNumbersCreateRequest],
        Field(None, description="Create Phone Request Information"),
        Body(),
    ]


class PhoneNumbersListRequest(PackModel):
    """List Phone Numbers

    Retrieve all Phone Numbers

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    provider: Annotated[
        Optional[TelephonyProvider],
        Field(None, description="Filter by telephony provider"),
        Query(),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(None, description="Filter by assigned agent ID"),
        Query(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="Filter by assigned branch ID"),
        Query(),
    ]


class PhoneNumbersGetRequest(PackModel):
    """Get Phone Number

    Retrieve Phone Number details by ID

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    phone_number_id: Annotated[
        str,
        Field(
            ...,
            description="The phone number ID. This is returned when a phone number is imported.",
        ),
        Path(),
    ]


class PhoneNumbersUpdateRequest(PackModel):
    """Update Phone Number

    Update assigned agent of a phone number

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    phone_number_id: Annotated[
        str,
        Field(
            ...,
            description="The phone number ID. This is returned when a phone number is imported.",
        ),
        Path(),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented(
            "The agent to assign to this phone number. The id of an agent. This is "
            "returned on agent creation."
        ),
    ]
    label: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented("Label for the phone number"),
    ]
    inbound_trunk_config: Annotated[
        Optional[InboundSIPTrunkConfigRequestModel],
        Field(None),
        Body(),
        Undocumented(
            "The SIP trunk's settings for calls into this number. Only for a number"
            " imported through SIP trunking."
        ),
    ]
    outbound_trunk_config: Annotated[
        Optional[OutboundSIPTrunkConfigRequestModel],
        Field(None),
        Body(),
        Undocumented(
            "The SIP trunk's settings for calls made from this number. Only for a "
            "number imported through SIP trunking."
        ),
    ]
    livekit_stack: Annotated[
        Optional[LivekitStackType],
        Field(None),
        Body(),
        Undocumented("Type of Livekit stack used for this number."),
    ]
    store_sip_messages: Annotated[
        Optional[bool],
        Field(None),
        Body(),
        Undocumented("Whether to store SIP messages for this phone number."),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Environment to use for resolving environment variables on calls to this number."
            ),
        ),
        Body(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="Agent branch to use for calls to this number."),
        Body(),
    ]


class PhoneNumbersDeleteRequest(PackModel):
    """Delete Phone Number

    Delete Phone Number by ID

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    phone_number_id: Annotated[
        str,
        Field(
            ...,
            description="The phone number ID. This is returned when a phone number is imported.",
        ),
        Path(),
    ]


class PhoneNumbersGetSipMessagesRequest(PackModel):
    """Get Sip Messages For A Phone Number

    Get SIP messages for a phone number

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    phone_number_id: Annotated[
        str,
        Field(
            ...,
            description="The phone number ID. This is returned when a phone number is imported.",
        ),
        Path(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=20),
        Query(),
        ServerDefault(20),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class PhoneNumbersListV2Request(PackModel):
    """List Phone Numbers Page

    Retrieve a page of Phone Numbers

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=1000, description="Number of phone numbers per page"),
        Query(),
        ServerDefault(100),
    ]
    search: Annotated[
        Optional[str],
        Field(
            None,
            max_length=100,
            description=(
                "Filter by phone number ID, label, or phone number. A phone number ID "
                "must match exactly; label and phone number matching is a "
                "case-insensitive substring."
            ),
        ),
        Query(),
    ]
    label: Annotated[
        Optional[str],
        Field(
            None,
            max_length=100,
            description="Filter by label. Matching is a case-insensitive substring.",
        ),
        Query(),
    ]
    phone_number: Annotated[
        Optional[str],
        Field(None, max_length=100, description="Filter by phone number"),
        Query(),
    ]
    provider: Annotated[
        Optional[TelephonyProvider],
        Field(None, description="Filter by telephony provider"),
        Query(),
    ]
    supports_outbound: Annotated[
        Optional[bool],
        Field(None, description="Filter by whether the phone number can place outbound calls"),
        Query(),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(None, description="Filter by assigned agent ID"),
        Query(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="Filter by assigned branch ID"),
        Query(),
    ]
    sort_by: Annotated[
        Optional[PhoneNumberSortBy],
        Field(None, description="The field to sort the results by"),
        Query(),
    ]
    sort_direction: Annotated[
        Optional[SortDirection],
        Field(None, description="The direction to sort the results"),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
