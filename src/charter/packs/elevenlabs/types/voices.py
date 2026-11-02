# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs voices operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    V1SharedVoicesGetParametersCategory,
    V1SharedVoicesGetParametersSort,
    V1VoicesVoiceIdEditPostRequestBodyContentMultipartFormDataSchemaLabels,
)
from charter.types import Body, FromContext, Gloss, Mode, Path, Query, Upload
from charter.types.model import PackModel

__all__ = [
    "VoicesFindSimilarVoicesRequest",
    "VoicesGetSharedRequest",
    "VoicesShareRequest",
    "VoicesGetRequest",
    "VoicesDeleteRequest",
    "VoicesUpdateRequest",
    "VoicesSearchRequest",
    "VoicesReplicateToIsolatedEnvRequest",
]


class VoicesGetSharedRequest(PackModel):
    """Get shared voices

    Retrieves a list of shared voices.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "How many shared voices to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    category: Annotated[
        Optional[V1SharedVoicesGetParametersCategory],
        Field(None, description="Voice category used for filtering"),
        Query(),
    ]
    gender: Annotated[
        Optional[str],
        Field(None, description="Gender used for filtering"),
        Query(),
    ]
    age: Annotated[
        Optional[str],
        Field(None, description="Age used for filtering"),
        Query(),
    ]
    accent: Annotated[
        Optional[str],
        Field(None, description="Accent used for filtering"),
        Query(),
    ]
    language: Annotated[
        Optional[str],
        Field(None, description="Language used for filtering"),
        Query(),
    ]
    locale: Annotated[
        Optional[str],
        Field(None, description="Locale used for filtering"),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(None, description="Search term used for filtering"),
        Query(),
    ]
    use_cases: Annotated[
        Optional[List[str]],
        Field(None, description="Use-case used for filtering"),
        Query(),
    ]
    descriptives: Annotated[
        Optional[List[str]],
        Field(None, description="Search term used for filtering"),
        Query(),
    ]
    featured: Annotated[
        Optional[bool],
        Field(None, description="Filter featured voices"),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]
    min_notice_period_days: Annotated[
        Optional[int],
        Field(
            None,
            description="Filter voices with a minimum notice period of the given number of days.",
        ),
        Query(),
    ]
    include_custom_rates: Annotated[
        Optional[bool],
        Field(None, description="Include/exclude voices with custom rates"),
        Query(),
    ]
    include_live_moderated: Annotated[
        Optional[bool],
        Field(None, description="Include/exclude voices that are live moderated"),
        Query(),
    ]
    reader_app_enabled: Annotated[
        Optional[bool],
        Field(None, description="Filter voices that are enabled for the reader app"),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]
    owner_id: Annotated[
        Optional[str],
        Field(None, description="Filter voices by public owner ID"),
        Query(),
    ]
    sort: Annotated[
        Optional[V1SharedVoicesGetParametersSort],
        Field(
            None,
            description=(
                "Sort criteria. Must be one of: created_date, usage_character_count_1y,"
                " trending, cloned_by_count."
            ),
        ),
        Query(),
        Gloss("Defaults to `created_date` when omitted."),
    ]
    page: Annotated[
        Optional[int],
        Field(None),
        Query(),
        Gloss("Defaults to `0` when omitted."),
    ]


class VoicesShareRequest(PackModel):
    """Add shared voice

    Add a shared voice to your collection of Voices

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    public_user_id: Annotated[
        str,
        Field(..., description="Public user ID used to publicly identify ElevenLabs users."),
        Path(),
    ]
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
    new_name: Annotated[
        str,
        Field(
            ...,
            description=(
                "The name that identifies this voice. This will be displayed in the "
                "dropdown of the website."
            ),
        ),
        Body(),
    ]
    bookmarked: Annotated[
        Optional[bool],
        Field(None),
        Body(),
        Gloss("Defaults to `true` when omitted."),
    ]


class VoicesGetRequest(PackModel):
    """Get voice

    Returns metadata about a specific voice.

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
    with_settings: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This parameter is now deprecated. It is ignored and will be removed in"
                " a future version."
            ),
        ),
        Mode("disabled"),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]


class VoicesDeleteRequest(PackModel):
    """Delete voice

    Deletes a voice by its ID.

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


class VoicesUpdateRequest(PackModel):
    """Edit voice

    Edit a voice created by you.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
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
    name: Annotated[
        str,
        Field(
            ...,
            description=(
                "The name that identifies this voice. This will be displayed in the "
                "dropdown of the website."
            ),
        ),
        Body(),
    ]
    files: Annotated[
        Optional[List[Upload]],
        Field(None, description="Audio files to add to the voice"),
        Body(),
        FromContext(),
    ]
    remove_background_noise: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set will remove background noise for voice samples using our audio "
                "isolation model. If the samples do not include background noise, it "
                "can make the quality worse."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    description: Annotated[
        Optional[str],
        Field(None, description="A description of the voice."),
        Body(),
    ]
    labels: Annotated[
        Optional[V1VoicesVoiceIdEditPostRequestBodyContentMultipartFormDataSchemaLabels],
        Field(
            None, description="Labels for the voice. Keys can be language, accent, gender, or age."
        ),
        Body(),
    ]
    moderate_metadata: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Run synchronous LLM moderation over the voice name and description "
                "when they change. Has no effect unless the "
                "voice_library_metadata_moderation feature flag is enabled for the "
                "user."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]


class VoicesSearchRequest(PackModel):
    """List voices

    Gets a list of all available voices for a user with search, filtering and pagination.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    next_page_token: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The next page token to use for pagination. Returned from the previous "
                "request. Use this in combination with the has_more flag for reliable "
                "pagination."
            ),
        ),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "How many voices to return at maximum. Can not exceed 100, defaults to "
                "10. Page 0 may include more voices due to default voices being "
                "included."
            ),
        ),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Search term to filter voices by. Searches in name, description, labels, category."
            ),
        ),
        Query(),
    ]
    sort: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Which field to sort by, one of 'created_at_unix' or 'name'. "
                "'created_at_unix' may not be available for older voices."
            ),
        ),
        Query(),
    ]
    sort_direction: Annotated[
        Optional[str],
        Field(None, description="Which direction to sort the voices in. 'asc' or 'desc'."),
        Query(),
    ]
    voice_type: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Type of the voice to filter by. One of 'personal', 'community', "
                "'default', 'workspace', 'non-default', 'non-community', 'saved'. "
                "'non-default' is equal to all but 'default'. 'non-community' is equal "
                "to 'personal' and 'workspace' combined (excludes library copies). "
                "'saved' is equal to non-default, but includes default voices if they "
                "have been added to a collection."
            ),
        ),
        Query(),
    ]
    category: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Category of the voice to filter by. One of 'premade', 'cloned', "
                "'generated', 'professional'"
            ),
        ),
        Query(),
    ]
    fine_tuning_state: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "State of the voice's fine tuning to filter by. Applicable only to "
                "professional voices clones. One of 'draft', 'not_verified', "
                "'not_started', 'queued', 'fine_tuning', 'fine_tuned', 'failed', "
                "'delayed'"
            ),
        ),
        Query(),
    ]
    collection_id: Annotated[
        Optional[str],
        Field(None, description="Collection ID to filter voices by."),
        Query(),
    ]
    gender: Annotated[
        Optional[str],
        Field(None, description="Gender used for filtering, based on the voice's 'gender' label."),
        Query(),
    ]
    age: Annotated[
        Optional[str],
        Field(None, description="Age used for filtering, based on the voice's 'age' label."),
        Query(),
    ]
    language: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Languages used for filtering, based on the voice's 'language' label. "
                "Voices matching any of the given languages are returned."
            ),
        ),
        Query(),
    ]
    accent: Annotated[
        Optional[str],
        Field(None, description="Accent used for filtering, based on the voice's 'accent' label."),
        Query(),
    ]
    use_cases: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Use cases used for filtering, based on the voice's 'use_case' label. "
                "Voices matching any of the given use cases are returned."
            ),
        ),
        Query(),
    ]
    min_notice_period_days: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Filter to voices whose sharing notice period is at least the given number of days."
            ),
        ),
        Query(),
    ]
    include_custom_rates: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to include voices that have a custom sharing rate. Defaults to"
                " including them."
            ),
        ),
        Query(),
    ]
    include_live_moderated: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to include voices that have live moderation enabled. Defaults "
                "to including them."
            ),
        ),
        Query(),
    ]
    high_quality: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, only return studio-quality voices (those whose category is "
                "'high_quality')."
            ),
        ),
        Query(),
    ]
    include_total_count: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to include the total count of voices found in the response. "
                "NOTE: The total_count value is a live snapshot and may change between "
                "requests as users create, modify, or delete voices. For pagination, "
                "rely on the has_more flag instead. Only enable this when you actually "
                "need the total count (e.g., for display purposes), as it incurs a "
                "performance cost."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    voice_ids: Annotated[
        Optional[List[str]],
        Field(None, description="Voice IDs to lookup by. Maximum 100 voice IDs."),
        Query(),
    ]


class VoicesReplicateToIsolatedEnvRequest(PackModel):
    """Replicate Voice To Isolated Environment

    Replicates an Instant Voice Clone or Voice Design voice to a workspace in a different
    data residency. The target workspace must belong to the same consolidated billing group.
    The user must have VOICES_WRITE in the source workspace, and be an admin on the source
    voice. Human users (i.e. not service accounts) must also have VOICES_WRITE in the target
    workspace. This endpoint is available on the central environment only.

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
    target_workspace_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "ID of the workspace to replicate the voice into. It must belong to the"
                " same consolidated billing group as the calling workspace; the "
                "target's data residency is derived from that link."
            ),
        ),
        Body(),
    ]
    preserve_voice_id: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true (default) the replicated voice keeps the same voice ID in "
                "the target residency; set to false to assign a new voice ID."
            ),
        ),
        Body(),
    ]


class VoicesFindSimilarVoicesRequest(PackModel):
    """List similar voices

    Returns a list of shared voices similar to the provided audio sample. If neither
    similarity_threshold nor top_k is provided, we will apply default values.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    audio_file: Annotated[
        Optional[Upload],
        Field(None),
        Body(),
        FromContext(),
    ]
    similarity_threshold: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "Threshold for voice similarity between provided sample and library "
                "voices. Values range from 0 to 2. The smaller the value the more "
                "similar voices will be returned."
            ),
        ),
        Body(),
    ]
    top_k: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Number of most similar voices to return. If similarity_threshold is "
                "provided, less than this number of voices may be returned. Values "
                "range from 1 to 100."
            ),
        ),
        Body(),
    ]
