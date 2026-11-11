# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs secrets operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import SecretDependencyResourceType
from charter.types import Body, Path, Query, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "SecretsListRequest",
    "SecretsCreateRequest",
    "SecretsGetRequest",
    "SecretsUpdateRequest",
    "SecretsDeleteRequest",
    "SecretsGetDependenciesRequest",
]


class SecretsListRequest(PackModel):
    """Get Convai Workspace Secrets

    Get all workspace secrets for the user

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many documents to return at maximum. Can not exceed 100. If not "
                "provided, returns all secrets."
            ),
        ),
        Query(),
    ]
    dependency_limit: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "Maximum number of dependent resources (tools, agents, phone numbers) "
                "to return per secret. Can not exceed 100."
            ),
        ),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(
            None,
            description="If specified, returns only secrets whose names start with this string.",
        ),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class SecretsCreateRequest(PackModel):
    """Create Convai Workspace Secret

    Create a new secret for the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("A name to identify the secret by."),
    ]
    value: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The secret value to store."),
    ]


class SecretsGetRequest(PackModel):
    """Get Convai Workspace Secret

    Get a workspace secret by ID

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    secret_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The secret's ID, as `secrets_list` or `secrets_create` returns it."),
    ]


class SecretsUpdateRequest(PackModel):
    """Update Convai Workspace Secret

    Update an existing secret for the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    secret_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The secret's ID, as `secrets_list` or `secrets_create` returns it."),
    ]
    name: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented("A new name for the secret."),
    ]
    value: Annotated[
        Optional[str],
        Field(None),
        Body(),
        Undocumented("A new value for the secret."),
    ]


class SecretsDeleteRequest(PackModel):
    """Delete Convai Workspace Secret

    Delete a workspace secret if it's not in use

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    secret_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The secret's ID, as `secrets_list` or `secrets_create` returns it."),
    ]


class SecretsGetDependenciesRequest(PackModel):
    """Get Secret Dependencies By Type

    Get paginated list of resources that depend on a specific secret, filtered by resource
    type.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    secret_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The secret's ID, as `secrets_list` or `secrets_create` returns it."),
    ]
    resource_type: Annotated[
        SecretDependencyResourceType,
        Field(...),
        Path(),
        Undocumented("Which kind of resource using the secret to list."),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=100, description="How many dependency items to return per page."),
        Query(),
        ServerDefault(20),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
