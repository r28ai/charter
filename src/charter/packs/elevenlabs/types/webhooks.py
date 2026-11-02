# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs webhooks operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Dict, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import WebhookHMACSettings, WorkspaceWebhookEventType
from charter.types import Body, Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "WebhooksListRequest",
    "WebhooksCreateRequest",
    "WebhooksDeleteRequest",
    "WebhooksUpdateRequest",
]


class WebhooksListRequest(PackModel):
    """List Workspace Webhooks

    List all webhooks for a workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    include_usages: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to include active usages of the webhook, only usable by admins",
        ),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]


class WebhooksCreateRequest(PackModel):
    """Create Workspace Webhook

    Create a new webhook for the workspace with the specified authentication type.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    settings: Annotated[
        WebhookHMACSettings,
        Field(
            ...,
            description=(
                "Webhook settings object containing auth_type and corresponding configuration"
            ),
        ),
        Body(envelop=True),
    ]


class WebhooksDeleteRequest(PackModel):
    """Delete Workspace Webhook

    Delete the specified workspace webhook

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    webhook_id: Annotated[
        str,
        Field(..., description="The unique ID for the webhook"),
        Path(),
    ]


class WebhooksUpdateRequest(PackModel):
    """Update Workspace Webhook

    Update the specified workspace webhook

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    webhook_id: Annotated[
        str,
        Field(..., description="The unique ID for the webhook"),
        Path(),
    ]
    is_disabled: Annotated[
        Optional[bool],
        Field(None, description="Whether to disable or enable the webhook"),
        Body(),
    ]
    name: Annotated[
        Optional[str],
        Field(
            None, description="The display name of the webhook (used for display purposes only)."
        ),
        Body(),
    ]
    retry_enabled: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to enable automatic retries for transient failures (5xx, 429, timeout)"
            ),
        ),
        Body(),
    ]
    request_headers: Annotated[
        Optional[Dict[str, str]],
        Field(
            None,
            description=(
                "A list of request headers to include with the webhook delivery (optional)"
            ),
        ),
        Body(),
    ]
    events: Annotated[
        Optional[List[WorkspaceWebhookEventType]],
        Field(
            None,
            description=(
                "The complete set of workspace-level events this webhook should be "
                "subscribed to. The webhook is added to the events in the list and "
                "removed from any not in the list. Omit to leave the current event "
                "subscriptions unchanged."
            ),
        ),
        Body(),
    ]
