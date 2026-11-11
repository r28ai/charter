# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for Firecrawl browser sandbox interact endpoints.

API Reference: https://docs.firecrawl.dev/api-reference/endpoint/interact
"""

from __future__ import annotations

from typing import Annotated, Literal, Optional

from pydantic import Field

from charter.types import Body, Path, Query, ServerDefault
from charter.types.model import PackModel

__all__ = [
    "InteractLocation",
    "InteractCreateRequest",
    "InteractExecuteRequest",
    "InteractListRequest",
    "InteractDeleteRequest",
]


class InteractProfile(PackModel):
    """Persistent storage profile for interact sessions."""

    name: str = Field(
        ...,
        min_length=1,
        max_length=128,
        description="A name for the profile. Sessions with the same name share storage.",
    )
    save_changes: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, browser state is saved back to the profile on close. Set to"
                " false to load existing data without writing. Multiple non-saving "
                "sessions are allowed but only one saving session at a time."
            ),
        ),
        ServerDefault(True),
    ] = None


class InteractLocation(PackModel):
    """Country the session browses from. Defaults to the US. Sessions started from a scrape
    with interact use the scrape's location."""

    country: str = Field(
        ...,
        description="ISO 3166-1 alpha-2 country code, such as `GB` or `DE`. Case-insensitive.",
    )


class InteractCreateRequest(PackModel):
    """Create a browser sandbox interact session.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/interact-create
    """

    ttl: Annotated[
        Optional[int],
        Field(
            None,
            ge=30,
            le=3600,
            description="Total time-to-live in seconds for the interact session",
        ),
        Body(),
        ServerDefault(300),
    ]
    activity_ttl: Annotated[
        Optional[int],
        Field(
            None,
            ge=10,
            le=3600,
            description="Time in seconds before the session is destroyed due to inactivity",
        ),
        Body(),
    ]
    stream_web_view: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to stream a live view of the browser",
        ),
        Body(),
        ServerDefault(True),
    ]
    profile: Annotated[
        Optional[InteractProfile],
        Field(None, description="Enable persistent storage across interact sessions."),
        Body(),
    ]
    block_ads: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Enable ad and cookie popup blocking, as in scrape. Sessions started from a "
                "scrape with interact use the scrape's blockAds."
            ),
        ),
        Body(),
    ]
    location: Annotated[
        Optional[InteractLocation],
        Field(
            None,
            description=(
                "Country the session browses from. Defaults to the US. Sessions started "
                "from a scrape with interact use the scrape's location."
            ),
        ),
        Body(),
    ]


class InteractExecuteRequest(PackModel):
    """Execute code in an interact session.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/interact-execute
    """

    session_id: Annotated[str, Field(..., description="The interact session ID"), Path()]
    code: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=100000,
            description="Code to execute in the browser sandbox",
        ),
        Body(),
    ]
    language: Annotated[
        Optional[Literal["python", "node", "bash"]],
        Field(
            None,
            description=(
                "Language of the code to execute. Use `node` for JavaScript or `bash` "
                "for agent-browser CLI commands."
            ),
        ),
        Body(),
        ServerDefault("node"),
    ]
    timeout: Annotated[
        Optional[int],
        Field(None, ge=1, le=300, description="Execution timeout in seconds"),
        Body(),
    ]


class InteractListRequest(PackModel):
    """List interact sessions.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/interact-list
    """

    status: Annotated[
        Optional[Literal["active", "destroyed"]],
        Field(None, description="Filter sessions by status"),
        Query(),
    ]


class InteractDeleteRequest(PackModel):
    """Delete an interact session.

    API Reference: https://docs.firecrawl.dev/api-reference/endpoint/interact-delete
    """

    session_id: Annotated[str, Field(..., description="The interact session ID"), Path()]
