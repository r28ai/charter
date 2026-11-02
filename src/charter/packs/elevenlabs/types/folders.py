# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs folders operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Body, Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "FoldersCreateRequest",
    "FoldersGetRequest",
    "FoldersUpdateRequest",
    "FoldersDeleteRequest",
]


class FoldersCreateRequest(PackModel):
    """Create Agent Test Folder

    Creates a folder for organizing agent tests.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(..., description="The name of the folder to create"),
        Body(),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the parent folder. If not provided, the folder will be "
                "created at the root level."
            ),
        ),
        Body(),
    ]


class FoldersGetRequest(PackModel):
    """Get Agent Test Folder By Id

    Gets an agent test folder by ID, including its folder path.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    folder_id: Annotated[
        str,
        Field(..., description="The folder ID."),
        Path(),
    ]


class FoldersUpdateRequest(PackModel):
    """Update Agent Test Folder

    Updates an agent test folder. Currently only supports updating the folder name.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    folder_id: Annotated[
        str,
        Field(..., description="The folder ID."),
        Path(),
    ]
    name: Annotated[
        Optional[str],
        Field(None, description="The new name for the folder"),
        Body(envelop=True),
    ]


class FoldersDeleteRequest(PackModel):
    """Delete Agent Test Folder

    Deletes an agent test folder by ID. Use force=true to delete a non-empty folder and all
    its contents.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    folder_id: Annotated[
        str,
        Field(..., description="The folder ID."),
        Path(),
    ]
    force: Annotated[
        Optional[bool],
        Field(None, description="Force delete. Required for deleting non-empty folders."),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]
