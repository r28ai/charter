# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs invocations operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import AdhocAgentConfigOverrideForTestRequestModel
from charter.types import Body, Path, Query
from charter.types.model import PackModel

__all__ = [
    "InvocationsGetRequest",
    "InvocationsUpdateRequest",
    "InvocationsResubmitRequest",
    "InvocationsCancelRequest",
    "InvocationsListRequest",
]


class InvocationsGetRequest(PackModel):
    """Get Test Invocation

    Gets a test invocation by ID.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    test_invocation_id: Annotated[
        str,
        Field(..., description="The id of a test invocation. This is returned when tests are run."),
        Path(),
    ]


class InvocationsUpdateRequest(PackModel):
    """Update Test Invocation

    Updates the user-provided name of a test invocation.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    test_invocation_id: Annotated[
        str,
        Field(..., description="The id of a test invocation. This is returned when tests are run."),
        Path(),
    ]
    name: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=256,
            description=(
                "New name for the test invocation. Set to null to restore the generated title."
            ),
        ),
        Body(envelop=True),
    ]


class InvocationsResubmitRequest(PackModel):
    """Resubmit Tests

    Resubmits specific test runs from a test invocation.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    test_invocation_id: Annotated[
        str,
        Field(..., description="The id of a test invocation. This is returned when tests are run."),
        Path(),
    ]
    test_run_ids: Annotated[
        List[str],
        Field(..., description="List of test run IDs to resubmit"),
        Body(),
    ]
    agent_config_override: Annotated[
        Optional[AdhocAgentConfigOverrideForTestRequestModel],
        Field(
            None,
            description=(
                "Configuration overrides to use for testing. If not provided, the "
                "agent's default configuration will be used."
            ),
        ),
        Body(),
    ]
    agent_id: Annotated[
        str,
        Field(..., description="Agent ID to resubmit tests for"),
        Body(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ID of the branch to run the tests on. If not provided, the tests will "
                "be run on the agent's main branch."
            ),
        ),
        Body(),
    ]


class InvocationsCancelRequest(PackModel):
    """Cancel Test Invocation

    Cancels all pending runs in a test invocation.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    test_invocation_id: Annotated[
        str,
        Field(..., description="The id of a test invocation. This is returned when tests are run."),
        Path(),
    ]


class InvocationsListRequest(PackModel):
    """List Test Invocations

    Lists all test invocations with pagination support and optional search filtering.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        Optional[str],
        Field(None, description="Filter by agent ID"),
        Query(),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="Filter by branch ID"),
        Query(),
    ]
    created_by_user_id: Annotated[
        Optional[str],
        Field(None, description="Filter by test run creator user ID"),
        Query(),
    ]
    test_id: Annotated[
        Optional[str],
        Field(None, description="Filter to invocations that include a run of this test id"),
        Query(),
    ]
    start_time: Annotated[
        Optional[int],
        Field(None, description="Inclusive lower bound on created_at, in unix seconds"),
        Query(),
    ]
    end_time: Annotated[
        Optional[int],
        Field(None, description="Inclusive upper bound on created_at, in unix seconds"),
        Query(),
    ]
    version_id: Annotated[
        Optional[str],
        Field(None, description="Filter by the agent version the tests ran against"),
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
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
