# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs hold audio operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Body, FromContext, Path, Upload
from charter.types.model import PackModel

__all__ = [
    "HoldAudioCreateRequest",
    "HoldAudioDeleteRequest",
]


class HoldAudioDeleteRequest(PackModel):
    """Delete Agent Hold Audio

    Removes the agent's custom hold audio; queued callers hear the default hold tone again.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]


class HoldAudioCreateRequest(PackModel):
    """Post Agent Hold Audio

    Sets the custom hold audio played on loop to callers waiting in the agent's concurrency
    wait queue. Replaces any previously uploaded clip.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    hold_audio_file: Annotated[
        Upload,
        Field(
            ...,
            description=(
                "An MP3 or WAV file played on loop to callers waiting in the agent's "
                "concurrency wait queue. Maximum size 40 MB, maximum duration 180 "
                "seconds."
            ),
        ),
        Body(envelop=True),
        FromContext(),
    ]
