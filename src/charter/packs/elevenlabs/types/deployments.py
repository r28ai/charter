# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs deployments operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import AgentDeploymentRequest
from charter.types import Body, Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "DeploymentsCreateRequest",
    "DeploymentsListRequest",
]


class DeploymentsCreateRequest(PackModel):
    """Create Or Update Deployments

    Create a new deployment for an agent

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    deployment_request: Annotated[
        AgentDeploymentRequest,
        Field(..., description="Request to create a new deployment"),
        Body(envelop=True),
    ]


class DeploymentsListRequest(PackModel):
    """List Agent Deployments

    List the traffic split history of an agent, newest first

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        str,
        Field(..., description="The id of an agent. This is returned on agent creation."),
        Path(),
    ]
    page: Annotated[
        Optional[int],
        Field(None, ge=1, description="Page number, starting at 1"),
        Query(),
        Gloss("Defaults to `1` when omitted."),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=100, description="How many results at most should be returned"),
        Query(),
        Gloss("Defaults to `30` when omitted."),
    ]
