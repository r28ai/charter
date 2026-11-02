# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs files operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Gloss, Path
from charter.types.model import PackModel

__all__ = [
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
        Gloss("The ID of a file uploaded to this conversation."),
    ]
    conversation_id: Annotated[
        str,
        Field(...),
        Path(),
        Gloss("ID of the conversation"),
    ]
