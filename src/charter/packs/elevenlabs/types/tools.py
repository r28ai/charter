# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs tools operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    SortDirection,
    ToolRequestModelToolConfig,
    ToolResponseMockConfigInput,
    ToolSortBy,
    ToolTypeFilter,
)
from charter.types import Body, Gloss, Mode, Path, Query
from charter.types.model import PackModel

__all__ = [
    "ToolsListRequest",
    "ToolsCreateRequest",
    "ToolsGetRequest",
    "ToolsUpdateRequest",
    "ToolsDeleteRequest",
    "ToolsGetDependentAgentsRequest",
    "McpServerToolsListRequest",
]


class ToolsListRequest(PackModel):
    """Get Tools

    Get all available tools in the workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    search: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If specified, the endpoint returns only tools whose names start with this string."
            ),
        ),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many documents to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    show_only_owned_documents: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set to true, the endpoint will return only tools owned by you (and "
                "not shared from somebody else). Deprecated: use created_by_user_id "
                "instead."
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
                "Filter tools by creator user ID. When set, only tools created by this "
                "user are returned. Takes precedence over show_only_owned_documents. "
                "Use '@me' to refer to the authenticated user."
            ),
        ),
        Query(),
    ]
    types: Annotated[
        Optional[List[ToolTypeFilter]],
        Field(
            None, description="If present, the endpoint will return only tools of the given types."
        ),
        Query(),
    ]
    sort_direction: Annotated[
        Optional[SortDirection],
        Field(None, description="The direction to sort the results"),
        Query(),
    ]
    sort_by: Annotated[
        Optional[ToolSortBy],
        Field(None, description="The field to sort the results by"),
        Query(),
    ]
    used_by_agent_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Filter to tools referenced by this agent's main branch: tools attached"
                " to the agent, tools on authored workflow nodes, and tools referenced "
                "by procedures."
            ),
        ),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class ToolsCreateRequest(PackModel):
    """Add Tool

    Add a new tool to the available tools in the workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    tool_config: Annotated[
        ToolRequestModelToolConfig,
        Field(..., description="Configuration for the tool"),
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


class ToolsGetRequest(PackModel):
    """Get Tool

    Get tool that is available in the workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    tool_id: Annotated[
        str,
        Field(..., description="ID of the requested tool."),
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


class ToolsUpdateRequest(PackModel):
    """Update Tool

    Update tool that is available in the workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    tool_id: Annotated[
        str,
        Field(..., description="ID of the requested tool."),
        Path(),
    ]
    tool_config: Annotated[
        Optional[ToolRequestModelToolConfig],
        Field(None, description="Configuration for the tool"),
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


class ToolsDeleteRequest(PackModel):
    """Delete Tool

    Delete tool from the workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    tool_id: Annotated[
        str,
        Field(..., description="ID of the requested tool."),
        Path(),
    ]
    force: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set to true, the tool will be deleted regardless of whether it is "
                "used by any agents and it will be removed from the dependent agents "
                "and branches."
            ),
        ),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]


class ToolsGetDependentAgentsRequest(PackModel):
    """Get Dependent Agents List

    Get a list of agents depending on this tool

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    tool_id: Annotated[
        str,
        Field(..., description="ID of the requested tool."),
        Path(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many documents to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]


class McpServerToolsListRequest(PackModel):
    """List Mcp Server Tools

    Retrieve all tools available for a specific MCP server configuration.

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
