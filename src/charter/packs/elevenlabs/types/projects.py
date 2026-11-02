# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs projects operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    QualityPresetType,
    V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaApplyTextNormalization,
    V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaFiction,
    V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaSourceType,
    V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaTargetAudience,
)
from charter.types import Body, FromContext, Gloss, Path, Query, Upload
from charter.types.model import PackModel

__all__ = [
    "ProjectsListRequest",
    "ProjectsCreateRequest",
    "ProjectsUpdateRequest",
    "ProjectsGetRequest",
    "ProjectsDeleteRequest",
    "ProjectsConvertRequest",
    "ProjectsGetMutedTracksRequest",
]


class ProjectsListRequest(PackModel):
    """List Studio Projects

    Returns a list of your Studio projects with metadata.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class ProjectsCreateRequest(PackModel):
    """Create Studio Project

    Creates a new Studio project, it can be either initialized as blank, from a document or
    from a URL.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(..., description="The name of the Studio project, used for identification only."),
        Body(),
    ]
    default_title_voice_id: Annotated[
        Optional[str],
        Field(
            None,
            description="The voice_id that corresponds to the default voice used for new titles.",
        ),
        Body(),
    ]
    default_paragraph_voice_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The voice_id that corresponds to the default voice used for new paragraphs."
            ),
        ),
        Body(),
    ]
    default_model_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the model to be used for this Studio project, you can query "
                "GET /v1/models to list all available models."
            ),
        ),
        Body(),
    ]
    from_url: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An optional URL from which we will extract content to initialize the "
                "Studio project. If this is set, 'from_url' and 'from_content' must be "
                "null. If neither 'from_url', 'from_document', 'from_content' are "
                "provided we will initialize the Studio project as blank."
            ),
        ),
        Body(),
    ]
    from_document: Annotated[
        Optional[Upload],
        Field(
            None,
            description=(
                "An optional .epub, .pdf, .txt or similar file can be provided. If "
                "provided, we will initialize the Studio project with its content. If "
                "this is set, 'from_url' and 'from_content' must be null. If neither "
                "'from_url', 'from_document', 'from_content' are provided we will "
                "initialize the Studio project as blank."
            ),
        ),
        Body(),
        FromContext(),
    ]
    from_content_json: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An optional content to initialize the Studio project with. If this is "
                "set, 'from_url' and 'from_document' must be null. If neither "
                "'from_url', 'from_document', 'from_content' are provided we will "
                "initialize the Studio project as blank.\n"
                "\n"
                "    Example:\n"
                '    [{"name": "Chapter A", "blocks": [{"sub_type": "p", "nodes": '
                '[{"voice_id": "6lCwbsX1yVjD49QmpkT0", "text": "A", "type": '
                '"tts_node"}, {"voice_id": "6lCwbsX1yVjD49QmpkT1", "text": "B", "type":'
                ' "tts_node"}]}, {"sub_type": "h1", "nodes": [{"voice_id": '
                '"6lCwbsX1yVjD49QmpkT0", "text": "C", "type": "tts_node"}, {"voice_id":'
                ' "6lCwbsX1yVjD49QmpkT1", "text": "D", "type": "tts_node"}]}]}, '
                '{"name": "Chapter B", "blocks": [{"sub_type": "p", "nodes": '
                '[{"voice_id": "6lCwbsX1yVjD49QmpkT0", "text": "E", "type": '
                '"tts_node"}, {"voice_id": "6lCwbsX1yVjD49QmpkT1", "text": "F", "type":'
                ' "tts_node"}]}, {"sub_type": "h2", "nodes": [{"voice_id": '
                '"6lCwbsX1yVjD49QmpkT0", "text": "G", "type": "tts_node"}, {"voice_id":'
                ' "6lCwbsX1yVjD49QmpkT1", "text": "H", "type": "tts_node"}]}]}]'
            ),
        ),
        Body(),
    ]
    quality_preset: Annotated[
        Optional[QualityPresetType],
        Field(
            None,
            description=(
                "Output quality of the generated audio. Must be one of:\n"
                "'standard' - standard output format, 128kbps with 44.1kHz sample rate.\n"
                "'high' - high quality output format, 192kbps with 44.1kHz sample rate "
                "and major improvements on our side.\n"
                "'ultra' - ultra quality output format, 192kbps with 44.1kHz sample "
                "rate and highest improvements on our side.\n"
                "'ultra_lossless' - ultra quality output format, 705.6kbps with 44.1kHz"
                " sample rate and highest improvements on our side in a fully lossless "
                "format.\n"
                "If not provided, defaults to the highest quality preset available on "
                "your subscription tier."
            ),
        ),
        Body(),
    ]
    title: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An optional name of the author of the Studio project, this will be "
                "added as metadata to the mp3 file on Studio project or chapter "
                "download."
            ),
        ),
        Body(),
    ]
    author: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An optional name of the author of the Studio project, this will be "
                "added as metadata to the mp3 file on Studio project or chapter "
                "download."
            ),
        ),
        Body(),
    ]
    description: Annotated[
        Optional[str],
        Field(None, description="An optional description of the Studio project."),
        Body(),
    ]
    genres: Annotated[
        Optional[List[str]],
        Field(None, description="An optional list of genres associated with the Studio project."),
        Body(),
    ]
    target_audience: Annotated[
        Optional[V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaTargetAudience],
        Field(None, description="An optional target audience of the Studio project."),
        Body(),
    ]
    language: Annotated[
        Optional[str],
        Field(
            None,
            min_length=2,
            max_length=2,
            description=(
                "An optional language of the Studio project. Two-letter language code (ISO 639-1)."
            ),
        ),
        Body(),
    ]
    content_type: Annotated[
        Optional[str],
        Field(None, description="An optional content type of the Studio project."),
        Body(),
    ]
    original_publication_date: Annotated[
        Optional[str],
        Field(
            None,
            pattern=r"^\d{4}-\d{2}-\d{2}$|^\d{4}$",
            description=(
                "An optional original publication date of the Studio project, in the "
                "format YYYY-MM-DD or YYYY."
            ),
        ),
        Body(),
    ]
    mature_content: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "An optional specification of whether this Studio project contains mature content."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    isbn_number: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An optional ISBN number of the Studio project you want to create, this"
                " will be added as metadata to the mp3 file on Studio project or "
                "chapter download."
            ),
        ),
        Body(),
    ]
    acx_volume_normalization: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "[Deprecated] When the Studio project is downloaded, should the "
                "returned audio have postprocessing in order to make it compliant with "
                "audiobook normalized volume requirements"
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    volume_normalization: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When the Studio project is downloaded, should the returned audio have "
                "postprocessing in order to make it compliant with audiobook normalized"
                " volume requirements"
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    pronunciation_dictionary_locators: Annotated[
        Optional[List[str]],
        Field(
            None,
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
    ]
    callback_url: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "A url that will be called by our service when the Studio project is "
                "converted. Request will contain a json blob containing the status of "
                "the conversion\n"
                "    Messages:\n"
                "    1. When project was converted successfully:\n"
                "    {\n"
                '      type: "project_conversion_status",\n'
                "      event_timestamp: 1234567890,\n"
                "      data: {\n"
                '        request_id: "1234567890",\n'
                '        project_id: "21m00Tcm4TlvDq8ikWAM",\n'
                '        conversion_status: "success",\n'
                '        project_snapshot_id: "22m00Tcm4TlvDq8ikMAT",\n'
                "        error_details: None,\n"
                "      }\n"
                "    }\n"
                "    2. When project conversion failed:\n"
                "    {\n"
                '      type: "project_conversion_status",\n'
                "      event_timestamp: 1234567890,\n"
                "      data: {\n"
                '        request_id: "1234567890",\n'
                '        project_id: "21m00Tcm4TlvDq8ikWAM",\n'
                '        conversion_status: "error",\n'
                "        project_snapshot_id: None,\n"
                '        error_details: "Error details if conversion failed"\n'
                "      }\n"
                "    }\n"
                "\n"
                "    3. When chapter was converted successfully:\n"
                "    {\n"
                '      type: "chapter_conversion_status",\n'
                "      event_timestamp: 1234567890,\n"
                "      data: {\n"
                '        request_id: "1234567890",\n'
                '        project_id: "21m00Tcm4TlvDq8ikWAM",\n'
                '        chapter_id: "22m00Tcm4TlvDq8ikMAT",\n'
                '        conversion_status: "success",\n'
                '        chapter_snapshot_id: "23m00Tcm4TlvDq8ikMAV",\n'
                "        error_details: None,\n"
                "      }\n"
                "    }\n"
                "    4. When chapter conversion failed:\n"
                "    {\n"
                '      type: "chapter_conversion_status",\n'
                "      event_timestamp: 1234567890,\n"
                "      data: {\n"
                '        request_id: "1234567890",\n'
                '        project_id: "21m00Tcm4TlvDq8ikWAM",\n'
                '        chapter_id: "22m00Tcm4TlvDq8ikMAT",\n'
                '        conversion_status: "error",\n'
                "        chapter_snapshot_id: None,\n"
                '        error_details: "Error details if conversion failed"\n'
                "      }\n"
                "    }"
            ),
        ),
        Body(),
    ]
    fiction: Annotated[
        Optional[V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaFiction],
        Field(
            None,
            description=(
                "An optional specification of whether the content of this Studio "
                "project is fiction."
            ),
        ),
        Body(),
    ]
    apply_text_normalization: Annotated[
        Optional[
            V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaApplyTextNormalization
        ],
        Field(
            None,
            description=(
                "This parameter controls text normalization with four modes: 'auto', "
                "'on', 'apply_english' and 'off'.\n"
                "    When set to 'auto', the system will automatically decide whether "
                "to apply text normalization\n"
                "    (e.g., spelling out numbers). With 'on', text normalization will "
                "always be applied, while\n"
                "    with 'off', it will be skipped. 'apply_english' is the same as "
                "'on' but will assume that text is in English."
            ),
        ),
        Body(),
    ]
    auto_convert: Annotated[
        Optional[bool],
        Field(None, description="Whether to auto convert the Studio project to audio or not."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    auto_assign_voices: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "[Alpha Feature] Whether automatically assign voices to phrases in the "
                "create Project."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    source_type: Annotated[
        Optional[V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaSourceType],
        Field(None, description="The type of Studio project to create."),
        Body(),
    ]
    voice_settings: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Optional voice settings overrides for the project, encoded as a list "
                "of JSON strings.\n"
                "\n"
                "    Example:\n"
                '    ["{\\"voice_id\\": \\"21m00Tcm4TlvDq8ikWAM\\", \\"stability\\": 0.7, '
                '\\"similarity_boost\\": 0.8, \\"style\\": 0.5, \\"speed\\": 1.0, '
                '\\"use_speaker_boost\\": true}"]'
            ),
        ),
        Body(),
    ]
    create_publishing_read: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, creates a corresponding read for direct publishing in draft state"
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]


class ProjectsUpdateRequest(PackModel):
    """Update Studio Project

    Updates the specified Studio project by setting the values of the parameters passed.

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
    name: Annotated[
        str,
        Field(..., description="The name of the Studio project, used for identification only."),
        Body(),
    ]
    default_title_voice_id: Annotated[
        str,
        Field(
            ...,
            description="The voice_id that corresponds to the default voice used for new titles.",
        ),
        Body(),
    ]
    default_paragraph_voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The voice_id that corresponds to the default voice used for new paragraphs."
            ),
        ),
        Body(),
    ]
    title: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An optional name of the author of the Studio project, this will be "
                "added as metadata to the mp3 file on Studio project or chapter "
                "download."
            ),
        ),
        Body(),
    ]
    author: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An optional name of the author of the Studio project, this will be "
                "added as metadata to the mp3 file on Studio project or chapter "
                "download."
            ),
        ),
        Body(),
    ]
    isbn_number: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An optional ISBN number of the Studio project you want to create, this"
                " will be added as metadata to the mp3 file on Studio project or "
                "chapter download."
            ),
        ),
        Body(),
    ]
    volume_normalization: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When the Studio project is downloaded, should the returned audio have "
                "postprocessing in order to make it compliant with audiobook normalized"
                " volume requirements"
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]


class ProjectsGetRequest(PackModel):
    """Get Studio Project

    Returns information about a specific Studio project. This endpoint returns more detailed
    information about a project than `GET /v1/studio`.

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
    share_id: Annotated[
        Optional[str],
        Field(None, description="The share ID of the project"),
        Query(),
    ]


class ProjectsDeleteRequest(PackModel):
    """Delete Studio Project

    Deletes a Studio project.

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


class ProjectsConvertRequest(PackModel):
    """Convert Studio Project

    Starts conversion of a Studio project and all of its chapters.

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


class ProjectsGetMutedTracksRequest(PackModel):
    """Get Project Muted Tracks

    Returns a list of chapter IDs that have muted tracks in a project.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="The ID of the Studio project."),
        Path(),
    ]
