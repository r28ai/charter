# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs speech to speech operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    V1VoiceChangerVoiceIdPostParametersOutputFormat,
    V1VoiceChangerVoiceIdPostRequestBodyContentMultipartFormDataSchemaFileFormat,
)
from charter.types import Body, FromContext, Gloss, Mode, Path, Query, Upload, WireName
from charter.types.model import PackModel

__all__ = [
    "SpeechToSpeechConvertRequest",
]


class SpeechToSpeechConvertRequest(PackModel):
    """Voice changer

    Transform audio from one voice to another. Maintain full control over emotion, timing
    and delivery.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    voice_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "ID of the voice to be used. Use the [Get "
                "voices](https://elevenlabs.io/docs/api-reference/voices/search) endpoint list all the "
                "available voices."
            ),
        ),
        Path(),
    ]
    enable_logging: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enable_logging is set to false zero retention mode will be used "
                "for the request. This will mean history features are unavailable for "
                "this request, including request stitching. Zero retention mode may "
                "only be used by enterprise customers."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    optimize_streaming_latency: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "You can turn on latency optimizations at some cost of quality. The "
                "best possible final latency varies by model. Possible values:\n"
                "0 - default mode (no latency optimizations)\n"
                "1 - normal latency optimizations (about 50% of possible latency "
                "improvement of option 3)\n"
                "2 - strong latency optimizations (about 75% of possible latency "
                "improvement of option 3)\n"
                "3 - max latency optimizations\n"
                "4 - max latency optimizations, but also with text normalizer turned "
                "off for even more latency savings (best latency, but can mispronounce "
                "eg numbers and dates).\n"
                "\n"
                "Defaults to None."
            ),
        ),
        Mode("disabled"),
        Query(),
    ]
    output_format: Annotated[
        Optional[V1VoiceChangerVoiceIdPostParametersOutputFormat],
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
    audio: Annotated[
        Upload,
        Field(
            ...,
            description=(
                "The audio file which holds the content and emotion that will control "
                "the generated speech."
            ),
        ),
        Body(),
        FromContext(),
    ]
    model_id_: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Identifier of the model that will be used, you can query them using "
                "GET /v1/models. The model needs to have support for speech to speech, "
                "you can check this using the can_do_voice_conversion property."
            ),
        ),
        Body(),
        WireName("model_id"),
        Gloss("Defaults to `eleven_english_sts_v2` when omitted."),
    ]
    voice_settings: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Voice settings overriding stored settings for the given voice. They "
                "are applied only on the given request. Needs to be send as a JSON "
                "encoded string."
            ),
        ),
        Body(),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "If specified, our system will make a best effort to sample "
                "deterministically, such that repeated requests with the same seed and "
                "parameters should return the same result. Determinism is not "
                "guaranteed. Must be integer between 0 and 4294967295."
            ),
        ),
        Body(),
    ]
    remove_background_noise: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set, will remove the background noise from your audio input using "
                "our audio isolation model. Only applies to Voice Changer."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    file_format: Annotated[
        Optional[V1VoiceChangerVoiceIdPostRequestBodyContentMultipartFormDataSchemaFileFormat],
        Field(
            None,
            description=(
                "The format of input audio. Options are 'pcm_s16le_16' or 'other' For "
                "`pcm_s16le_16`, the input audio must be 16-bit PCM at a 16kHz sample "
                "rate, single channel (mono), and little-endian byte order. Latency "
                "will be lower than with passing an encoded waveform."
            ),
        ),
        Body(),
        Gloss("Defaults to `other` when omitted."),
    ]
