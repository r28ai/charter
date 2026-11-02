# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs conversational ai operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Path
from charter.types.model import PackModel

__all__ = [
    "DocumentRagIndexesListRequest",
    "ConversationalAiRagIndexOverviewRequest",
    "DocumentRagIndexDeleteRequest",
]


class DocumentRagIndexesListRequest(PackModel):
    """Get Rag Indexes Of The Specified Knowledgebase Document.

    Provides information about all RAG indexes of the specified knowledgebase document.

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


class ConversationalAiRagIndexOverviewRequest(PackModel):
    """Get Rag Index Overview.

    Provides total size and other information of RAG indexes used by knowledgebase documents

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class DocumentRagIndexDeleteRequest(PackModel):
    """Delete Rag Index.

    Delete RAG index for the knowledgebase document.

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
    rag_index_id: Annotated[
        str,
        Field(..., description="The id of RAG index of document from the knowledge base."),
        Path(),
    ]
