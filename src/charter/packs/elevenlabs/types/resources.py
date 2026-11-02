# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs resources operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyShareWorkspaceResourceV1WorkspaceResourcesResourceIdSharePostRole,
    WorkspaceResourceType,
)
from charter.types import Body, Path, Query
from charter.types.model import PackModel

__all__ = [
    "ResourcesGetRequest",
    "ResourcesShareRequest",
    "ResourcesUnshareRequest",
]


class ResourcesGetRequest(PackModel):
    """Get Resource

    Gets the metadata of a resource by ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    resource_id: Annotated[
        str,
        Field(..., description="The ID of the target resource."),
        Path(),
    ]
    resource_type: Annotated[
        WorkspaceResourceType,
        Field(..., description="Resource type of the target resource."),
        Query(),
    ]


class ResourcesShareRequest(PackModel):
    """Share Workspace Resource

    Grants a role (one of 'admin', 'editor', 'commenter', or 'viewer') on a workspace
    resource to a user, group, or workspace (service account) API key. This overrides any
    existing role the target has on the resource. To target a user or service account, pass
    only the user email; the user must be in your workspace. To target a group, pass only
    the group id. To target a workspace (service account) API key, pass the api key id; the
    resource will be shared with the service account associated with that key. You must have
    admin access to the resource to share it.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    resource_id: Annotated[
        str,
        Field(..., description="The ID of the target resource."),
        Path(),
    ]
    role: Annotated[
        BodyShareWorkspaceResourceV1WorkspaceResourcesResourceIdSharePostRole,
        Field(
            ...,
            description=(
                "Role to grant to the target: one of 'admin', 'editor', 'commenter', or 'viewer'."
            ),
        ),
        Body(),
    ]
    resource_type: Annotated[
        WorkspaceResourceType,
        Field(..., description="Resource type of the target resource."),
        Body(),
    ]
    user_email: Annotated[
        Optional[str],
        Field(None, description="The email of the user or service account."),
        Body(),
    ]
    group_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the target group. Use 'default' to set the resource's "
                "baseline role — every workspace member receives this role unless they "
                "hold a higher one through a direct user grant, group membership, or "
                "workspace (service account) API key."
            ),
        ),
        Body(),
    ]
    workspace_api_key_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the target workspace (service account) API key. This is not "
                "the API key string itself that you pass in the header for "
                "authentication — it is the key's ID, which workspace admins can find "
                "under Developers → Service Accounts."
            ),
        ),
        Body(),
    ]


class ResourcesUnshareRequest(PackModel):
    """Unshare Workspace Resource

    Removes any existing role on a workspace resource from a user, group, or workspace
    (service account) API key. To target a user or service account, pass only the user
    email; the user must be in your workspace. To target a group, pass only the group id. To
    target a workspace (service account) API key, pass the api key id; the resource will be
    unshared from the service account associated with that key. You must have admin access
    to the resource to unshare it. You cannot remove permissions from the user who created
    the resource.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    resource_id: Annotated[
        str,
        Field(..., description="The ID of the target resource."),
        Path(),
    ]
    resource_type: Annotated[
        WorkspaceResourceType,
        Field(..., description="Resource type of the target resource."),
        Body(),
    ]
    user_email: Annotated[
        Optional[str],
        Field(None, description="The email of the user or service account."),
        Body(),
    ]
    group_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the target group. Use 'default' to set the resource's "
                "baseline role — every workspace member receives this role unless they "
                "hold a higher one through a direct user grant, group membership, or "
                "workspace (service account) API key."
            ),
        ),
        Body(),
    ]
    workspace_api_key_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the target workspace (service account) API key. This is not "
                "the API key string itself that you pass in the header for "
                "authentication — it is the key's ID, which workspace admins can find "
                "under Developers → Service Accounts."
            ),
        ),
        Body(),
    ]
