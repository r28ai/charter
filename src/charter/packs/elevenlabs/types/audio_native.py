# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs audio native operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    V1AudioNativePostRequestBodyContentMultipartFormDataSchemaApplyTextNormalization,
)
from charter.types import Body, Gloss, Path, WireName
from charter.types.model import PackModel

__all__ = [
    "AudioNativeCreateRequest",
    "AudioNativeGetSettingsRequest",
    "AudioNativeUpdateContentFromUrlRequest",
]


class AudioNativeCreateRequest(PackModel):
    """Create audio native project

    Creates Audio Native enabled project, optionally starts conversion and returns project
    ID and embeddable HTML snippet.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(..., description="Project name."),
        Body(),
    ]
    image: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "(Deprecated) Image URL used in the player. If not provided, default "
                "image set in the Player settings is used."
            ),
        ),
        Body(),
    ]
    author: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Author used in the player and inserted at the start of the uploaded "
                "article. If not provided, the default author set in the Player "
                "settings is used."
            ),
        ),
        Body(),
    ]
    title: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Title used in the player and inserted at the top of the uploaded "
                "article. If not provided, the default title set in the Player settings"
                " is used."
            ),
        ),
        Body(),
    ]
    small: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "(Deprecated) Whether to use small player or not. If not provided, "
                "default value set in the Player settings is used."
            ),
        ),
        Body(),
    ]
    text_color: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Text color used in the player. If not provided, default text color set"
                " in the Player settings is used."
            ),
        ),
        Body(),
    ]
    background_color: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Background color used in the player. If not provided, default "
                "background color set in the Player settings is used."
            ),
        ),
        Body(),
    ]
    sessionization: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "(Deprecated) Specifies for how many minutes to persist the session "
                "across page reloads. If not provided, default sessionization set in "
                "the Player settings is used."
            ),
        ),
        Body(),
    ]
    voice_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Voice ID used to voice the content. If not provided, default voice ID "
                "set in the Player settings is used."
            ),
        ),
        Body(),
    ]
    model_id_: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "TTS Model ID used in the player. If not provided, default model ID set"
                " in the Player settings is used."
            ),
        ),
        Body(),
        WireName("model_id"),
    ]
    auto_convert: Annotated[
        Optional[bool],
        Field(None, description="Whether to auto convert the project to audio or not."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    apply_text_normalization: Annotated[
        Optional[V1AudioNativePostRequestBodyContentMultipartFormDataSchemaApplyTextNormalization],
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


class AudioNativeGetSettingsRequest(PackModel):
    """Get Audio Native Project Settings

    Get player settings for the specific project.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="The ID of the Studio project."),
        Path(),
    ]


class AudioNativeUpdateContentFromUrlRequest(PackModel):
    """Update Audio-Native Content From Url

    Finds an AudioNative project matching the provided URL, extracts content from the URL,
    updates the project content, and queues it for conversion and auto-publishing.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    url: Annotated[
        str,
        Field(..., description="URL of the page to extract content from."),
        Body(),
    ]
    author: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Author used in the player and inserted at the start of the uploaded "
                "article. If not provided, the default author set in the Player "
                "settings is used."
            ),
        ),
        Body(),
    ]
    title: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Title used in the player and inserted at the top of the uploaded "
                "article. If not provided, the default title set in the Player settings"
                " is used."
            ),
        ),
        Body(),
    ]
