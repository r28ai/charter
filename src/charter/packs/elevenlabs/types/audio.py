# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs audio operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "ConversationsAudioGetRequest",
    "PvcSamplesAudioGetRequest",
    "PvcSamplesSpeakersAudioGetRequest",
    "SamplesAudioGetRequest",
]


class ConversationsAudioGetRequest(PackModel):
    """Get Conversation Audio

    Get the audio recording of a particular conversation

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(..., description="The id of the conversation you're taking the action on."),
        Path(),
    ]


class PvcSamplesAudioGetRequest(PackModel):
    """Retrieve Voice Sample Audio

    Retrieve the first 30 seconds of voice sample audio with or without noise removal.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "Voice ID to be used, you can use https://api.elevenlabs.io/v1/voices "
                "to list all the available voices."
            ),
        ),
        Path(),
    ]
    sample_id: Annotated[
        str,
        Field(..., description="Sample ID to be used"),
        Path(),
    ]
    remove_background_noise: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set will remove background noise for voice samples using our audio "
                "isolation model. If the samples do not include background noise, it "
                "can make the quality worse."
            ),
        ),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]


class PvcSamplesSpeakersAudioGetRequest(PackModel):
    """Retrieve Separated Speaker Audio

    Retrieve the separated audio for a specific speaker.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "Voice ID to be used, you can use https://api.elevenlabs.io/v1/voices "
                "to list all the available voices."
            ),
        ),
        Path(),
    ]
    sample_id: Annotated[
        str,
        Field(..., description="Sample ID to be used"),
        Path(),
    ]
    speaker_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "Speaker ID to be used, you can use GET "
                "https://api.elevenlabs.io/v1/voices/{voice_id}/samples/{sample_id}/speakers"
                " to list all the available speakers for a sample."
            ),
        ),
        Path(),
    ]


class SamplesAudioGetRequest(PackModel):
    """Get audio from sample

    Returns the audio corresponding to a sample attached to a voice.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "ID of the voice to be used. You can use the [Get "
                "voices](https://elevenlabs.io/docs/api-reference/voices/search) endpoint list all the "
                "available voices."
            ),
        ),
        Path(),
    ]
    sample_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "ID of the sample to be used. You can use the [Get "
                "voices](https://elevenlabs.io/docs/api-reference/voices/get) endpoint list all the "
                "available samples for a voice."
            ),
        ),
        Path(),
    ]
