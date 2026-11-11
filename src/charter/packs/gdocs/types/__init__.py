# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for the Google Docs pack.

Three endpoints, one of which — ``batchUpdate`` — carries the whole editing
surface of Google Docs as a union of thirty-three request types. That union
lives in :mod:`~charter.packs.gdocs.types.requests`.

API Reference: https://developers.google.com/workspace/docs/api/reference/rest/v1/documents
"""

from __future__ import annotations

from typing import Annotated, List, Literal, Optional

from pydantic import Field, model_validator

from charter.packs.gdocs.types.requests import Request
from charter.types import Body, Gloss, Path, Query, Undocumented
from charter.types.model import PackModel

__all__ = [
    "Request",
    "WriteControl",
    "SuggestionsViewMode",
    "DocumentsGetRequest",
    "DocumentsCreateRequest",
    "DocumentsBatchUpdateRequest",
    "BatchUpdateBody",
    "DocumentsCreateBody",
]


SuggestionsViewMode = Literal[
    "DEFAULT_FOR_CURRENT_ACCESS",
    "SUGGESTIONS_INLINE",
    "PREVIEW_SUGGESTIONS_ACCEPTED",
    "PREVIEW_WITHOUT_SUGGESTIONS",
]
"""How suggested edits are rendered in a fetched document.

API Reference: https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/get
"""


CommentsViewMode = Literal[
    "COMMENTS_VIEW_MODE_UNSPECIFIED",
    "COMMENTS_VIEW_MODE_DEFAULT_FOR_CURRENT_ACCESS",
    "COMMENTS_VIEW_MODE_OMITTED",
    "COMMENTS_VIEW_MODE_INCLUDED",
]
"""Whether a fetched document carries its comments.

API Reference: https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/get
"""


class WriteControl(PackModel):
    """Optimistic concurrency for a batch update.

    Set ``required_revision_id`` to make the write conditional: if the document
    has moved on, the API answers 400 rather than applying edits to something
    that is no longer what you read. Without it, updates apply to whatever the
    latest revision happens to be — which is the right default for a single
    writer and the wrong one for an agent racing a human.

    API Reference: https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/batchUpdate#WriteControl
    """

    required_revision_id: Annotated[
        Optional[str],
        Field(
            default=None,
            description=(
                "The optional revision ID of the document the write request is applied "
                "to. If this is not the latest revision of the document, the request is"
                " not processed and returns a 400 bad request error."
            ),
        ),
        Gloss("Obtain it from `revisionId` on a document you fetched."),
    ] = None
    target_revision_id: Annotated[
        Optional[str],
        Field(
            default=None,
            description=(
                "The optional target revision ID of the document the write request is applied to."
            ),
        ),
        Gloss(
            "The request is applied to the latest revision, with any changes made "
            "since the target revision transformed onto it rather than rejected. "
            "Mutually exclusive with requiredRevisionId."
        ),
    ] = None


class DocumentsGetRequest(PackModel):
    """Fetch a document's content.

    API Reference: https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/get
    """

    document_id: Annotated[
        str,
        Field(
            ...,
            description="The ID of the document to retrieve.",
        ),
        Path(),
        Gloss("This is the long string in the document's URL, between `/d/` and `/edit`."),
    ]
    suggestions_view_mode: Annotated[
        Optional[SuggestionsViewMode],
        Field(
            None,
            description=(
                "The suggestions view mode to apply to the document. This allows "
                "viewing the document with all suggestions inline, accepted or "
                "rejected. If one is not specified, DEFAULT_FOR_CURRENT_ACCESS is used."
            ),
        ),
        Query(),
    ]
    include_tabs_content: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to populate the `Document.tabs` field instead of the text "
                "content fields like `body` and `documentStyle` on `Document`."
            ),
        ),
        Query(),
        Gloss(
            "When true, content is returned in the `tabs` field, covering every tab"
            " in the document. When false or omitted, only the first tab's content "
            "is returned, in the legacy top-level `body` field."
        ),
    ] = None
    comments_view_mode: Annotated[
        Optional[CommentsViewMode],
        Field(
            None,
            description=(
                "The comments view mode to apply to the document. This allows viewing the "
                "document with comments omitted or included. If one is not specified, "
                "COMMENTS_VIEW_MODE_OMITTED is used. If you set comments_view_mode to any "
                "value, you must also set include_tabs_content to `true` or use a field mask "
                "that references the Document.tabs field (or any subfield). If you set "
                "comments_view_mode to COMMENTS_VIEW_MODE_INCLUDED, you must also explicitly "
                "set suggestions_view_mode to SUGGESTIONS_INLINE. If you set "
                "comments_view_mode to COMMENTS_VIEW_MODE_INCLUDED or "
                "COMMENTS_VIEW_MODE_DEFAULT_FOR_CURRENT_ACCESS, you may not set "
                "suggestions_view_mode to PREVIEW_WITHOUT_SUGGESTIONS or "
                "PREVIEW_SUGGESTIONS_ACCEPTED."
            ),
        ),
        Query(),
    ]

    @model_validator(mode="after")
    def _comments_need_tabs_and_inline_suggestions(self):
        """The three rules Google states for ``commentsViewMode``, each a 400 otherwise.

        The field-mask alternative to ``include_tabs_content`` is not offered here:
        the tool has no ``fields`` parameter, so the flag is the only way.
        """
        mode = self.comments_view_mode
        if mode is None:
            return self
        if self.include_tabs_content is not True:
            raise ValueError("comments_view_mode needs include_tabs_content set to true.")
        if mode == "COMMENTS_VIEW_MODE_INCLUDED" and (
            self.suggestions_view_mode != "SUGGESTIONS_INLINE"
        ):
            raise ValueError(
                "comments_view_mode COMMENTS_VIEW_MODE_INCLUDED needs suggestions_view_mode "
                "set to SUGGESTIONS_INLINE."
            )
        if mode in (
            "COMMENTS_VIEW_MODE_INCLUDED",
            "COMMENTS_VIEW_MODE_DEFAULT_FOR_CURRENT_ACCESS",
        ) and self.suggestions_view_mode in (
            "PREVIEW_WITHOUT_SUGGESTIONS",
            "PREVIEW_SUGGESTIONS_ACCEPTED",
        ):
            raise ValueError(
                f"comments_view_mode {mode} cannot be combined with suggestions_view_mode "
                f"{self.suggestions_view_mode}."
            )
        return self


class DocumentsCreateBody(PackModel):
    """The body of a create-document request.

    Only ``title`` is honoured. Google's own reference is explicit about this:
    the request takes a full Document, and every field except the title is
    ignored. Modelling the rest would advertise capabilities the endpoint does
    not have — to add content, create the document and then call
    ``documents_batch_update``.

    API Reference: https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/create
    """

    title: Annotated[
        Optional[str],
        Field(
            default=None,
            description="The title of the document.",
        ),
        Gloss("This is the only field documents.create honours; the document is created empty."),
    ] = None


class DocumentsCreateRequest(PackModel):
    """Create a blank document.

    API Reference: https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/create
    """

    body: Annotated[
        DocumentsCreateBody,
        Field(
            default_factory=DocumentsCreateBody,
        ),
        Body(),
        Undocumented("The document to create. Only the title is honoured."),
    ]


class BatchUpdateBody(PackModel):
    """The body of a batch-update request.

    API Reference: https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/batchUpdate
    """

    requests: Annotated[
        List[Request],
        Field(
            ...,
            description="A list of updates to apply to the document.",
        ),
        Gloss(
            "The edits to apply, in order. Each entry sets exactly one kind of "
            "request. Note that edits are applied sequentially and indices shift as"
            " they are: when inserting several pieces of text by index, order the "
            "requests back-to-front so that earlier insertions do not move the "
            "positions later ones refer to."
        ),
    ]
    write_control: Annotated[
        Optional[WriteControl],
        Field(
            default=None,
            description="Provides control over how write requests are executed.",
        ),
        Gloss(
            "Optional concurrency control. Set requiredRevisionId to refuse the "
            "write if the document has changed since it was read."
        ),
    ] = None


class DocumentsBatchUpdateRequest(PackModel):
    """Apply a list of edits to a document.

    API Reference: https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/batchUpdate
    """

    document_id: Annotated[
        str,
        Field(..., description="The ID of the document to update."),
        Path(),
    ]
    body: Annotated[
        BatchUpdateBody,
        Field(...),
        Body(),
        Undocumented("The edits to apply."),
    ]
