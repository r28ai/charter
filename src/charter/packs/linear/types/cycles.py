# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for Linear's cycle operations.

A cycle is a team's time-box — Linear's name for a sprint. Cycles are created by
the team's own cadence settings rather than by hand: ``cycleCreate`` exists in
the API but Linear has deprecated it, so it is deliberately not a tool here.
What is left is reading cycles, editing the ones that exist, and the two
schedule operations.

API Reference: https://linear.app/developers/graphql
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field, model_validator

from charter.packs.linear.types.common import PageVariables, PaginationOrderBy
from charter.packs.linear.types.filters import CycleFilter
from charter.types import Body, Gloss
from charter.types.model import PackModel

__all__ = [
    "CyclesListRequest",
    "CycleGetRequest",
    "CycleUpdateRequest",
    "CycleArchiveRequest",
    "CycleStartUpcomingCycleTodayRequest",
]


class CyclesListVariables(PageVariables):
    """Variables for the ``cycles`` connection."""

    filter: Annotated[
        Optional[CycleFilter],
        Field(
            default=None,
            description="Filter returned cycles.",
        ),
        Gloss("Filter on `is_active.eq` for a team's current cycle."),
    ] = None
    include_archived: Optional[bool] = Field(
        default=None, description="Should archived resources be included (default: false)"
    )
    order_by: Optional[PaginationOrderBy] = Field(
        default=None,
        description=(
            "By which field should the pagination order by. Available options are "
            "createdAt (default) and updatedAt."
        ),
    )


class CyclesListRequest(PackModel):
    """List cycles."""

    variables: Annotated[
        CyclesListVariables,
        Field(default_factory=CyclesListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class CycleGetVariables(PackModel):
    """Variables for the ``cycle`` query."""

    id: str = Field(..., description="The identifier of the cycle to retrieve.")


class CycleGetRequest(PackModel):
    """Get one cycle."""

    variables: Annotated[
        CycleGetVariables,
        Field(..., description="Which cycle to fetch."),
        Body(envelop=True),
    ]


class CycleUpdateInput(PackModel):
    """The fields ``cycleUpdate`` changes. All optional."""

    name: Optional[str] = Field(None, description="The custom name of the cycle.")
    description: Optional[str] = Field(None, description="The description of the cycle.")
    starts_at: Annotated[
        Optional[str],
        Field(None, description="The start time of the cycle."),
        Gloss("The start date of the cycle, as an ISO 8601 timestamp."),
    ] = None
    ends_at: Annotated[
        Optional[str],
        Field(None, description="The end time of the cycle."),
        Gloss("The end date of the cycle, as an ISO 8601 timestamp."),
    ] = None
    completed_at: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The completion time of the cycle. If null, the cycle hasn't been completed."
            ),
        ),
        Gloss("The completion time of the cycle, as an ISO 8601 timestamp."),
    ] = None

    @model_validator(mode="after")
    def _at_least_one_change(self) -> CycleUpdateInput:
        if not self.model_dump(exclude_none=True):
            raise ValueError("cycleUpdate needs at least one field to change.")
        return self


class CycleUpdateVariables(PackModel):
    """Variables for the ``cycleUpdate`` mutation."""

    id: str = Field(..., description="The identifier of the cycle to update.")
    input: CycleUpdateInput = Field(
        ..., description="A partial cycle object to update the cycle with."
    )


class CycleUpdateRequest(PackModel):
    """Update a cycle."""

    variables: Annotated[
        CycleUpdateVariables,
        Field(..., description="The cycle to update."),
        Body(envelop=True),
    ]


class CycleArchiveVariables(PackModel):
    """Variables for the ``cycleArchive`` mutation."""

    id: str = Field(..., description="The identifier of the cycle to archive.")


class CycleArchiveRequest(PackModel):
    """Archive a cycle."""

    variables: Annotated[
        CycleArchiveVariables,
        Field(..., description="The cycle to archive."),
        Body(envelop=True),
    ]


class CycleStartUpcomingCycleTodayVariables(PackModel):
    """Variables for the ``cycleStartUpcomingCycleToday`` mutation."""

    id: str = Field(
        ...,
        description=(
            "The identifier of the cycle to start as of midnight today. Must be the upcoming cycle."
        ),
    )


class CycleStartUpcomingCycleTodayRequest(PackModel):
    """Start a team's next cycle today rather than on its scheduled date."""

    variables: Annotated[
        CycleStartUpcomingCycleTodayVariables,
        Field(..., description="The cycle to start."),
        Body(envelop=True),
    ]
