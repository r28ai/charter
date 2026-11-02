# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs audio isolation operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    V1AudioIsolationPostRequestBodyContentMultipartFormDataSchemaFileFormat,
)
from charter.types import Body, FromContext, Gloss, Path, Query, Upload
from charter.types.model import PackModel

__all__ = [
    "AudioIsolationConvertRequest",
    "AudioIsolationListRequest",
    "AudioIsolationDeleteRequest",
]


class AudioIsolationListRequest(PackModel):
    """Get Audio Isolation History

    Returns a list of all your audio isolation generations.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=1000,
            description="How many history items to return at maximum. Defaults to 100.",
        ),
        Query(),
    ]
    page: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            description=(
                "Page number for search pagination (1-based). Only used when search is provided."
            ),
        ),
        Query(),
        Gloss("Defaults to `1` when omitted."),
    ]
    search: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Optional search term used for filtering audio isolation history (title/text)."
            ),
        ),
        Query(),
    ]


class AudioIsolationDeleteRequest(PackModel):
    """Delete Audio Isolation History Item

    Deletes a specific audio isolation history item and the associated media files.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    history_item_id: Annotated[
        str,
        Field(..., description="Identifier of the audio isolation history item."),
        Path(),
    ]


class AudioIsolationConvertRequest(PackModel):
    """Audio isolation

    Removes background noise from audio.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    audio: Annotated[
        Upload,
        Field(..., description="The audio file from which vocals/speech will be isolated from."),
        Body(),
        FromContext(),
    ]
    file_format: Annotated[
        Optional[V1AudioIsolationPostRequestBodyContentMultipartFormDataSchemaFileFormat],
        Field(
            None,
            description=(
                "The format of input audio. Options are 'pcm_s16le_16' or 'other' For "
                "`pcm_s16le_16`, the input audio must be 16-bit PCM at a 16kHz sample "
                "rate, single channel (mono), and little-endian byte order. Latency "
                "will be lower than with passing an encoded waveform."
            ),
        ),
        Body(),
        Gloss("Defaults to `other` when omitted."),
    ]
    preview_b64: Annotated[
        Optional[str],
        Field(None, description="Optional preview image base64 for tracking this generation."),
        Body(),
    ]
