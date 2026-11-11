# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for the workspace lookups: teams, members, states, organization.

These are the tools that turn a name into a UUID. Linear's write operations take
identifiers and nothing else — ``issue_create`` wants a ``team_id``, not
``"ENG"`` — so almost every sequence an agent runs starts here.

**Team administration is deliberately absent.** Linear's ``teamCreate`` and
``teamUpdate`` carry 40 and 55 fields respectively, nearly all of them workspace
settings: cycle cadence, triage routing, estimation scales, SLA policy,
auto-archive thresholds, Slack and GitHub wiring. Those configure a workspace
rather than do work in one, and an agent that reaches for them is doing
something a human should confirm in Linear's own settings UI. Teams are readable
here, and their membership is writable; the settings are not.

API Reference: https://linear.app/developers/graphql
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field, model_validator

from charter.packs.linear.types.common import PageVariables, PaginationOrderBy
from charter.packs.linear.types.filters import TeamFilter, UserFilter, WorkflowStateFilter
from charter.types import Body, Gloss
from charter.types.model import PackModel

__all__ = [
    "ViewerRequest",
    "OrganizationRequest",
    "TeamsListRequest",
    "TeamGetRequest",
    "UsersListRequest",
    "UserGetRequest",
    "WorkflowStatesListRequest",
    "WorkflowStateGetRequest",
    "WorkflowStateCreateRequest",
    "WorkflowStateUpdateRequest",
    "WorkflowStateArchiveRequest",
    "TeamMembershipsListRequest",
    "TeamMembershipGetRequest",
    "TeamMembershipCreateRequest",
    "TeamMembershipUpdateRequest",
    "TeamMembershipDeleteRequest",
]

WORKFLOW_STATE_TYPES = (
    "triage",
    "backlog",
    "unstarted",
    "started",
    "completed",
    "canceled",
)


class NoVariables(PackModel):
    """A query that takes no arguments."""


class ViewerRequest(PackModel):
    """Get the authenticated user.

    API Reference: https://linear.app/developers/graphql
    """

    variables: Annotated[
        Optional[NoVariables],
        Field(None, description="This query takes no variables."),
        Body(envelop=True),
    ]


class OrganizationRequest(PackModel):
    """Get the workspace itself.

    API Reference: https://linear.app/developers/graphql
    """

    variables: Annotated[
        Optional[NoVariables],
        Field(None, description="This query takes no variables."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# teams
# -----------------------------------------------------


class TeamsListVariables(PageVariables):
    """Variables for the ``teams`` connection."""

    filter: Optional[TeamFilter] = Field(default=None, description="Filter returned teams.")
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


class TeamsListRequest(PackModel):
    """List the workspace's teams. Use this to resolve a team key to its UUID."""

    variables: Annotated[
        TeamsListVariables,
        Field(default_factory=TeamsListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class TeamGetVariables(PackModel):
    """Variables for the ``team`` query."""

    id: Annotated[
        str,
        Field(..., description="The identifier of the team to retrieve."),
        Gloss("The team's UUID, or its key such as 'ENG'."),
    ]


class TeamGetRequest(PackModel):
    """Get one team."""

    variables: Annotated[
        TeamGetVariables,
        Field(..., description="Which team to fetch."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# users
# -----------------------------------------------------


class UsersListVariables(PageVariables):
    """Variables for the ``users`` connection."""

    filter: Optional[UserFilter] = Field(default=None, description="Filter returned users.")
    include_archived: Optional[bool] = Field(
        default=None, description="Should archived resources be included (default: false)"
    )
    include_disabled: Optional[bool] = Field(
        default=None,
        description="Should query return disabled/suspended users (default: false).",
    )
    order_by: Optional[PaginationOrderBy] = Field(
        default=None,
        description=(
            "By which field should the pagination order by. Available options are "
            "createdAt (default) and updatedAt."
        ),
    )


class UsersListRequest(PackModel):
    """List workspace members. Use this to resolve a name to an assignee UUID."""

    variables: Annotated[
        UsersListVariables,
        Field(default_factory=UsersListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class UserGetVariables(PackModel):
    """Variables for the ``user`` query."""

    id: str = Field(
        ...,
        description=(
            "The identifier of the user to retrieve. To retrieve the authenticated "
            "user, use `viewer` query."
        ),
    )


class UserGetRequest(PackModel):
    """Get one workspace member."""

    variables: Annotated[
        UserGetVariables,
        Field(..., description="Which user to fetch."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# workflow states
# -----------------------------------------------------


class WorkflowStatesListVariables(PageVariables):
    """Variables for the ``workflowStates`` connection."""

    filter: Optional[WorkflowStateFilter] = Field(
        default=None, description="Filter returned workflow states."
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


class WorkflowStatesListRequest(PackModel):
    """List workflow states — the statuses an issue can be moved between."""

    variables: Annotated[
        WorkflowStatesListVariables,
        Field(default_factory=WorkflowStatesListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class WorkflowStateGetVariables(PackModel):
    """Variables for the ``workflowState`` query."""

    id: str = Field(..., description="The identifier of the workflow state to retrieve.")


class WorkflowStateGetRequest(PackModel):
    """Get one workflow state."""

    variables: Annotated[
        WorkflowStateGetVariables,
        Field(..., description="Which state to fetch."),
        Body(envelop=True),
    ]


class WorkflowStateCreateInput(PackModel):
    """The input to ``workflowStateCreate``."""

    name: str = Field(..., description="The name of the state.")
    team_id: str = Field(..., description="The team associated with the state.")
    type: Annotated[
        str,
        Field(
            ...,
            description=(
                "The workflow state type, which categorizes the state. Valid values: "
                "backlog, unstarted, started, completed, canceled. The type determines "
                "how the state is treated in workflow progression and reporting."
            ),
        ),
        Gloss(
            "Linear types this as a string rather than a closed enum, so treat the "
            "list as the documented set rather than an exhaustive one."
        ),
    ]
    color: Annotated[
        str,
        Field(..., description="The color of the state."),
        Gloss("The color of the state, as a hex string such as '#4ea7fc'."),
    ]
    description: Optional[str] = Field(None, description="The description of the state.")
    position: Optional[float] = Field(
        None, description="The position of the state in the team's workflow."
    )
    id: Optional[str] = Field(
        None,
        description=(
            "The identifier in UUID v4 format. If none is provided, the backend will generate one."
        ),
    )


class WorkflowStateCreateVariables(PackModel):
    """Variables for the ``workflowStateCreate`` mutation."""

    input: WorkflowStateCreateInput = Field(..., description="The state to create.")


class WorkflowStateCreateRequest(PackModel):
    """Create a workflow state."""

    variables: Annotated[
        WorkflowStateCreateVariables,
        Field(..., description="The state to create."),
        Body(envelop=True),
    ]


class WorkflowStateUpdateInput(PackModel):
    """The fields ``workflowStateUpdate`` changes. All optional.

    The state's ``type`` and its team are fixed at creation; Linear's update
    input does not accept either.
    """

    name: Optional[str] = Field(None, description="The name of the state.")
    color: Annotated[
        Optional[str],
        Field(None, description="The color of the state."),
        Gloss("The color of the state, as a hex string such as '#4ea7fc'."),
    ] = None
    description: Optional[str] = Field(None, description="The description of the state.")
    position: Optional[float] = Field(
        None, description="The position of the state in the team's workflow."
    )

    @model_validator(mode="after")
    def _at_least_one_change(self) -> WorkflowStateUpdateInput:
        if not self.model_dump(exclude_none=True):
            raise ValueError("workflowStateUpdate needs at least one field to change.")
        return self


class WorkflowStateUpdateVariables(PackModel):
    """Variables for the ``workflowStateUpdate`` mutation."""

    id: str = Field(..., description="The identifier of the state to update.")
    input: WorkflowStateUpdateInput = Field(..., description="A partial state object to update.")


class WorkflowStateUpdateRequest(PackModel):
    """Update a workflow state."""

    variables: Annotated[
        WorkflowStateUpdateVariables,
        Field(..., description="The state to update."),
        Body(envelop=True),
    ]


class WorkflowStateArchiveVariables(PackModel):
    """Variables for the ``workflowStateArchive`` mutation."""

    id: str = Field(..., description="The identifier of the state to archive.")


class WorkflowStateArchiveRequest(PackModel):
    """Archive a workflow state."""

    variables: Annotated[
        WorkflowStateArchiveVariables,
        Field(..., description="The state to archive."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# team membership
# -----------------------------------------------------


class TeamMembershipsListVariables(PageVariables):
    """Variables for the ``teamMemberships`` connection."""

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


class TeamMembershipsListRequest(PackModel):
    """List who belongs to which team."""

    variables: Annotated[
        TeamMembershipsListVariables,
        Field(default_factory=TeamMembershipsListVariables, description="Paging."),
        Body(envelop=True),
    ]


class TeamMembershipGetVariables(PackModel):
    """Variables for the ``teamMembership`` query."""

    id: str = Field(..., description="The identifier of the team membership to retrieve.")


class TeamMembershipGetRequest(PackModel):
    """Get one team membership."""

    variables: Annotated[
        TeamMembershipGetVariables,
        Field(..., description="Which membership to fetch."),
        Body(envelop=True),
    ]


class TeamMembershipCreateInput(PackModel):
    """The input to ``teamMembershipCreate``."""

    team_id: str = Field(
        ..., description="The identifier of the team associated with the membership."
    )
    user_id: str = Field(
        ..., description="The identifier of the user associated with the membership."
    )
    owner: Optional[bool] = Field(None, description="Whether the user is the owner of the team.")
    sort_order: Optional[float] = Field(
        None, description="The position of the item in the users list."
    )
    id: Optional[str] = Field(
        None,
        description=(
            "The identifier in UUID v4 format. If none is provided, the backend will generate one."
        ),
    )


class TeamMembershipCreateVariables(PackModel):
    """Variables for the ``teamMembershipCreate`` mutation."""

    input: TeamMembershipCreateInput = Field(
        ..., description="The team membership object to create."
    )


class TeamMembershipCreateRequest(PackModel):
    """Add a member to a team."""

    variables: Annotated[
        TeamMembershipCreateVariables,
        Field(..., description="The membership to create."),
        Body(envelop=True),
    ]


class TeamMembershipUpdateInput(PackModel):
    """The fields ``teamMembershipUpdate`` changes. All optional."""

    owner: Optional[bool] = Field(None, description="Whether the user is the owner of the team.")
    sort_order: Optional[float] = Field(
        None, description="The position of the item in the users list."
    )

    @model_validator(mode="after")
    def _at_least_one_change(self) -> TeamMembershipUpdateInput:
        if not self.model_dump(exclude_none=True):
            raise ValueError("teamMembershipUpdate needs at least one field to change.")
        return self


class TeamMembershipUpdateVariables(PackModel):
    """Variables for the ``teamMembershipUpdate`` mutation."""

    id: str = Field(..., description="The identifier of the team membership to update.")
    input: TeamMembershipUpdateInput = Field(
        ..., description="A partial team membership object to update the team membership with."
    )


class TeamMembershipUpdateRequest(PackModel):
    """Change a team membership, such as making someone the team's owner."""

    variables: Annotated[
        TeamMembershipUpdateVariables,
        Field(..., description="The membership to update."),
        Body(envelop=True),
    ]


class TeamMembershipDeleteVariables(PackModel):
    """Variables for the ``teamMembershipDelete`` mutation."""

    id: str = Field(..., description="The identifier of the team membership to delete.")


class TeamMembershipDeleteRequest(PackModel):
    """Remove a member from a team."""

    variables: Annotated[
        TeamMembershipDeleteVariables,
        Field(..., description="The membership to remove."),
        Body(envelop=True),
    ]
