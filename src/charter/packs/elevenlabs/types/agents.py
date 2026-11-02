# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs agents operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Dict, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    AdhocAgentConfigOverrideForTestRequestModel,
    AgentPlatformSettingsRequestModel,
    AgentSortBy,
    AgentWorkflowRequestModel,
    ConversationalConfigAPIModelInput,
    ProcedureVersionRef,
    SingleTestRunRequestModel,
    SortDirection,
)
from charter.types import Body, Gloss, Mode, Path, Query
from charter.types.model import PackModel

__all__ = [
    "AgentsCreateRequest",
    "AgentsGetRequest",
    "AgentsUpdateRequest",
    "AgentsDeleteRequest",
    "AgentsListRequest",
    "AgentsDuplicateRequest",
    "AgentsRunTestsRequest",
]


class AgentsCreateRequest(PackModel):
    """Create agent

    Create an agent from a config object

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    enable_versioning: Annotated[
        Optional[bool],
        Field(None, description="Deprecated: all agents are versioned. This parameter is ignored."),
        Mode("disabled"),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    conversation_config: Annotated[
        ConversationalConfigAPIModelInput,
        Field(..., description="Conversation configuration for an agent"),
        Body(),
    ]
    platform_settings: Annotated[
        Optional[AgentPlatformSettingsRequestModel],
        Field(
            None,
            description=(
                "Platform settings for the agent are all settings that aren't related "
                "to the conversation orchestration and content."
            ),
        ),
        Body(),
    ]
    workflow: Annotated[
        Optional[AgentWorkflowRequestModel],
        Field(
            None,
            description=(
                "Workflow for the agent. This is used to define the flow of the "
                "conversation and how the agent interacts with tools."
            ),
        ),
        Body(),
    ]
    name: Annotated[
        Optional[str],
        Field(None, description="A name to make the agent easier to find"),
        Body(),
    ]
    tags: Annotated[
        Optional[List[str]],
        Field(None, description="Tags to help classify and filter the agent"),
        Body(),
    ]


class AgentsGetRequest(PackModel):
    """Get agent

    Retrieve config for an agent

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    version_id: Annotated[
        Optional[str],
        Field(None, description="The ID of the agent version to use"),
        Query(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="The ID of the branch to use"),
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


class AgentsUpdateRequest(PackModel):
    """Update agent

    Patches an Agent settings

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    enable_versioning_if_not_enabled: Annotated[
        Optional[bool],
        Field(None, description="Deprecated: all agents are versioned. This parameter is ignored."),
        Mode("disabled"),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="The ID of the branch to use"),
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
    conversation_config: Annotated[
        Optional[ConversationalConfigAPIModelInput],
        Field(None, description="Conversation configuration for an agent"),
        Body(),
    ]
    platform_settings: Annotated[
        Optional[AgentPlatformSettingsRequestModel],
        Field(
            None,
            description=(
                "Platform settings for the agent are all settings that aren't related "
                "to the conversation orchestration and content."
            ),
        ),
        Body(),
    ]
    workflow: Annotated[
        Optional[AgentWorkflowRequestModel],
        Field(
            None,
            description=(
                "Workflow for the agent. This is used to define the flow of the "
                "conversation and how the agent interacts with tools."
            ),
        ),
        Body(),
    ]
    name: Annotated[
        Optional[str],
        Field(None, description="A name to make the agent easier to find"),
        Body(),
    ]
    tags: Annotated[
        Optional[List[str]],
        Field(None, description="Tags to help classify and filter the agent"),
        Body(),
    ]
    version_description: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Description for this version when publishing changes (only applicable "
                "for versioned agents)"
            ),
        ),
        Body(),
    ]
    procedures: Annotated[
        Optional[Dict[str, ProcedureVersionRef]],
        Field(
            None,
            description=(
                "Procedure versions to publish, keyed by procedure_id. When provided, "
                "this map replaces the procedures from the current draft or branch tip."
                " When omitted or null, unpublished procedure edits are used if "
                "present; otherwise, the branch tip's procedures are retained. Pass an "
                "empty object to remove all procedures."
            ),
        ),
        Body(),
    ]


class AgentsDeleteRequest(PackModel):
    """Delete agent

    Delete an agent

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    force: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set to true, the agent is deleted even if other agents use it as a "
                "subagent, and it is removed from those agents and their branches."
            ),
        ),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]


class AgentsListRequest(PackModel):
    """List Agents

    Returns a list of your agents and their metadata.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many Agents to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(None, description="Search by agents name."),
        Query(),
    ]
    archived: Annotated[
        Optional[bool],
        Field(None, description="Filter agents by archived status"),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]
    show_only_owned_agents: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set to true, the endpoint will omit any agents that were shared "
                "with you by someone else and include only the ones you own. "
                "Deprecated: use created_by_user_id instead."
            ),
        ),
        Mode("disabled"),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]
    created_by_user_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Filter agents by creator user ID. When set, only agents created by "
                "this user are returned. Takes precedence over show_only_owned_agents. "
                "Use '@me' to refer to the authenticated user."
            ),
        ),
        Query(),
    ]
    tags: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Filter agents by tag. Repeat the parameter to match any of several tags."
            ),
        ),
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


class AgentsDuplicateRequest(PackModel):
    """Duplicate Agent

    Create a new agent by duplicating an existing one. The new agent gets a copy of every
    unarchived branch of the source agent, each with the same name and description and
    starting from the latest version on that branch. The live traffic split is copied onto
    the new branches, with any share held by a branch that was not copied moved to main.
    Version history, drafts, archived branches, past traffic splits and experiments are not
    copied.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    name: Annotated[
        Optional[str],
        Field(None, description="A name to make the agent easier to find"),
        Body(envelop=True),
    ]


class AgentsRunTestsRequest(PackModel):
    """Run Tests On The Agent

    Run selected tests on the agent with provided configuration. If the agent configuration
    is provided, it will be used to override default agent configuration.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    name: Annotated[
        Optional[str],
        Field(
            None, min_length=1, max_length=256, description="Optional name for the test invocation."
        ),
        Body(),
    ]
    tests: Annotated[
        List[SingleTestRunRequestModel],
        Field(..., description="List of tests to run on the agent"),
        Body(),
    ]
    agent_config_override: Annotated[
        Optional[AdhocAgentConfigOverrideForTestRequestModel],
        Field(
            None,
            description=(
                "Configuration overrides to use for testing. If not provided, the "
                "agent's default configuration will be used."
            ),
        ),
        Body(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ID of the branch to run the tests on. If not provided, the tests will "
                "be run on the agent's main branch."
            ),
        ),
        Body(),
    ]
    repeat_count: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=50,
            description=(
                "Number of times to run each test. When greater than 1, results are "
                "grouped and summarized."
            ),
        ),
        Body(),
        Gloss("Defaults to `1` when omitted."),
    ]
