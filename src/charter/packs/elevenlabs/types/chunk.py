# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs chunk operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import EmbeddingModelEnum
from charter.types import Path, Query
from charter.types.model import PackModel

__all__ = [
    "ChunkGetRequest",
]


class ChunkGetRequest(PackModel):
    """Get Documentation Chunk From Knowledge Base

    Get details about a specific documentation part used by RAG.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    documentation_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The id of a document from the knowledge base. This is returned on "
                "document addition."
            ),
        ),
        Path(),
    ]
    chunk_id: Annotated[
        str,
        Field(..., description="The id of a document RAG chunk from the knowledge base."),
        Path(),
    ]
    embedding_model: Annotated[
        Optional[EmbeddingModelEnum],
        Field(None, description="The embedding model used to retrieve the chunk."),
        Query(),
    ]
