# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs preview operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Path
from charter.types.model import PackModel

__all__ = [
    "PreviewStreamRequest",
]


class PreviewStreamRequest(PackModel):
    """Text To Voice Preview Streaming

    Stream a voice preview that was created via the /v1/text-to-voice/design endpoint.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    generated_voice_id: Annotated[
        str,
        Field(..., description="The generated_voice_id to stream."),
        Path(),
    ]
