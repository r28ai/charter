# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs knowledge base operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    GetOrCreateRAGIndexRequestModel,
    KnowledgeBaseDocumentType,
    KnowledgeBaseSortBy,
    SortDirection,
)
from charter.types import Body, Gloss, Mode, Path, Query
from charter.types.model import PackModel

__all__ = [
    "KnowledgeBaseListRequest",
    "RagIndexesGetOrCreateRequest",
    "KnowledgeBaseSearchRequest",
    "KnowledgeBaseSizeRequest",
]


class KnowledgeBaseListRequest(PackModel):
    """Get Knowledge Base List

    Get a list of available knowledge base documents

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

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
    search: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If specified, the endpoint returns only such knowledge base documents "
                "whose names start with this string."
            ),
        ),
        Query(),
    ]
    show_only_owned_documents: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set to true, the endpoint will return only documents owned by you "
                "(and not shared from somebody else). Deprecated: use "
                "created_by_user_id instead."
            ),
        ),
        Mode("disabled"),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]
    created_by_user_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Filter documents by creator user ID. When set, only documents created "
                "by this user are returned. Takes precedence over "
                "show_only_owned_documents. Use '@me' to refer to the authenticated "
                "user."
            ),
        ),
        Query(),
    ]
    types: Annotated[
        Optional[List[KnowledgeBaseDocumentType]],
        Field(
            None,
            description="If present, the endpoint will return only documents of the given types.",
        ),
        Query(),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If set, the endpoint will return only documents that are direct "
                "children of the given folder."
            ),
        ),
        Query(),
    ]
    ancestor_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If set, the endpoint will return only documents that are descendants "
                "of the given folder."
            ),
        ),
        Query(),
    ]
    folders_first: Annotated[
        Optional[bool],
        Field(
            None, description="Whether folders should be returned first in the list of documents."
        ),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]
    sort_direction: Annotated[
        Optional[SortDirection],
        Field(None, description="The direction to sort the results"),
        Query(),
    ]
    sort_by: Annotated[
        Optional[KnowledgeBaseSortBy],
        Field(None, description="The field to sort the results by"),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class RagIndexesGetOrCreateRequest(PackModel):
    """Compute Rag Indexes In Batch

    Retrieves and/or creates RAG indexes for multiple knowledge base documents in a single
    request. Maximum 100 items per request.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    items: Annotated[
        List[GetOrCreateRAGIndexRequestModel],
        Field(..., description="List of requested RAG indexes. Minimum 1, maximum 100 items."),
        Body(envelop=True),
    ]


class KnowledgeBaseSearchRequest(PackModel):
    """Search Knowledge Base Content

    Fuzzy text search over knowledge base document content

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    query: Annotated[
        str,
        Field(..., description="The search query text"),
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
    types: Annotated[
        Optional[List[KnowledgeBaseDocumentType]],
        Field(
            None,
            description="If present, the endpoint will return only documents of the given types.",
        ),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class KnowledgeBaseSizeRequest(PackModel):
    """Returns The Size Of The Agent'S Knowledge Base

    Returns the number of pages in the agent's knowledge base.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(...),
        Path(),
        Gloss("The id of an agent. This is returned on agent creation."),
    ]
