# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs batch calls operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BatchCallWhatsAppParams,
    OutboundCallRecipient,
    TelephonyCallConfigInput,
)
from charter.types import Body, Path, Query, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "BatchCallsCreateRequest",
    "BatchCallsListRequest",
    "BatchCallsGetRequest",
    "BatchCallsDeleteRequest",
    "BatchCallsExportRequest",
    "BatchCallsCancelRequest",
    "BatchCallsRetryRequest",
]


class BatchCallsCreateRequest(PackModel):
    """Submit A Batch Call Request.

    Submit a batch call request to schedule calls for multiple recipients.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    call_name: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented('A descriptive name for the batch, such as "Delivery notice".'),
    ]
    agent_id: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The id of an agent. This is returned on agent creation."),
    ]
    recipients: Annotated[
        List[OutboundCallRecipient],
        Field(...),
        Body(),
        Undocumented(
            "Who to call, each with a phone number (or WhatsApp user ID) and "
            "optional dynamic variables to personalise the call."
        ),
    ]
    scheduled_time_unix: Annotated[
        Optional[int],
        Field(None),
        Body(),
        Undocumented(
            "When to start, as a Unix timestamp. Omitted, the batch starts as soon "
            "as it is submitted."
        ),
    ]
    agent_phone_number_id: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented("The phone number to call from, by the ID `phone_numbers_list` returns."),
    ]
    whatsapp_params: Annotated[
        Optional[BatchCallWhatsAppParams],
        Field(None),
        Body(),
        Undocumented(
            "The WhatsApp number to call from and the call permission request "
            "template, for a batch of WhatsApp calls."
        ),
    ]
    timezone: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented("The timezone the schedule is in."),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented("The agent branch to run the calls on."),
    ]
    environment: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented(
            "The environment to use for resolving environment variables (e.g. "
            "'production', 'staging'). Defaults to 'production'."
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
    target_concurrency_limit: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            description=(
                "Maximum number of simultaneous calls for this batch. When set, "
                "dispatch is governed by this limit rather than workspace/agent "
                "capacity percentages."
            ),
        ),
        Body(),
    ]


class BatchCallsListRequest(PackModel):
    """Get All Batch Calls For A Workspace.

    Get all batch calls for the current workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    limit: Annotated[
        Optional[int],
        Field(None),
        Query(),
        ServerDefault(100),
    ]
    last_doc: Annotated[
        Optional[str],
        Field(None),
        Query(),
        Undocumented("The `next_doc` from the previous page, to fetch the page after it."),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(None, description="Filter batch calls to a single agent."),
        Query(),
    ]


class BatchCallsGetRequest(PackModel):
    """Get A Batch Call By Id.

    Get detailed information about a batch call including all recipients.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    batch_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The batch call's ID, as `batch_calls_list` or `batch_calls_create` returns it."
        ),
    ]


class BatchCallsDeleteRequest(PackModel):
    """Delete A Batch Call.

    Permanently delete a batch call and all recipient records. Conversations remain in
    history.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    batch_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The batch call's ID, as `batch_calls_list` or `batch_calls_create` returns it."
        ),
    ]


class BatchCallsExportRequest(PackModel):
    """Export Batch Call Results

    Download all recipients and conversation results for a terminal batch call as CSV.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    batch_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The batch call's ID, as `batch_calls_list` or `batch_calls_create` returns it."
        ),
    ]
    limit: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            description=(
                "Only export the first N recipients; used to preview the columns. Omit "
                "to export every recipient."
            ),
        ),
        Query(),
    ]


class BatchCallsCancelRequest(PackModel):
    """Cancel A Batch Call.

    Cancel a running batch call and set all recipients to cancelled status.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    batch_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The batch call's ID, as `batch_calls_list` or `batch_calls_create` returns it."
        ),
    ]


class BatchCallsRetryRequest(PackModel):
    """Retry A Batch Call.

    Retry a batch call, calling failed and no-response recipients again.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    batch_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The batch call's ID, as `batch_calls_list` or `batch_calls_create` returns it."
        ),
    ]
