# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs content operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Body, FromContext, Gloss, Path, Upload
from charter.types.model import PackModel

__all__ = [
    "ContentUpdateRequest",
]


class ContentUpdateRequest(PackModel):
    """Update Studio Project Content

    Updates Studio project content.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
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
    auto_convert: Annotated[
        Optional[bool],
        Field(None, description="Whether to auto convert the Studio project to audio or not."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
