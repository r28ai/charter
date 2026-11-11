# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs procedures operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import CreateProcedureRequestModel
from charter.types import Body, Path, Query, Undocumented
from charter.types.model import PackModel

__all__ = [
    "ProceduresListRequest",
    "ProceduresCreateRequest",
    "ProceduresCompileRequest",
    "ProceduresGetRequest",
    "ProceduresRemoveRequest",
]


class ProceduresListRequest(PackModel):
    """List Procedures

    List the procedures attached to this agent branch. By default, unpublished drafts take
    precedence over the latest committed version. Pass agent_version_id to list a published
    snapshot instead. has_draft is true when a procedure has unpublished draft changes on
    this branch. Procedure content is not included; use Get Procedure to read a procedure's
    body.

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
    agent_version_id: Annotated[
        Optional[str],
        Field(None, description="The agent version ID to retrieve the procedure for."),
        Query(),
    ]


class ProceduresCreateRequest(PackModel):
    """Create Procedure

    Create a new procedure for the agent on a branch.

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
    body: Annotated[
        Optional[CreateProcedureRequestModel],
        Field(None),
        Body(),
        Undocumented("The procedure: its name, content, type, trigger and folder."),
    ]


class ProceduresCompileRequest(PackModel):
    """Legacy: Compile Procedures

    Legacy. Do not use. Saving an agent draft (`POST /v1/convai/agents/{agent_id}/drafts`)
    and publishing an agent (`PATCH /v1/convai/agents/{agent_id}`) compile structured
    procedures into workflow nodes and edges, save the compiled workflow with the draft or
    version, and return validation errors, so a separate compile call is no longer needed.
    This endpoint remains available for the time being so existing callers do not break, as
    a dry-run that compiles the current procedure drafts into a workflow without persisting
    anything. It will eventually be deprecated.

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


class ProceduresGetRequest(PackModel):
    """Get Procedure

    Retrieve a procedure at a specific version or the current branch HEAD.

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
    version_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The version ID to retrieve. If omitted, returns the version at branch HEAD."
            ),
        ),
        Query(),
    ]
    agent_version_id: Annotated[
        Optional[str],
        Field(None, description="The agent version ID to retrieve the procedure for."),
        Query(),
    ]


class ProceduresRemoveRequest(PackModel):
    """Remove Procedure

    Remove a procedure from the agent's draft working set. Removing a folder cascades to its
    entire subtree, rejected if any procedure outside the subtree hands off into it.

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
