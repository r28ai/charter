# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs tool configs operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Dict, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    DynamicVariableAssignment,
    McpToolConfigOverrideCreateRequestModelInputOverrides,
    McpToolConfigOverrideCreateRequestModelToolCallSound,
    McpToolConfigOverrideUpdateRequestModelInputOverrides,
    McpToolConfigOverrideUpdateRequestModelToolCallSound,
    PreToolSpeechMode,
    ToolCallSoundBehavior,
    ToolExecutionMode,
    ToolInterruptionMode,
    ToolResponseMockConfigInput,
)
from charter.types import Body, Mode, Path, Query
from charter.types.model import PackModel

__all__ = [
    "ToolConfigsCreateRequest",
    "ToolConfigsGetRequest",
    "ToolConfigsUpdateRequest",
    "ToolConfigsDeleteRequest",
]


class ToolConfigsCreateRequest(PackModel):
    """Create Mcp Tool Configuration Override

    Create configuration overrides for a specific MCP tool.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    mcp_server_id: Annotated[
        str,
        Field(..., description="ID of the MCP Server."),
        Path(),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Environment whose values are used when the MCP server URL, headers, or"
                " auth connection reference environment variables. Mirrors the "
                "environment a conversation would run in; defaults to production."
            ),
        ),
        Query(),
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
        Optional[McpToolConfigOverrideCreateRequestModelToolCallSound],
        Field(
            None,
            description=(
                "Overrides the server's tool_call_sound setting for this tool. A sound "
                "name plays that sound; 'off' overrides to no sound (silence); null "
                "means do not override (inherit the server default)."
            ),
        ),
        Body(),
    ]
    tool_call_sound_behavior: Annotated[
        Optional[ToolCallSoundBehavior],
        Field(
            None,
            description=(
                "If set, overrides the server's tool_call_sound_behavior setting for this tool"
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
            description="If set, overrides the server's response timeout for this MCP tool.",
        ),
        Body(),
    ]
    assignments: Annotated[
        Optional[List[DynamicVariableAssignment]],
        Field(None, description="Dynamic variable assignments for this MCP tool"),
        Body(),
    ]
    input_overrides: Annotated[
        Optional[Dict[str, McpToolConfigOverrideCreateRequestModelInputOverrides]],
        Field(None, description="Mapping of json path to input override configuration"),
        Body(),
    ]
    response_mocks: Annotated[
        Optional[List[ToolResponseMockConfigInput]],
        Field(
            None,
            description=(
                "Mock responses with optional parameter conditions. Evaluated "
                "top-to-bottom; first match wins."
            ),
        ),
        Body(),
    ]
    tool_name: Annotated[
        str,
        Field(..., description="The name of the MCP tool"),
        Body(),
    ]


class ToolConfigsGetRequest(PackModel):
    """Get Mcp Tool Configuration Override

    Retrieve configuration overrides for a specific MCP tool.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    mcp_server_id: Annotated[
        str,
        Field(..., description="ID of the MCP Server."),
        Path(),
    ]
    tool_name: Annotated[
        str,
        Field(..., description="Name of the MCP tool to retrieve config overrides for."),
        Path(),
    ]


class ToolConfigsUpdateRequest(PackModel):
    """Update Mcp Tool Configuration Override

    Update configuration overrides for a specific MCP tool.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    mcp_server_id: Annotated[
        str,
        Field(..., description="ID of the MCP Server."),
        Path(),
    ]
    tool_name: Annotated[
        str,
        Field(..., description="Name of the MCP tool to update config overrides for."),
        Path(),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Environment whose values are used when the MCP server URL, headers, or"
                " auth connection reference environment variables. Mirrors the "
                "environment a conversation would run in; defaults to production."
            ),
        ),
        Query(),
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
        Optional[McpToolConfigOverrideUpdateRequestModelToolCallSound],
        Field(
            None,
            description=(
                "Overrides the server's tool_call_sound setting for this tool. A sound "
                "name plays that sound; 'off' overrides to no sound (silence); null "
                "means do not override (inherit the server default)."
            ),
        ),
        Body(),
    ]
    tool_call_sound_behavior: Annotated[
        Optional[ToolCallSoundBehavior],
        Field(
            None,
            description=(
                "If set, overrides the server's tool_call_sound_behavior setting for this tool"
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
            description="If set, overrides the server's response timeout for this MCP tool.",
        ),
        Body(),
    ]
    assignments: Annotated[
        Optional[List[DynamicVariableAssignment]],
        Field(None, description="Dynamic variable assignments for this MCP tool"),
        Body(),
    ]
    input_overrides: Annotated[
        Optional[Dict[str, McpToolConfigOverrideUpdateRequestModelInputOverrides]],
        Field(None, description="Mapping of json path to input override configuration"),
        Body(),
    ]
    response_mocks: Annotated[
        Optional[List[ToolResponseMockConfigInput]],
        Field(
            None,
            description=(
                "Mock responses with optional parameter conditions. Evaluated "
                "top-to-bottom; first match wins."
            ),
        ),
        Body(),
    ]


class ToolConfigsDeleteRequest(PackModel):
    """Delete Mcp Tool Configuration Override

    Remove configuration overrides for a specific MCP tool.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    mcp_server_id: Annotated[
        str,
        Field(..., description="ID of the MCP Server."),
        Path(),
    ]
    tool_name: Annotated[
        str,
        Field(..., description="Name of the MCP tool to remove config overrides for."),
        Path(),
    ]
