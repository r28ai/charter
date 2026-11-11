# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for Linear's issue operations.

An issue is the unit of work in Linear, and almost everything else in this pack
hangs off one. The operations here cover reading, writing, filing, labelling,
subscribing, linking and archiving.

API Reference: https://linear.app/developers/graphql
"""

from __future__ import annotations

from typing import Annotated, List, Literal, Optional

from pydantic import Field, model_validator

from charter.packs.linear.types.common import (
    PRIORITY_DESCRIPTION,
    PageVariables,
    PaginationOrderBy,
    Priority,
    SlaDayCountType,
)
from charter.packs.linear.types.filters import IssueFilter
from charter.types import Body, Gloss
from charter.types.model import PackModel

__all__ = [
    "IssuesListRequest",
    "IssueGetRequest",
    "IssueCreateRequest",
    "IssueUpdateRequest",
    "IssueDeleteRequest",
    "IssueArchiveRequest",
    "IssueUnarchiveRequest",
    "IssueAddLabelRequest",
    "IssueRemoveLabelRequest",
    "IssueSubscribeRequest",
    "IssueUnsubscribeRequest",
    "IssueBatchUpdateRequest",
    "IssueRelationsListRequest",
    "IssueRelationGetRequest",
    "IssueRelationCreateRequest",
    "IssueRelationUpdateRequest",
    "IssueRelationDeleteRequest",
    "IssueRelationType",
]


IssueRelationType = Literal["blocks", "duplicate", "related", "similar"]
"""How two issues are linked. ``blocks`` is directional — the issue named in
``issue_id`` blocks the one in ``related_issue_id``."""


# -----------------------------------------------------
# reading
# -----------------------------------------------------


class IssuesListVariables(PageVariables):
    """Variables for the ``issues`` connection."""

    filter: Annotated[
        Optional[IssueFilter],
        Field(default=None, description="Filter returned issues."),
        Gloss("Conditions combine with AND."),
    ] = None
    order_by: Optional[PaginationOrderBy] = Field(
        default=None,
        description=(
            "By which field should the pagination order by. Available options are "
            "createdAt (default) and updatedAt."
        ),
    )
    include_archived: Optional[bool] = Field(
        default=None, description="Should archived resources be included (default: false)"
    )


class IssuesListRequest(PackModel):
    """List issues, optionally filtered.

    API Reference: https://linear.app/developers/filtering
    """

    variables: Annotated[
        IssuesListVariables,
        Field(default_factory=IssuesListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class IssueGetVariables(PackModel):
    """Variables for the ``issue`` query."""

    id: Annotated[
        str,
        Field(
            ...,
            description="The identifier of the issue to retrieve.",
        ),
        Gloss(
            "The issue's UUID, or its human identifier such as 'ENG-123'. Both are accepted here."
        ),
    ]


class IssueGetRequest(PackModel):
    """Get one issue, with its comments."""

    variables: Annotated[
        IssueGetVariables,
        Field(..., description="Which issue to fetch."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# writing
# -----------------------------------------------------


class IssueCreateInput(PackModel):
    """The input to ``issueCreate``.

    API Reference: https://linear.app/developers/graphql
    """

    team_id: Annotated[
        str,
        Field(
            ...,
            description="The identifier of the team associated with the issue. Required.",
        ),
        Gloss(
            "UUID of the team the issue belongs to. Use `teams_list` to resolve a "
            "team key such as 'ENG' to its UUID."
        ),
    ]
    title: str = Field(..., description="The issue title.")
    description: Optional[str] = Field(
        None, description="The issue description in markdown format."
    )
    assignee_id: Annotated[
        Optional[str],
        Field(
            None,
            description="The identifier of the user to assign the issue to.",
        ),
        Gloss("Use `users_list` to resolve a name."),
    ] = None
    priority: Optional[Priority] = Field(None, description=PRIORITY_DESCRIPTION)
    state_id: Annotated[
        Optional[str],
        Field(
            None,
            description="The team state of the issue.",
        ),
        Gloss(
            "Use `workflow_states_list` to resolve a state name such as 'In "
            "Progress'. Omit to use the team's default."
        ),
    ] = None
    label_ids: Optional[List[str]] = Field(
        None, description="The identifiers of the issue labels associated with this ticket."
    )
    project_id: Optional[str] = Field(None, description="The project associated with the issue.")
    project_milestone_id: Optional[str] = Field(
        None, description="The project milestone associated with the issue."
    )
    cycle_id: Optional[str] = Field(None, description="The cycle associated with the issue.")
    parent_id: Optional[str] = Field(
        None,
        description=(
            "The identifier of the parent issue. Can be a UUID or issue identifier "
            "(e.g., 'LIN-123')."
        ),
    )
    subscriber_ids: Optional[List[str]] = Field(
        None, description="The identifiers of the users subscribing to this ticket."
    )
    estimate: Optional[int] = Field(None, description="The estimated complexity of the issue.")
    due_date: Optional[str] = Field(None, description="The date at which the issue is due.")
    sort_order: Optional[float] = Field(
        None, description="The position of the issue related to other issues."
    )
    priority_sort_order: Optional[float] = Field(
        None,
        description="The position of the issue related to other issues, when ordered by priority.",
    )
    sub_issue_sort_order: Optional[float] = Field(
        None, description="The position of the issue in parent's sub-issue list."
    )
    preserve_sort_order_on_create: Optional[bool] = Field(
        None, description="Whether the passed sort order should be preserved."
    )
    delegate_id: Optional[str] = Field(
        None, description="The identifier of the agent user to delegate the issue to."
    )
    sla_type: Optional[SlaDayCountType] = Field(
        None,
        description=(
            "The SLA day count type for the issue. Whether SLA should be business "
            "days only or calendar days (default)."
        ),
    )
    template_id: Optional[str] = Field(
        None,
        description=(
            "The identifier of a template the issue should be created from. If "
            "other values are provided in the input, they will override template "
            "values."
        ),
    )
    last_applied_template_id: Optional[str] = Field(
        None, description="The ID of the last template applied to the issue."
    )
    use_default_template: Optional[bool] = Field(
        None,
        description=(
            "Whether to use the default template for the team. When set to true, "
            "the default template of this team based on user's membership will "
            "be applied."
        ),
    )
    source_comment_id: Optional[str] = Field(
        None, description="The comment the issue is created from."
    )
    reference_comment_id: Optional[str] = Field(
        None, description="The comment the issue is referencing."
    )
    release_ids: Optional[List[str]] = Field(
        None, description="The identifiers of the releases to associate with this issue."
    )
    created_at: Optional[str] = Field(
        None,
        description=(
            "The time at which the issue was created (e.g. if importing from "
            "another system). Must be a time in the past. If none is provided, "
            "the backend will generate the time as now."
        ),
    )
    completed_at: Optional[str] = Field(
        None,
        description=(
            "The time at which the issue was completed (e.g. if importing from "
            "another system). Must be a time in the past and after createdAt. "
            "Cannot be provided with an incompatible workflow state."
        ),
    )
    id: Optional[str] = Field(
        None,
        description=(
            "The identifier in UUID v4 format. If none is provided, the backend will generate one."
        ),
    )


class IssueCreateVariables(PackModel):
    """Variables for the ``issueCreate`` mutation."""

    input: IssueCreateInput = Field(..., description="The issue object to create.")


class IssueCreateRequest(PackModel):
    """Create an issue."""

    variables: Annotated[
        IssueCreateVariables,
        Field(..., description="The issue to create."),
        Body(envelop=True),
    ]


class IssueUpdateInput(PackModel):
    """The input to ``issueUpdate``. Every field is optional.

    Labels can be changed two ways, and they mean different things:
    ``label_ids`` *replaces* the issue's labels, while ``added_label_ids`` and
    ``removed_label_ids`` adjust the set that is already there. Prefer the
    additive pair unless you genuinely mean to overwrite.

    API Reference: https://linear.app/developers/graphql
    """

    title: Optional[str] = Field(None, description="The issue title.")
    description: Optional[str] = Field(
        None,
        description="The issue description in markdown format. Replaces the existing one.",
    )
    assignee_id: Optional[str] = Field(
        None, description="The identifier of the user to assign the issue to."
    )
    priority: Optional[Priority] = Field(None, description=PRIORITY_DESCRIPTION)
    state_id: Annotated[
        Optional[str],
        Field(
            None,
            description="The team state of the issue.",
        ),
        Gloss(
            "This is how an issue is closed: move it to a state whose type is "
            "'completed' or 'canceled'."
        ),
    ] = None
    label_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description="The identifiers of the issue labels associated with this ticket.",
        ),
        Gloss("This *replaces* the issue's labels; use `added_label_ids` to add to them instead."),
    ] = None
    added_label_ids: Optional[List[str]] = Field(
        None, description="The identifiers of the issue labels to be added to this issue."
    )
    removed_label_ids: Optional[List[str]] = Field(
        None,
        description="The identifiers of the issue labels to be removed from this issue.",
    )
    team_id: Optional[str] = Field(
        None, description="The identifier of the team associated with the issue."
    )
    project_id: Optional[str] = Field(None, description="The project associated with the issue.")
    project_milestone_id: Optional[str] = Field(
        None, description="The project milestone associated with the issue."
    )
    cycle_id: Optional[str] = Field(None, description="The cycle associated with the issue.")
    parent_id: Optional[str] = Field(None, description="The identifier of the parent issue.")
    subscriber_ids: Optional[List[str]] = Field(
        None, description="The identifiers of the users subscribing to this ticket."
    )
    estimate: Optional[int] = Field(None, description="The estimated complexity of the issue.")
    due_date: Optional[str] = Field(None, description="The date at which the issue is due.")
    snoozed_until_at: Annotated[
        Optional[str],
        Field(None, description="The time until which the issue will be snoozed in Triage view."),
        Gloss("The time until which the issue is snoozed, as an ISO 8601 timestamp."),
    ] = None
    snoozed_by_id: Optional[str] = Field(
        None, description="The identifier of the user who snoozed the issue."
    )
    delegate_id: Optional[str] = Field(
        None, description="The identifier of the agent user to delegate the issue to."
    )
    trashed: Optional[bool] = Field(
        None,
        description=(
            "Whether the issue has been trashed. Set to true to trash, or null to restore."
        ),
    )
    sort_order: Optional[float] = Field(
        None, description="The position of the issue related to other issues."
    )
    priority_sort_order: Optional[float] = Field(
        None,
        description="The position of the issue related to other issues, when ordered by priority.",
    )
    sub_issue_sort_order: Optional[float] = Field(
        None, description="The position of the issue in parent's sub-issue list."
    )
    sla_type: Optional[SlaDayCountType] = Field(
        None,
        description=(
            "The SLA day count type for the issue. Whether SLA should be business "
            "days only or calendar days (default)."
        ),
    )
    last_applied_template_id: Optional[str] = Field(
        None, description="The ID of the last template applied to the issue."
    )
    release_ids: Optional[List[str]] = Field(
        None, description="The identifiers of the releases associated with this issue."
    )
    added_release_ids: Optional[List[str]] = Field(
        None, description="The identifiers of the releases to be added to this issue."
    )
    removed_release_ids: Optional[List[str]] = Field(
        None,
        description="The identifiers of the releases to be removed from this issue.",
    )
    auto_closed_by_parent_closing: Optional[bool] = Field(
        None,
        description=(
            "Whether the issue was automatically closed because its parent issue was closed."
        ),
    )
    inherits_shared_access: Optional[bool] = Field(
        None,
        description=("Whether this issue should inherit shared access from its parent issue."),
    )

    @model_validator(mode="after")
    def _at_least_one_change(self) -> IssueUpdateInput:
        if not self.model_dump(exclude_none=True):
            raise ValueError(
                "issueUpdate needs at least one field to change; an empty input "
                "would send a mutation that does nothing."
            )
        return self


class IssueUpdateVariables(PackModel):
    """Variables for the ``issueUpdate`` mutation."""

    id: str = Field(..., description="The identifier of the issue to update.")
    input: IssueUpdateInput = Field(
        ..., description="A partial issue object to update the issue with."
    )


class IssueUpdateRequest(PackModel):
    """Update an issue."""

    variables: Annotated[
        IssueUpdateVariables,
        Field(..., description="Which issue to update, and how."),
        Body(envelop=True),
    ]


class IssueBatchUpdateVariables(PackModel):
    """Variables for the ``issueBatchUpdate`` mutation."""

    ids: Annotated[
        List[str],
        Field(
            ...,
            min_length=1,
            description="The id's of the issues to update. Can't be more than 50 at a time.",
        ),
        Gloss("These must be UUIDs, not identifiers such as 'ENG-123'."),
    ]
    input: IssueUpdateInput = Field(
        ..., description="A partial issue object to update the issues with."
    )


class IssueBatchUpdateRequest(PackModel):
    """Apply the same change to many issues at once."""

    variables: Annotated[
        IssueBatchUpdateVariables,
        Field(..., description="Which issues to update, and how."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# removing
# -----------------------------------------------------


class IssueDeleteVariables(PackModel):
    """Variables for the ``issueDelete`` mutation.

    Linear's delete is a *trash*, not an erasure: the issue leaves the active
    lists and can be restored. ``permanently_delete`` is the irreversible one,
    which is why it is absent by default rather than carrying the API's own
    documented value.
    """

    id: str = Field(..., description="The identifier of the issue to delete.")
    permanently_delete: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to permanently delete the issue and skip the grace period of "
                "30 days. Available only to admins!"
            ),
        ),
        Gloss(
            "Permanently delete the issue instead of moving it to the trash. This "
            "cannot be undone. Absent, the issue is trashed and can be restored."
        ),
    ] = None


class IssueDeleteRequest(PackModel):
    """Move an issue to the trash, or permanently delete it."""

    variables: Annotated[
        IssueDeleteVariables,
        Field(..., description="The issue to delete."),
        Body(envelop=True),
    ]


class IssueArchiveVariables(PackModel):
    """Variables for the ``issueArchive`` mutation."""

    id: str = Field(..., description="The identifier of the issue to archive.")
    trash: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to trash the issue and its sub-issues.",
        ),
        Gloss(
            "Send the issue to the trash as well as archiving it. Absent, it is "
            "archived and stays findable."
        ),
    ] = None


class IssueArchiveRequest(PackModel):
    """Archive an issue."""

    variables: Annotated[
        IssueArchiveVariables,
        Field(..., description="The issue to archive."),
        Body(envelop=True),
    ]


class IssueUnarchiveVariables(PackModel):
    """Variables for the ``issueUnarchive`` mutation."""

    id: str = Field(..., description="The identifier of the issue to unarchive.")


class IssueUnarchiveRequest(PackModel):
    """Restore an archived issue."""

    variables: Annotated[
        IssueUnarchiveVariables,
        Field(..., description="The issue to restore."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# labels and subscribers on one issue
# -----------------------------------------------------


class IssueLabelLinkVariables(PackModel):
    """Variables for ``issueAddLabel`` and ``issueRemoveLabel``."""

    id: str = Field(..., description="The identifier of the issue to add the label to.")
    label_id: str = Field(..., description="The identifier of the label to add.")


class IssueAddLabelRequest(PackModel):
    """Add one label to an issue."""

    variables: Annotated[
        IssueLabelLinkVariables,
        Field(..., description="The issue and the label."),
        Body(envelop=True),
    ]


class IssueRemoveLabelRequest(PackModel):
    """Remove one label from an issue."""

    variables: Annotated[
        IssueLabelLinkVariables,
        Field(..., description="The issue and the label."),
        Body(envelop=True),
    ]


class IssueSubscriptionVariables(PackModel):
    """Variables for ``issueSubscribe`` and ``issueUnsubscribe``.

    The user is named by UUID or by email; giving neither acts on the
    authenticated user.
    """

    id: str = Field(..., description="The identifier of the issue to subscribe to.")
    user_id: Annotated[
        Optional[str],
        Field(
            None,
            description="The identifier of the user to subscribe, default is the current user.",
        ),
        Gloss("Omit both this and `user_email` to act on the authenticated user."),
    ] = None
    user_email: Optional[str] = Field(
        None, description="The email of the user to subscribe, default is the current user."
    )

    @model_validator(mode="after")
    def _one_way_of_naming_the_user(self) -> IssueSubscriptionVariables:
        if self.user_id is not None and self.user_email is not None:
            raise ValueError("Name the user by `user_id` or by `user_email`, not both.")
        return self


class IssueSubscribeRequest(PackModel):
    """Subscribe a user to an issue's updates."""

    variables: Annotated[
        IssueSubscriptionVariables,
        Field(..., description="The issue, and who to subscribe."),
        Body(envelop=True),
    ]


class IssueUnsubscribeRequest(PackModel):
    """Unsubscribe a user from an issue's updates."""

    variables: Annotated[
        IssueSubscriptionVariables,
        Field(..., description="The issue, and who to unsubscribe."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# relations between issues
# -----------------------------------------------------


class IssueRelationsListVariables(PageVariables):
    """Variables for the ``issueRelations`` connection."""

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


class IssueRelationsListRequest(PackModel):
    """List the links between issues."""

    variables: Annotated[
        IssueRelationsListVariables,
        Field(default_factory=IssueRelationsListVariables, description="Paging."),
        Body(envelop=True),
    ]


class IssueRelationGetVariables(PackModel):
    """Variables for the ``issueRelation`` query."""

    id: str = Field(..., description="The identifier of the issue relation to retrieve.")


class IssueRelationGetRequest(PackModel):
    """Get one issue relation."""

    variables: Annotated[
        IssueRelationGetVariables,
        Field(..., description="Which relation to fetch."),
        Body(envelop=True),
    ]


class IssueRelationCreateInput(PackModel):
    """The input to ``issueRelationCreate``.

    ``blocks`` and ``duplicate`` are directional: the issue in ``issue_id`` is
    the one doing the blocking, or the one that is the duplicate.
    """

    issue_id: str = Field(..., description="The identifier of the issue that is related.")
    related_issue_id: str = Field(..., description="The identifier of the related issue.")
    type: IssueRelationType = Field(
        ..., description="The type of relation of the issue to the related issue."
    )
    id: Optional[str] = Field(
        None,
        description=(
            "The identifier in UUID v4 format. If none is provided, the backend will generate one."
        ),
    )


class IssueRelationCreateVariables(PackModel):
    """Variables for the ``issueRelationCreate`` mutation."""

    input: IssueRelationCreateInput = Field(..., description="The issue relation to create.")


class IssueRelationCreateRequest(PackModel):
    """Link two issues."""

    variables: Annotated[
        IssueRelationCreateVariables,
        Field(..., description="The relation to create."),
        Body(envelop=True),
    ]


class IssueRelationUpdateInput(PackModel):
    """The fields ``issueRelationUpdate`` changes. All optional."""

    issue_id: Optional[str] = Field(
        None, description="The identifier of the issue that is related."
    )
    related_issue_id: Optional[str] = Field(
        None, description="The identifier of the related issue."
    )
    type: Optional[IssueRelationType] = Field(
        None, description="The type of relation of the issue to the related issue."
    )

    @model_validator(mode="after")
    def _at_least_one_change(self) -> IssueRelationUpdateInput:
        if not self.model_dump(exclude_none=True):
            raise ValueError("issueRelationUpdate needs at least one field to change.")
        return self


class IssueRelationUpdateVariables(PackModel):
    """Variables for the ``issueRelationUpdate`` mutation."""

    id: str = Field(..., description="The identifier of the issue relation to update.")
    input: IssueRelationUpdateInput = Field(
        ..., description="The properties of the issue relation to update."
    )


class IssueRelationUpdateRequest(PackModel):
    """Change how two issues are linked."""

    variables: Annotated[
        IssueRelationUpdateVariables,
        Field(..., description="The relation to update."),
        Body(envelop=True),
    ]


class IssueRelationDeleteVariables(PackModel):
    """Variables for the ``issueRelationDelete`` mutation."""

    id: str = Field(..., description="The identifier of the issue relation to delete.")


class IssueRelationDeleteRequest(PackModel):
    """Unlink two issues."""

    variables: Annotated[
        IssueRelationDeleteVariables,
        Field(..., description="The relation to remove."),
        Body(envelop=True),
    ]
