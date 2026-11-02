# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs analysis operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import AnalysisScope
from charter.types import Body, Gloss, Path
from charter.types.model import PackModel

__all__ = [
    "AnalysisRunRequest",
    "AnalysisRunEvaluationRequest",
]


class AnalysisRunRequest(PackModel):
    """Run Conversation Analysis

    Run the analysis for a conversation using the agent's current evaluation criteria and
    data collection settings.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(..., description="ID of the conversation"),
        Path(),
    ]


class AnalysisRunEvaluationRequest(PackModel):
    """Run Conversation Evaluation

    Rerun a specific evaluation for a conversation.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(..., description="ID of the conversation"),
        Path(),
    ]
    evaluation_id: Annotated[
        str,
        Field(..., description="ID of the single evaluation criterion to rerun."),
        Body(),
    ]
    scope: Annotated[
        Optional[AnalysisScope],
        Field(None),
        Body(),
        Gloss("Defaults to `conversation` when omitted."),
    ]
