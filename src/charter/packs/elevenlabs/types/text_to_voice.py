# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs text to voice operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Dict, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    AllowedOutputFormats,
    VoiceDesignRequestModelModelId,
)
from charter.types import Body, Gloss, Path, Query, WireName
from charter.types.model import PackModel

__all__ = [
    "TextToVoiceDesignRequest",
    "TextToVoiceCreateRequest",
    "TextToVoiceRemixRequest",
]


class TextToVoiceDesignRequest(PackModel):
    """Design A Voice.

    Design a voice via a prompt. This method returns a list of voice previews. Each preview
    has a generated_voice_id and a sample of the voice as base64 encoded mp3 audio. To
    create a voice use the generated_voice_id of the preferred preview with the
    /v1/text-to-voice endpoint.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    output_format: Annotated[
        Optional[AllowedOutputFormats],
        Field(
            None,
            description=(
                "Output format of the generated audio. Formatted as "
                "codec_sample_rate_bitrate. So an mp3 with 22.05kHz sample rate at "
                "32kbs is represented as mp3_22050_32. MP3 with 192kbps bitrate "
                "requires you to be subscribed to Creator tier or above. PCM with "
                "44.1kHz sample rate requires you to be subscribed to Pro tier or "
                "above. Note that the μ-law format (sometimes written mu-law, often "
                "approximated as u-law) is commonly used for Twilio audio inputs."
            ),
        ),
        Query(),
    ]
    voice_description: Annotated[
        str,
        Field(
            ...,
            min_length=20,
            max_length=1000,
            description="Description to use for the created voice.",
        ),
        Body(),
    ]
    model_id_: Annotated[
        Optional[VoiceDesignRequestModelModelId],
        Field(
            None,
            description=(
                "Model to use for the voice generation. Possible values: "
                "eleven_multilingual_ttv_v2, eleven_ttv_v3."
            ),
        ),
        Body(),
        WireName("model_id"),
        Gloss("Defaults to `eleven_multilingual_ttv_v2` when omitted."),
    ]
    text: Annotated[
        Optional[str],
        Field(
            None,
            min_length=100,
            max_length=1000,
            description="Text to generate, text length has to be between 100 and 1000.",
        ),
        Body(),
    ]
    auto_generate_text: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to automatically generate a text suitable for the voice description."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    loudness: Annotated[
        Optional[float],
        Field(
            None,
            ge=-1,
            le=1,
            description=(
                "Controls the volume level of the generated voice. -1 is quietest, 1 is"
                " loudest, 0 corresponds to roughly -24 LUFS."
            ),
        ),
        Body(),
        Gloss("Defaults to `0.5` when omitted."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            le=2147483647,
            description=(
                "Random number that controls the voice generation. Same seed with same "
                "inputs produces same voice."
            ),
        ),
        Body(),
    ]
    guidance_scale: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=100,
            description=(
                "Controls how closely the AI follows the prompt. Lower numbers give the"
                " AI more freedom to be creative, while higher numbers force it to "
                "stick more to the prompt. High numbers can cause voice to sound "
                "artificial or robotic. We recommend to use longer, more detailed "
                "prompts at lower Guidance Scale."
            ),
        ),
        Body(),
        Gloss("Defaults to `5` when omitted."),
    ]
    stream_previews: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Determines whether the Text to Voice previews should be included in "
                "the response. If true, only the generated IDs will be returned which "
                "can then be streamed via the "
                "/v1/text-to-voice/:generated_voice_id/stream endpoint."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    should_enhance: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to enhance the voice description using AI to add more detail "
                "and improve voice generation quality. When enabled, the system will "
                "automatically expand simple prompts into more detailed voice "
                "descriptions. Defaults to False"
            ),
        ),
        Body(),
    ]
    remixing_session_id: Annotated[
        Optional[str],
        Field(None, description="The remixing session id."),
        Body(),
    ]
    remixing_session_iteration_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The id of the remixing session iteration where these generations "
                "should be attached to. If not provided, a new iteration will be "
                "created."
            ),
        ),
        Body(),
    ]
    quality: Annotated[
        Optional[float],
        Field(
            None,
            ge=-1,
            le=1,
            description="Higher quality results in better voice output but less variety.",
        ),
        Body(),
    ]
    reference_audio_base64: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Reference audio to use for the voice generation. The audio should be "
                "base64 encoded. Only supported when using the  eleven_ttv_v3 model."
            ),
        ),
        Body(),
    ]
    prompt_strength: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Controls the balance of prompt versus reference audio when generating "
                "voice samples. 0 means almost no prompt influence, 1 means almost no "
                "reference audio influence. Only supported when using the eleven_ttv_v3"
                " model."
            ),
        ),
        Body(),
    ]


class TextToVoiceCreateRequest(PackModel):
    """Create A New Voice From Voice Preview

    Create a voice from previously generated voice preview. This endpoint should be called
    after you fetched a generated_voice_id using POST /v1/text-to-voice/design or POST
    /v1/text-to-voice/:voice_id/remix.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    voice_name: Annotated[
        str,
        Field(..., description="Name to use for the created voice."),
        Body(),
    ]
    voice_description: Annotated[
        str,
        Field(
            ...,
            min_length=20,
            max_length=1000,
            description="Description to use for the created voice.",
        ),
        Body(),
    ]
    generated_voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The generated_voice_id to create; obtain it from POST "
                "/v1/text-to-voice/design, POST /v1/text-to-voice/:voice_id/remix, or "
                "the response headers when generating previews."
            ),
        ),
        Body(),
    ]
    labels: Annotated[
        Optional[Dict[str, str]],
        Field(
            None, description="Optional, metadata to add to the created voice. Defaults to None."
        ),
        Body(),
    ]
    played_not_selected_voice_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "List of voice ids that the user has played but not selected. Used for RLHF."
            ),
        ),
        Body(),
    ]


class TextToVoiceRemixRequest(PackModel):
    """Remix A Voice.

    Remix an existing voice via a prompt. This method returns a list of voice previews. Each
    preview has a generated_voice_id and a sample of the voice as base64 encoded mp3 audio.
    To create a voice use the generated_voice_id of the preferred preview with the
    /v1/text-to-voice endpoint.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "Voice ID to be used, you can use https://api.elevenlabs.io/v1/voices "
                "to list all the available voices."
            ),
        ),
        Path(),
    ]
    output_format: Annotated[
        Optional[AllowedOutputFormats],
        Field(
            None,
            description=(
                "Output format of the generated audio. Formatted as "
                "codec_sample_rate_bitrate. So an mp3 with 22.05kHz sample rate at "
                "32kbs is represented as mp3_22050_32. MP3 with 192kbps bitrate "
                "requires you to be subscribed to Creator tier or above. PCM with "
                "44.1kHz sample rate requires you to be subscribed to Pro tier or "
                "above. Note that the μ-law format (sometimes written mu-law, often "
                "approximated as u-law) is commonly used for Twilio audio inputs."
            ),
        ),
        Query(),
    ]
    voice_description: Annotated[
        str,
        Field(
            ...,
            min_length=5,
            max_length=1000,
            description="Description of the changes to make to the voice.",
        ),
        Body(),
    ]
    text: Annotated[
        Optional[str],
        Field(
            None,
            min_length=100,
            max_length=1000,
            description="Text to generate, text length has to be between 100 and 1000.",
        ),
        Body(),
    ]
    auto_generate_text: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to automatically generate a text suitable for the voice description."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    loudness: Annotated[
        Optional[float],
        Field(
            None,
            ge=-1,
            le=1,
            description=(
                "Controls the volume level of the generated voice. -1 is quietest, 1 is"
                " loudest, 0 corresponds to roughly -24 LUFS."
            ),
        ),
        Body(),
        Gloss("Defaults to `0.5` when omitted."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            le=2147483647,
            description=(
                "Random number that controls the voice generation. Same seed with same "
                "inputs produces same voice."
            ),
        ),
        Body(),
    ]
    guidance_scale: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=100,
            description=(
                "Controls how closely the AI follows the prompt. Lower numbers give the"
                " AI more freedom to be creative, while higher numbers force it to "
                "stick more to the prompt. High numbers can cause voice to sound "
                "artificial or robotic. We recommend to use longer, more detailed "
                "prompts at lower Guidance Scale."
            ),
        ),
        Body(),
        Gloss("Defaults to `2` when omitted."),
    ]
    stream_previews: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Determines whether the Text to Voice previews should be included in "
                "the response. If true, only the generated IDs will be returned which "
                "can then be streamed via the "
                "/v1/text-to-voice/:generated_voice_id/stream endpoint."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    remixing_session_id: Annotated[
        Optional[str],
        Field(None, description="The remixing session id."),
        Body(),
    ]
    remixing_session_iteration_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The id of the remixing session iteration where these generations "
                "should be attached to. If not provided, a new iteration will be "
                "created."
            ),
        ),
        Body(),
    ]
    prompt_strength: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Controls the balance of prompt versus reference audio when generating "
                "voice samples. 0 means almost no prompt influence, 1 means almost no "
                "reference audio influence. Only supported when using the eleven_ttv_v3"
                " model."
            ),
        ),
        Body(),
    ]
