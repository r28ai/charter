# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs tags operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.types import Body, Path, Query, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "TagsListRequest",
    "TagsCreateRequest",
    "TagsGetRequest",
    "TagsUpdateRequest",
    "TagsDeleteRequest",
    "TagsAssignRequest",
    "TagsUnassignRequest",
]


class TagsListRequest(PackModel):
    """List Conversation Tags

    List conversation tags for the workspace, ordered by most recently created first.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description="How many conversation tags to return. Can not exceed 100.",
        ),
        Query(),
        ServerDefault(100),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class TagsCreateRequest(PackModel):
    """Create Conversation Tag

    Create a new conversation tag for the workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    title: Annotated[
        str,
        Field(..., min_length=1, max_length=120, description="Display title of the tag."),
        Body(),
    ]
    description: Annotated[
        Optional[str],
        Field(None, max_length=1000, description="Optional free-text description."),
        Body(),
    ]


class TagsGetRequest(PackModel):
    """Get Conversation Tag

    Get a conversation tag by ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    tag_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The tag's ID, as `tags_list` or `tags_create` returns it."),
    ]


class TagsUpdateRequest(PackModel):
    """Update Conversation Tag

    Update a conversation tag's title and/or description. Restricted to the tag owner or a
    workspace admin.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    tag_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The tag's ID, as `tags_list` or `tags_create` returns it."),
    ]
    title: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=120,
            description="If provided, replaces the tag title. Omit to leave unchanged.",
        ),
        Body(),
    ]
    description: Annotated[
        Optional[str],
        Field(
            None,
            max_length=1000,
            description="If provided, replaces the tag description. Omit to leave unchanged.",
        ),
        Body(),
    ]


class TagsDeleteRequest(PackModel):
    """Delete Conversation Tag

    Delete a conversation tag. Restricted to the tag owner or a workspace admin.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    tag_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The tag's ID, as `tags_list` or `tags_create` returns it."),
    ]


class TagsAssignRequest(PackModel):
    """Assign Conversation Tags

    Assign one or more conversation tags to a conversation. Tags that are already assigned
    are ignored. Tags must belong to the same workspace.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("ID of the conversation"),
    ]
    tag_ids: Annotated[
        List[str],
        Field(
            ...,
            description=(
                "Tag IDs to add to the conversation. Re-assigning an existing tag is a no-op."
            ),
        ),
        Body(envelop=True),
    ]


class TagsUnassignRequest(PackModel):
    """Unassign Conversation Tag

    Remove a single conversation tag from a conversation.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    conversation_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("ID of the conversation"),
    ]
    tag_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The tag's ID, as `tags_list` or `tags_create` returns it."),
    ]
