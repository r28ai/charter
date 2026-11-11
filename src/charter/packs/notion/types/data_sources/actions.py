# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for Notion's data source endpoints.

API Reference: https://developers.notion.com/reference/data-source
"""

from __future__ import annotations

from typing import Annotated, Dict, List, Literal, Optional

from pydantic import Field

from charter.packs.notion.types.common import Icon, PaginatedQuery, RichText
from charter.packs.notion.types.data_sources.models import (
    Filter,
    PropertyConfiguration,
    PropertyUpdate,
    Sort,
)
from charter.types import Body, Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "DataSourcesCreateRequest",
    "DataSourcesRetrieveRequest",
    "DataSourcesUpdateRequest",
    "DataSourcesQueryRequest",
    "DataSourcesTemplatesListRequest",
]

DATA_SOURCE_ID = "The ID of the data source."


class DataSourceParent(PackModel):
    """The database a data source belongs to.

    API Reference: https://developers.notion.com/reference/update-a-data-source
    """

    type: Optional[Literal["database_id"]] = Field(None, description="Always `database_id`.")
    database_id: str = Field(
        ..., description="The ID of the parent database, with or without dashes."
    )


class DataSourceCreateBody(PackModel):
    """The body of a create-data-source request.

    API Reference: https://developers.notion.com/reference/create-a-data-source
    """

    parent: Annotated[
        DataSourceParent,
        Field(
            ...,
            description="An object specifying the parent of the new data source to be created.",
        ),
        Gloss(
            'The database this data source becomes a table of, as `{"type": '
            '"database_id", "database_id": ...}`.'
        ),
    ]
    properties: Annotated[
        Dict[str, PropertyConfiguration],
        Field(
            ...,
            description="Property schema of data source.",
        ),
        Gloss(
            "The columns, keyed by name. Exactly one must be the `title` column — "
            "every data source has one and it cannot be removed."
        ),
    ]
    title: Optional[List[RichText]] = Field(
        None, max_length=100, description="Title of data source as it appears in Notion."
    )
    icon: Optional[Icon] = Field(None, description="Page icon.")


class DataSourcesCreateRequest(PackModel):
    """Add a data source to an existing database.

    API Reference: https://developers.notion.com/reference/create-a-data-source
    """

    body: Annotated[
        DataSourceCreateBody, Field(..., description="The data source to create."), Body()
    ]


class DataSourcesRetrieveRequest(PackModel):
    """Retrieve a data source, including its property schema.

    This returns the *schema*, not the rows. Use `data_sources_query` for those.

    API Reference: https://developers.notion.com/reference/retrieve-a-data-source
    """

    data_source_id: Annotated[str, Field(..., description=DATA_SOURCE_ID), Path()]


class DataSourceUpdateBody(PackModel):
    """The body of an update-data-source request.

    API Reference: https://developers.notion.com/reference/update-a-data-source
    """

    parent: Annotated[
        Optional[DataSourceParent],
        Field(
            None,
            description=(
                "The parent of the data source, when moving it to a different database."
                " If not provided, the parent will not be updated."
            ),
        ),
        Gloss("Left where it is when absent."),
    ] = None
    title: Optional[List[RichText]] = Field(
        None, max_length=100, description="Title of data source as it appears in Notion."
    )
    icon: Optional[Icon] = Field(None, description="Data source icon.")
    properties: Annotated[
        Optional[Dict[str, Optional[PropertyUpdate]]],
        Field(
            None,
            description=(
                "The property schema of the data source. The keys are property names or"
                " IDs, and the values are property configuration objects. Properties "
                "set to null will be removed."
            ),
        ),
        Gloss(
            "The columns to change, keyed by current name or ID. A name not already"
            ' on the data source adds a column; `{"name": "..."}` renames one; '
            "mapping a key to null removes it."
        ),
    ] = None
    in_trash: Optional[bool] = Field(None, description="Whether the data source is in the trash.")


class DataSourcesUpdateRequest(PackModel):
    """Update a data source's title, icon or column schema.

    API Reference: https://developers.notion.com/reference/update-a-data-source
    """

    data_source_id: Annotated[str, Field(..., description=DATA_SOURCE_ID), Path()]
    body: Annotated[DataSourceUpdateBody, Field(..., description="The fields to change."), Body()]


class DataSourceQueryBody(PackModel):
    """The body of a query request.

    API Reference: https://developers.notion.com/reference/query-a-data-source
    """

    filter: Annotated[
        Optional[Filter],
        Field(
            default=None,
            description="A property filter, timestamp filter, or compound and/or filter.",
        ),
        Gloss("Which rows to return. Omit to return all of them."),
    ] = None
    sorts: Optional[List[Sort]] = Field(
        default=None,
        description=("How to order the rows. Earlier entries in the list take precedence."),
    )
    start_cursor: Optional[str] = Field(
        default=None, description="A `next_cursor` from a previous response."
    )
    page_size: Optional[int] = Field(
        default=None, ge=1, le=100, description="How many rows to return. Maximum 100."
    )
    is_archived: Optional[bool] = Field(
        default=None,
        description=(
            "Whether to return archived pages. When omitted or false, returns non-"
            "archived pages. When true, returns archived pages."
        ),
    )
    result_type: Optional[Literal["page", "data_source"]] = Field(
        default=None,
        description=(
            "Optionally filter the results to only include pages or data sources. "
            "Regular, non-wiki databases only support page children."
        ),
    )


class DataSourcesQueryRequest(PackModel):
    """Query a data source for its rows.

    API Reference: https://developers.notion.com/reference/query-a-data-source
    """

    data_source_id: Annotated[str, Field(..., description=DATA_SOURCE_ID), Path()]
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
        Gloss("The cheapest way to keep a wide table's query readable."),
    ]
    body: Annotated[
        DataSourceQueryBody,
        Field(
            default_factory=DataSourceQueryBody,
            description="The filter, sort and paging options. All optional.",
        ),
        Body(),
    ]


class DataSourcesTemplatesListRequest(PaginatedQuery):
    """List a data source's page templates.

    API Reference: https://developers.notion.com/reference/list-data-source-templates
    """

    data_source_id: Annotated[str, Field(..., description=DATA_SOURCE_ID), Path()]
    name: Annotated[
        Optional[str],
        Field(None, description="Filter templates by name (case-insensitive substring match)."),
        Query(),
    ]
