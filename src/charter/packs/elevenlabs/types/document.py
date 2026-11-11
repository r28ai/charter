# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs document operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import EmbeddingModelEnum
from charter.types import Body, FromContext, Path, Undocumented, Upload
from charter.types.model import PackModel

__all__ = [
    "DocumentUpdateFileRequest",
    "DocumentRefreshRequest",
    "DocumentComputeRagIndexRequest",
]


class DocumentRefreshRequest(PackModel):
    """Refresh Url Document Content

    Manually refresh a URL document by re-fetching its content from the source URL.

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


class DocumentComputeRagIndexRequest(PackModel):
    """Compute Rag Index.

    In case the document is not RAG indexed, it triggers rag indexing task, otherwise it
    just returns the current status.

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
    model: Annotated[
        EmbeddingModelEnum,
        Field(...),
        Body(envelop=True),
        Undocumented("The embedding model to index the document with."),
    ]


class DocumentUpdateFileRequest(PackModel):
    """Update File Document

    Update the source file of a file document. The document name, content, and metadata are
    updated to reflect the new file. Any manual content edits will be overwritten.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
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
    file: Annotated[
        Optional[Upload],
        Field(
            None,
            description=(
                "Documentation that the agent will have access to in order to interact with users."
            ),
        ),
        Body(envelop=True),
        FromContext(),
    ]
