# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs speakers operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Path
from charter.types.model import PackModel

__all__ = [
    "SpeakersGetRequest",
    "SpeakersSeparateRequest",
]


class SpeakersGetRequest(PackModel):
    """Retrieve Speaker Separation Status

    Retrieve the status of the speaker separation process and the list of detected speakers
    if complete.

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


class SpeakersSeparateRequest(PackModel):
    """Start Speaker Separation

    Start speaker separation process for a sample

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
