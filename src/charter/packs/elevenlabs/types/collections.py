# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs collections operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Body, Path
from charter.types.model import PackModel

__all__ = [
    "CollectionsListRequest",
    "CollectionsCreateRequest",
    "CollectionsGetRequest",
    "CollectionsDeleteRequest",
    "CollectionsUpdateRequest",
    "CollectionsAddVoiceRequest",
    "CollectionsRemoveVoiceRequest",
]


class CollectionsListRequest(PackModel):
    """List Voice Collections

    Returns all the voice collections the user has access to, sorted by title.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class CollectionsCreateRequest(PackModel):
    """Create Voice Collection

    Creates a new voice collection. The caller becomes its admin.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    title: Annotated[
        str,
        Field(..., max_length=1000, description="Title of the collection to create/update."),
        Body(),
    ]
    icon: Annotated[
        str,
        Field(..., max_length=1000, description="Icon of the collection to create/update."),
        Body(),
    ]


class CollectionsGetRequest(PackModel):
    """Get Voice Collection

    Returns a voice collection the user has access to.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    collection_id: Annotated[
        str,
        Field(..., description="Collection ID."),
        Path(),
    ]


class CollectionsDeleteRequest(PackModel):
    """Delete Voice Collection

    Deletes a voice collection. The voices in it are not deleted. Requires admin access to
    the collection.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    collection_id: Annotated[
        str,
        Field(..., description="Collection ID."),
        Path(),
    ]


class CollectionsUpdateRequest(PackModel):
    """Update Voice Collection

    Updates the title and icon of a voice collection. Fields that are omitted are left
    unchanged. Requires editor access to the collection.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    collection_id: Annotated[
        str,
        Field(..., description="Collection ID."),
        Path(),
    ]
    title: Annotated[
        Optional[str],
        Field(None, max_length=1000, description="Title of the collection to create/update."),
        Body(),
    ]
    icon: Annotated[
        Optional[str],
        Field(None, max_length=1000, description="Icon of the collection to create/update."),
        Body(),
    ]


class CollectionsAddVoiceRequest(PackModel):
    """Add Voice To Collection

    Adds a voice to a voice collection. Adding a voice that is already in the collection
    succeeds without changes. Requires editor access to the collection.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    collection_id: Annotated[
        str,
        Field(..., description="Collection ID."),
        Path(),
    ]
    voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "Voice ID to be used, you can use https://api.elevenlabs.io/v1/voices "
                "to list all the available voices."
            ),
        ),
        Path(),
    ]


class CollectionsRemoveVoiceRequest(PackModel):
    """Remove Voice From Collection

    Removes a voice from a voice collection. The voice itself is not deleted. Requires
    editor access to the collection.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    collection_id: Annotated[
        str,
        Field(..., description="Collection ID."),
        Path(),
    ]
    voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "Voice ID to be used, you can use https://api.elevenlabs.io/v1/voices "
                "to list all the available voices."
            ),
        ),
        Path(),
    ]
