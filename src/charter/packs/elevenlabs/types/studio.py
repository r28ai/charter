# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs studio operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyCreatePodcastV1StudioPodcastsPostApplyTextNormalization,
    BodyCreatePodcastV1StudioPodcastsPostDurationScale,
    BodyCreatePodcastV1StudioPodcastsPostMode,
    BodyCreatePodcastV1StudioPodcastsPostSource,
    QualityPresetType,
)
from charter.types import Body, Header, WireName
from charter.types.model import PackModel

__all__ = [
    "StudioCreatePodcastRequest",
]


class StudioCreatePodcastRequest(PackModel):
    """Create Podcast

    Create and auto-convert a podcast project. Currently, the LLM cost is covered by us but
    you will still be charged for the audio generation. In the future, you will be charged
    for both the LLM and audio generation costs.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    safety_identifier: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Used for moderation. Your workspace must be allowlisted to use this feature."
            ),
        ),
        Header("safety-identifier"),
    ]
    model_id_: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the model to be used for this Studio project, you can query "
                "GET /v1/models to list all available models."
            ),
        ),
        Body(),
        WireName("model_id"),
    ]
    mode: Annotated[
        BodyCreatePodcastV1StudioPodcastsPostMode,
        Field(
            ...,
            description=(
                "The type of podcast to generate. Can be 'conversation', an interaction"
                " between two voices, or 'bulletin', a monologue."
            ),
        ),
        Body(),
    ]
    source: Annotated[
        BodyCreatePodcastV1StudioPodcastsPostSource,
        Field(..., description="The source content for the Podcast."),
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
    duration_scale: Annotated[
        Optional[BodyCreatePodcastV1StudioPodcastsPostDurationScale],
        Field(
            None,
            description=(
                "Duration of the generated podcast. Must be one of:\n"
                "short - produces podcasts shorter than 3 minutes.\n"
                "default - produces podcasts roughly between 3-7 minutes.\n"
                "long - produces podcasts longer than 7 minutes."
            ),
        ),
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
    intro: Annotated[
        Optional[str],
        Field(
            None,
            max_length=1500,
            description=(
                "The intro text that will always be added to the beginning of the podcast."
            ),
        ),
        Body(),
    ]
    outro: Annotated[
        Optional[str],
        Field(
            None,
            max_length=1500,
            description="The outro text that will always be added to the end of the podcast.",
        ),
        Body(),
    ]
    instructions_prompt: Annotated[
        Optional[str],
        Field(
            None,
            max_length=3000,
            description=(
                "Additional instructions prompt for the podcast generation used to "
                "adjust the podcast's style and tone."
            ),
        ),
        Body(),
    ]
    highlights: Annotated[
        Optional[List[Annotated[str, Field(min_length=10, max_length=70)]]],
        Field(
            None,
            description=(
                "A brief summary or highlights of the Studio project's content, "
                "providing key points or themes. This should be between 10 and 70 "
                "characters."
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
    apply_text_normalization: Annotated[
        Optional[BodyCreatePodcastV1StudioPodcastsPostApplyTextNormalization],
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
