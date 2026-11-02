# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs samples operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.types import Body, FromContext, Gloss, Path, Upload
from charter.types.model import PackModel

__all__ = [
    "SamplesCreateRequest",
    "SamplesUpdateRequest",
    "SamplesDeleteRequest",
    "VoiceSamplesDeleteRequest",
]


class SamplesUpdateRequest(PackModel):
    """Update Pvc Voice Sample

    Update a PVC voice sample - apply noise removal, select speaker, change trim times or
    file name.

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
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    selected_speaker_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Speaker IDs to be used for PVC training. Make sure you send all the "
                "speaker IDs you want to use for PVC training in one request because "
                "the last request will override the previous ones."
            ),
        ),
        Body(),
    ]
    trim_start_time: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "The start time of the audio to be used for PVC training. Time should "
                "be in milliseconds"
            ),
        ),
        Body(),
    ]
    trim_end_time: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "The end time of the audio to be used for PVC training. Time should be "
                "in milliseconds"
            ),
        ),
        Body(),
    ]
    file_name: Annotated[
        Optional[str],
        Field(None, description="The name of the audio file to be used for PVC training."),
        Body(),
    ]


class SamplesDeleteRequest(PackModel):
    """Delete Pvc Voice Sample

    Delete a sample from a PVC voice.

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


class VoiceSamplesDeleteRequest(PackModel):
    """Delete voice sample

    Removes a sample by its ID.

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


class SamplesCreateRequest(PackModel):
    """Add Samples To Pvc Voice

    Add audio samples to a PVC voice

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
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
    files: Annotated[
        List[Upload],
        Field(..., description="Audio files used to create the voice."),
        Body(),
        FromContext(),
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
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
