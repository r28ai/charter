# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs pvc operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Dict, Optional

from pydantic import Field

from charter.types import Body, Path, WireName
from charter.types.model import PackModel

__all__ = [
    "PvcCreateRequest",
    "PvcUpdateRequest",
    "PvcTrainRequest",
]


class PvcCreateRequest(PackModel):
    """Create PVC voice

    Creates a new PVC voice with metadata but no samples

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(
            ...,
            max_length=100,
            description=(
                "The name that identifies this voice. This will be displayed in the "
                "dropdown of the website."
            ),
        ),
        Body(),
    ]
    language: Annotated[
        str,
        Field(..., description="Language used in the samples."),
        Body(),
    ]
    description: Annotated[
        Optional[str],
        Field(None, max_length=500, description="Description to use for the created voice."),
        Body(),
    ]
    labels: Annotated[
        Optional[Dict[str, str]],
        Field(
            None, description="Labels for the voice. Keys can be language, accent, gender, or age."
        ),
        Body(),
    ]


class PvcUpdateRequest(PackModel):
    """Edit Pvc Voice

    Edit PVC voice metadata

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
    name: Annotated[
        Optional[str],
        Field(
            None,
            max_length=100,
            description=(
                "The name that identifies this voice. This will be displayed in the "
                "dropdown of the website."
            ),
        ),
        Body(),
    ]
    language: Annotated[
        Optional[str],
        Field(None, description="Language used in the samples."),
        Body(),
    ]
    description: Annotated[
        Optional[str],
        Field(None, max_length=500, description="Description to use for the created voice."),
        Body(),
    ]
    labels: Annotated[
        Optional[Dict[str, str]],
        Field(
            None, description="Labels for the voice. Keys can be language, accent, gender, or age."
        ),
        Body(),
    ]


class PvcTrainRequest(PackModel):
    """Run Pvc Training

    Start PVC training process for a voice.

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
    model_id_: Annotated[
        Optional[str],
        Field(None, description="The model ID to use for the conversion."),
        Body(envelop=True),
        WireName("model_id"),
    ]
