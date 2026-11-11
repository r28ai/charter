# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs triage tickets operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    AgentConversationTicketIssueType,
    AgentConversationTicketPriority,
    AgentConversationTicketSortBy,
    AgentConversationTicketSource,
    AgentConversationTicketStatus,
    TurnCommentRequestModel,
)
from charter.types import Body, Path, Query, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "TriageTicketsListForWorkspaceRequest",
    "TriageTicketsCreateRequest",
    "TriageTicketsListRequest",
    "TriageTicketsCreateManualRequest",
    "TriageTicketsListAssignableUsersRequest",
    "TriageTicketsGetRequest",
    "TriageTicketsUpdateRequest",
    "TriageTicketsDeleteRequest",
    "TriageTicketsAddCommentRequest",
    "TriageTicketsAddTurnCommentRequest",
    "TriageTicketsMergeRequest",
]


class TriageTicketsListForWorkspaceRequest(PackModel):
    """List Workspace Conversation Tickets

    List conversation triage tickets across every agent in the workspace, ordered by most
    recently created first. Use this to build a workspace-wide view (for example, tickets
    assigned to the caller). Supports the same filters, sorting and search as the per-agent
    endpoint. Tickets for agents the caller cannot access are omitted.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description="How many agent conversation tickets to return. Can not exceed 100.",
        ),
        Query(),
        ServerDefault(100),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(None, description="Only tickets for this agent."),
        Query(),
    ]
    status: Annotated[
        Optional[AgentConversationTicketStatus],
        Field(None, description="Filter tickets by status."),
        Query(),
    ]
    sources: Annotated[
        Optional[List[AgentConversationTicketSource]],
        Field(
            None,
            description=(
                "Filter tickets by how they were raised (qa, agent, manual). Repeat the"
                " parameter to filter by multiple sources."
            ),
        ),
        Query(),
    ]
    priorities: Annotated[
        Optional[List[AgentConversationTicketPriority]],
        Field(
            None,
            description=(
                "Filter tickets by priority. Repeat the parameter to filter by multiple priorities."
            ),
        ),
        Query(),
    ]
    sort_by: Annotated[
        Optional[AgentConversationTicketSortBy],
        Field(
            None,
            description=(
                "Order by most recently created, or by priority (most urgent first, "
                "then most recently created)."
            ),
        ),
        Query(),
    ]
    owner_user_id: Annotated[
        Optional[str],
        Field(None, description="Filter tickets by creator. Use 'agent' for agent-raised tickets."),
        Query(),
    ]
    assignee_user_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Filter tickets by assignee. Use 'unassigned' for tickets with no assignee."
            ),
        ),
        Query(),
    ]
    issue_type: Annotated[
        Optional[AgentConversationTicketIssueType],
        Field(None, description="Filter clusters by issue type."),
        Query(),
    ]
    label: Annotated[
        Optional[str],
        Field(None, description="Filter tickets by an exact label."),
        Query(),
    ]
    merged_into_ticket_id: Annotated[
        Optional[str],
        Field(None, description="Filter tickets merged into this ticket."),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(
            None,
            max_length=200,
            description=(
                "Case-insensitive free-text search across the ticket's title, "
                "description, comments, and turn comments."
            ),
        ),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class TriageTicketsCreateRequest(PackModel):
    """Create Agent Conversation Ticket

    Raise a ticket about an agent's performance on a conversation, for triage with
    Architect. Provide an overall comment and/or turn-level comments describing what went
    wrong.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(..., description="Conversation this ticket is about."),
        Body(),
    ]
    title: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=120,
            description=(
                "One-line headline shown in the triage list. Defaults to one derived "
                "from the comments, falling back to the conversation's summary title. "
                "Ignored when the comment is added to the conversation's open ticket."
            ),
        ),
        Body(),
    ]
    qa_comment: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=10000,
            description=(
                "The issue this ticket is about, covering the whole conversation rather"
                " than a single turn."
            ),
        ),
        Body(),
    ]
    turn_comments: Annotated[
        Optional[List[TurnCommentRequestModel]],
        Field(None, description="Optional turn-level comments on what went wrong."),
        Body(),
    ]
    priority: Annotated[
        Optional[AgentConversationTicketPriority],
        Field(
            None,
            description=(
                "How urgently the ticket needs attention. If the conversation already "
                "has an open ticket, it is raised to this priority when lower."
            ),
        ),
        Body(),
    ]


class TriageTicketsListRequest(PackModel):
    """List Agent Conversation Tickets

    List an agent's conversation triage tickets, ordered by most recently created first
    unless sorted by priority. These are tickets about the agent's own performance on a
    conversation (for triage with Architect), not tickets an agent opens for end users.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The id of an agent. This is returned on agent creation."),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description="How many agent conversation tickets to return. Can not exceed 100.",
        ),
        Query(),
        ServerDefault(100),
    ]
    conversation_id: Annotated[
        Optional[str],
        Field(None, description="Filter tickets by conversation id."),
        Query(),
    ]
    status: Annotated[
        Optional[AgentConversationTicketStatus],
        Field(None, description="Filter tickets by status."),
        Query(),
    ]
    sources: Annotated[
        Optional[List[AgentConversationTicketSource]],
        Field(
            None,
            description=(
                "Filter tickets by how they were raised (qa, agent, manual). Repeat the"
                " parameter to filter by multiple sources."
            ),
        ),
        Query(),
    ]
    priorities: Annotated[
        Optional[List[AgentConversationTicketPriority]],
        Field(
            None,
            description=(
                "Filter tickets by priority. Repeat the parameter to filter by multiple priorities."
            ),
        ),
        Query(),
    ]
    sort_by: Annotated[
        Optional[AgentConversationTicketSortBy],
        Field(
            None,
            description=(
                "Order by most recently created, or by priority (most urgent first, "
                "then most recently created)."
            ),
        ),
        Query(),
    ]
    owner_user_id: Annotated[
        Optional[str],
        Field(None, description="Filter tickets by creator. Use 'agent' for agent-raised tickets."),
        Query(),
    ]
    assignee_user_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Filter tickets by assignee. Use 'unassigned' for tickets with no assignee."
            ),
        ),
        Query(),
    ]
    issue_type: Annotated[
        Optional[AgentConversationTicketIssueType],
        Field(None, description="Filter clusters by issue type."),
        Query(),
    ]
    label: Annotated[
        Optional[str],
        Field(None, description="Filter tickets by an exact label."),
        Query(),
    ]
    merged_into_ticket_id: Annotated[
        Optional[str],
        Field(None, description="Filter tickets merged into this ticket."),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(
            None,
            max_length=200,
            description=(
                "Case-insensitive free-text search across the ticket's title, "
                "description, comments, and turn comments."
            ),
        ),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class TriageTicketsCreateManualRequest(PackModel):
    """Create Manual Agent Ticket

    Manually raise a follow-up ticket against an agent, not tied to any conversation (for
    example a task like 'add the KB about X'). Without a title, one is derived from the
    comment. Requires viewer access to the agent.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The id of an agent. This is returned on agent creation."),
    ]
    title: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=120,
            description=(
                "One-line headline shown in the triage list. Defaults to one derived "
                "from qa_comment."
            ),
        ),
        Body(),
    ]
    qa_comment: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=10000,
            description="What the ticket is about, e.g. a follow-up task for the agent.",
        ),
        Body(),
    ]
    priority: Annotated[
        Optional[AgentConversationTicketPriority],
        Field(None, description="How urgently the ticket needs attention."),
        Body(),
    ]


class TriageTicketsListAssignableUsersRequest(PackModel):
    """Get Agent Conversation Ticket Assignable Users

    All non-service-account workspace members, each flagged with whether they currently have
    at least viewer access to the agent. Members without access are included (not filtered
    out) so the UI can offer them as an assignee and prompt to grant access first.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The id of an agent. This is returned on agent creation."),
    ]


class TriageTicketsGetRequest(PackModel):
    """Get Agent Conversation Ticket

    Get an agent conversation ticket by ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agentqa_ticket_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The ticket's ID, as `triage_tickets_list` or "
            "`triage_tickets_list_for_workspace` returns it."
        ),
    ]


class TriageTicketsUpdateRequest(PackModel):
    """Update Agent Conversation Ticket

    Update a ticket's title, comment, status, priority, and/or assignee. Requires viewer
    access to the ticket's agent.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agentqa_ticket_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The ticket's ID, as `triage_tickets_list` or "
            "`triage_tickets_list_for_workspace` returns it."
        ),
    ]
    title: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=120,
            description="If provided, updates the ticket title. Omit to leave unchanged.",
        ),
        Body(),
    ]
    qa_comment: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=10000,
            description="If provided, updates the ticket description. Omit to leave unchanged.",
        ),
        Body(),
    ]
    status: Annotated[
        Optional[AgentConversationTicketStatus],
        Field(None, description="If provided, updates the ticket status. Omit to leave unchanged."),
        Body(),
    ]
    assignee_user_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If provided, updates who is responsible for resolving this ticket. "
                "Must be a workspace member with at least viewer access to the agent. "
                "Pass null to unassign. Omit to leave unchanged."
            ),
        ),
        Body(),
    ]
    priority: Annotated[
        Optional[AgentConversationTicketPriority],
        Field(
            None,
            description=(
                "If provided, updates how urgently the ticket needs attention. Pass "
                "null to clear it. Omit to leave unchanged."
            ),
        ),
        Body(),
    ]


class TriageTicketsDeleteRequest(PackModel):
    """Delete Agent Conversation Ticket

    Delete an agent conversation ticket. Restricted to the ticket creator or a workspace
    admin.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agentqa_ticket_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The ticket's ID, as `triage_tickets_list` or "
            "`triage_tickets_list_for_workspace` returns it."
        ),
    ]


class TriageTicketsAddCommentRequest(PackModel):
    """Add Comment To Agent Conversation Ticket

    Append a comment discussing how to resolve the ticket. Requires viewer access to the
    ticket's agent.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agentqa_ticket_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The ticket's ID, as `triage_tickets_list` or "
            "`triage_tickets_list_for_workspace` returns it."
        ),
    ]
    comment: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=10000,
            description="A comment discussing how to resolve the ticket.",
        ),
        Body(envelop=True),
    ]


class TriageTicketsAddTurnCommentRequest(PackModel):
    """Add Turn Comment To Agent Conversation Ticket

    Append a turn-level comment to a ticket. Requires viewer access to the ticket's agent.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agentqa_ticket_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The ticket's ID, as `triage_tickets_list` or "
            "`triage_tickets_list_for_workspace` returns it."
        ),
    ]
    turn_index: Annotated[
        int,
        Field(
            ..., ge=0, description="Zero-based index of the transcript turn this comment refers to."
        ),
        Body(),
    ]
    comment: Annotated[
        str,
        Field(..., min_length=1, max_length=10000, description="What went wrong at this turn."),
        Body(),
    ]


class TriageTicketsMergeRequest(PackModel):
    """Merge Agent Conversation Tickets

    Merge other open tickets of the same agent into this pending, in-progress, or resolved
    one. Their conversations move onto this ticket, its priority is raised to the highest
    among them, and they are kept with status 'merged'. Requires viewer access to the
    ticket's agent.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agentqa_ticket_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The ticket's ID, as `triage_tickets_list` or "
            "`triage_tickets_list_for_workspace` returns it."
        ),
    ]
    source_ticket_ids: Annotated[
        List[str],
        Field(
            ...,
            description=(
                "Open tickets of the same agent to fold into this one. They are kept "
                "with status 'merged', pointing at this ticket."
            ),
        ),
        Body(envelop=True),
    ]
