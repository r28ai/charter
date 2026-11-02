# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs pronunciation dictionaries operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyAddAPronunciationDictionaryV1PronunciationDictionariesAddFromRulesPostRulesItems,
    BodyAddAPronunciationDictionaryV1PronunciationDictionariesAddFromRulesPostWorkspaceAccess,
    PronunciationDictionaryVersionLocatorDBModel,
    V1PronunciationDictionariesAddFromFilePostRequestBodyContentMultipartFormDataSchemaWorkspaceAccess,
    V1PronunciationDictionariesGetParametersSortSchema,
)
from charter.types import Body, FromContext, Gloss, Path, Query, Upload
from charter.types.model import PackModel

__all__ = [
    "PronunciationDictionariesUploadRequest",
    "PronunciationDictionariesCreateRequest",
    "PronunciationDictionariesGetRequest",
    "PronunciationDictionariesUpdateRequest",
    "PronunciationDictionariesDownloadRequest",
    "PronunciationDictionariesListRequest",
    "ProjectsPronunciationDictionariesAddRequest",
]


class PronunciationDictionariesCreateRequest(PackModel):
    """Create a pronunciation dictionary from rules

    Creates a new pronunciation dictionary from provided rules.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    rules: Annotated[
        List[BodyAddAPronunciationDictionaryV1PronunciationDictionariesAddFromRulesPostRulesItems],
        Field(
            ...,
            description=(
                "List of pronunciation rules. Rule can be either:\n"
                "    an alias rule: {'string_to_replace': 'a', 'type': 'alias', "
                "'alias': 'b', }\n"
                "    or a phoneme rule: {'string_to_replace': 'a', 'type': 'phoneme', "
                "'phoneme': 'b', 'alphabet': 'ipa' }"
            ),
        ),
        Body(),
    ]
    name: Annotated[
        str,
        Field(
            ...,
            description="The name of the pronunciation dictionary, used for identification only.",
        ),
        Body(),
    ]
    description: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "A description of the pronunciation dictionary, used for identification only."
            ),
        ),
        Body(),
    ]
    workspace_access: Annotated[
        Optional[
            BodyAddAPronunciationDictionaryV1PronunciationDictionariesAddFromRulesPostWorkspaceAccess
        ],
        Field(
            None,
            description=(
                "Should be one of 'admin', 'editor' or 'viewer'. If not provided, "
                "defaults to no access."
            ),
        ),
        Body(),
    ]


class PronunciationDictionariesGetRequest(PackModel):
    """Get pronunciation dictionary

    Get metadata for a pronunciation dictionary

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    pronunciation_dictionary_id: Annotated[
        str,
        Field(..., description="The id of the pronunciation dictionary"),
        Path(),
    ]


class PronunciationDictionariesUpdateRequest(PackModel):
    """Update Pronunciation Dictionary

    Partially update the pronunciation dictionary without changing the version

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    pronunciation_dictionary_id: Annotated[
        str,
        Field(..., description="The id of the pronunciation dictionary"),
        Path(),
    ]
    archived: Annotated[
        Optional[bool],
        Field(None, description="Whether to archive the pronunciation dictionary."),
        Body(),
    ]
    name: Annotated[
        Optional[str],
        Field(
            None,
            description="The name of the pronunciation dictionary, used for identification only.",
        ),
        Body(),
    ]


class PronunciationDictionariesDownloadRequest(PackModel):
    """Get pronunciation dictionary by version

    Get a PLS file with a pronunciation dictionary version rules

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    dictionary_id: Annotated[
        str,
        Field(..., description="The id of the pronunciation dictionary"),
        Path(),
    ]
    version_id: Annotated[
        str,
        Field(..., description="The id of the pronunciation dictionary version"),
        Path(),
    ]


class PronunciationDictionariesListRequest(PackModel):
    """List pronunciation dictionaries

    Get a list of the pronunciation dictionaries you have access to and their metadata

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many pronunciation dictionaries to return at maximum. Can not "
                "exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    sort: Annotated[
        Optional[V1PronunciationDictionariesGetParametersSortSchema],
        Field(None, description="Which field to sort by, one of 'created_at_unix' or 'name'."),
        Query(),
        Gloss("Defaults to `creation_time_unix` when omitted."),
    ]
    sort_direction: Annotated[
        Optional[str],
        Field(
            None, description="Which direction to sort the voices in. 'ascending' or 'descending'."
        ),
        Query(),
        Gloss("Defaults to `DESCENDING` when omitted."),
    ]
    include_archived: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to include archived pronunciation dictionaries in the response.",
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]


class ProjectsPronunciationDictionariesAddRequest(PackModel):
    """Create Pronunciation Dictionaries

    Create a set of pronunciation dictionaries acting on a project. This will automatically
    mark text within this project as requiring reconverting where the new dictionary would
    apply or the old one no longer does.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the project to be used. You can use the [List "
                "projects](https://elevenlabs.io/docs/api-reference/studio/get-projects) endpoint to list "
                "all the available projects."
            ),
        ),
        Path(),
    ]
    pronunciation_dictionary_locators: Annotated[
        List[PronunciationDictionaryVersionLocatorDBModel],
        Field(
            ...,
            description=(
                "A list of pronunciation dictionary locators "
                "(pronunciation_dictionary_id, version_id) encoded as a list of JSON "
                "strings for pronunciation dictionaries to be applied to the text. A "
                "list of json encoded strings is required as adding projects may occur "
                "through formData as opposed to jsonBody. To specify multiple "
                "dictionaries use multiple --form lines in your curl, such as --form "
                '\'pronunciation_dictionary_locators="{\\"pronunciation_dictionary_id\\":\\"Vmd4Zor6fplcA7WrINey\\",\\"version_id\\":\\"hRPaxjlTdR7wFMhV4w0b\\"}"\''
                " --form "
                '\'pronunciation_dictionary_locators="{\\"pronunciation_dictionary_id\\":\\"JzWtcGQMJ6bnlWwyMo7e\\",\\"version_id\\":\\"lbmwxiLu4q6txYxgdZqn\\"}"\'.'
            ),
        ),
        Body(),
        Gloss(
            "This tool sends JSON, so each locator is an object with `pronunciation_dictionary_id` and `version_id`, not a string."
        ),
    ]
    invalidate_affected_text: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This will automatically mark text in this project for reconversion "
                "when the new dictionary applies or the old one no longer does."
            ),
        ),
        Body(),
        Gloss("Defaults to `true` when omitted."),
    ]


class PronunciationDictionariesUploadRequest(PackModel):
    """Create a pronunciation dictionary from a file

    Creates a new pronunciation dictionary from a lexicon .PLS file

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(
            ...,
            description="The name of the pronunciation dictionary, used for identification only.",
        ),
        Body(),
    ]
    file: Annotated[
        Optional[Upload],
        Field(
            None,
            description="A lexicon .pls file which we will use to initialize the project with.",
        ),
        Body(),
        FromContext(),
    ]
    description: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "A description of the pronunciation dictionary, used for identification only."
            ),
        ),
        Body(),
    ]
    workspace_access: Annotated[
        Optional[
            V1PronunciationDictionariesAddFromFilePostRequestBodyContentMultipartFormDataSchemaWorkspaceAccess
        ],
        Field(
            None,
            description=(
                "Should be one of 'admin', 'editor' or 'viewer'. If not provided, "
                "defaults to no access."
            ),
        ),
        Body(),
    ]
