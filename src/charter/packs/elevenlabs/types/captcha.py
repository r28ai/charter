# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs captcha operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Body, FromContext, Path, Upload
from charter.types.model import PackModel

__all__ = [
    "CaptchaVerifyRequest",
    "CaptchaGetRequest",
]


class CaptchaGetRequest(PackModel):
    """Get Pvc Voice Captcha

    Get captcha for PVC voice verification.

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


class CaptchaVerifyRequest(PackModel):
    """Verify Pvc Voice Captcha

    Submit captcha verification for PVC voice.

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
    recording: Annotated[
        Upload,
        Field(..., description="Audio recording of the user"),
        Body(envelop=True),
        FromContext(),
    ]
