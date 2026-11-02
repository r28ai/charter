# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs merge proposals operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import MergeProposalReviewState, MergeProposalStatus
from charter.types import Body, Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "MergeProposalsListRequest",
    "MergeProposalsCreateRequest",
    "MergeProposalsGetRequest",
    "MergeProposalsUpdateRequest",
    "MergeProposalsSubmitReviewRequest",
    "MergeProposalsAddCommentRequest",
    "MergeProposalsMergeRequest",
]


class MergeProposalsListRequest(PackModel):
    """List Proposals

    List the proposals for an agent, newest first.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    status: Annotated[
        Optional[MergeProposalStatus],
        Field(None, description="Only return proposals with this status."),
        Query(),
    ]
    source_branch_id: Annotated[
        Optional[str],
        Field(None, description="Only return proposals with this source branch."),
        Query(),
    ]
    target_branch_id: Annotated[
        Optional[str],
        Field(None, description="Only return proposals with this target branch."),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(
            None,
            max_length=140,
            description="Case-insensitive substring match over title and description.",
        ),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=100, description="How many results at most should be returned"),
        Query(),
        Gloss("Defaults to `100` when omitted."),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class MergeProposalsCreateRequest(PackModel):
    """Create A Merge Proposal

    Record a request to merge a source branch into a target branch. Anyone with edit access
    can open one; merging it later is gated on write access to the target branch, so this is
    how a change reaches a protected branch the author cannot merge into themselves.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    source_branch_id: Annotated[
        str,
        Field(..., description="Branch whose changes should be merged."),
        Body(),
    ]
    target_branch_id: Annotated[
        str,
        Field(..., description="Branch that should receive the changes."),
        Body(),
    ]
    title: Annotated[
        str,
        Field(..., min_length=1, max_length=140, description="Short title for the merge_proposal."),
        Body(),
    ]
    description: Annotated[
        Optional[str],
        Field(None, max_length=4096, description="Optional longer description for reviewers."),
        Body(),
    ]
    requested_reviewer_user_ids: Annotated[
        Optional[List[str]],
        Field(None, description="User IDs to request a review from."),
        Body(),
    ]
    triage_ticket_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Triage ticket of this agent that the merge_proposal resolves. Merging "
                "it resolves the ticket if still open."
            ),
        ),
        Body(),
    ]


class MergeProposalsGetRequest(PackModel):
    """Get A Merge Proposal

    Get a single merge_proposal.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    merge_proposal_id: Annotated[
        str,
        Field(..., description="Unique identifier for the merge_proposal."),
        Path(),
    ]


class MergeProposalsUpdateRequest(PackModel):
    """Update A Merge Proposal

    Edit an open merge_proposal's title or description, or close it. The author closing it
    is recorded as withdrawn; anyone else as rejected.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    merge_proposal_id: Annotated[
        str,
        Field(..., description="Unique identifier for the merge_proposal."),
        Path(),
    ]
    title: Annotated[
        Optional[str],
        Field(None, min_length=1, max_length=140, description="New title for the merge_proposal."),
        Body(),
    ]
    description: Annotated[
        Optional[str],
        Field(None, max_length=4096, description="New description for the merge_proposal."),
        Body(),
    ]
    requested_reviewer_user_ids: Annotated[
        Optional[List[str]],
        Field(None, description="Replacement list of user IDs to request a review from."),
        Body(),
    ]
    close: Annotated[
        Optional[bool],
        Field(None, description="When true, close the merge_proposal without merging."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]


class MergeProposalsSubmitReviewRequest(PackModel):
    """Review A Merge Proposal

    Approve a merge_proposal or request changes on it. A user's latest review replaces their
    previous one. Non-admins need an approval from another user before the merge is allowed.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    merge_proposal_id: Annotated[
        str,
        Field(..., description="Unique identifier for the merge_proposal."),
        Path(),
    ]
    state: Annotated[
        MergeProposalReviewState,
        Field(..., description="The review verdict."),
        Body(),
    ]
    comment: Annotated[
        Optional[str],
        Field(None, max_length=4096, description="Optional comment to leave with the review."),
        Body(),
    ]


class MergeProposalsAddCommentRequest(PackModel):
    """Comment On A Merge Proposal

    Leave a comment on a merge_proposal without recording a review verdict. Unlike reviews,
    comments accumulate and can still be added once the merge_proposal is merged or closed.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    merge_proposal_id: Annotated[
        str,
        Field(..., description="Unique identifier for the merge_proposal."),
        Path(),
    ]
    body: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=4096,
            description="The comment text. Markdown is supported.",
        ),
        Body(envelop=True),
    ]


class MergeProposalsMergeRequest(PackModel):
    """Merge A Merge Proposal

    Execute the merge. The caller must have write access to the target branch (admins only,
    for a protected branch), so this is where a reviewer approves and merges a request
    opened by someone who could not.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    merge_proposal_id: Annotated[
        str,
        Field(..., description="Unique identifier for the merge_proposal."),
        Path(),
    ]
    archive_source_branch: Annotated[
        Optional[bool],
        Field(None, description="Whether to archive the source branch after merging."),
        Body(),
        Gloss("Defaults to `true` when omitted."),
    ]
    force: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Force source branch changes onto the target, overriding "
                "timestamp-based conflict resolution."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
