# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs accents operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Query, WireName
from charter.types.model import PackModel

__all__ = [
    "AccentsGetRequest",
]


class AccentsGetRequest(PackModel):
    """Get Voice Accents

    Gets the list of available accents in the shared voice library.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    language: Annotated[
        Optional[str],
        Field(None, description="If provided, only accents for this language code are returned."),
        Query(),
    ]
    model_id_: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If provided, returns the accents available for this model. Defaults to"
                " the most complete accent list when omitted."
            ),
        ),
        Query(),
        WireName("model_id"),
    ]
