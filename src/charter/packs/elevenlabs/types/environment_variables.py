# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs environment variables operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Dict, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    EnvironmentVariablesCreateRequestModel,
    UpdateEnvironmentVariableRequestValues,
    V1ConvaiEnvironmentVariablesGetParametersTypeSchema,
)
from charter.types import Body, Path, Query, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "EnvironmentVariablesListRequest",
    "EnvironmentVariablesCreateRequest",
    "EnvironmentVariablesGetRequest",
    "EnvironmentVariablesUpdateRequest",
    "EnvironmentVariablesDeleteRequest",
]


class EnvironmentVariablesListRequest(PackModel):
    """List Environment Variables

    List all environment variables for the workspace with optional filtering

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    cursor: Annotated[
        Optional[str],
        Field(None, description="Pagination cursor from previous response"),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=100, description="Number of items to return (1-100)"),
        Query(),
        ServerDefault(100),
    ]
    label: Annotated[
        Optional[str],
        Field(None, description="Filter by exact label match"),
        Query(),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Filter to only return variables that have this environment. When "
                "specified, the values dict in the response will only contain this "
                "environment."
            ),
        ),
        Query(),
    ]
    type: Annotated[
        Optional[V1ConvaiEnvironmentVariablesGetParametersTypeSchema],
        Field(None, description="Filter by variable type"),
        Query(),
    ]


class EnvironmentVariablesCreateRequest(PackModel):
    """Create Environment Variable

    Create a new environment variable for the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    body: Annotated[
        Optional[EnvironmentVariablesCreateRequestModel],
        Field(None),
        Body(),
        Undocumented(
            "The variable, chosen by `type` — `string`, `secret` or "
            "`auth_connection` — with its label and its values."
        ),
    ]


class EnvironmentVariablesGetRequest(PackModel):
    """Get Environment Variable

    Get a specific environment variable by ID

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    env_var_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The environment variable's ID, as `environment_variables_list` or "
            "`environment_variables_create` returns it."
        ),
    ]


class EnvironmentVariablesUpdateRequest(PackModel):
    """Update Environment Variable

    Replace an environment variable's values. Use null to remove its value for an
    environment (except production); delete an environment with DELETE
    /v1/convai/environments/{environment}.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    env_var_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The environment variable's ID, as `environment_variables_list` or "
            "`environment_variables_create` returns it."
        ),
    ]
    values: Annotated[
        Optional[Dict[str, Optional[UpdateEnvironmentVariableRequestValues]]],
        Field(
            None,
            description=(
                "Values to replace. Set to null to remove the value for an environment "
                "(except 'production')."
            ),
        ),
        Body(envelop=True),
    ]


class EnvironmentVariablesDeleteRequest(PackModel):
    """Delete Environment Variable

    Delete an environment variable and its values in all environments. WARNING: Agents are
    not checked. A variable that an agent still uses (custom LLM, webhooks or cloud storage
    export, on any branch or version) is deleted anyway, and that agent's conversations then
    fail. The delete is only rejected while tools, MCP servers or the workspace conversation
    initiation webhook use the variable.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    env_var_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The environment variable's ID, as `environment_variables_list` or "
            "`environment_variables_create` returns it."
        ),
    ]
