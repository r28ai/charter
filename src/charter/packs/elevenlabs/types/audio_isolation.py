# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs audio isolation operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "AudioIsolationListRequest",
    "AudioIsolationDeleteRequest",
]


class AudioIsolationListRequest(PackModel):
    """Get Audio Isolation History

    Returns a list of all your audio isolation generations.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=1000,
            description="How many history items to return at maximum. Defaults to 100.",
        ),
        Query(),
    ]
    page: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            description=(
                "Page number for search pagination (1-based). Only used when search is provided."
            ),
        ),
        Query(),
        Gloss("Defaults to `1` when omitted."),
    ]
    search: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Optional search term used for filtering audio isolation history (title/text)."
            ),
        ),
        Query(),
    ]


class AudioIsolationDeleteRequest(PackModel):
    """Delete Audio Isolation History Item

    Deletes a specific audio isolation history item and the associated media files.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    history_item_id: Annotated[
        str,
        Field(..., description="Identifier of the audio isolation history item."),
        Path(),
    ]
