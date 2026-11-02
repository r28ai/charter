# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs history operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    V1HistoryGetParametersSortDirectionSchema,
    V1HistoryGetParametersSourceSchema,
)
from charter.types import Body, Gloss, Path, Query, WireName
from charter.types.model import PackModel

__all__ = [
    "HistoryListRequest",
    "HistoryGetRequest",
    "HistoryDeleteRequest",
    "HistoryGetAudioRequest",
    "HistoryDownloadRequest",
]


class HistoryListRequest(PackModel):
    """Get generated items

    Returns a list of your generated audio (e.g. text to speech, speech to speech, Studio,
    dubbing). Music and SFX generations are not included and cannot currently be retrieved
    via the API.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    page_size: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "How many history items to return at maximum. Can not exceed 1000, defaults to 100."
            ),
        ),
        Query(),
    ]
    start_after_history_item_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "After which ID to start fetching, use this parameter to paginate "
                "across a large collection of history items. In case this parameter is "
                "not provided history items will be fetched starting from the most "
                "recently created one ordered descending by their creation date."
            ),
        ),
        Query(),
    ]
    voice_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ID of the voice to be filtered for. You can use the [Get "
                "voices](https://elevenlabs.io/docs/api-reference/voices/search) endpoint list all the "
                "available voices."
            ),
        ),
        Query(),
    ]
    model_id_: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Search term used for filtering history items. If provided, source "
                "becomes required."
            ),
        ),
        Query(),
        WireName("model_id"),
    ]
    date_before_unix: Annotated[
        Optional[int],
        Field(
            None, description="Unix timestamp to filter history items before this date (exclusive)."
        ),
        Query(),
    ]
    date_after_unix: Annotated[
        Optional[int],
        Field(
            None, description="Unix timestamp to filter history items after this date (inclusive)."
        ),
        Query(),
    ]
    sort_direction: Annotated[
        Optional[V1HistoryGetParametersSortDirectionSchema],
        Field(None, description="Sort direction for the results."),
        Query(),
        Gloss("Defaults to `desc` when omitted."),
    ]
    search: Annotated[
        Optional[str],
        Field(None, description="search term used for filtering"),
        Query(),
    ]
    source: Annotated[
        Optional[V1HistoryGetParametersSourceSchema],
        Field(None, description="Source of the generated history item"),
        Query(),
    ]


class HistoryGetRequest(PackModel):
    """Get history item

    Retrieves a history item.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    history_item_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "ID of the history item to be used. You can use the [Get generated "
                "items](https://elevenlabs.io/docs/api-reference/history/list) endpoint to retrieve a list "
                "of history items."
            ),
        ),
        Path(),
    ]


class HistoryDeleteRequest(PackModel):
    """Delete history item

    Delete a history item by its ID

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    history_item_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "ID of the history item to be used. You can use the [Get generated "
                "items](https://elevenlabs.io/docs/api-reference/history/list) endpoint to retrieve a list "
                "of history items."
            ),
        ),
        Path(),
    ]


class HistoryGetAudioRequest(PackModel):
    """Get audio from history item

    Returns the audio of an history item.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    history_item_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "ID of the history item to be used. You can use the [Get generated "
                "items](https://elevenlabs.io/docs/api-reference/history/list) endpoint to retrieve a list "
                "of history items."
            ),
        ),
        Path(),
    ]


class HistoryDownloadRequest(PackModel):
    """Download history items

    Download one or more history items. If one history item ID is provided, we will return a
    single audio file. If more than one history item IDs are provided, we will provide the
    history items packed into a .zip file.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    history_item_ids: Annotated[
        List[str],
        Field(
            ...,
            description=(
                "A list of history items to download, you can get IDs of history items "
                "and other metadata using the GET https://api.elevenlabs.io/v1/history "
                "endpoint."
            ),
        ),
        Body(),
    ]
    output_format: Annotated[
        Optional[str],
        Field(
            None, description="Output format to transcode the audio file, can be wav or default."
        ),
        Body(),
    ]
