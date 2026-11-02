# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs tool approvals operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Any, Dict, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import MCPToolApprovalPolicy
from charter.types import Body, Gloss, Path
from charter.types.model import PackModel

__all__ = [
    "ToolApprovalsCreateRequest",
    "ToolApprovalsDeleteRequest",
]


class ToolApprovalsCreateRequest(PackModel):
    """Create Mcp Server Tool Approval

    Add approval for a specific MCP tool when using per-tool approval mode.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    mcp_server_id: Annotated[
        str,
        Field(..., description="ID of the MCP Server."),
        Path(),
    ]
    tool_name: Annotated[
        str,
        Field(..., description="The name of the MCP tool"),
        Body(),
    ]
    tool_description: Annotated[
        str,
        Field(..., description="The description of the MCP tool"),
        Body(),
    ]
    input_schema: Annotated[
        Optional[Dict[str, Any]],
        Field(
            None,
            description=(
                "The input schema of the MCP tool (the schema defined on the MCP server"
                " before ElevenLabs does any extra processing)"
            ),
        ),
        Body(),
    ]
    approval_policy: Annotated[
        Optional[MCPToolApprovalPolicy],
        Field(None, description="The tool-level approval policy"),
        Body(),
        Gloss("Defaults to `requires_approval` when omitted."),
    ]


class ToolApprovalsDeleteRequest(PackModel):
    """Delete Mcp Server Tool Approval

    Remove approval for a specific MCP tool when using per-tool approval mode.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    mcp_server_id: Annotated[
        str,
        Field(..., description="ID of the MCP Server."),
        Path(),
    ]
    tool_name: Annotated[
        str,
        Field(..., description="Name of the MCP tool to remove approval for."),
        Path(),
    ]
