# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs messages operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    ConversationInitiationSource,
    ConversationProduct,
    EvaluationResultFilter,
    MessageSearchSortBy,
    V1ConvaiConversationsMessagesTextSearchGetParametersExcludeStatusesSchemaItems,
    V1ConvaiConversationsMessagesTextSearchGetParametersSummaryMode,
)
from charter.types import Query, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "MessagesTextSearchRequest",
    "MessagesSearchRequest",
]


class MessagesTextSearchRequest(PackModel):
    """Text Search Conversation Messages

    Search through conversation transcript messages by full-text and fuzzy search

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    text_query: Annotated[
        str,
        Field(..., description="The search query text for full-text and fuzzy matching"),
        Query(),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Agent id (agent_…) or speech engine external id (seng_), resolved to "
                "the same underlying resource."
            ),
        ),
        Query(),
    ]
    visited_agent_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Filter conversations where any of these agents participated. Can not "
                "exceed 50 values."
            ),
        ),
        Query(),
    ]
    visited_agent_branch_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Filter conversations where any of these agent branches participated. "
                "Can not exceed 50 values."
            ),
        ),
        Query(),
    ]
    triggered_procedure_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Filter conversations where any of these procedures were triggered. Can"
                " not exceed 50 values."
            ),
        ),
        Query(),
    ]
    call_successful: Annotated[
        Optional[EvaluationResultFilter],
        Field(None, description="The result of the success evaluation"),
        Query(),
    ]
    call_start_before_unix: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Unix timestamp (in seconds) to filter conversations up to this start date."
            ),
        ),
        Query(),
    ]
    call_start_after_unix: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Unix timestamp (in seconds) to filter conversations after to this start date."
            ),
        ),
        Query(),
    ]
    call_duration_min_secs: Annotated[
        Optional[int],
        Field(None, description="Minimum call duration in seconds."),
        Query(),
    ]
    call_duration_max_secs: Annotated[
        Optional[int],
        Field(None, description="Maximum call duration in seconds."),
        Query(),
    ]
    rating_max: Annotated[
        Optional[int],
        Field(None, ge=1, le=5, description="Maximum overall rating (1-5)."),
        Query(),
    ]
    rating_min: Annotated[
        Optional[int],
        Field(None, ge=1, le=5, description="Minimum overall rating (1-5)."),
        Query(),
    ]
    has_feedback_comment: Annotated[
        Optional[bool],
        Field(None, description="Filter conversations with user feedback comments."),
        Query(),
    ]
    user_id: Annotated[
        Optional[str],
        Field(None, description="Filter conversations by the user ID who initiated them."),
        Query(),
    ]
    evaluation_params: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Evaluation filters. Repeat param. Format: criteria_id:result where "
                "result is one of success|failure|unknown. Example: "
                "eval=value_framing:success"
            ),
        ),
        Query(),
    ]
    data_collection_params: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Data collection filters. Repeat param. Format: id:op:value where op is"
                " one of eq|neq|gt|gte|lt|lte|in. For in, pipe-delimit values. An empty"
                " value matches conversations where the field was not collected "
                "(id:eq:), and neq with an empty value matches where it was (id:neq:). "
                "eq is exact equality. gt|gte|lt|lte require a numeric value."
            ),
        ),
        Query(),
    ]
    dynamic_variable_params: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Dynamic variable filters. Repeat param. Format: name:op:value where op"
                " is one of eq|neq|gt|gte|lt|lte|in. For in, pipe-delimit values. An "
                "empty value matches conversations where the variable was not set "
                "(name:eq:), and neq with an empty value matches where it was "
                "(name:neq:). eq is exact equality. gt|gte|lt|lte require a numeric "
                "value. Names containing ':' cannot be expressed."
            ),
        ),
        Query(),
    ]
    tool_names: Annotated[
        Optional[List[str]],
        Field(None, description="Filter conversations by tool names used during the call."),
        Query(),
    ]
    tool_names_successful: Annotated[
        Optional[List[str]],
        Field(None, description="Filter conversations by tool names that had successful calls."),
        Query(),
    ]
    tool_names_errored: Annotated[
        Optional[List[str]],
        Field(None, description="Filter conversations by tool names that had errored calls."),
        Query(),
    ]
    include_invalid_tool_calls: Annotated[
        Optional[bool],
        Field(None, description="Also match tool calls that never ran."),
        Query(),
        ServerDefault(False),
    ]
    main_languages: Annotated[
        Optional[List[str]],
        Field(None, description="Filter conversations by detected main language (language code)."),
        Query(),
    ]
    exclude_statuses: Annotated[
        Optional[
            List[V1ConvaiConversationsMessagesTextSearchGetParametersExcludeStatusesSchemaItems]
        ],
        Field(
            None,
            description=(
                "Exclude conversations with the given statuses. Useful for hiding "
                "in-progress / processing conversations from list views."
            ),
        ),
        Query(),
    ]
    termination_reasons: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Filter conversations by their stored termination_reason "
                "(metadata.termination_reason). Repeat param to match any of several."
            ),
        ),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=50, description="Number of results per page. Max 50."),
        Query(),
        ServerDefault(20),
    ]
    summary_mode: Annotated[
        Optional[V1ConvaiConversationsMessagesTextSearchGetParametersSummaryMode],
        Field(None, description="Whether to include transcript summaries in the response."),
        Query(),
        ServerDefault("exclude"),
    ]
    conversation_initiation_source: Annotated[
        Optional[ConversationInitiationSource],
        Field(None),
        Query(),
        Undocumented(
            "Only conversations that began through this channel: an SDK, the "
            "widget, a telephony or messaging integration, or a helpdesk "
            "integration."
        ),
    ]
    text_only: Annotated[
        Optional[bool],
        Field(None),
        Query(),
        Undocumented(
            "Filters on whether the conversation was text-only: the mode where, in "
            "ElevenLabs' words, \"audio will not be processed and only text will be "
            'used".'
        ),
    ]
    conversation_product_type: Annotated[
        Optional[ConversationProduct],
        Field(None, description="Restrict results to a single conversation product surface."),
        Query(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="Filter conversations by branch ID."),
        Query(),
    ]
    version_id: Annotated[
        Optional[str],
        Field(None, description="Filter conversations by version ID."),
        Query(),
    ]
    topic_ids: Annotated[
        Optional[List[str]],
        Field(
            None, description="Filter conversations by topic IDs assigned during topic discovery."
        ),
        Query(),
    ]
    sort_by: Annotated[
        Optional[MessageSearchSortBy],
        Field(
            None,
            description=(
                "Sort order for search results. 'search_score' sorts by search score, "
                "'created_at' sorts by conversation start time."
            ),
        ),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class MessagesSearchRequest(PackModel):
    """Smart Search Conversation Messages

    Search conversation transcripts by semantic similarity to surface relevant messages
    based on meaning and intent, rather than exact keyword matches

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    text_query: Annotated[
        str,
        Field(..., description="The search query text for semantic similarity matching"),
        Query(),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Agent id (agent_…) or speech engine external id (seng_), resolved to "
                "the same underlying resource."
            ),
        ),
        Query(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="Filter conversations by branch ID."),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=50, description="Number of results per page. Max 50."),
        Query(),
        ServerDefault(20),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
