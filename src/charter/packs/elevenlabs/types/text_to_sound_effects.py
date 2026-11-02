# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs text to sound effects operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    SFXModelId,
    V1SoundGenerationPostParametersOutputFormat,
)
from charter.types import Body, Gloss, Query, WireName
from charter.types.model import PackModel

__all__ = [
    "TextToSoundEffectsConvertRequest",
]


class TextToSoundEffectsConvertRequest(PackModel):
    """Create sound effect

    Turn text into sound effects for your videos, voice-overs or video games using the most
    advanced sound effects models in the world.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    output_format: Annotated[
        Optional[V1SoundGenerationPostParametersOutputFormat],
        Field(
            None,
            description=(
                "Output format of the generated audio. Formatted as "
                "codec_sample_rate_bitrate. So an mp3 with 22.05kHz sample rate at "
                "32kbs is represented as mp3_22050_32. MP3 with 192kbps bitrate "
                "requires you to be subscribed to Creator tier or above. PCM and WAV "
                "formats with 44.1kHz sample rate requires you to be subscribed to Pro "
                "tier or above. Note that the μ-law format (sometimes written mu-law, "
                "often approximated as u-law) is commonly used for Twilio audio inputs."
            ),
        ),
        Query(),
        Gloss("Defaults to `mp3_44100_128` when omitted."),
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
    text: Annotated[
        str,
        Field(..., description="The text that will get converted into a sound effect."),
        Body(),
    ]
    loop: Annotated[
        Optional[bool],
        Field(None, description="Whether to create a sound effect that loops smoothly."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    duration_seconds: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "The duration of the sound which will be generated in seconds. Must be "
                "at least 0.5 and at most 30. If set to None we will guess the optimal "
                "duration using the prompt. Defaults to None."
            ),
        ),
        Body(),
    ]
    prompt_influence: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "A higher prompt influence makes your generation follow the prompt more"
                " closely while also making generations less variable. Must be a value "
                "between 0 and 1. Defaults to 0.3."
            ),
        ),
        Body(),
    ]
    model_id_: Annotated[
        Optional[SFXModelId],
        Field(None, description="The model ID to use for the sound generation."),
        Body(),
        WireName("model_id"),
        Gloss("Defaults to `eleven_text_to_sound_v2` when omitted."),
    ]
