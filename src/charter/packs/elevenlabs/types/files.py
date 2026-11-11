# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs files operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Body, FromContext, Path, Undocumented, Upload
from charter.types.model import PackModel

__all__ = [
    "FilesCreateRequest",
    "FilesDeleteRequest",
]


class FilesDeleteRequest(PackModel):
    """Delete File Upload

    Remove a file upload from a conversation. Only possible if the file hasn't already been
    used in the conversation.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    file_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The ID of a file uploaded to this conversation."),
    ]
    conversation_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("ID of the conversation"),
    ]


class FilesCreateRequest(PackModel):
    """Upload File

    Upload an image, PDF, or text file for a conversation. Returns a unique file ID that can
    be used to reference the file in the conversation.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("ID of the conversation"),
    ]
    file: Annotated[
        Upload,
        Field(..., description="Image, PDF, or text file to upload"),
        Body(envelop=True),
        FromContext(),
    ]
