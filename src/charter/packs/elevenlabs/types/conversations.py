# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs conversations operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    ConversationInitiationSource,
    ConversationProduct,
    EvaluationResultFilter,
    GuardrailType,
    SortDirection,
    V1ConvaiConversationsConversationIdGetParametersFormat,
    V1ConvaiConversationsGetParametersExcludeStatusesSchemaItems,
    V1ConvaiConversationsGetParametersSummaryMode,
)
from charter.types import Gloss, Mode, Path, Query
from charter.types.model import PackModel

__all__ = [
    "ConversationsListRequest",
    "ConversationsGetRequest",
    "ConversationsDeleteRequest",
    "ConversationsGetSummaryRequest",
    "ConversationsGetSignedUrlRequest",
    "ConversationsGetWebrtcTokenRequest",
    "ConversationsGetSipMessagesRequest",
    "ConversationsResolveRequest",
]


class ConversationsListRequest(PackModel):
    """List conversations

    Get all conversations of agents that user owns. With option to restrict to a specific
    agent.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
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
    data_collection_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Data collection field IDs to include in each conversation summary. "
                "Repeat param. When omitted, data_collection_results is not returned."
            ),
        ),
        Query(),
    ]
    evaluation_criteria_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Evaluation criteria IDs to include in each conversation summary. "
                "Repeat param. When omitted, evaluation_criteria_results is not "
                "returned."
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
        Gloss("Defaults to `false` when omitted."),
    ]
    main_languages: Annotated[
        Optional[List[str]],
        Field(None, description="Filter conversations by detected main language (language code)."),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many conversations to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    summary_mode: Annotated[
        Optional[V1ConvaiConversationsGetParametersSummaryMode],
        Field(None, description="Whether to include transcript summaries in the response."),
        Query(),
        Gloss("Defaults to `exclude` when omitted."),
    ]
    search: Annotated[
        Optional[str],
        Field(None, description="Full-text or fuzzy search over transcript messages"),
        Mode("disabled"),
        Query(),
    ]
    conversation_initiation_source: Annotated[
        Optional[ConversationInitiationSource],
        Field(None),
        Query(),
        Gloss(
            "Only conversations that began through this channel: an SDK, the widget, a telephony or messaging integration, or a helpdesk integration."
        ),
    ]
    text_only: Annotated[
        Optional[bool],
        Field(None),
        Query(),
        Gloss(
            'Filters on whether the conversation was text-only: the mode where, in ElevenLabs\' words, "audio will not be processed and only text will be used".'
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
    parent_conversation_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Filter conversations by parent conversation ID for subagent conversations."
            ),
        ),
        Query(),
    ]
    topic_ids: Annotated[
        Optional[List[str]],
        Field(
            None, description="Filter conversations by topic IDs assigned during topic discovery."
        ),
        Query(),
    ]
    exclude_statuses: Annotated[
        Optional[List[V1ConvaiConversationsGetParametersExcludeStatusesSchemaItems]],
        Field(
            None,
            description=(
                "Exclude conversations with the given statuses. Useful for hiding "
                "in-progress / processing conversations from list views."
            ),
        ),
        Query(),
    ]
    tag_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Filter conversations by conversation tag IDs assigned via the "
                "conversation-tags endpoints."
            ),
        ),
        Query(),
    ]
    workflow_node_entered_id: Annotated[
        Optional[str],
        Field(None, description="Filter conversations to only those that entered the given node."),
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
    guardrail_types: Annotated[
        Optional[List[GuardrailType]],
        Field(
            None,
            description=(
                "Filter to conversations where a guardrail of any of these types "
                "triggered (metadata.triggered_guardrails.guardrail_type). Repeat param"
                " to match any of several."
            ),
        ),
        Query(),
    ]
    custom_guardrail_names: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Filter to conversations where a custom guardrail with any of these "
                "names triggered (metadata.triggered_guardrails.guardrail_name). Only "
                "custom guardrails carry a name. Repeat param to match any of several."
            ),
        ),
        Query(),
    ]
    sort_direction: Annotated[
        Optional[SortDirection],
        Field(
            None,
            description=(
                "The direction to sort conversations by call start time. Defaults to "
                "descending (newest first)."
            ),
        ),
        Query(),
    ]


class ConversationsGetRequest(PackModel):
    """Get Conversation Details

    Get the details of a particular conversation

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(..., description="The id of the conversation you're taking the action on."),
        Path(),
    ]
    format: Annotated[
        Optional[V1ConvaiConversationsConversationIdGetParametersFormat],
        Field(
            None,
            description=(
                "Response format. Defaults to 'json'. Set to 'opentelemetry' for an "
                "OTLP-compatible trace payload using the same structure as the "
                "post-call webhook."
            ),
        ),
        Query(),
    ]


class ConversationsDeleteRequest(PackModel):
    """Delete Conversation

    Delete a particular conversation

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(..., description="The id of the conversation you're taking the action on."),
        Path(),
    ]


class ConversationsGetSummaryRequest(PackModel):
    """Get Conversation Summary

    Get a lightweight summary of a conversation: its title, the generated transcript
    summary, whether the call was successful, and — only when the conversation is short —
    the plain chat messages. Tool calls, tool results, and contextual updates are omitted so
    the response stays small. Use this instead of the full conversation endpoint when you
    only need the gist (e.g. an agent reading many conversations); use GET
    /v1/convai/conversations/{conversation_id} when you need the full transcript with tool
    calls and contextual updates.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(..., description="The id of the conversation you're taking the action on."),
        Path(),
    ]
    max_messages: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=200,
            description=(
                "Maximum number of chat message turns to include inline. When the "
                "conversation has more than this, the messages are omitted and "
                "messages_omitted is set."
            ),
        ),
        Query(),
        Gloss("Defaults to `40` when omitted."),
    ]


class ConversationsGetSignedUrlRequest(PackModel):
    """Get Signed Url

    Get a signed url to start a conversation with an agent with an agent that requires
    authorization

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "Agent id (agent_…) or speech engine external id (seng_), resolved to "
                "the same underlying resource."
            ),
        ),
        Query(),
    ]
    include_conversation_id: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to include a conversation_id with the response. If included, "
                "the conversation_signature cannot be used again."
            ),
        ),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="The ID of the branch to use"),
        Query(),
    ]
    version_id: Annotated[
        Optional[str],
        Field(None, description="The ID of the version to use"),
        Query(),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The environment to use for resolving environment variables (e.g. "
                "'production', 'staging'). Defaults to 'production'."
            ),
        ),
        Query(),
    ]
    debug_events_request: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to enable debug events. Only available for users with editor "
                "access to the agent."
            ),
        ),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]


class ConversationsGetWebrtcTokenRequest(PackModel):
    """Get a webrtc token to start a conversation with an agent that requires authorization

    Get a WebRTC session token for real-time communication.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "Agent id (agent_…) or speech engine external id (seng_), resolved to "
                "the same underlying resource."
            ),
        ),
        Query(),
    ]
    participant_name: Annotated[
        Optional[str],
        Field(
            None,
            description="Optional custom participant name. If not provided, user ID will be used",
        ),
        Query(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="The ID of the branch to use"),
        Query(),
    ]
    version_id: Annotated[
        Optional[str],
        Field(None, description="The ID of the version to use"),
        Query(),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The environment to use for resolving environment variables (e.g. "
                "'production', 'staging'). Defaults to 'production'."
            ),
        ),
        Query(),
    ]
    debug_events_request: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to enable debug events. Only available for users with editor "
                "access to the agent."
            ),
        ),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]


class ConversationsGetSipMessagesRequest(PackModel):
    """Get Sip Messages For A Conversation

    Get SIP messages associated with a conversation's phone call

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(..., description="The id of the conversation you're taking the action on."),
        Path(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=20),
        Query(),
        Gloss("Defaults to `20` when omitted."),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class ConversationsResolveRequest(PackModel):
    """Resolve Conversation Reference

    Resolve a conversation URL (a Slack message URL or a Zendesk ticket URL) to the
    deterministic conversation ID for the given agent, then confirm the conversation exists.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "Agent id (agent_…) or speech engine external id (seng_), resolved to "
                "the same underlying resource."
            ),
        ),
        Query(),
    ]
    reference: Annotated[
        str,
        Field(..., description="A Slack message URL or a Zendesk ticket URL."),
        Query(),
    ]
