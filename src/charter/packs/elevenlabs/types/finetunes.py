# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs finetunes operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    FinetuneCreatedBy,
    FinetuneVisibility,
    MusicModelID,
    UpdateMusicFinetuneRequestModelVisibility,
    V1MusicFinetunesGetParametersSort,
    V1MusicFinetunesGetParametersSortDirection,
    V1MusicFinetunesPostRequestBodyContentMultipartFormDataSchemaVisibility,
)
from charter.types import Body, FromContext, Gloss, Path, Query, Upload, WireName
from charter.types.model import PackModel

__all__ = [
    "FinetunesCreateRequest",
    "FinetunesListRequest",
    "FinetunesGetRequest",
    "FinetunesDeleteRequest",
    "FinetunesUpdateRequest",
]


class FinetunesListRequest(PackModel):
    """Get Music Finetunes

    List music finetunes accessible to you (your own, workspace-shared, and
    ElevenLabs-curated), with optional filtering, sorting, and cursor pagination.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    cursor: Annotated[
        Optional[str],
        Field(
            None, description="Used for fetching the next page. Cursor is returned in the response."
        ),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=150, description="How many finetunes to return. Max 150, default 50."),
        Query(),
    ]
    visibility: Annotated[
        Optional[FinetuneVisibility],
        Field(
            None,
            description=(
                "Filter by visibility. 'private' returns private finetunes; 'workspace'"
                " returns workspace-shared finetunes; 'public' returns public "
                "finetunes, which are currently ElevenLabs curated finetunes. Omit to "
                "return all accessible finetunes."
            ),
        ),
        Query(),
    ]
    created_by: Annotated[
        Optional[FinetuneCreatedBy],
        Field(
            None,
            description=(
                "Filter by creator. 'self' returns finetunes you created; 'workspace' "
                "returns finetunes created by workspace teammates; 'elevenlabs' returns"
                " ElevenLabs curated finetunes. Omit to return finetunes from all "
                "creators."
            ),
        ),
        Query(),
    ]
    sort: Annotated[
        Optional[V1MusicFinetunesGetParametersSort],
        Field(None, description="Sort by field (created_at or name)"),
        Query(),
        Gloss("Defaults to `created_at` when omitted."),
    ]
    sort_direction: Annotated[
        Optional[V1MusicFinetunesGetParametersSortDirection],
        Field(None, description="Sort direction (asc or desc)"),
        Query(),
        Gloss("Defaults to `desc` when omitted."),
    ]


class FinetunesGetRequest(PackModel):
    """Get Music Finetune

    Get a music finetune.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    finetune_id: Annotated[
        str,
        Field(...),
        Path(),
        Gloss("The finetune's ID, as `finetunes_list` returns it."),
    ]


class FinetunesDeleteRequest(PackModel):
    """Delete Music Finetune

    Delete a music finetune

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    finetune_id: Annotated[
        str,
        Field(...),
        Path(),
        Gloss("The finetune's ID, as `finetunes_list` returns it."),
    ]


class FinetunesUpdateRequest(PackModel):
    """Update Music Finetune

    Update a music finetune.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    finetune_id: Annotated[
        str,
        Field(...),
        Path(),
        Gloss("The finetune's ID, as `finetunes_list` returns it."),
    ]
    name: Annotated[
        Optional[str],
        Field(None, min_length=5, max_length=200, description="Updated name for the finetune."),
        Body(),
    ]
    tags: Annotated[
        Optional[List[str]],
        Field(None, description="Replacement set of tags."),
        Body(),
    ]
    primary_genre: Annotated[
        Optional[str],
        Field(None, description="Updated primary musical genre."),
        Body(),
    ]
    visibility: Annotated[
        Optional[UpdateMusicFinetuneRequestModelVisibility],
        Field(None, description="Finetune visibility. Only 'private' and 'workspace' can be set."),
        Body(),
    ]


class FinetunesCreateRequest(PackModel):
    """Create Music Finetune

    Create a new music finetune

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(
            ...,
            min_length=5,
            max_length=200,
            description="Name for the finetune (5-200 characters).",
        ),
        Body(),
    ]
    primary_genre: Annotated[
        str,
        Field(..., description="Primary musical genre of the finetune."),
        Body(),
    ]
    files: Annotated[
        Optional[List[Upload]],
        Field(None, description="Audio files to train on."),
        Body(),
        FromContext(),
    ]
    tags: Annotated[
        Optional[List[str]],
        Field(None, description="Tags to associate with the finetune."),
        Body(),
        Gloss("Defaults to `[]` when omitted."),
    ]
    visibility: Annotated[
        Optional[V1MusicFinetunesPostRequestBodyContentMultipartFormDataSchemaVisibility],
        Field(None, description="Finetune visibility. Only 'private' and 'workspace' can be set."),
        Body(),
    ]
    model_id_: Annotated[
        Optional[MusicModelID],
        Field(None, description="The model to create a finetune for."),
        Body(),
        WireName("model_id"),
        Gloss("Defaults to `music_v1` when omitted."),
    ]
