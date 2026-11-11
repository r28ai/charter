# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs llm usage operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import LLMServiceTier
from charter.types import Body, Path, Undocumented
from charter.types.model import PackModel

__all__ = [
    "LlmUsageCalculateRequest",
    "LlmUsageCalculateForConfigRequest",
]


class LlmUsageCalculateRequest(PackModel):
    """Calculate Expected Llm Usage For An Agent

    Calculates expected number of LLM tokens needed for the specified agent.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The id of an agent. This is returned on agent creation."),
    ]
    prompt_length: Annotated[
        Optional[int],
        Field(None, description="Length of the prompt in characters."),
        Body(),
    ]
    number_of_pages: Annotated[
        Optional[int],
        Field(
            None, description="Pages of content in pdf documents OR urls in agent's Knowledge Base."
        ),
        Body(),
    ]
    rag_enabled: Annotated[
        Optional[bool],
        Field(None, description="Whether RAG is enabled."),
        Body(),
    ]
    service_tier: Annotated[
        Optional[LLMServiceTier],
        Field(
            None,
            description=(
                "Service tier to price against. Only affects models that offer the "
                "tier; others fall back to their standard price."
            ),
        ),
        Body(),
    ]


class LlmUsageCalculateForConfigRequest(PackModel):
    """Calculate Expected Llm Usage

    Returns a list of LLM models and the expected cost for using them based on the provided
    values.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    prompt_length: Annotated[
        int,
        Field(..., description="Length of the prompt in characters."),
        Body(),
    ]
    number_of_pages: Annotated[
        int,
        Field(
            ...,
            description=(
                "Pages of content in PDF documents or URLs in the agent's knowledge base."
            ),
        ),
        Body(),
    ]
    rag_enabled: Annotated[
        bool,
        Field(..., description="Whether RAG is enabled."),
        Body(),
    ]
    service_tier: Annotated[
        Optional[LLMServiceTier],
        Field(
            None,
            description=(
                "Service tier to price against. Only affects models that offer the "
                "tier; others fall back to their standard price."
            ),
        ),
        Body(),
    ]
