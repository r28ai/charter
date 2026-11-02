# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs avatar operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Body, FromContext, Path, Upload
from charter.types.model import PackModel

__all__ = [
    "AvatarCreateRequest",
]


class AvatarCreateRequest(PackModel):
    """Post Agent Avatar

    Sets the avatar for an agent displayed in the widget

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    avatar_file: Annotated[
        Upload,
        Field(..., description="An image file to be used as the agent's avatar."),
        Body(envelop=True),
        FromContext(),
    ]
