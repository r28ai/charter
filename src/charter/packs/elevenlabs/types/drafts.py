# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs drafts operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Any, Dict, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import AgentWorkflowRequestModel, ProcedureType
from charter.types import Body, Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "DraftsGetRequest",
    "DraftsDeleteRequest",
    "DraftsUpdateRequest",
    "DraftsCreateRequest",
    "AgentDraftsDeleteRequest",
]


class DraftsGetRequest(PackModel):
    """Get Procedure Draft

    Get user's draft for a procedure

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="Agent ID to get the procedure draft from"),
        Path(),
    ]
    branch_id: Annotated[
        str,
        Field(..., description="Branch ID to get the procedure draft from"),
        Path(),
    ]
    procedure_id: Annotated[
        str,
        Field(..., description="The procedure ID"),
        Path(),
    ]


class DraftsDeleteRequest(PackModel):
    """Delete Procedure Draft

    Delete user's draft for a procedure, resetting to the committed version

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="Agent ID to get the procedure draft from"),
        Path(),
    ]
    branch_id: Annotated[
        str,
        Field(..., description="Branch ID to get the procedure draft from"),
        Path(),
    ]
    procedure_id: Annotated[
        str,
        Field(..., description="The procedure ID"),
        Path(),
    ]


class DraftsUpdateRequest(PackModel):
    """Update Procedure Draft

    Create or update user's draft for a procedure

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="Agent ID to get the procedure draft from"),
        Path(),
    ]
    branch_id: Annotated[
        str,
        Field(..., description="Branch ID to get the procedure draft from"),
        Path(),
    ]
    procedure_id: Annotated[
        str,
        Field(..., description="The procedure ID"),
        Path(),
    ]
    name: Annotated[
        Optional[str],
        Field(None, max_length=200, description="Procedure name"),
        Body(),
    ]
    content: Annotated[
        Optional[str],
        Field(None, max_length=50000, description="Procedure content"),
        Body(),
    ]
    type: Annotated[
        Optional[ProcedureType],
        Field(None, description="Procedure type"),
        Body(),
        Gloss("Defaults to `free_form` when omitted."),
    ]
    trigger: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "When the agent should use this procedure. Empty string means this is a"
                " sub-procedure that should only start when another procedure "
                "references it. Omit this field (or send null) to keep the stored "
                'trigger, which is empty on create. Send `""` to clear it. '
                "`description` is accepted as an alias."
            ),
        ),
        Body(),
    ]


class DraftsCreateRequest(PackModel):
    """Create Agent Draft

    Create a new draft for an agent

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    branch_id: Annotated[
        str,
        Field(..., description="The ID of the agent branch to use"),
        Query(),
    ]
    conversation_config: Annotated[
        Dict[str, Any],
        Field(..., description="Conversation config for the draft"),
        Body(),
    ]
    platform_settings: Annotated[
        Dict[str, Any],
        Field(..., description="Platform settings for the draft"),
        Body(),
    ]
    workflow: Annotated[
        AgentWorkflowRequestModel,
        Field(..., description="Workflow for the draft"),
        Body(),
    ]
    name: Annotated[
        str,
        Field(..., description="Name for the draft"),
        Body(),
    ]
    tags: Annotated[
        Optional[List[str]],
        Field(None, description="Tags to help classify and filter the agent"),
        Body(),
    ]


class AgentDraftsDeleteRequest(PackModel):
    """Delete Agent Draft

    Delete a draft for an agent

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    branch_id: Annotated[
        str,
        Field(..., description="The ID of the agent branch to use"),
        Query(),
    ]
