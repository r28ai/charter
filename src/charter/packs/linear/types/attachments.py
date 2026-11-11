# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for Linear's attachment operations.

An attachment links an issue to something outside Linear — a pull request, a
Slack thread, a Zendesk ticket, a URL. Linear deduplicates them by URL, so
creating an attachment whose ``url`` already exists on the issue updates that
attachment rather than adding a second one.

``attachmentsForURL`` is the reverse lookup, and is the tool to reach for when
the question is "is this PR already linked to an issue?".

**``title`` is required on update.** Linear's ``AttachmentUpdateInput`` declares
it non-null, so unlike every other update body in this pack, this one mandates a
field. That is the API's rule rather than an oversight here: read the attachment
first if you only mean to change its subtitle.

API Reference: https://linear.app/developers/attachments
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.linear.types.common import JSONObject, PageVariables, PaginationOrderBy
from charter.packs.linear.types.filters import AttachmentFilter
from charter.types import Body
from charter.types.model import PackModel

__all__ = [
    "AttachmentsListRequest",
    "AttachmentGetRequest",
    "AttachmentsForUrlRequest",
    "AttachmentCreateRequest",
    "AttachmentUpdateRequest",
    "AttachmentDeleteRequest",
]


class AttachmentsListVariables(PageVariables):
    """Variables for the ``attachments`` connection."""

    filter: Optional[AttachmentFilter] = Field(
        default=None, description="Filter returned attachments."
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


class AttachmentsListRequest(PackModel):
    """List attachments."""

    variables: Annotated[
        AttachmentsListVariables,
        Field(default_factory=AttachmentsListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class AttachmentGetVariables(PackModel):
    """Variables for the ``attachment`` query."""

    id: str = Field(..., description="The attachment's UUID.")


class AttachmentGetRequest(PackModel):
    """Get one attachment."""

    variables: Annotated[
        AttachmentGetVariables,
        Field(..., description="Which attachment to fetch."),
        Body(envelop=True),
    ]


class AttachmentsForUrlVariables(PageVariables):
    """Variables for the ``attachmentsForURL`` query."""

    url: str = Field(..., description="The attachment URL.")


class AttachmentsForUrlRequest(PackModel):
    """Find the attachments that link to a given URL."""

    variables: Annotated[
        AttachmentsForUrlVariables,
        Field(..., description="The URL to look up."),
        Body(envelop=True),
    ]


class AttachmentCreateInput(PackModel):
    """The input to ``attachmentCreate``.

    Creating an attachment whose ``url`` is already attached to the issue
    updates the existing one instead of adding a duplicate.
    """

    issue_id: str = Field(..., description="The issue to associate the attachment with.")
    title: str = Field(..., description="The attachment title.")
    url: str = Field(..., description="The attachment URL.")
    subtitle: Optional[str] = Field(None, description="The attachment subtitle.")
    icon_url: Optional[str] = Field(
        None,
        description=(
            "An icon url to display with the attachment. Should be of jpg or png "
            "format. Maximum of 1MB in size. Dimensions should be 20x20px for "
            "optimal display quality."
        ),
    )
    comment_body: Optional[str] = Field(
        None, description="Create a linked comment with markdown body."
    )
    group_by_source: Optional[bool] = Field(
        None,
        description=(
            "Indicates if attachments for the same source application should be "
            "grouped in the Linear UI."
        ),
    )
    metadata: Optional[JSONObject] = Field(
        None, description="Attachment metadata object with string and number values."
    )
    id: Optional[str] = Field(
        None,
        description=(
            "The identifier in UUID v4 format. If none is provided, the backend will generate one."
        ),
    )


class AttachmentCreateVariables(PackModel):
    """Variables for the ``attachmentCreate`` mutation."""

    input: AttachmentCreateInput = Field(..., description="The attachment object to create.")


class AttachmentCreateRequest(PackModel):
    """Link an issue to something outside Linear."""

    variables: Annotated[
        AttachmentCreateVariables,
        Field(..., description="The attachment to create."),
        Body(envelop=True),
    ]


class AttachmentUpdateInput(PackModel):
    """The fields ``attachmentUpdate`` changes.

    ``title`` is required — Linear declares it non-null on this input.
    """

    title: str = Field(..., description="The attachment title.")
    subtitle: Optional[str] = Field(None, description="The attachment subtitle.")
    icon_url: Optional[str] = Field(
        None,
        description=(
            "An icon url to display with the attachment. Should be of jpg or png "
            "format. Maximum of 1MB in size. Dimensions should be 20x20px for "
            "optimal display quality."
        ),
    )
    metadata: Optional[JSONObject] = Field(
        None, description="Attachment metadata object with string and number values."
    )


class AttachmentUpdateVariables(PackModel):
    """Variables for the ``attachmentUpdate`` mutation."""

    id: str = Field(..., description="The identifier of the attachment to update.")
    input: AttachmentUpdateInput = Field(
        ..., description="A partial attachment object to update the attachment with."
    )


class AttachmentUpdateRequest(PackModel):
    """Update an attachment."""

    variables: Annotated[
        AttachmentUpdateVariables,
        Field(..., description="The attachment to update."),
        Body(envelop=True),
    ]


class AttachmentDeleteVariables(PackModel):
    """Variables for the ``attachmentDelete`` mutation."""

    id: str = Field(..., description="The identifier of the attachment to delete.")


class AttachmentDeleteRequest(PackModel):
    """Remove an attachment."""

    variables: Annotated[
        AttachmentDeleteVariables,
        Field(..., description="The attachment to remove."),
        Body(envelop=True),
    ]
