# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs branches operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Any, Dict, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    AgentWorkflowRequestModel,
    BranchProtectionStatus,
)
from charter.types import Body, Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "BranchesListRequest",
    "BranchesCreateRequest",
    "BranchesGetRequest",
    "BranchesUpdateRequest",
    "BranchesPreviewMergeRequest",
    "BranchesMergeRequest",
    "BranchesPreviewRebaseRequest",
    "BranchesRebaseRequest",
]


class BranchesListRequest(PackModel):
    """List Agent Branches

    Returns a list of branches an agent has

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    include_archived: Annotated[
        Optional[bool],
        Field(None, description="Whether archived branches should be included"),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]
    limit: Annotated[
        Optional[int],
        Field(None, le=100, gt=1, description="How many results at most should be returned"),
        Query(),
        Gloss("Defaults to `100` when omitted."),
    ]
    include_commit_status: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to compute how far each branch has diverged from main "
                "(commits_ahead/commits_behind). This walks the version DAG of every "
                "branch, so it is slow on agents with long histories and is off by "
                "default, leaving those fields null."
            ),
        ),
        Query(),
    ]


class BranchesCreateRequest(PackModel):
    """Create A New Branch

    Create a new branch from a given version of any branch

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    parent_version_id: Annotated[
        str,
        Field(..., description="ID of the version to branch from"),
        Body(),
    ]
    name: Annotated[
        str,
        Field(
            ..., max_length=140, description="Name of the branch. It is unique within the agent."
        ),
        Body(),
    ]
    description: Annotated[
        str,
        Field(..., max_length=4096, description="Description for the branch"),
        Body(),
    ]
    conversation_config: Annotated[
        Optional[Dict[str, Any]],
        Field(None, description="Changes to apply to conversation config"),
        Body(),
    ]
    platform_settings: Annotated[
        Optional[Dict[str, Any]],
        Field(None, description="Changes to apply to platform settings"),
        Body(),
    ]
    workflow: Annotated[
        Optional[AgentWorkflowRequestModel],
        Field(None, description="Updated workflow definition"),
        Body(),
    ]
    include_draft: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, the new branch uses the caller's draft procedure set "
                "instead of the branch tip. Requires parent_version_id to be the branch"
                " tip."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]


class BranchesGetRequest(PackModel):
    """Get Agent Branch

    Get information about a single agent branch

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    branch_id: Annotated[
        str,
        Field(..., description="Unique identifier for the branch."),
        Path(),
    ]


class BranchesUpdateRequest(PackModel):
    """Update Agent Branch

    Update agent branch properties such as name, description, archiving status, protection
    level, and auto-rebase onto main

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    branch_id: Annotated[
        str,
        Field(..., description="Unique identifier for the branch."),
        Path(),
    ]
    name: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=140,
            description="New name for the branch. Must be unique within the agent.",
        ),
        Body(),
    ]
    description: Annotated[
        Optional[str],
        Field(
            None,
            max_length=4096,
            description="New description for the branch. Pass an empty string to clear it.",
        ),
        Body(),
    ]
    is_archived: Annotated[
        Optional[bool],
        Field(None, description="Whether the branch should be archived"),
        Body(),
    ]
    protection_status: Annotated[
        Optional[BranchProtectionStatus],
        Field(None, description="The protection level for the branch"),
        Body(),
    ]
    auto_rebase: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, rebase this branch onto main automatically after each new "
                "main version. Cannot be enabled on the main branch."
            ),
        ),
        Body(),
    ]


class BranchesPreviewMergeRequest(PackModel):
    """Preview Merged Configuration

    Returns the result of merging the source branch into the target branch without
    performing the merge. Useful for showing an accurate diff before confirming.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    source_branch_id: Annotated[
        str,
        Field(..., description="Unique identifier for the source branch to merge from."),
        Path(),
    ]
    target_branch_id: Annotated[
        str,
        Field(..., description="The ID of the target branch to merge into."),
        Query(),
    ]
    force: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, source branch changes always win conflicts regardless of timestamps"
            ),
        ),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]
    include_procedure_generated_workflow_elements: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to include the workflow nodes and edges generated from "
                "structured procedures. When false, the workflow contains only authored"
                " elements."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]


class BranchesMergeRequest(PackModel):
    """Merge A Branch Into A Target Branch

    Merge a branch into a target branch

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    source_branch_id: Annotated[
        str,
        Field(..., description="Unique identifier for the source branch to merge from."),
        Path(),
    ]
    target_branch_id: Annotated[
        str,
        Field(..., description="The ID of the target branch to merge into."),
        Query(),
    ]
    archive_source_branch: Annotated[
        Optional[bool],
        Field(None, description="Whether to archive the source branch after merging"),
        Body(),
        Gloss("Defaults to `true` when omitted."),
    ]
    force: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Force source branch changes onto the target, overriding "
                "timestamp-based conflict resolution"
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]


class BranchesPreviewRebaseRequest(PackModel):
    """Preview Rebased Configuration

    Returns the result of pulling changes from a source branch (defaults to main) into the
    given branch without performing it, preserving the given branch's own changes. Useful
    for showing an accurate diff before confirming.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    branch_id: Annotated[
        str,
        Field(..., description="Unique identifier for the source branch to merge from."),
        Path(),
    ]
    source_branch_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the branch to pull changes from. Defaults to the agent's main branch."
            ),
        ),
        Query(),
    ]
    include_procedure_generated_workflow_elements: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to include the workflow nodes and edges generated from "
                "structured procedures. When false, the workflow contains only authored"
                " elements."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]


class BranchesRebaseRequest(PackModel):
    """Rebase A Branch Onto Main

    Pull changes from a source branch (defaults to main) into this branch as a new version,
    preserving this branch's own changes on conflicts.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    branch_id: Annotated[
        str,
        Field(..., description="Unique identifier for the source branch to merge from."),
        Path(),
    ]
    source_branch_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the branch to pull changes from. Defaults to the agent's main branch."
            ),
        ),
        Query(),
    ]
