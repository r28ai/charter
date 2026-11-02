# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs snapshots operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Body, Gloss, Path
from charter.types.model import PackModel

__all__ = [
    "ProjectSnapshotsListRequest",
    "ProjectSnapshotsStreamRequest",
    "ProjectSnapshotsStreamArchiveRequest",
    "ChapterSnapshotsListRequest",
    "ChapterSnapshotsStreamRequest",
    "ChapterSnapshotsGetRequest",
    "ProjectSnapshotsGetRequest",
]


class ProjectSnapshotsListRequest(PackModel):
    """List Studio Project Snapshots

    Retrieves a list of snapshots for a Studio project.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="The ID of the Studio project."),
        Path(),
    ]


class ProjectSnapshotsStreamRequest(PackModel):
    """Stream Studio Project Audio

    Stream the audio from a Studio project snapshot.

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
    project_snapshot_id: Annotated[
        str,
        Field(..., description="The ID of the Studio project snapshot."),
        Path(),
    ]
    convert_to_mpeg: Annotated[
        Optional[bool],
        Field(None, description="Whether to convert the audio to mpeg format."),
        Body(envelop=True),
        Gloss("Defaults to `false` when omitted."),
    ]


class ProjectSnapshotsStreamArchiveRequest(PackModel):
    """Stream Archive With Studio Project Audio

    Returns a compressed archive of the Studio project's audio.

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
    project_snapshot_id: Annotated[
        str,
        Field(..., description="The ID of the Studio project snapshot."),
        Path(),
    ]


class ChapterSnapshotsListRequest(PackModel):
    """List Chapter Snapshots

    Gets information about all the snapshots of a chapter. Each snapshot can be downloaded
    as audio. Whenever a chapter is converted a snapshot will automatically be created.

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


class ChapterSnapshotsStreamRequest(PackModel):
    """Stream Chapter Audio

    Stream the audio from a chapter snapshot. Use `GET
    /v1/studio/projects/{project_id}/chapters/{chapter_id}/snapshots` to return the
    snapshots of a chapter.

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
    chapter_snapshot_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the chapter snapshot to be used. You can use the [List "
                "project chapter snapshots](https://elevenlabs.io/docs/api-reference/studio/get-snapshots) "
                "endpoint to list all the available snapshots."
            ),
        ),
        Path(),
    ]
    convert_to_mpeg: Annotated[
        Optional[bool],
        Field(None, description="Whether to convert the audio to mpeg format."),
        Body(envelop=True),
        Gloss("Defaults to `false` when omitted."),
    ]


class ChapterSnapshotsGetRequest(PackModel):
    """Get Chapter Snapshot

    Returns the chapter snapshot.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="The ID of the Studio project."),
        Path(),
    ]
    chapter_id: Annotated[
        str,
        Field(..., description="The ID of the chapter."),
        Path(),
    ]
    chapter_snapshot_id: Annotated[
        str,
        Field(..., description="The ID of the chapter snapshot."),
        Path(),
    ]


class ProjectSnapshotsGetRequest(PackModel):
    """Get Project Snapshot

    Returns the project snapshot.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="The ID of the Studio project."),
        Path(),
    ]
    project_snapshot_id: Annotated[
        str,
        Field(..., description="The ID of the Studio project snapshot."),
        Path(),
    ]
