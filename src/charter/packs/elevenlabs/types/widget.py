# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs widget operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Path, Query
from charter.types.model import PackModel

__all__ = [
    "WidgetGetRequest",
]


class WidgetGetRequest(PackModel):
    """Get Agent Widget Config

    Retrieve the widget configuration for an agent

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    conversation_signature: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An expiring token that enables a websocket conversation to start. "
                "These can be generated for an agent using the "
                "/v1/convai/conversation/get_signed_url endpoint"
            ),
        ),
        Query(),
    ]
