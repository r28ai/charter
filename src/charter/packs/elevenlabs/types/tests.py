# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs tests operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    ConversationalAiTestsCreateRequest,
    ConversationalAiTestsUpdateRequest,
    TestSharingMode,
    TestType,
    V1ConvaiAgentTestingGetParametersSortMode,
)
from charter.types import Body, Gloss, Mode, Path, Query
from charter.types.model import PackModel

__all__ = [
    "TestsListRequest",
    "TestsGetRequest",
    "TestsUpdateRequest",
    "TestsDeleteRequest",
    "TestsCreateRequest",
    "TestsSummariesRequest",
    "TestsMoveRequest",
]


class TestsListRequest(PackModel):
    """List Agent Response Tests

    Lists all agent response tests with pagination support and optional search filtering.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many Tests to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    search: Annotated[
        Optional[str],
        Field(None, description="Search query to filter tests and folders by name."),
        Query(),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description="Filter by parent folder ID. Use 'root' to get items in the root folder.",
        ),
        Query(),
    ]
    types: Annotated[
        Optional[List[TestType]],
        Field(
            None,
            description=(
                "If present, the endpoint will return only tests/folders of the given types."
            ),
        ),
        Query(),
    ]
    include_folders: Annotated[
        Optional[bool],
        Field(
            None,
            description="Deprecated. Use the `types` query param and include `folder` instead.",
        ),
        Mode("disabled"),
        Query(),
    ]
    sort_mode: Annotated[
        Optional[V1ConvaiAgentTestingGetParametersSortMode],
        Field(
            None,
            description=(
                "Sort mode for listing tests. Use 'folders_first' to place folders before tests."
            ),
        ),
        Query(),
        Gloss("Defaults to `default` when omitted."),
    ]
    sharing_mode: Annotated[
        Optional[TestSharingMode],
        Field(
            None,
            description=(
                "Filter test visibility. Use `shared_with_me` to return only "
                "tests/folders shared with the current user that they did not create."
            ),
        ),
        Query(),
    ]
    created_by_user_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Filter tests and folders by creator user ID. Use '@me' to refer to the"
                " authenticated user."
            ),
        ),
        Query(),
    ]


class TestsGetRequest(PackModel):
    """Get Agent Response Test By Id

    Gets an agent response test by ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    test_id: Annotated[
        str,
        Field(
            ..., description="The id of a chat response test. This is returned on test creation."
        ),
        Path(),
    ]


class TestsUpdateRequest(PackModel):
    """Update Agent Response Test

    Updates an agent response test by ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    test_id: Annotated[
        str,
        Field(
            ..., description="The id of a chat response test. This is returned on test creation."
        ),
        Path(),
    ]
    body: Annotated[
        Optional[ConversationalAiTestsUpdateRequest],
        Field(None, description="Agent test to update"),
        Body(),
    ]


class TestsDeleteRequest(PackModel):
    """Delete Agent Response Test

    Deletes an agent response test by ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    test_id: Annotated[
        str,
        Field(
            ..., description="The id of a chat response test. This is returned on test creation."
        ),
        Path(),
    ]


class TestsCreateRequest(PackModel):
    """Create Agent Response Test

    Creates a new agent response test.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    body: Annotated[
        Optional[ConversationalAiTestsCreateRequest],
        Field(None, description="Create Chat Response Test Request Information"),
        Body(),
    ]


class TestsSummariesRequest(PackModel):
    """Get Agent Response Test Summaries By Ids

    Gets agent response test summaries for the requested test IDs.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    test_ids: Annotated[
        List[str],
        Field(
            ...,
            description=(
                "List of test IDs to fetch. No duplicates allowed. Prefer at most 1000 "
                "IDs per request."
            ),
        ),
        Body(envelop=True),
    ]


class TestsMoveRequest(PackModel):
    """Bulk Move Tests To Folder

    Moves multiple tests or folders from one folder to another.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    entity_ids: Annotated[
        List[str],
        Field(..., description="The IDs of tests or folders to move."),
        Body(),
    ]
    move_to: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The folder to move the entities to. If not set, the entities will be "
                "moved to the root folder."
            ),
        ),
        Body(),
    ]
