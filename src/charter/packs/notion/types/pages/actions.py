# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for Notion's page endpoints.

API Reference: https://developers.notion.com/reference/page
"""

from __future__ import annotations

from typing import Annotated, Dict, List, Literal, Optional

from pydantic import Field, model_validator

from charter.packs.notion.types.blocks.models import Block
from charter.packs.notion.types.common import (
    Cover,
    Icon,
    MoveParent,
    PageParent,
    PageWriteNotifications,
    Position,
    Template,
    UpdateTemplate,
    exactly_one_of,
)
from charter.packs.notion.types.pages.models import PagePropertyValue
from charter.types import Body, ConflictsWith, Gloss, Mode, Path, Query, Undocumented
from charter.types.model import PackModel

__all__ = [
    "PagesCreateRequest",
    "PagesRetrieveRequest",
    "PagesUpdateRequest",
    "PagesMoveRequest",
    "PagesRetrievePropertyItemRequest",
    "PagesRetrieveMarkdownRequest",
    "PagesUpdateMarkdownRequest",
]

PAGE_ID = "The ID of the page."

PROPERTIES = (
    "The values of the page's properties, keyed by property name or ID. A page "
    "whose parent is a data source must use that data source's schema; a page "
    "whose parent is another page has only `title`."
)


class PageCreateBody(PackModel):
    """The body of a create-page request.

    Content can arrive three ways and only one at a time: as `children` blocks,
    as a `markdown` string Notion parses, or from a `template`.

    API Reference: https://developers.notion.com/reference/post-page
    """

    parent: PageParent = Field(
        ...,
        description=(
            "Where the page is created: `page_id` for a subpage, or "
            "`data_source_id` to add a row to a database."
        ),
    )
    properties: Optional[Dict[str, PagePropertyValue]] = Field(None, description=PROPERTIES)
    icon: Optional[Icon] = Field(None, description="The page's icon.")
    cover: Optional[Cover] = Field(None, description="The page's cover image.")
    children: Annotated[
        Optional[List[Block]],
        Field(
            None,
            max_length=100,
            description=(
                "The content of the new page, as blocks. At most 100, and at most "
                "two levels of nesting — append the rest afterwards."
            ),
        ),
        ConflictsWith(
            "markdown",
            reason="Content comes from blocks or from Markdown, not both.",
        ),
    ]
    content: Annotated[
        Optional[List[Block]],
        Field(
            None,
            max_length=100,
            description="An alias for `children`. Send one or the other, not both.",
        ),
        ConflictsWith(
            "children",
            "markdown",
            reason="`content` and `children` are the same field under two names.",
        ),
    ]
    markdown: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Page content as Markdown, in the syntax set by `markdown_version`: "
                "Notion-flavored Markdown (`v2`, recommended) or enhanced markdown "
                "(`v1`, deprecated, the default on current Notion-Versions)."
            ),
        ),
        Gloss(
            "The content of the new page as Notion-flavored Markdown, which Notion "
            "parses into blocks. Newlines must be `\\n`."
        ),
    ]
    template: Annotated[
        Optional[Template],
        Field(
            None,
            description=(
                "A template to build the page from. Applying one is incompatible "
                "with supplying content directly."
            ),
        ),
        ConflictsWith(
            "children",
            "content",
            "markdown",
            reason="A template supplies the content itself.",
        ),
    ]
    position: Optional[Position] = Field(
        None, description="Where the content is placed within the page."
    )
    allow_async: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Set to true to receive an async_task response for markdown page "
                "creation. Only supported when markdown is provided."
            ),
        ),
        Gloss(
            "Whether a large `markdown` body may be parsed in the background. When "
            "true the call answers 202 with an async task to poll rather than the "
            "finished page."
        ),
    ] = None
    markdown_version: Optional[Literal["v1", "v2"]] = Field(
        None,
        description=(
            "The Markdown syntax to use. `v2` is Notion-flavored Markdown and is "
            "recommended. `v1` is enhanced markdown. It's deprecated. It's the default on "
            "current Notion-Versions. The next Notion-Version rejects `v1` with a `400` "
            "`validation_error`."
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


class PagesCreateRequest(PackModel):
    """Create a page.

    API Reference: https://developers.notion.com/reference/post-page
    """

    body: Annotated[PageCreateBody, Field(..., description="The page to create."), Body()]
    filter_properties: Annotated[
        Optional[List[str]],
        Field(
            None,
            max_length=100,
            description=(
                "Property names or IDs to include in each page's `properties` object. "
                "Other properties are left out."
            ),
        ),
        Query(),
        Gloss(
            "Property IDs to return on the page that comes back, instead of all of "
            "them. A page that does not have a listed property omits it."
        ),
    ]


class PagesRetrieveRequest(PackModel):
    """Retrieve a page.

    API Reference: https://developers.notion.com/reference/retrieve-a-page
    """

    page_id: Annotated[str, Field(..., description=PAGE_ID), Path()]
    filter_properties: Annotated[
        Optional[List[str]],
        Field(
            None,
            max_length=100,
            description=(
                "Property names or IDs to include in each page's `properties` object. "
                "Other properties are left out."
            ),
        ),
        Query(),
        Gloss("A page that does not have a listed property simply omits it."),
    ]


class PageUpdateBody(PackModel):
    """The body of an update-page request.

    Every field is optional: anything omitted is left unchanged. A page's parent
    cannot be changed here — see :class:`PagesMoveRequest`.

    API Reference: https://developers.notion.com/reference/patch-page
    """

    properties: Optional[Dict[str, PagePropertyValue]] = Field(
        None,
        description=(
            f"{PROPERTIES} Set a value to null to clear it. Leave the computed "
            "types out of the map entirely rather than sending them as null."
        ),
    )
    icon: Optional[Icon] = Field(None, description="The page's icon. Null removes it.")
    cover: Optional[Cover] = Field(None, description="The page's cover image. Null removes it.")
    in_trash: Optional[bool] = Field(
        None, description="Whether the page is in the trash. False restores it."
    )
    is_archived: Optional[bool] = Field(
        None,
        description=(
            "Whether the page is archived. `in_trash` is the field to reach for; "
            "this is the older spelling and the API still accepts it."
        ),
    )
    is_locked: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether the page should be locked from editing in the Notion app UI. "
                "If not provided, the locked state will not be updated."
            ),
        ),
        Gloss("It does not block writes through the API."),
    ] = None
    template: Optional[UpdateTemplate] = Field(None, description="A template to apply to the page.")
    erase_content: Optional[bool] = Field(
        None,
        description=(
            "Whether to erase all existing content from the page. When used with a "
            "template, the template content replaces the existing content. When "
            "used without a template, simply clears the page content."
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


class PagesUpdateRequest(PackModel):
    """Update a page's properties, icon, cover or trash state.

    API Reference: https://developers.notion.com/reference/patch-page
    """

    page_id: Annotated[str, Field(..., description=PAGE_ID), Path()]
    body: Annotated[PageUpdateBody, Field(..., description="The fields to change."), Body()]
    filter_properties: Annotated[
        Optional[List[str]],
        Field(
            None,
            max_length=100,
            description=(
                "Property names or IDs to include in each page's `properties` object. "
                "Other properties are left out."
            ),
        ),
        Query(),
        Gloss(
            "Property IDs to return on the page that comes back, instead of all of "
            "them. A page that does not have a listed property omits it."
        ),
    ]


class PageMoveBody(PackModel):
    """The body of a move-page request.

    API Reference: https://developers.notion.com/reference/move-page
    """

    parent: MoveParent = Field(..., description="The new parent of the page.")


class PagesMoveRequest(PackModel):
    """Move a page under a different parent.

    The update endpoint cannot change a parent; this is the one that can.

    API Reference: https://developers.notion.com/reference/move-page
    """

    page_id: Annotated[str, Field(..., description=PAGE_ID), Path()]
    body: Annotated[PageMoveBody, Field(..., description="The new parent."), Body()]


class PagesRetrievePropertyItemRequest(PackModel):
    """Retrieve one property value of a page, in full.

    A page object truncates the list-valued properties — title, rich text,
    relation and people — at 25 entries. This endpoint pages through all of them.

    API Reference: https://developers.notion.com/reference/retrieve-a-page-property
    """

    page_id: Annotated[str, Field(..., description=PAGE_ID), Path()]
    property_id: Annotated[
        str,
        Field(..., description="The ID or name of the property to retrieve."),
        Path(),
    ]
    start_cursor: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "A `next_cursor` from a previous response, for the properties that paginate."
            ),
        ),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=100, description="How many entries to return. Maximum 100."),
        Query(),
    ]


class PagesRetrieveMarkdownRequest(PackModel):
    """Retrieve a page's content as Markdown.

    Notion renders the block tree itself, which is the cheap way to read a page:
    one call and no recursion through `blocks_children_list`.

    API Reference: https://developers.notion.com/reference/retrieve-page-markdown
    """

    page_id: Annotated[str, Field(..., description=PAGE_ID), Path()]
    include_transcript: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to include meeting note transcripts. Defaults to false. When "
                "true, full transcripts are included; when false, a placeholder with "
                "the meeting note URL is shown instead."
            ),
        ),
        Query(),
    ]
    markdown_version: Annotated[
        Optional[Literal["v1", "v2"]],
        Field(
            None,
            description=(
                "The Markdown syntax to use. `v2` is Notion-flavored Markdown and is "
                "recommended. `v1` is enhanced markdown. It's deprecated. It's the default on "
                "current Notion-Versions. The next Notion-Version rejects `v1` with a `400` "
                "`validation_error`."
            ),
        ),
        Query(),
    ]


class ContentUpdate(PackModel):
    """One search-and-replace over a page's Markdown.

    API Reference: https://developers.notion.com/reference/update-page-markdown
    """

    old_str: Annotated[
        str,
        Field(
            ...,
            description=(
                "The existing content string to find and replace. Must exactly match "
                "the page content."
            ),
        ),
        Gloss(
            "It must match a unique stretch of the page, or the operation cannot "
            "tell which one you meant."
        ),
    ]
    new_str: str = Field(..., description="The new content string to replace old_str with.")
    replace_all_matches: Optional[bool] = Field(
        None,
        description=(
            "If true, replaces all occurrences of old_str. If false (default), the "
            "operation fails if there are multiple matches."
        ),
    )


class UpdateContentOp(PackModel):
    """Edit parts of a page, leaving the rest alone.

    API Reference: https://developers.notion.com/reference/update-page-markdown
    """

    content_updates: List[ContentUpdate] = Field(
        ...,
        description=(
            "An array of search-and-replace operations, each with old_str (content "
            "to find) and new_str (replacement content)."
        ),
    )
    allow_deleting_content: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Set to true to allow the operation to delete child pages or databases."
                " Defaults to false."
            ),
        ),
        Gloss(
            "Refused when absent, so a replacement that would remove one fails "
            "rather than doing it quietly."
        ),
    ] = None


class ReplaceContentOp(PackModel):
    """Replace a page's entire content.

    API Reference: https://developers.notion.com/reference/update-page-markdown
    """

    new_str: str = Field(
        ...,
        description=(
            "The new Markdown content to replace the entire page content, in the "
            "syntax set by `markdown_version`: Notion-flavored Markdown (`v2`, "
            "recommended) or enhanced markdown (`v1`, deprecated, the default on "
            "current Notion-Versions)."
        ),
    )
    allow_deleting_content: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Set to true to allow the operation to delete child pages or databases."
                " Defaults to false."
            ),
        ),
        Gloss("Refused when absent."),
    ] = None


class InsertPosition(PackModel):
    """Which end of the page content is inserted at.

    API Reference: https://developers.notion.com/reference/update-page-markdown
    """

    type: Literal["start", "end"] = Field(
        ..., description="Whether to prepend or append the content."
    )


class InsertContentOp(PackModel):
    """Add content without touching what is there.

    Deprecated by Notion in favour of `update_content`.

    API Reference: https://developers.notion.com/reference/update-page-markdown
    """

    content: str = Field(..., description="The Markdown to insert.")
    after: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                'Existing content to insert after, written as "start text...end '
                'text". Omit to append at the end of the page.'
            ),
        ),
        ConflictsWith("position", reason="Both say where the content goes."),
    ]
    position: Optional[InsertPosition] = Field(
        None, description="Insert at the start or the end of the page."
    )


class ReplaceContentRangeOp(PackModel):
    """Replace one stretch of a page.

    Deprecated by Notion in favour of `update_content`.

    API Reference: https://developers.notion.com/reference/update-page-markdown
    """

    content: str = Field(..., description="The Markdown that replaces the range.")
    content_range: str = Field(
        ...,
        description='The existing content to replace, written as "start text...end text".',
    )
    allow_deleting_content: Optional[bool] = Field(
        None,
        description="Whether the replacement may delete child pages or databases.",
    )


class PageMarkdownUpdateBody(PackModel):
    """The body of an update-page-markdown request.

    This is not a single field of Markdown: it is one of four operations, named
    by ``type``. Two of them Notion has deprecated in favour of
    ``update_content``, and they are marked ``Mode("disabled")`` so a model is
    offered the two that are current — they stay declared here because the API
    still accepts them and the schema is what documents that.

    API Reference: https://developers.notion.com/reference/update-page-markdown
    """

    type: Annotated[
        Literal["update_content", "replace_content", "insert_content", "replace_content_range"],
        Field(...),
        Undocumented("Which operation to perform, named again by its field."),
    ]
    markdown_version: Optional[Literal["v1", "v2"]] = Field(
        None,
        description=(
            "The Markdown syntax to use. `v2` is Notion-flavored Markdown and is "
            "recommended. `v1` is enhanced markdown. It's deprecated. It's the default on "
            "current Notion-Versions. The next Notion-Version rejects `v1` with a `400` "
            "`validation_error`."
        ),
    )
    update_content: Optional[UpdateContentOp] = Field(
        None, description="Update specific content using search-and-replace operations."
    )
    replace_content: Optional[ReplaceContentOp] = Field(
        None, description="Replace the entire page content with new markdown."
    )
    insert_content: Annotated[
        Optional[InsertContentOp],
        Field(None, description="Insert new content into the page. Deprecated."),
        Mode("disabled"),
    ]
    replace_content_range: Annotated[
        Optional[ReplaceContentRangeOp],
        Field(None, description="Replace a range of content in the page. Deprecated."),
        Mode("disabled"),
    ]
    allow_async: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Set to true to opt into receiving an async_task result when this "
                "update operation is accepted for background execution. If omitted or "
                "false, the endpoint keeps the existing synchronous response shape."
            ),
        ),
        Gloss(
            "Whether a large edit may run in the background, answering 202 with an "
            "async task to poll rather than the finished page."
        ),
    ] = None

    @model_validator(mode="after")
    def _one_operation(self):
        return exactly_one_of(
            self,
            "type",
            ("update_content", "replace_content", "insert_content", "replace_content_range"),
        )


class PagesUpdateMarkdownRequest(PackModel):
    """Replace a page's content with Markdown.

    API Reference: https://developers.notion.com/reference/update-page-markdown
    """

    page_id: Annotated[str, Field(..., description=PAGE_ID), Path()]
    body: Annotated[PageMarkdownUpdateBody, Field(..., description="The new content."), Body()]
