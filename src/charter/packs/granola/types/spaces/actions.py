# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schema for Granola's space endpoint.

Spaces hold folders, and the API only lists them: to find the ``space_id`` that
narrows a note listing to one space and its folders.

API Reference: https://docs.granola.ai/api-reference/list-spaces
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.granola.types.common import CURSOR_DESCRIPTION
from charter.types import Query
from charter.types.model import PackModel

__all__ = ["SpacesListRequest"]


class SpacesListRequest(PackModel):
    """List all accessible spaces with pagination. Folders reference their space via space_id.

    API Reference: https://docs.granola.ai/api-reference/list-spaces
    """

    cursor: Annotated[
        Optional[str],
        Field(None, description=CURSOR_DESCRIPTION),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=30,
            description=(
                "The number of spaces to return. The server returns 10 when this is absent."
            ),
        ),
        Query(),
    ]
