# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs transcripts operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Path
from charter.types.model import PackModel

__all__ = [
    "TranscriptsGetRequest",
    "TranscriptsDeleteRequest",
]


class TranscriptsGetRequest(PackModel):
    """Get Transcript By Id

    Retrieve a previously generated transcript by its ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    transcription_id: Annotated[
        str,
        Field(..., description="The unique ID of the transcript to retrieve"),
        Path(),
    ]


class TranscriptsDeleteRequest(PackModel):
    """Delete Transcript By Id

    Delete a previously generated transcript by its ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    transcription_id: Annotated[
        str,
        Field(..., description="The unique ID of the transcript to delete"),
        Path(),
    ]
