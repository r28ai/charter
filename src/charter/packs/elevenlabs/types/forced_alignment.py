# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs forced alignment operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Body, FromContext, Upload
from charter.types.model import PackModel

__all__ = [
    "ForcedAlignmentCreateRequest",
]


class ForcedAlignmentCreateRequest(PackModel):
    """Create Forced Alignment

    Force align an audio file to text. Use this endpoint to get the timing information for
    each character and word in an audio file based on a provided text transcript.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    file: Annotated[
        Upload,
        Field(
            ...,
            description=(
                "The file to align. All major audio formats are supported. The file "
                "size must be less than 1GB."
            ),
        ),
        Body(),
        FromContext(),
    ]
    text: Annotated[
        str,
        Field(
            ...,
            description=(
                "The text to align with the audio. The input text can be in any format,"
                " however diarization is not supported at this time."
            ),
        ),
        Body(),
    ]
