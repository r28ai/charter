# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs feedback operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import UserFeedbackScore
from charter.types import Body, Path
from charter.types.model import PackModel

__all__ = [
    "FeedbackCreateRequest",
]


class FeedbackCreateRequest(PackModel):
    """Send Conversation Feedback

    Send the feedback for the given conversation

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(..., description="The id of the conversation you're taking the action on."),
        Path(),
    ]
    feedback: Annotated[
        Optional[UserFeedbackScore],
        Field(
            None,
            description=(
                "Either 'like' or 'dislike' to indicate the feedback for the conversation."
            ),
        ),
        Body(envelop=True),
    ]
