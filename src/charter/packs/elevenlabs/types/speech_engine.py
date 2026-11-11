# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs speech engine operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    AgentCallLimits,
    AgentSortBy,
    ASRConversationalConfig,
    BaseTurnConfig,
    ConversationConfigInput,
    DuplicateSpeechEngineRequest,
    PrivacyConfigInput,
    SortDirection,
    SpeechEngineAuthConfig,
    SpeechEngineConfig,
    SpeechEngineConversationInitiationClientDataConfig,
    TTSConversationalConfigInput,
    VADConfig,
)
from charter.types import Body, Path, Query, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "SpeechEngineCreateRequest",
    "SpeechEngineListRequest",
    "SpeechEngineGetRequest",
    "SpeechEngineUpdateRequest",
    "SpeechEngineDeleteRequest",
    "SpeechEngineDuplicateRequest",
]


class SpeechEngineCreateRequest(PackModel):
    """Create Speech Engine

    Create a new Speech Engine resource

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    name: Annotated[
        Optional[str],
        Field(None, description="Name of the speech engine"),
        Body(),
        ServerDefault("Speech Engine"),
    ]
    speech_engine: Annotated[
        SpeechEngineConfig,
        Field(..., description="Speech engine WebSocket configuration"),
        Body(),
    ]
    asr: Annotated[
        Optional[ASRConversationalConfig],
        Field(None, description="ASR configuration"),
        Body(),
    ]
    tts: Annotated[
        Optional[TTSConversationalConfigInput],
        Field(None, description="TTS configuration"),
        Body(),
    ]
    turn: Annotated[
        Optional[BaseTurnConfig],
        Field(None, description="Turn detection configuration"),
        Body(),
    ]
    vad: Annotated[
        Optional[VADConfig],
        Field(None, description="Configuration for voice activity detection"),
        Body(),
    ]
    conversation: Annotated[
        Optional[ConversationConfigInput],
        Field(None, description="Conversation configuration (client events, etc.)"),
        Body(),
    ]
    privacy: Annotated[
        Optional[PrivacyConfigInput],
        Field(None, description="Privacy settings (recording, retention, zero retention mode)"),
        Body(),
    ]
    call_limits: Annotated[
        Optional[AgentCallLimits],
        Field(None, description="Concurrency and daily conversation limits for this speech engine"),
        Body(),
    ]
    auth: Annotated[
        Optional[SpeechEngineAuthConfig],
        Field(None, description="Who may start a conversation with this speech engine"),
        Body(),
    ]
    language: Annotated[
        Optional[str],
        Field(None, description="Language for the speech engine"),
        Body(),
        ServerDefault("en"),
    ]
    cascade_timeout_seconds: Annotated[
        Optional[float],
        Field(
            None,
            ge=2,
            le=15,
            description=(
                "Time in seconds to wait for the upstream speech engine endpoint to "
                "respond before the attempt is abandoned and retried. Must be between 2"
                " and 15 seconds."
            ),
        ),
        Body(),
        ServerDefault(4),
    ]
    tags: Annotated[
        Optional[List[str]],
        Field(None, description="Tags for categorization"),
        Body(),
    ]
    overrides: Annotated[
        Optional[SpeechEngineConversationInitiationClientDataConfig],
        Field(
            None, description="Override settings the client may set during conversation initiation"
        ),
        Body(),
    ]


class SpeechEngineListRequest(PackModel):
    """List Speech Engines

    Returns a paginated list of Speech Engine resources.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(
            None,
            le=100,
            description=(
                "How many Speech Engines to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(None, description="Search term to filter Speech Engines by name"),
        Query(),
    ]
    sort_direction: Annotated[
        Optional[SortDirection],
        Field(None, description="The direction to sort the results"),
        Query(),
    ]
    sort_by: Annotated[
        Optional[AgentSortBy],
        Field(None, description="The field to sort the results by"),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class SpeechEngineGetRequest(PackModel):
    """Get Speech Engine

    Retrieve a Speech Engine resource

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    speech_engine_id: Annotated[
        str,
        Field(..., description="The speech engine ID (accepts seng_ or agent_ prefix)"),
        Path(),
    ]


class SpeechEngineUpdateRequest(PackModel):
    """Update Speech Engine

    Update a Speech Engine resource (partial update)

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    speech_engine_id: Annotated[
        str,
        Field(..., description="The speech engine ID (accepts seng_ or agent_ prefix)"),
        Path(),
    ]
    name: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented("Name of the speech engine"),
    ]
    speech_engine: Annotated[
        Optional[SpeechEngineConfig],
        Field(None),
        Body(),
        Undocumented("Speech engine WebSocket configuration"),
    ]
    asr: Annotated[
        Optional[ASRConversationalConfig],
        Field(None),
        Body(),
        Undocumented("ASR configuration"),
    ]
    tts: Annotated[
        Optional[TTSConversationalConfigInput],
        Field(None),
        Body(),
        Undocumented("TTS configuration"),
    ]
    turn: Annotated[
        Optional[BaseTurnConfig],
        Field(None),
        Body(),
        Undocumented("Turn detection configuration"),
    ]
    vad: Annotated[
        Optional[VADConfig],
        Field(None),
        Body(),
        Undocumented("Configuration for voice activity detection"),
    ]
    conversation: Annotated[
        Optional[ConversationConfigInput],
        Field(None),
        Body(),
        Undocumented("Conversation configuration (client events, etc.)"),
    ]
    privacy: Annotated[
        Optional[PrivacyConfigInput],
        Field(None),
        Body(),
        Undocumented("Privacy settings (recording, retention, zero retention mode)"),
    ]
    call_limits: Annotated[
        Optional[AgentCallLimits],
        Field(None),
        Body(),
        Undocumented("Concurrency and daily conversation limits for this speech engine"),
    ]
    auth: Annotated[
        Optional[SpeechEngineAuthConfig],
        Field(None, description="Who may start a conversation with this speech engine"),
        Body(),
    ]
    language: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented("Language for the speech engine"),
    ]
    cascade_timeout_seconds: Annotated[
        Optional[float],
        Field(
            None,
            ge=2,
            le=15,
            description=(
                "Time in seconds to wait for the upstream speech engine endpoint to "
                "respond before the attempt is abandoned and retried. Must be between 2"
                " and 15 seconds."
            ),
        ),
        Body(),
    ]
    tags: Annotated[
        Optional[List[str]],
        Field(None),
        Body(),
        Undocumented("Tags for categorization"),
    ]
    overrides: Annotated[
        Optional[SpeechEngineConversationInitiationClientDataConfig],
        Field(None),
        Body(),
        Undocumented("Override settings the client may set during conversation initiation"),
    ]


class SpeechEngineDeleteRequest(PackModel):
    """Delete Speech Engine

    Delete a Speech Engine resource

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    speech_engine_id: Annotated[
        str,
        Field(..., description="The speech engine ID (accepts seng_ or agent_ prefix)"),
        Path(),
    ]


class SpeechEngineDuplicateRequest(PackModel):
    """Duplicate Speech Engine

    Create a new Speech Engine resource by duplicating an existing one

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    speech_engine_id: Annotated[
        str,
        Field(..., description="The speech engine ID (accepts seng_ or agent_ prefix)"),
        Path(),
    ]
    body: Annotated[
        Optional[DuplicateSpeechEngineRequest],
        Field(None),
        Body(),
        Undocumented("Optionally, a name for the copy."),
    ]
