# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs assets operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "AssetsListRequest",
    "AssetsGetRequest",
    "AssetsDeleteRequest",
]


class AssetsListRequest(PackModel):
    """List Assets

    List assets in the workspace, most recently created first.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=100, description="Number of assets to return."),
        Query(),
        Gloss("Defaults to `30` when omitted."),
    ]
    cursor: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Token from a previous response's `next_cursor`. Omit to fetch the first page."
            ),
        ),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(None, description="Optional free-text search filter over asset names."),
        Query(),
    ]


class AssetsGetRequest(PackModel):
    """Get Asset

    Retrieve a single asset by ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    asset_id: Annotated[
        str,
        Field(..., description="ID of the asset."),
        Path(),
    ]


class AssetsDeleteRequest(PackModel):
    """Delete Asset

    Delete an asset by ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    asset_id: Annotated[
        str,
        Field(..., description="ID of the asset."),
        Path(),
    ]
