# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs composition plan operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyGenerateCompositionPlanV1MusicPlanPostSourceCompositionPlan,
    MusicModelID,
)
from charter.types import Body, Gloss, Query, WireName
from charter.types.model import PackModel

__all__ = [
    "CompositionPlanCreateRequest",
]


class CompositionPlanCreateRequest(PackModel):
    """Generate Composition Plan

    Create a composition plan for music generation. Usage of this endpoint does not cost any
    credits but is subject to rate limiting depending on your tier.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    enable_logging: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enable_logging is set to false zero retention mode will be used "
                "for the request. Zero retention mode may only be used by enterprise "
                "customers."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    prompt: Annotated[
        str,
        Field(..., max_length=4100, description="A simple text prompt to compose a plan from."),
        Body(),
    ]
    music_length_ms: Annotated[
        Optional[int],
        Field(
            None,
            ge=3000,
            le=600000,
            description=(
                "The length of the composition plan to generate in milliseconds. Must "
                "be between 3000ms and 600000ms. Optional - if not provided, the model "
                "will choose a length based on the prompt."
            ),
        ),
        Body(),
    ]
    source_composition_plan: Annotated[
        Optional[BodyGenerateCompositionPlanV1MusicPlanPostSourceCompositionPlan],
        Field(
            None,
            description=(
                "An optional composition plan to use as a source for the new composition plan."
            ),
        ),
        Body(),
    ]
    model_id_: Annotated[
        Optional[MusicModelID],
        Field(None, description="The model to use for the generation."),
        Body(),
        WireName("model_id"),
        Gloss("Defaults to `music_v1` when omitted."),
    ]
