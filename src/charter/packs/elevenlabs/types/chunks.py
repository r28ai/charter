# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs chunks operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import EmbeddingModelEnum
from charter.types import Path, Query
from charter.types.model import PackModel

__all__ = [
    "ChunksListRequest",
]


class ChunksListRequest(PackModel):
    """Get All Rag Chunks For A Document

    Get all RAG chunks for a specific knowledge base document.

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
    embedding_model: Annotated[
        EmbeddingModelEnum,
        Field(..., description="The embedding model used to retrieve the chunk."),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many documents to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
