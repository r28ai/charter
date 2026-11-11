# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs single use operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from charter.packs.elevenlabs.types.common import SingleUseTokenType
from charter.types import Path, Undocumented
from charter.types.model import PackModel

__all__ = [
    "SingleUseCreateRequest",
]


class SingleUseCreateRequest(PackModel):
    """Create Single Use Token

    Generate a time limited single-use token with embedded authentication for frontend
    clients.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    token_type: Annotated[
        SingleUseTokenType,
        Field(...),
        Path(),
        Undocumented(
            "What the token opens: a realtime Scribe session, a batch Scribe "
            "request, or a text-to-speech WebSocket."
        ),
    ]
