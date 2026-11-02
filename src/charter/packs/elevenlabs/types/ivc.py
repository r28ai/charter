# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs ivc operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    V1VoicesAddPostRequestBodyContentMultipartFormDataSchemaLabels,
)
from charter.types import Body, FromContext, Gloss, Upload
from charter.types.model import PackModel

__all__ = [
    "IvcCreateRequest",
]


class IvcCreateRequest(PackModel):
    """Create voice clone

    Create a voice clone and add it to your Voices

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(
            ...,
            description=(
                "The name that identifies this voice. This will be displayed in the "
                "dropdown of the website."
            ),
        ),
        Body(),
    ]
    files: Annotated[
        List[Upload],
        Field(
            ..., description="A list of file paths to audio recordings intended for voice cloning."
        ),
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
    description: Annotated[
        Optional[str],
        Field(None, description="A description of the voice."),
        Body(),
    ]
    labels: Annotated[
        Optional[V1VoicesAddPostRequestBodyContentMultipartFormDataSchemaLabels],
        Field(
            None, description="Labels for the voice. Keys can be language, accent, gender, or age."
        ),
        Body(),
    ]
