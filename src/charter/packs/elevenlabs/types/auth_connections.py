# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs auth connections operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    WorkspaceAuthConnectionsCreateRequest,
    WorkspaceAuthConnectionsUpdateRequest,
)
from charter.types import Body, Path, Undocumented
from charter.types.model import PackModel

__all__ = [
    "AuthConnectionsListRequest",
    "AuthConnectionsCreateRequest",
    "AuthConnectionsDeleteRequest",
    "AuthConnectionsUpdateRequest",
]


class AuthConnectionsListRequest(PackModel):
    """Get Workspace Auth Connections

    Get all auth connections for the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class AuthConnectionsCreateRequest(PackModel):
    """Create Workspace Auth Connection

    Create a new OAuth2 auth connection for the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    body: Annotated[
        Optional[WorkspaceAuthConnectionsCreateRequest],
        Field(None, description="Auth connection to create"),
        Body(),
    ]


class AuthConnectionsDeleteRequest(PackModel):
    """Delete Workspace Auth Connection

    Delete an auth connection

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    auth_connection_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The auth connection's ID, as `auth_connections_list` or "
            "`auth_connections_create` returns it."
        ),
    ]


class AuthConnectionsUpdateRequest(PackModel):
    """Update Workspace Auth Connection

    Update an auth connection

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    auth_connection_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The auth connection's ID, as `auth_connections_list` or "
            "`auth_connections_create` returns it."
        ),
    ]
    body: Annotated[
        Optional[WorkspaceAuthConnectionsUpdateRequest],
        Field(None, description="Updated auth connection fields"),
        Body(),
    ]
