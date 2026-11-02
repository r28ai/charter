# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs chapters operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import ChapterContentInputModel
from charter.types import Body, Path
from charter.types.model import PackModel

__all__ = [
    "ChaptersListRequest",
    "ChaptersCreateRequest",
    "ChaptersGetRequest",
    "ChaptersUpdateRequest",
    "ChaptersDeleteRequest",
    "ChaptersConvertRequest",
]


class ChaptersListRequest(PackModel):
    """List Chapters

    Returns a list of a Studio project's chapters.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="The ID of the Studio project."),
        Path(),
    ]


class ChaptersCreateRequest(PackModel):
    """Create Chapter

    Creates a new chapter either as blank or from a URL.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="The ID of the Studio project."),
        Path(),
    ]
    name: Annotated[
        str,
        Field(..., description="The name of the chapter, used for identification only."),
        Body(),
    ]
    from_url: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An optional URL from which we will extract content to initialize the "
                "Studio project. If this is set, 'from_url' and 'from_content' must be "
                "null. If neither 'from_url', 'from_document', 'from_content' are "
                "provided we will initialize the Studio project as blank."
            ),
        ),
        Body(),
    ]


class ChaptersGetRequest(PackModel):
    """Get Chapter

    Returns information about a specific chapter.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the project to be used. You can use the [List "
                "projects](https://elevenlabs.io/docs/api-reference/studio/get-projects) endpoint to list "
                "all the available projects."
            ),
        ),
        Path(),
    ]
    chapter_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the chapter to be used. You can use the [List project "
                "chapters](https://elevenlabs.io/docs/api-reference/studio/get-chapters) endpoint to list "
                "all the available chapters."
            ),
        ),
        Path(),
    ]


class ChaptersUpdateRequest(PackModel):
    """Update Chapter

    Updates a chapter.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the project to be used. You can use the [List "
                "projects](https://elevenlabs.io/docs/api-reference/studio/get-projects) endpoint to list "
                "all the available projects."
            ),
        ),
        Path(),
    ]
    chapter_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the chapter to be used. You can use the [List project "
                "chapters](https://elevenlabs.io/docs/api-reference/studio/get-chapters) endpoint to list "
                "all the available chapters."
            ),
        ),
        Path(),
    ]
    name: Annotated[
        Optional[str],
        Field(None, description="The name of the chapter, used for identification only."),
        Body(),
    ]
    content: Annotated[
        Optional[ChapterContentInputModel],
        Field(None, description="The chapter content to use."),
        Body(),
    ]


class ChaptersDeleteRequest(PackModel):
    """Delete Chapter

    Deletes a chapter.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the project to be used. You can use the [List "
                "projects](https://elevenlabs.io/docs/api-reference/studio/get-projects) endpoint to list "
                "all the available projects."
            ),
        ),
        Path(),
    ]
    chapter_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the chapter to be used. You can use the [List project "
                "chapters](https://elevenlabs.io/docs/api-reference/studio/get-chapters) endpoint to list "
                "all the available chapters."
            ),
        ),
        Path(),
    ]


class ChaptersConvertRequest(PackModel):
    """Convert Chapter

    Starts conversion of a specific chapter.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the project to be used. You can use the [List "
                "projects](https://elevenlabs.io/docs/api-reference/studio/get-projects) endpoint to list "
                "all the available projects."
            ),
        ),
        Path(),
    ]
    chapter_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the chapter to be used. You can use the [List project "
                "chapters](https://elevenlabs.io/docs/api-reference/studio/get-chapters) endpoint to list "
                "all the available chapters."
            ),
        ),
        Path(),
    ]
