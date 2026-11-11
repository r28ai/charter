# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs realtime operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import CreateClientSecretRequest
from charter.types import Body, Undocumented
from charter.types.model import PackModel

__all__ = [
    "RealtimeCreateClientSecretRequest",
]


class RealtimeCreateClientSecretRequest(PackModel):
    """Create Realtime Client Secret

    Create an ephemeral client secret for authenticating browser-based Realtime API
    sessions.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    body: Annotated[
        Optional[CreateClientSecretRequest],
        Field(None),
        Body(),
        Undocumented("The session the secret opens, and when it expires."),
    ]
