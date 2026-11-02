# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs summaries operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List

from pydantic import Field

from charter.types import Query
from charter.types.model import PackModel

__all__ = [
    "AgentSummariesGetRequest",
    "KnowledgeBaseSummariesGetRequest",
]


class AgentSummariesGetRequest(PackModel):
    """Get Agent Summaries

    Returns summaries for the specified agents.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_ids: Annotated[
        List[str],
        Field(..., description="List of agent IDs to fetch summaries for"),
        Query(),
    ]


class KnowledgeBaseSummariesGetRequest(PackModel):
    """Get Knowledge Base Summaries By Ids

    Gets multiple knowledge base document summaries by their IDs.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    document_ids: Annotated[
        List[str],
        Field(..., description="The ids of knowledge base documents."),
        Query(),
    ]
