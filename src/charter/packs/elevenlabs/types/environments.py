# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs environments operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.types import Body, Path
from charter.types.model import PackModel

__all__ = [
    "EnvironmentsListRequest",
    "EnvironmentsCreateRequest",
    "EnvironmentsDeleteRequest",
]


class EnvironmentsListRequest(PackModel):
    """List Environments

    List the workspace environments, including 'production'.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class EnvironmentsCreateRequest(PackModel):
    """Create Environment

    Create a workspace environment. Variables without a value for it fall back to their
    production value.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(..., description="Unique name of the environment, e.g. 'staging'."),
        Body(envelop=True),
    ]


class EnvironmentsDeleteRequest(PackModel):
    """Delete Environment

    Delete a workspace environment and remove its values from all environment variables.
    'production' cannot be deleted.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    environment: Annotated[
        str,
        Field(..., description="Name of the environment to delete, e.g. 'staging'."),
        Path(),
    ]
