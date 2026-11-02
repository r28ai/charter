# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs music operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyComposeMusicV1MusicPostCompositionPlan,
    BodyComposeMusicWithADetailedResponseV1MusicDetailedPostCompositionPlan,
    MusicModelID,
    V1MusicDetailedPostParametersOutputFormat,
    V1MusicPostParametersOutputFormat,
)
from charter.types import Body, Gloss, Query, WireName
from charter.types.model import PackModel

__all__ = [
    "MusicComposeRequest",
    "MusicComposeDetailedRequest",
]


class MusicComposeRequest(PackModel):
    """Compose Music

    Compose a song from a prompt or a composition plan.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    output_format: Annotated[
        Optional[V1MusicPostParametersOutputFormat],
        Field(
            None,
            description=(
                "Output format of the generated audio. Formatted as "
                'codec_sample_rate_bitrate. Use "auto" (the default) to let the API '
                "pick the best format for the selected model: mp3_44100_128 for v1 "
                "models and mp3_48000_192 for v2 models."
            ),
        ),
        Query(),
    ]
    enable_logging: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enable_logging is set to false zero retention mode will be used "
                "for the request. Zero retention mode may only be used by enterprise "
                "customers."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    prompt: Annotated[
        Optional[str],
        Field(
            None,
            max_length=4100,
            description=(
                "A simple text prompt to generate a song from. Cannot be used in "
                "conjunction with `composition_plan`."
            ),
        ),
        Body(),
    ]
    composition_plan: Annotated[
        Optional[BodyComposeMusicV1MusicPostCompositionPlan],
        Field(
            None,
            description=(
                "A detailed composition plan to guide music generation. Cannot be used "
                "in conjunction with `prompt`."
            ),
        ),
        Body(),
    ]
    music_length_ms: Annotated[
        Optional[int],
        Field(
            None,
            ge=3000,
            le=600000,
            description=(
                "The length of the song to generate in milliseconds. Used only in "
                "conjunction with `prompt`. Must be between 3000ms and 600000ms. "
                "Optional - if not provided, the model will choose a length based on "
                "the prompt."
            ),
        ),
        Body(),
    ]
    model_id_: Annotated[
        Optional[MusicModelID],
        Field(None, description="The model to use for the generation."),
        Body(),
        WireName("model_id"),
        Gloss("Defaults to `music_v1` when omitted."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            le=2147483647,
            description=(
                "Random seed to initialize the music generation process. Providing the "
                "same seed with the same parameters can help achieve more consistent "
                "results, but exact reproducibility is not guaranteed and outputs may "
                "change across system updates. Cannot be used in conjunction with "
                "prompt."
            ),
        ),
        Body(),
    ]
    force_instrumental: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, guarantees that the generated song will be instrumental. If "
                "false, the song may or may not be instrumental depending on the "
                "`prompt`. Can only be used with `prompt`."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    finetune_id: Annotated[
        Optional[str],
        Field(None, max_length=100, description="The ID of the finetune to use for the generation"),
        Body(),
    ]
    respect_sections_durations: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Controls how strictly section durations in the `composition_plan` are "
                "enforced. Only used with `composition_plan` and only applies to "
                "`music_v1`; for `music_v2` and `music_v2_5` section durations are "
                "always enforced and this is ignored. When false for `music_v1`, the "
                "model may adjust individual section durations for better quality and "
                "latency, while preserving the total song duration from the plan."
            ),
        ),
        Body(),
        Gloss("Defaults to `true` when omitted."),
    ]
    store_for_inpainting: Annotated[
        Optional[bool],
        Field(None, description="Whether to store the generated song for inpainting."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    sign_with_c2pa: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to sign the generated song with C2PA. Applicable only for mp3 files."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]


class MusicComposeDetailedRequest(PackModel):
    """Compose Music With A Detailed Response

    Compose a song from a prompt or a composition plan.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    output_format: Annotated[
        Optional[V1MusicDetailedPostParametersOutputFormat],
        Field(
            None,
            description=(
                "Output format of the generated audio. Formatted as "
                'codec_sample_rate_bitrate. Use "auto" (the default) to let the API '
                "pick the best format for the selected model: mp3_44100_128 for v1 "
                "models and mp3_48000_192 for v2 models."
            ),
        ),
        Query(),
    ]
    enable_logging: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enable_logging is set to false zero retention mode will be used "
                "for the request. Zero retention mode may only be used by enterprise "
                "customers."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    prompt: Annotated[
        Optional[str],
        Field(
            None,
            max_length=4100,
            description=(
                "A simple text prompt to generate a song from. Cannot be used in "
                "conjunction with `composition_plan`."
            ),
        ),
        Body(),
    ]
    composition_plan: Annotated[
        Optional[BodyComposeMusicWithADetailedResponseV1MusicDetailedPostCompositionPlan],
        Field(
            None,
            description=(
                "A detailed composition plan to guide music generation. Cannot be used "
                "in conjunction with `prompt`."
            ),
        ),
        Body(),
    ]
    music_length_ms: Annotated[
        Optional[int],
        Field(
            None,
            ge=3000,
            le=600000,
            description=(
                "The length of the song to generate in milliseconds. Used only in "
                "conjunction with `prompt`. Must be between 3000ms and 600000ms. "
                "Optional - if not provided, the model will choose a length based on "
                "the prompt."
            ),
        ),
        Body(),
    ]
    model_id_: Annotated[
        Optional[MusicModelID],
        Field(None, description="The model to use for the generation."),
        Body(),
        WireName("model_id"),
        Gloss("Defaults to `music_v1` when omitted."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            le=2147483647,
            description=(
                "Random seed to initialize the music generation process. Providing the "
                "same seed with the same parameters can help achieve more consistent "
                "results, but exact reproducibility is not guaranteed and outputs may "
                "change across system updates. Cannot be used in conjunction with "
                "prompt."
            ),
        ),
        Body(),
    ]
    force_instrumental: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, guarantees that the generated song will be instrumental. If "
                "false, the song may or may not be instrumental depending on the "
                "`prompt`. Can only be used with `prompt`."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    finetune_id: Annotated[
        Optional[str],
        Field(None, max_length=100, description="The ID of the finetune to use for the generation"),
        Body(),
    ]
    respect_sections_durations: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Controls how strictly section durations in the `composition_plan` are "
                "enforced. Only used with `composition_plan` and only applies to "
                "`music_v1`; for `music_v2` and `music_v2_5` section durations are "
                "always enforced and this is ignored. When false for `music_v1`, the "
                "model may adjust individual section durations for better quality and "
                "latency, while preserving the total song duration from the plan."
            ),
        ),
        Body(),
        Gloss("Defaults to `true` when omitted."),
    ]
    store_for_inpainting: Annotated[
        Optional[bool],
        Field(None, description="Whether to store the generated song for inpainting."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    with_timestamps: Annotated[
        Optional[bool],
        Field(
            None, description="Whether to return the timestamps of the words in the generated song."
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    with_waveform_visual: Annotated[
        Optional[bool],
        Field(None, description="Whether to return the visual waveform of the generated song."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    sign_with_c2pa: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to sign the generated song with C2PA. Applicable only for mp3 files."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
