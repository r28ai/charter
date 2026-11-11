# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for Notion's block endpoints.

API Reference: https://developers.notion.com/reference/block
"""

from __future__ import annotations

from typing import Annotated, List, Literal, Optional

from pydantic import Field, model_validator

from charter.execution.schema import partial_of
from charter.packs.notion.types.blocks.models import (
    Block,
    BookmarkContent,
    CalloutContent,
    CodeContent,
    ColumnContent,
    EmptyContent,
    EquationBlockContent,
    HeadingContent,
    LinkToPageContent,
    ParagraphContent,
    SyncedBlockContent,
    TableOfContentsContent,
    TableRowContent,
    TemplateContent,
    TextBlockContent,
    ToDoContent,
)
from charter.packs.notion.types.common import (
    AfterBlockRef,
    ExternalFileData,
    FileUploadRef,
    PageWriteNotifications,
    PaginatedQuery,
    RichText,
    exactly_one_of,
)
from charter.types import Body, Path, Undocumented
from charter.types.model import PackModel

__all__ = [
    "BlocksRetrieveRequest",
    "BlocksUpdateRequest",
    "BlocksDeleteRequest",
    "BlocksChildrenListRequest",
    "BlocksChildrenAppendRequest",
]

BLOCK_ID = "The ID of the block."
BLOCK_OR_PAGE_ID = (
    "The ID of the block, or of a page — a page is the block its top-level content hangs from."
)


class BlocksRetrieveRequest(PackModel):
    """Retrieve a block.

    API Reference: https://developers.notion.com/reference/retrieve-a-block
    """

    block_id: Annotated[str, Field(..., description=BLOCK_ID), Path()]


# What an update takes, per kind, is what Notion's spec gives `PATCH /blocks/{id}`.
# It is not the create shape: no `children` (Notion: "A block's children CANNOT be
# directly updated with this endpoint"), no `table_width` ("Calls to the Update
# block endpoint to update `table_width` fail"), and rich text optional where the
# spec leaves it so, since a field that is not sent keeps its value. Derived with
# `partial_of` where only the requiredness differs, so the descriptions keep one
# home.
ParagraphUpdate = partial_of(ParagraphContent, name="ParagraphUpdate")
ToDoUpdate = partial_of(ToDoContent, name="ToDoUpdate")
CalloutUpdate = partial_of(CalloutContent, name="CalloutUpdate")
CodeUpdate = partial_of(CodeContent, name="CodeUpdate")
BookmarkUpdate = partial_of(BookmarkContent, name="BookmarkUpdate")


class MediaUpdate(PackModel):
    """New content for an image, a video, an audio clip or a PDF.

    API Reference: https://developers.notion.com/reference/update-a-block
    """

    external: Annotated[
        Optional[ExternalFileData],
        Field(None),
        Undocumented("A file hosted elsewhere, referenced by URL."),
    ] = None
    file_upload: Annotated[
        Optional[FileUploadRef],
        Field(None),
        Undocumented("A completed file upload to attach, referenced by its ID."),
    ] = None
    caption: Annotated[
        Optional[List[RichText]],
        Field(None, max_length=100),
        Undocumented("The caption shown beneath the media."),
    ] = None

    @model_validator(mode="after")
    def _one_source(self):
        if self.external is not None and self.file_upload is not None:
            raise ValueError("a file comes from `external` or `file_upload`, not both")
        return self


class FileUpdate(MediaUpdate):
    """New content for a file attachment.

    API Reference: https://developers.notion.com/reference/update-a-block
    """

    name: Annotated[
        Optional[str],
        Field(None, max_length=100),
        Undocumented("The name of the file, as shown in Notion."),
    ] = None


class EmbedUpdate(PackModel):
    """New content for an embed.

    API Reference: https://developers.notion.com/reference/update-a-block
    """

    url: Annotated[
        Optional[str],
        Field(None),
        Undocumented("The link to the embedded content."),
    ] = None
    file_upload: Annotated[
        Optional[FileUploadRef],
        Field(
            None,
        ),
        Undocumented(
            "A completed file upload to embed. An uploaded `.html` file becomes an HTML embed."
        ),
    ] = None
    caption: Annotated[
        Optional[List[RichText]],
        Field(None, max_length=100),
        Undocumented("The caption shown with the embed."),
    ] = None

    @model_validator(mode="after")
    def _one_source(self):
        if self.url is not None and self.file_upload is not None:
            raise ValueError("an embed takes `url` or `file_upload`, not both")
        return self


class TableUpdate(PackModel):
    """New settings for a table. Its width is fixed when it is created.

    API Reference: https://developers.notion.com/reference/update-a-block
    """

    has_column_header: Annotated[
        Optional[bool],
        Field(None),
        Undocumented("Whether the first row is styled as a header."),
    ] = None
    has_row_header: Annotated[
        Optional[bool],
        Field(None),
        Undocumented("Whether the first column is styled as a header."),
    ] = None


_UPDATABLE = (
    "paragraph",
    "heading_1",
    "heading_2",
    "heading_3",
    "heading_4",
    "bulleted_list_item",
    "numbered_list_item",
    "quote",
    "toggle",
    "to_do",
    "callout",
    "code",
    "template",
    "synced_block",
    "equation",
    "bookmark",
    "embed",
    "image",
    "video",
    "audio",
    "pdf",
    "file",
    "divider",
    "breadcrumb",
    "tab",
    "table_of_contents",
    "table",
    "table_row",
    "column",
    "link_to_page",
)


class BlockUpdateBody(PackModel):
    """The body of an update-block request.

    A block's own content, under the field named for its type. The type cannot be
    changed: send the field matching the block's existing type. Whatever is sent
    replaces that value — sending `rich_text` replaces the entire array rather than
    appending to it — and what is not sent is kept. Children are not editable
    here: append to the block instead.

    API Reference: https://developers.notion.com/reference/update-a-block
    """

    type: Annotated[
        Optional[Literal[_UPDATABLE]],  # type: ignore[valid-type]
        Field(  # type: ignore[valid-type]
            None
        ),
        Undocumented("The block's type. Notion infers it from the content field sent."),
    ] = None
    in_trash: Optional[bool] = Field(
        None,
        description="Whether the block is in the trash. False restores it.",
    )
    paragraph: Annotated[
        Optional[ParagraphUpdate],  # type: ignore[valid-type]
        Field(  # type: ignore[valid-type]
            None
        ),
        Undocumented("A paragraph of text."),
    ] = None
    heading_1: Annotated[
        Optional[HeadingContent],
        Field(None),
        Undocumented("A top-level heading."),
    ] = None
    heading_2: Annotated[
        Optional[HeadingContent],
        Field(None),
        Undocumented("A second-level heading."),
    ] = None
    heading_3: Annotated[
        Optional[HeadingContent],
        Field(None),
        Undocumented("A third-level heading."),
    ] = None
    heading_4: Annotated[
        Optional[HeadingContent],
        Field(None),
        Undocumented("A fourth-level heading."),
    ] = None
    bulleted_list_item: Annotated[
        Optional[TextBlockContent],
        Field(None),
        Undocumented("A bulleted list item."),
    ] = None
    numbered_list_item: Annotated[
        Optional[TextBlockContent],
        Field(None),
        Undocumented("A numbered list item."),
    ] = None
    quote: Annotated[
        Optional[TextBlockContent],
        Field(None),
        Undocumented("A quotation."),
    ] = None
    toggle: Annotated[
        Optional[TextBlockContent],
        Field(None),
        Undocumented("A toggle, which collapses the blocks beneath it."),
    ] = None
    to_do: Annotated[
        Optional[ToDoUpdate],  # type: ignore[valid-type]
        Field(  # type: ignore[valid-type]
            None
        ),
        Undocumented("A checklist item."),
    ] = None
    callout: Annotated[
        Optional[CalloutUpdate],  # type: ignore[valid-type]
        Field(  # type: ignore[valid-type]
            None
        ),
        Undocumented("A callout — text in a tinted box with an icon."),
    ] = None
    code: Annotated[
        Optional[CodeUpdate],  # type: ignore[valid-type]
        Field(  # type: ignore[valid-type]
            None
        ),
        Undocumented("A block of code."),
    ] = None
    template: Annotated[
        Optional[TemplateContent],
        Field(None),
        Undocumented("A template button. Deprecated by Notion."),
    ] = None
    synced_block: Annotated[
        Optional[SyncedBlockContent],
        Field(None),
        Undocumented("Content mirrored between two places."),
    ] = None
    equation: Annotated[
        Optional[EquationBlockContent],
        Field(None),
        Undocumented("A standalone LaTeX equation."),
    ] = None
    bookmark: Annotated[
        Optional[BookmarkUpdate],  # type: ignore[valid-type]
        Field(  # type: ignore[valid-type]
            None
        ),
        Undocumented("A link rendered as a bookmark card."),
    ] = None
    embed: Annotated[
        Optional[EmbedUpdate],
        Field(None),
        Undocumented("Third-party content rendered inline."),
    ] = None
    image: Annotated[
        Optional[MediaUpdate],
        Field(None),
        Undocumented("An image."),
    ] = None
    video: Annotated[
        Optional[MediaUpdate],
        Field(None),
        Undocumented("A video."),
    ] = None
    audio: Annotated[
        Optional[MediaUpdate],
        Field(None),
        Undocumented("An audio clip."),
    ] = None
    pdf: Annotated[
        Optional[MediaUpdate],
        Field(None),
        Undocumented("A PDF."),
    ] = None
    file: Annotated[
        Optional[FileUpdate],
        Field(None),
        Undocumented("A file attachment."),
    ] = None
    divider: Annotated[
        Optional[EmptyContent],
        Field(None),
        Undocumented("A horizontal rule. Send an empty object."),
    ] = None
    breadcrumb: Annotated[
        Optional[EmptyContent],
        Field(None),
        Undocumented("The page's ancestry. Send an empty object."),
    ] = None
    tab: Annotated[
        Optional[EmptyContent],
        Field(None),
        Undocumented("A set of tabs. Send an empty object."),
    ] = None
    table_of_contents: Annotated[
        Optional[TableOfContentsContent],
        Field(None),
        Undocumented("A table of contents built from the page's headings."),
    ] = None
    table: Annotated[
        Optional[TableUpdate],
        Field(None),
        Undocumented("A table's header settings."),
    ] = None
    table_row: Annotated[
        Optional[TableRowContent],
        Field(None),
        Undocumented("One row of a table."),
    ] = None
    column: Annotated[
        Optional[ColumnContent],
        Field(None),
        Undocumented("One column of a column list."),
    ] = None
    link_to_page: Annotated[
        Optional[LinkToPageContent],
        Field(None),
        Undocumented("A link to another page, database or comment."),
    ] = None

    @model_validator(mode="after")
    def _one_kind(self):
        return exactly_one_of(self, "type", _UPDATABLE)


class BlocksUpdateRequest(PackModel):
    """Update a block's content, or trash and restore it.

    API Reference: https://developers.notion.com/reference/update-a-block
    """

    block_id: Annotated[str, Field(..., description=BLOCK_ID), Path()]
    body: Annotated[BlockUpdateBody, Field(..., description="The content to replace."), Body()]


class BlocksDeleteRequest(PackModel):
    """Move a block to the trash.

    A soft delete: the block comes back with `in_trash` true and can be restored
    by updating it.

    API Reference: https://developers.notion.com/reference/delete-a-block
    """

    block_id: Annotated[str, Field(..., description=BLOCK_ID), Path()]


class BlocksChildrenListRequest(PaginatedQuery):
    """List a block's direct children.

    Only one level: a child that has children of its own reports `has_children`,
    and reading those is another call with that child's ID.

    API Reference: https://developers.notion.com/reference/get-block-children
    """

    block_id: Annotated[str, Field(..., description=BLOCK_OR_PAGE_ID), Path()]


class AppendPosition(PackModel):
    """Where appended blocks land among a block's existing children.

    Not a page's position: Notion spells these `start` and `end`, where a new page
    is placed at `page_start` or `page_end`.

    API Reference: https://developers.notion.com/reference/patch-block-children
    """

    type: Annotated[
        Literal["start", "end", "after_block"],
        Field(...),
        Undocumented("Where to insert the new blocks."),
    ]
    after_block: Annotated[
        Optional[AfterBlockRef],
        Field(
            None,
        ),
        Undocumented("The existing block to insert after, when `type` is `after_block`."),
    ] = None

    @model_validator(mode="after")
    def _placed(self):
        if self.type == "after_block" and self.after_block is None:
            raise ValueError("type='after_block' needs `after_block` naming the block to follow")
        if self.after_block is not None and self.type != "after_block":
            raise ValueError(f"`after_block` is not read when type is {self.type!r}")
        return self


class BlockChildrenAppendBody(PackModel):
    """The body of an append-children request.

    API Reference: https://developers.notion.com/reference/patch-block-children
    """

    children: List[Block] = Field(
        ...,
        max_length=100,
        description=(
            "The blocks to append. At most 100 per call, nested at most two levels "
            "deep — build deeper trees by appending to the blocks that come back."
        ),
    )
    position: Optional[AppendPosition] = Field(
        None,
        description=(
            "Where among the existing children the new blocks land. Appended to the "
            "end when absent."
        ),
    )
    notifications: Optional[PageWriteNotifications] = Field(
        None,
        description=(
            "Controls the notifications Notion sends people about this change. Set mode "
            'to "silent" to skip page update notifications, @mention notifications, and '
            'notifications to people added to a Person property, or "default" to use the '
            "standard behavior. Database automations, reminders, and connection webhooks "
            "still work as usual. Page history, page activity, and workspace audit logs "
            "still record the change."
        ),
    )


class BlocksChildrenAppendRequest(PackModel):
    """Append blocks to a block or a page.

    Append-only: this cannot move or reorder blocks that are already there.

    API Reference: https://developers.notion.com/reference/patch-block-children
    """

    block_id: Annotated[str, Field(..., description=BLOCK_OR_PAGE_ID), Path()]
    body: Annotated[
        BlockChildrenAppendBody, Field(..., description="The blocks to append."), Body()
    ]
