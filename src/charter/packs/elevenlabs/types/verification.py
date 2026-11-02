# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs verification operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.types import Body, FromContext, Path, Upload
from charter.types.model import PackModel

__all__ = [
    "VerificationRequestRequest",
]


class VerificationRequestRequest(PackModel):
    """Request Manual Verification

    Request manual verification for a PVC voice.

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
        Field(..., description="Verification documents"),
        Body(),
        FromContext(),
    ]
    extra_text: Annotated[
        Optional[str],
        Field(None, description="Extra text to be used in the manual verification process."),
        Body(),
    ]
