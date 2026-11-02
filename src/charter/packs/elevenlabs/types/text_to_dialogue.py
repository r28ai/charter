# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs text to dialogue operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyTextToDialogueFullWithTimestampsApplyTextNormalization,
    BodyTextToDialogueMultiVoiceV1TextToDialoguePostApplyTextNormalization,
    DialogueInput,
    EffectsSpecInput,
    PronunciationDictionaryVersionLocatorRequestModel,
    ToDialogueSettingsResponseModel,
    V1TextToDialoguePostParametersOutputFormat,
    V1TextToDialogueWithTimestampsPostParametersOutputFormat,
)
from charter.types import Body, Gloss, Mode, Query, WireName
from charter.types.model import PackModel

__all__ = [
    "TextToDialogueConvertRequest",
    "TextToDialogueWithTimestampsRequest",
]


class TextToDialogueConvertRequest(PackModel):
    """Create dialogue

    Converts a list of text and voice ID pairs into speech (dialogue) and returns audio.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    output_format: Annotated[
        Optional[V1TextToDialoguePostParametersOutputFormat],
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
                "for the request. This will mean history features are unavailable for "
                "this request, including request stitching. Zero retention mode may "
                "only be used by enterprise customers."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    inputs: Annotated[
        List[DialogueInput],
        Field(
            ...,
            description=(
                "A list of dialogue inputs, each containing text and a voice ID which "
                "will be converted into speech. The maximum number of unique voice IDs "
                "is 10. For reliable generation, keep the total character count across "
                "all `inputs[].text` values at or below 2,000 characters per request. "
                "Longer requests can terminate early in streaming responses or return a"
                " validation error."
            ),
        ),
        Body(),
    ]
    model_id_: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Identifier of the model that will be used, you can query them using "
                "GET /v1/models. The model needs to have support for text to speech, "
                "you can check this using the can_do_text_to_speech property."
            ),
        ),
        Body(),
        WireName("model_id"),
        Gloss("Defaults to `eleven_v3` when omitted."),
    ]
    language_code: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Language code (ISO 639-1) used to enforce a language for the model and"
                " text normalization. If the model does not support the provided "
                "language code, it will be ignored. This parameter is not supported for"
                " multilingual_v2 models."
            ),
        ),
        Body(),
    ]
    settings: Annotated[
        Optional[ToDialogueSettingsResponseModel],
        Field(None, description="Settings controlling the dialogue generation."),
        Body(),
    ]
    previous_text: Annotated[
        Optional[str],
        Field(
            None,
            max_length=100,
            description=(
                "The text that comes immediately before this generation, used to "
                "condition the model for prosodic continuity. A maximum of 100 "
                "characters can be sent. Not supported by every model."
            ),
        ),
        Body(),
    ]
    future_text: Annotated[
        Optional[str],
        Field(
            None,
            max_length=100,
            description=(
                "The text that comes immediately after this generation, used to "
                "condition the model for prosodic continuity. A maximum of 100 "
                "characters can be sent. Not supported by every model."
            ),
        ),
        Body(),
    ]
    pronunciation_dictionary_locators: Annotated[
        Optional[List[PronunciationDictionaryVersionLocatorRequestModel]],
        Field(
            None,
            description=(
                "A list of pronunciation dictionary locators (id, version_id) to be "
                "applied to the text. They will be applied in order. You may have up to"
                " 3 locators per request"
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
    apply_text_normalization: Annotated[
        Optional[BodyTextToDialogueMultiVoiceV1TextToDialoguePostApplyTextNormalization],
        Field(
            None,
            description=(
                "This parameter controls text normalization with three modes: 'auto', "
                "'on', and 'off'. When set to 'auto', the system will automatically "
                "decide whether to apply text normalization (e.g., spelling out "
                "numbers). With 'on', text normalization will always be applied, while "
                "with 'off', it will be skipped."
            ),
        ),
        Body(),
        Gloss("Defaults to `auto` when omitted."),
    ]
    use_pvc_as_ivc: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to use the IVC version of a professional voice. This may "
                "improve expressiveness and reduce latency."
            ),
        ),
        Mode("disabled"),
        Body(),
    ]
    previous_request_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of request_ids of dialogue generations that came before this "
                "one. Used to condition the model for continuity when splitting a large"
                " task into multiple requests. A maximum of 3 request_ids can be sent. "
                "The last request_id is the audio which is closest to the current "
                "request. Not supported by every model."
            ),
        ),
        Body(),
    ]
    next_request_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of request_ids of dialogue generations that come after this "
                "one. Useful for maintaining continuity when regenerating a clip in the"
                " middle of a sequence. A maximum of 3 request_ids can be sent. The "
                "first request_id is the audio which is closest to the current request."
                " Not supported by every model."
            ),
        ),
        Body(),
    ]
    audio_effects: Annotated[
        Optional[EffectsSpecInput],
        Field(
            None,
            description=(
                "Audio effects applied to the generated audio. Unknown IDs return 404 "
                "with `param` naming the field. Reverb (`environment_id` with "
                "`send_level` above 0) and a non-zero `pan` produce stereo audio and "
                "are rejected with 400 for `ulaw_*`, `alaw_*`, and `pcm_*` output "
                "formats. Effects don't change the cost of the request."
            ),
        ),
        Body(),
    ]


class TextToDialogueWithTimestampsRequest(PackModel):
    """Text To Dialogue With Timestamps

    Generate dialogue from text with precise character-level timing information for
    audio-text synchronization.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    output_format: Annotated[
        Optional[V1TextToDialogueWithTimestampsPostParametersOutputFormat],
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
                "for the request. This will mean history features are unavailable for "
                "this request, including request stitching. Zero retention mode may "
                "only be used by enterprise customers."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    inputs: Annotated[
        List[DialogueInput],
        Field(
            ...,
            description=(
                "A list of dialogue inputs, each containing text and a voice ID which "
                "will be converted into speech. The maximum number of unique voice IDs "
                "is 10. For reliable generation, keep the total character count across "
                "all `inputs[].text` values at or below 2,000 characters per request. "
                "Longer requests can terminate early in streaming responses or return a"
                " validation error."
            ),
        ),
        Body(),
    ]
    model_id_: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Identifier of the model that will be used, you can query them using "
                "GET /v1/models. The model needs to have support for text to speech, "
                "you can check this using the can_do_text_to_speech property."
            ),
        ),
        Body(),
        WireName("model_id"),
        Gloss("Defaults to `eleven_v3` when omitted."),
    ]
    language_code: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Language code (ISO 639-1) used to enforce a language for the model and"
                " text normalization. If the model does not support the provided "
                "language code, it will be ignored. This parameter is not supported for"
                " multilingual_v2 models."
            ),
        ),
        Body(),
    ]
    settings: Annotated[
        Optional[ToDialogueSettingsResponseModel],
        Field(None, description="Settings controlling the dialogue generation."),
        Body(),
    ]
    pronunciation_dictionary_locators: Annotated[
        Optional[List[PronunciationDictionaryVersionLocatorRequestModel]],
        Field(
            None,
            description=(
                "A list of pronunciation dictionary locators (id, version_id) to be "
                "applied to the text. They will be applied in order. You may have up to"
                " 3 locators per request"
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
    apply_text_normalization: Annotated[
        Optional[BodyTextToDialogueFullWithTimestampsApplyTextNormalization],
        Field(
            None,
            description=(
                "This parameter controls text normalization with three modes: 'auto', "
                "'on', and 'off'. When set to 'auto', the system will automatically "
                "decide whether to apply text normalization (e.g., spelling out "
                "numbers). With 'on', text normalization will always be applied, while "
                "with 'off', it will be skipped."
            ),
        ),
        Body(),
        Gloss("Defaults to `auto` when omitted."),
    ]
    use_pvc_as_ivc: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to use the IVC version of a professional voice. This may "
                "improve expressiveness and reduce latency."
            ),
        ),
        Mode("disabled"),
        Body(),
    ]
    previous_request_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of request_ids of dialogue generations that came before this "
                "one. Used to condition the model for continuity when splitting a large"
                " task into multiple requests. A maximum of 3 request_ids can be sent. "
                "The last request_id is the audio which is closest to the current "
                "request. Not supported by every model."
            ),
        ),
        Body(),
    ]
    next_request_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of request_ids of dialogue generations that come after this "
                "one. Useful for maintaining continuity when regenerating a clip in the"
                " middle of a sequence. A maximum of 3 request_ids can be sent. The "
                "first request_id is the audio which is closest to the current request."
                " Not supported by every model."
            ),
        ),
        Body(),
    ]
    previous_text: Annotated[
        Optional[str],
        Field(
            None,
            max_length=100,
            description=(
                "The text that comes immediately before this generation, used to "
                "condition the model for prosodic continuity. A maximum of 100 "
                "characters can be sent. Not supported by every model."
            ),
        ),
        Body(),
    ]
    future_text: Annotated[
        Optional[str],
        Field(
            None,
            max_length=100,
            description=(
                "The text that comes immediately after this generation, used to "
                "condition the model for prosodic continuity. A maximum of 100 "
                "characters can be sent. Not supported by every model."
            ),
        ),
        Body(),
    ]
    audio_effects: Annotated[
        Optional[EffectsSpecInput],
        Field(
            None,
            description=(
                "Audio effects applied to the generated audio. Unknown IDs return 404 "
                "with `param` naming the field. Reverb (`environment_id` with "
                "`send_level` above 0) and a non-zero `pan` produce stereo audio and "
                "are rejected with 400 for `ulaw_*`, `alaw_*`, and `pcm_*` output "
                "formats. Effects don't change the cost of the request."
            ),
        ),
        Body(),
    ]
