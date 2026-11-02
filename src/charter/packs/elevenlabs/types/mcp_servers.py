# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs mcp servers operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Dict, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    ConvAISecretLocator,
    MCPApprovalPolicy,
    MCPServerConfigInput,
    McpServerConfigUpdateRequestModelAuthConnection,
    McpServerConfigUpdateRequestModelRequestHeaders,
    McpServerConfigUpdateRequestModelRequestMeta,
    PreToolSpeechMode,
    ToolCallSoundBehavior,
    ToolCallSoundType,
    ToolExecutionMode,
    ToolInterruptionMode,
)
from charter.types import Body, Mode, Path
from charter.types.model import PackModel

__all__ = [
    "McpServersCreateRequest",
    "McpServersListRequest",
    "McpServersDeleteRequest",
    "McpServersGetRequest",
    "McpServersUpdateRequest",
]


class McpServersCreateRequest(PackModel):
    """Create Mcp Server

    Create a new MCP server configuration in the workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    config: Annotated[
        MCPServerConfigInput,
        Field(..., description="Configuration details for the MCP Server."),
        Body(envelop=True),
    ]


class McpServersListRequest(PackModel):
    """List Mcp Servers

    Retrieve all MCP server configurations available in the workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class McpServersDeleteRequest(PackModel):
    """Delete Mcp Server

    Delete a specific MCP server configuration from the workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    mcp_server_id: Annotated[
        str,
        Field(..., description="ID of the MCP Server."),
        Path(),
    ]


class McpServersGetRequest(PackModel):
    """Get Mcp Server

    Retrieve a specific MCP server configuration from the workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    mcp_server_id: Annotated[
        str,
        Field(..., description="ID of the MCP Server."),
        Path(),
    ]


class McpServersUpdateRequest(PackModel):
    """Update Mcp Server Configuration

    Update the configuration settings for an MCP server.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    mcp_server_id: Annotated[
        str,
        Field(..., description="ID of the MCP Server."),
        Path(),
    ]
    approval_policy: Annotated[
        Optional[MCPApprovalPolicy],
        Field(None, description="The approval mode to set for the MCP server"),
        Body(),
    ]
    force_pre_tool_speech: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `pre_tool_speech` instead. If set, overrides the "
                "server's force_pre_tool_speech setting for this tool."
            ),
        ),
        Mode("disabled"),
        Body(),
    ]
    pre_tool_speech: Annotated[
        Optional[PreToolSpeechMode],
        Field(
            None,
            description="If set, overrides the server's pre_tool_speech setting for this tool.",
        ),
        Body(),
    ]
    disable_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `interruption_mode` instead. If set, overrides the "
                "server's disable_interruptions setting for this tool."
            ),
        ),
        Mode("disabled"),
        Body(),
    ]
    interruption_mode: Annotated[
        Optional[ToolInterruptionMode],
        Field(
            None,
            description="If set, overrides the server's interruption_mode setting for this tool.",
        ),
        Body(),
    ]
    tool_call_sound: Annotated[
        Optional[ToolCallSoundType],
        Field(
            None,
            description=(
                "Predefined tool call sound type to play during tool execution for all "
                "tools from this MCP server"
            ),
        ),
        Body(),
    ]
    tool_call_sound_behavior: Annotated[
        Optional[ToolCallSoundBehavior],
        Field(
            None,
            description=(
                "Determines when the tool call sound should play for all tools from this MCP server"
            ),
        ),
        Body(),
    ]
    execution_mode: Annotated[
        Optional[ToolExecutionMode],
        Field(
            None, description="If set, overrides the server's execution_mode setting for this tool"
        ),
        Body(),
    ]
    response_timeout_secs: Annotated[
        Optional[int],
        Field(
            None,
            ge=5,
            le=300,
            description="The maximum time in seconds to wait for each MCP tool call to complete.",
        ),
        Body(),
    ]
    request_headers: Annotated[
        Optional[Dict[str, McpServerConfigUpdateRequestModelRequestHeaders]],
        Field(None, description="The headers to include in requests to the MCP server"),
        Body(),
    ]
    request_meta: Annotated[
        Optional[Dict[str, McpServerConfigUpdateRequestModelRequestMeta]],
        Field(
            None,
            description=(
                "Entries sent in the MCP `_meta` field of tools/call requests. Values "
                "may be JSON scalars, or references to a workspace secret, dynamic "
                "variable, or environment variable resolved per call."
            ),
        ),
        Body(),
    ]
    disable_compression: Annotated[
        Optional[bool],
        Field(None, description="Whether to disable HTTP compression for this MCP server"),
        Body(),
    ]
    secret_token: Annotated[
        Optional[ConvAISecretLocator],
        Field(None, description="Optional secret token for authentication with this MCP server"),
        Body(),
    ]
    auth_connection: Annotated[
        Optional[McpServerConfigUpdateRequestModelAuthConnection],
        Field(
            None,
            description="Optional auth connection to use for authentication with this MCP server",
        ),
        Body(),
    ]
