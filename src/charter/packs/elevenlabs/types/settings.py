# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs settings operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    ConvAIWebhooks,
    ConversationInitiationClientDataWebhook,
    LivekitStackType,
    PatchConvAiDashboardSettingsRequestChartsItems,
)
from charter.types import Body, Gloss, Path
from charter.types.model import PackModel

__all__ = [
    "SettingsGetRequest",
    "SettingsUpdateRequest",
    "DashboardSettingsGetRequest",
    "DashboardSettingsUpdateRequest",
    "SettingsGetDefaultRequest",
    "VoiceSettingsGetRequest",
    "VoiceSettingsUpdateRequest",
]


class SettingsGetRequest(PackModel):
    """Get Convai Settings

    Retrieve Convai settings for the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class SettingsUpdateRequest(PackModel):
    """Update Convai Settings

    Update Convai settings for the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_initiation_client_data_webhook: Annotated[
        Optional[ConversationInitiationClientDataWebhook],
        Field(None),
        Body(),
        Gloss("The webhook to send conversation initiation client data to"),
    ]
    webhooks: Annotated[
        Optional[ConvAIWebhooks],
        Field(None),
        Body(),
        Gloss(
            "The workspace's post-call webhook: which one, the events it receives, and the transcript format."
        ),
    ]
    can_use_mcp_servers: Annotated[
        Optional[bool],
        Field(None, description="Whether the workspace can use MCP servers"),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    rag_retention_period_days: Annotated[
        Optional[int],
        Field(None, le=30, gt=0),
        Body(),
        Gloss("Defaults to `10` when omitted."),
    ]
    conversation_embedding_retention_days: Annotated[
        Optional[int],
        Field(
            None,
            le=365,
            gt=0,
            description=(
                "Days to retain conversation embeddings. None means use the system "
                "default (30 days)."
            ),
        ),
        Body(),
    ]
    default_livekit_stack: Annotated[
        Optional[LivekitStackType],
        Field(None),
        Body(),
        Gloss("Defaults to `standard` when omitted."),
    ]


class DashboardSettingsGetRequest(PackModel):
    """Get Convai Dashboard Settings

    Retrieve Convai dashboard settings for the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class DashboardSettingsUpdateRequest(PackModel):
    """Update Convai Dashboard Settings

    Update Convai dashboard settings for the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    charts: Annotated[
        Optional[List[PatchConvAiDashboardSettingsRequestChartsItems]],
        Field(None),
        Body(envelop=True),
        Gloss("The charts the agents dashboard shows."),
    ]


class SettingsGetDefaultRequest(PackModel):
    """Get default voice settings

    Gets the default settings for voices. "similarity_boost" corresponds to"Clarity +
    Similarity Enhancement" in the web app and "stability" corresponds to "Stability" slider
    in the web app.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class VoiceSettingsGetRequest(PackModel):
    """Get voice settings

    Returns the settings for a specific voice. "similarity_boost" corresponds to"Clarity +
    Similarity Enhancement" in the web app and "stability" corresponds to "Stability" slider
    in the web app.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "Voice ID to be used, you can use https://api.elevenlabs.io/v1/voices "
                "to list all the available voices."
            ),
        ),
        Path(),
    ]


class VoiceSettingsUpdateRequest(PackModel):
    """Edit voice settings

    Edit your settings for a specific voice. "similarity_boost" corresponds to "Clarity +
    Similarity Enhancement" in the web app and "stability" corresponds to "Stability" slider
    in the web app.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "ID of the voice to be used. You can use the [Get "
                "voices](https://elevenlabs.io/docs/api-reference/voices/search) endpoint list all the "
                "available voices."
            ),
        ),
        Path(),
    ]
    stability: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Determines how stable the voice is and the randomness between each "
                "generation. Lower values introduce broader emotional range for the "
                "voice. Higher values can result in a monotonous voice with limited "
                "emotion."
            ),
        ),
        Body(),
        Gloss("Defaults to `0.5` when omitted."),
    ]
    use_speaker_boost: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This setting boosts the similarity to the original speaker. Using this"
                " setting requires a slightly higher computational load, which in turn "
                "increases latency."
            ),
        ),
        Body(),
        Gloss("Defaults to `true` when omitted."),
    ]
    similarity_boost: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Determines how closely the AI should adhere to the original voice when"
                " attempting to replicate it."
            ),
        ),
        Body(),
        Gloss("Defaults to `0.75` when omitted."),
    ]
    style: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "Determines the style exaggeration of the voice. This setting attempts "
                "to amplify the style of the original speaker. It does consume "
                "additional computational resources and might increase latency if set "
                "to anything other than 0."
            ),
        ),
        Body(),
        Gloss("Defaults to `0` when omitted."),
    ]
    speed: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "Adjusts the speed of the voice. A value of 1.0 is the default speed, "
                "while values less than 1.0 slow down the speech, and values greater "
                "than 1.0 speed it up."
            ),
        ),
        Body(),
    ]
    clone_strength: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Controls how closely the voice matches the professional voice clone "
                "samples, from 0 (low) to 1 (high). We recommend 0 for most use cases. "
                "Increase this value only if you experience issues with the default "
                "settings. Only applies to professional voice clones fine-tuned for the"
                " selected v4 model."
            ),
        ),
        Body(),
    ]
