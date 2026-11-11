# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for Linear's label operations.

Labels come in two kinds and they are different resources: ``issueLabels`` tag
issues, ``projectLabels`` tag projects. A label with no ``team_id`` belongs to
the whole workspace; one with a ``team_id`` belongs to that team alone.

Linear *retires* a label rather than deleting it where the label is still in
use, which is why ``issue_label_update`` carries ``retired_at``.

API Reference: https://linear.app/developers/graphql
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field, model_validator

from charter.packs.linear.types.common import PageVariables, PaginationOrderBy
from charter.packs.linear.types.filters import IssueLabelFilter
from charter.types import Body, Gloss
from charter.types.model import PackModel

__all__ = [
    "IssueLabelsListRequest",
    "IssueLabelGetRequest",
    "IssueLabelCreateRequest",
    "IssueLabelUpdateRequest",
    "IssueLabelDeleteRequest",
    "ProjectLabelsListRequest",
]


class IssueLabelsListVariables(PageVariables):
    """Variables for the ``issueLabels`` connection."""

    filter: Optional[IssueLabelFilter] = Field(
        default=None, description="Filter returned issue labels."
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


class IssueLabelsListRequest(PackModel):
    """List issue labels."""

    variables: Annotated[
        IssueLabelsListVariables,
        Field(default_factory=IssueLabelsListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class IssueLabelGetVariables(PackModel):
    """Variables for the ``issueLabel`` query."""

    id: str = Field(..., description="The identifier of the label to retrieve.")


class IssueLabelGetRequest(PackModel):
    """Get one issue label."""

    variables: Annotated[
        IssueLabelGetVariables,
        Field(..., description="Which label to fetch."),
        Body(envelop=True),
    ]


class IssueLabelCreateInput(PackModel):
    """The input to ``issueLabelCreate``."""

    name: str = Field(..., description="The name of the label.")
    color: Annotated[
        Optional[str],
        Field(None, description="The color of the label."),
        Gloss("The color of the label, as a hex string such as '#4ea7fc'."),
    ] = None
    description: Optional[str] = Field(None, description="The description of the label.")
    team_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The team associated with the label. If not given, the label will be "
                "associated with the entire workspace."
            ),
        ),
        Gloss("Omit it for a label the whole workspace can use."),
    ] = None
    parent_id: Optional[str] = Field(None, description="The identifier of the parent label.")
    is_group: Optional[bool] = Field(None, description="Whether the label is a group.")
    retired_at: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The time at which the label was retired. Set to null to restore a retired label."
            ),
        ),
        Gloss("This schema cannot send null — absent means unchanged."),
    ] = None
    id: Optional[str] = Field(
        None,
        description=(
            "The identifier in UUID v4 format. If none is provided, the backend will generate one."
        ),
    )


class IssueLabelCreateVariables(PackModel):
    """Variables for the ``issueLabelCreate`` mutation."""

    input: IssueLabelCreateInput = Field(..., description="The issue label to create.")


class IssueLabelCreateRequest(PackModel):
    """Create a label."""

    variables: Annotated[
        IssueLabelCreateVariables,
        Field(..., description="The label to create."),
        Body(envelop=True),
    ]


class IssueLabelUpdateInput(PackModel):
    """The fields ``issueLabelUpdate`` changes. All optional."""

    name: Optional[str] = Field(None, description="The name of the label.")
    color: Annotated[
        Optional[str],
        Field(None, description="The color of the label."),
        Gloss("The color of the label, as a hex string such as '#4ea7fc'."),
    ] = None
    description: Optional[str] = Field(None, description="The description of the label.")
    parent_id: Optional[str] = Field(None, description="The identifier of the parent label.")
    is_group: Optional[bool] = Field(None, description="Whether the label is a group.")
    retired_at: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The time at which the label was retired. Set to null to restore a retired label."
            ),
        ),
        Gloss(
            "The time at which the label was retired, as an ISO 8601 timestamp. "
            "Retiring keeps the label on the issues that already carry it while "
            "taking it out of the picker."
        ),
    ] = None

    @model_validator(mode="after")
    def _at_least_one_change(self) -> IssueLabelUpdateInput:
        if not self.model_dump(exclude_none=True):
            raise ValueError("issueLabelUpdate needs at least one field to change.")
        return self


class IssueLabelUpdateVariables(PackModel):
    """Variables for the ``issueLabelUpdate`` mutation."""

    id: str = Field(..., description="The identifier of the label to update.")
    input: IssueLabelUpdateInput = Field(..., description="A partial label object to update.")


class IssueLabelUpdateRequest(PackModel):
    """Update a label."""

    variables: Annotated[
        IssueLabelUpdateVariables,
        Field(..., description="The label to update."),
        Body(envelop=True),
    ]


class IssueLabelDeleteVariables(PackModel):
    """Variables for the ``issueLabelDelete`` mutation."""

    id: str = Field(..., description="The identifier of the label to delete.")


class IssueLabelDeleteRequest(PackModel):
    """Delete a label."""

    variables: Annotated[
        IssueLabelDeleteVariables,
        Field(..., description="The label to delete."),
        Body(envelop=True),
    ]


class ProjectLabelsListVariables(PageVariables):
    """Variables for the ``projectLabels`` connection."""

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


class ProjectLabelsListRequest(PackModel):
    """List the labels that tag projects."""

    variables: Annotated[
        ProjectLabelsListVariables,
        Field(default_factory=ProjectLabelsListVariables, description="Paging."),
        Body(envelop=True),
    ]
