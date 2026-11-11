# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for Linear's initiative operations.

An initiative groups projects into something longer-running than a project and
larger than a team. It is what Linear replaced roadmaps with: the whole
``roadmap`` family — ``roadmaps``, ``roadmapCreate``, ``roadmapUpdate``,
``roadmapArchive`` and the rest — is marked deprecated in the schema, so none of
it is a tool here.

Like a project, an initiative carries *status updates*: ``initiativeUpdate`` is
the mutation that edits the initiative, while ``initiativeUpdateCreate`` posts a
note on one. Linear's naming, mirrored rather than improved on.

API Reference: https://linear.app/developers/graphql
"""

from __future__ import annotations

from typing import Annotated, List, Literal, Optional

from pydantic import Field, model_validator

from charter.packs.linear.types.common import (
    Day,
    FrequencyResolutionType,
    PageVariables,
    PaginationOrderBy,
)
from charter.packs.linear.types.filters import InitiativeFilter
from charter.packs.linear.types.projects import DateResolutionType, ProjectHealth
from charter.types import Body, Gloss, Undocumented
from charter.types.model import PackModel

__all__ = [
    "InitiativesListRequest",
    "InitiativeGetRequest",
    "InitiativeCreateRequest",
    "InitiativeUpdateRequest",
    "InitiativeDeleteRequest",
    "InitiativeArchiveRequest",
    "InitiativeUnarchiveRequest",
    "InitiativeToProjectCreateRequest",
    "InitiativeToProjectDeleteRequest",
    "InitiativeUpdatesListRequest",
    "InitiativeUpdateCreateRequest",
    "InitiativeStatus",
]


InitiativeStatus = Literal["Planned", "Proposed", "Active", "Completed", "Canceled"]
"""Where an initiative is in its life. Capitalised exactly as Linear's enum is."""


class InitiativesListVariables(PageVariables):
    """Variables for the ``initiatives`` connection."""

    filter: Optional[InitiativeFilter] = Field(
        default=None, description="Filter returned initiatives."
    )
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


class InitiativesListRequest(PackModel):
    """List initiatives."""

    variables: Annotated[
        InitiativesListVariables,
        Field(default_factory=InitiativesListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class InitiativeGetVariables(PackModel):
    """Variables for the ``initiative`` query."""

    id: str = Field(..., description="The initiative's UUID.")


class InitiativeGetRequest(PackModel):
    """Get one initiative."""

    variables: Annotated[
        InitiativeGetVariables,
        Field(..., description="Which initiative to fetch."),
        Body(envelop=True),
    ]


class InitiativeCreateInput(PackModel):
    """The input to ``initiativeCreate``."""

    name: str = Field(..., description="The name of the initiative.")
    description: Optional[str] = Field(None, description="The description of the initiative.")
    content: Optional[str] = Field(None, description="The initiative's content in markdown format.")
    status: Optional[InitiativeStatus] = Field(None, description="The initiative's status.")
    owner_id: Optional[str] = Field(None, description="The owner of the initiative.")
    lead_team_id: Optional[str] = Field(None, description="The team that leads the initiative.")
    label_ids: Optional[List[str]] = Field(
        None,
        description=("The identifiers of the initiative labels associated with this initiative."),
    )
    priority: Optional[int] = Field(
        None,
        ge=0,
        le=4,
        description=(
            "The priority of the initiative. 0 = No priority, 1 = Urgent, "
            "2 = High, 3 = Medium, 4 = Low."
        ),
    )
    target_date: Optional[str] = Field(
        None, description="The estimated completion date of the initiative."
    )
    target_date_resolution: Optional[DateResolutionType] = Field(
        None, description="The resolution of the initiative's estimated completion date."
    )
    icon: Optional[str] = Field(None, description="The icon of the initiative.")
    color: Optional[str] = Field(None, description="The initiative's color.")
    sort_order: Optional[float] = Field(
        None, description="The sort order of the initiative within the workspace."
    )
    priority_sort_order: Optional[float] = Field(
        None,
        description=(
            "The sort order of the initiative within the workspace, when ordered by priority."
        ),
    )
    id: Optional[str] = Field(
        None,
        description=(
            "The identifier in UUID v4 format. If none is provided, the backend will generate one."
        ),
    )


class InitiativeCreateVariables(PackModel):
    """Variables for the ``initiativeCreate`` mutation."""

    input: InitiativeCreateInput = Field(..., description="The initiative to create.")


class InitiativeCreateRequest(PackModel):
    """Create an initiative."""

    variables: Annotated[
        InitiativeCreateVariables,
        Field(..., description="The initiative to create."),
        Body(envelop=True),
    ]


class InitiativeUpdateInput(PackModel):
    """The fields the ``initiativeUpdate`` mutation changes. All optional.

    This edits the initiative. To post a status update *on* one, use
    ``initiative_update_create``.
    """

    name: Optional[str] = Field(None, description="The name of the initiative.")
    description: Optional[str] = Field(None, description="The description of the initiative.")
    content: Optional[str] = Field(None, description="The initiative's content in markdown format.")
    status: Optional[InitiativeStatus] = Field(None, description="The initiative's status.")
    owner_id: Optional[str] = Field(None, description="The owner of the initiative.")
    lead_team_id: Optional[str] = Field(
        None, description="The team that leads the initiative. Set to null to clear."
    )
    label_ids: Optional[List[str]] = Field(
        None,
        description=("The identifiers of the initiative labels associated with this initiative."),
    )
    priority: Optional[int] = Field(
        None,
        ge=0,
        le=4,
        description=(
            "The priority of the initiative. 0 = No priority, 1 = Urgent, "
            "2 = High, 3 = Medium, 4 = Low."
        ),
    )
    target_date: Optional[str] = Field(
        None, description="The estimated completion date of the initiative. Set to null to clear."
    )
    target_date_resolution: Optional[DateResolutionType] = Field(
        None, description="The resolution of the initiative's estimated completion date."
    )
    icon: Optional[str] = Field(None, description="The icon of the initiative.")
    color: Optional[str] = Field(None, description="The initiative's color.")
    trashed: Optional[bool] = Field(None, description="Whether the initiative has been trashed.")
    sort_order: Optional[float] = Field(
        None, description="The sort order of the initiative within the workspace."
    )
    priority_sort_order: Optional[float] = Field(
        None,
        description=(
            "The sort order of the initiative within the workspace, when ordered by priority."
        ),
    )
    update_reminder_frequency: Optional[float] = Field(
        None,
        description=(
            "The frequency at which to prompt for initiative updates. When not "
            "set, reminders are inherited from workspace settings."
        ),
    )
    update_reminder_frequency_in_weeks: Optional[float] = Field(
        None,
        description=(
            "The n-weekly frequency at which to prompt for initiative updates. "
            "When not set, reminders are inherited from workspace settings."
        ),
    )
    frequency_resolution: Optional[FrequencyResolutionType] = Field(
        None,
        description=(
            "The resolution type for the update reminder frequency (e.g., weekly, biweekly)."
        ),
    )
    update_reminders_day: Optional[Day] = Field(
        None, description="The day of the week on which to prompt for initiative updates."
    )
    update_reminders_hour: Optional[int] = Field(
        None,
        ge=0,
        le=23,
        description="The hour of the day (0-23) at which to prompt for initiative updates.",
    )

    @model_validator(mode="after")
    def _at_least_one_change(self) -> InitiativeUpdateInput:
        if not self.model_dump(exclude_none=True):
            raise ValueError("initiativeUpdate needs at least one field to change.")
        return self


class InitiativeUpdateVariables(PackModel):
    """Variables for the ``initiativeUpdate`` mutation."""

    id: str = Field(..., description="The identifier of the initiative to update.")
    input: InitiativeUpdateInput = Field(
        ..., description="The properties of the initiative to update."
    )


class InitiativeUpdateRequest(PackModel):
    """Update an initiative."""

    variables: Annotated[
        InitiativeUpdateVariables,
        Field(..., description="The initiative to update."),
        Body(envelop=True),
    ]


class InitiativeIdVariables(PackModel):
    """Variables for the initiative mutations that take only an id."""

    id: str = Field(..., description="The identifier of the initiative to delete.")


class InitiativeDeleteRequest(PackModel):
    """Move an initiative to the trash."""

    variables: Annotated[
        InitiativeIdVariables,
        Field(..., description="The initiative to delete."),
        Body(envelop=True),
    ]


class InitiativeArchiveRequest(PackModel):
    """Archive an initiative."""

    variables: Annotated[
        InitiativeIdVariables,
        Field(..., description="The initiative to archive."),
        Body(envelop=True),
    ]


class InitiativeUnarchiveRequest(PackModel):
    """Restore an archived initiative."""

    variables: Annotated[
        InitiativeIdVariables,
        Field(..., description="The initiative to restore."),
        Body(envelop=True),
    ]


class InitiativeToProjectCreateInput(PackModel):
    """The input to ``initiativeToProjectCreate`` — puts a project in an initiative."""

    initiative_id: str = Field(..., description="The identifier of the initiative.")
    project_id: str = Field(..., description="The identifier of the project.")
    sort_order: Optional[float] = Field(
        None, description="The sort order for the project within the initiative."
    )
    id: Optional[str] = Field(
        None,
        description=(
            "The identifier in UUID v4 format. If none is provided, the backend will generate one."
        ),
    )


class InitiativeToProjectCreateVariables(PackModel):
    """Variables for the ``initiativeToProjectCreate`` mutation."""

    input: InitiativeToProjectCreateInput = Field(
        ..., description="The properties of the initiativeToProject to create."
    )


class InitiativeToProjectCreateRequest(PackModel):
    """Add a project to an initiative."""

    variables: Annotated[
        InitiativeToProjectCreateVariables,
        Field(..., description="The link to create."),
        Body(envelop=True),
    ]


class InitiativeToProjectDeleteVariables(PackModel):
    """Variables for the ``initiativeToProjectDelete`` mutation."""

    id: Annotated[
        str,
        Field(
            ...,
            description="The identifier of the initiativeToProject to delete.",
        ),
        Gloss(
            "The UUID of the initiative-to-project link, not of the project. It "
            "comes back from `initiative_get`."
        ),
    ]


class InitiativeToProjectDeleteRequest(PackModel):
    """Remove a project from an initiative."""

    variables: Annotated[
        InitiativeToProjectDeleteVariables,
        Field(..., description="The link to remove."),
        Body(envelop=True),
    ]


class InitiativeUpdatesListVariables(PageVariables):
    """Variables for the ``initiativeUpdates`` connection."""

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


class InitiativeUpdatesListRequest(PackModel):
    """Read the status updates posted on initiatives."""

    variables: Annotated[
        InitiativeUpdatesListVariables,
        Field(default_factory=InitiativeUpdatesListVariables, description="Paging."),
        Body(envelop=True),
    ]


class InitiativeUpdateCreateInput(PackModel):
    """The input to ``initiativeUpdateCreate`` — a status post on an initiative."""

    initiative_id: str = Field(..., description="The initiative to associate the update with.")
    body: Optional[str] = Field(None, description="The content of the update in markdown format.")
    health: Optional[ProjectHealth] = Field(
        None, description="The health of the initiative at the time of the update."
    )
    is_diff_hidden: Optional[bool] = Field(
        None,
        description=(
            "Whether the diff between the current update and the previous one should be hidden."
        ),
    )
    id: Optional[str] = Field(
        None,
        description=(
            "The identifier in UUID v4 format. If none is provided, the backend will generate one."
        ),
    )


class InitiativeUpdateCreateVariables(PackModel):
    """Variables for the ``initiativeUpdateCreate`` mutation."""

    input: InitiativeUpdateCreateInput = Field(
        ..., description="The initiative update object to create."
    )


class InitiativeUpdateCreateRequest(PackModel):
    """Post a status update on an initiative."""

    variables: Annotated[
        InitiativeUpdateCreateVariables,
        Field(...),
        Body(envelop=True),
        Undocumented("The status update to post."),
    ]
