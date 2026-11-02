# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs text to speech operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyTextToSpeechFullApplyTextNormalization,
    BodyTextToSpeechFullWithTimestampsApplyTextNormalization,
    EffectsSpecInput,
    PronunciationDictionaryVersionLocatorRequestModel,
    TextToSpeechGenerationRequest,
    V1FlowsTextToSpeechGetParametersStatusSchema,
    V1TextToSpeechVoiceIdPostParametersOutputFormat,
    V1TextToSpeechVoiceIdWithTimestampsPostParametersOutputFormat,
    VoiceSettingsResponseModel,
)
from charter.types import Body, Gloss, Mode, Path, Query, WireName
from charter.types.model import PackModel

__all__ = [
    "TextToSpeechConvertRequest",
    "TextToSpeechWithTimestampsRequest",
    "FlowsTextToSpeechListRequest",
    "FlowsTextToSpeechCreateRequest",
    "FlowsTextToSpeechGetRequest",
]


class TextToSpeechConvertRequest(PackModel):
    """Create speech

    Converts text into speech using a voice of your choice and returns audio.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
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
        Optional[V1TextToSpeechVoiceIdPostParametersOutputFormat],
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
    text: Annotated[
        str,
        Field(..., description="The text that will get converted into speech."),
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
        Gloss("Defaults to `eleven_multilingual_v2` when omitted."),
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
    voice_settings: Annotated[
        Optional[VoiceSettingsResponseModel],
        Field(
            None,
            description=(
                "Voice settings overriding stored settings for the given voice. They "
                "are applied only on the given request."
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
    previous_text: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The text that came before the text of the current request. Can be used"
                " to improve the speech's continuity when concatenating together "
                "multiple generations or to influence the speech's continuity in the "
                "current generation."
            ),
        ),
        Body(),
    ]
    next_text: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The text that comes after the text of the current request. Can be used"
                " to improve the speech's continuity when concatenating together "
                "multiple generations or to influence the speech's continuity in the "
                "current generation."
            ),
        ),
        Body(),
    ]
    previous_request_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of request_id of the samples that were generated before this "
                "generation. Can be used to improve the speech's continuity when "
                "splitting up a large task into multiple requests. The results will be "
                "best when the same model is used across the generations. In case both "
                "previous_text and previous_request_ids is send, previous_text will be "
                "ignored. A maximum of 3 request_ids can be send."
            ),
        ),
        Body(),
    ]
    next_request_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of request_id of the samples that come after this generation. "
                "next_request_ids is especially useful for maintaining the speech's "
                "continuity when regenerating a sample that has had some audio quality "
                "issues. For example, if you have generated 3 speech clips, and you "
                "want to improve clip 2, passing the request id of clip 3 as a "
                "next_request_id (and that of clip 1 as a previous_request_id) will "
                "help maintain natural flow in the combined speech. The results will be"
                " best when the same model is used across the generations. In case both"
                " next_text and next_request_ids is send, next_text will be ignored. A "
                "maximum of 3 request_ids can be send."
            ),
        ),
        Body(),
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
        Body(),
    ]
    apply_text_normalization: Annotated[
        Optional[BodyTextToSpeechFullApplyTextNormalization],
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
    apply_language_text_normalization: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This parameter controls language text normalization. This helps with "
                "proper pronunciation of text in some supported languages. WARNING: "
                "This parameter can heavily increase the latency of the request. "
                "Currently only supported for Japanese."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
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


class TextToSpeechWithTimestampsRequest(PackModel):
    """Create speech with timing

    Generate speech from text with precise character-level timing information for audio-text
    synchronization.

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
        Optional[V1TextToSpeechVoiceIdWithTimestampsPostParametersOutputFormat],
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
    text: Annotated[
        str,
        Field(..., description="The text that will get converted into speech."),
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
        Gloss("Defaults to `eleven_multilingual_v2` when omitted."),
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
    voice_settings: Annotated[
        Optional[VoiceSettingsResponseModel],
        Field(
            None,
            description=(
                "Voice settings overriding stored settings for the given voice. They "
                "are applied only on the given request."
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
    previous_text: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The text that came before the text of the current request. Can be used"
                " to improve the speech's continuity when concatenating together "
                "multiple generations or to influence the speech's continuity in the "
                "current generation."
            ),
        ),
        Body(),
    ]
    next_text: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The text that comes after the text of the current request. Can be used"
                " to improve the speech's continuity when concatenating together "
                "multiple generations or to influence the speech's continuity in the "
                "current generation."
            ),
        ),
        Body(),
    ]
    previous_request_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of request_id of the samples that were generated before this "
                "generation. Can be used to improve the speech's continuity when "
                "splitting up a large task into multiple requests. The results will be "
                "best when the same model is used across the generations. In case both "
                "previous_text and previous_request_ids is send, previous_text will be "
                "ignored. A maximum of 3 request_ids can be send."
            ),
        ),
        Body(),
    ]
    next_request_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of request_id of the samples that come after this generation. "
                "next_request_ids is especially useful for maintaining the speech's "
                "continuity when regenerating a sample that has had some audio quality "
                "issues. For example, if you have generated 3 speech clips, and you "
                "want to improve clip 2, passing the request id of clip 3 as a "
                "next_request_id (and that of clip 1 as a previous_request_id) will "
                "help maintain natural flow in the combined speech. The results will be"
                " best when the same model is used across the generations. In case both"
                " next_text and next_request_ids is send, next_text will be ignored. A "
                "maximum of 3 request_ids can be send."
            ),
        ),
        Body(),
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
        Body(),
    ]
    apply_text_normalization: Annotated[
        Optional[BodyTextToSpeechFullWithTimestampsApplyTextNormalization],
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
    apply_language_text_normalization: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This parameter controls language text normalization. This helps with "
                "proper pronunciation of text in some supported languages. WARNING: "
                "This parameter can heavily increase the latency of the request. "
                "Currently only supported for Japanese."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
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


class FlowsTextToSpeechListRequest(PackModel):
    """List Speech Generations

    List the speech generations created through this API, newest first.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    cursor: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Pagination cursor: the `next_cursor` value of the previous page's "
                "response. Omit it for the first page."
            ),
        ),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(None, ge=1, le=100, description="How many generations to return per page."),
        Query(),
        Gloss("Defaults to `30` when omitted."),
    ]
    status: Annotated[
        Optional[V1FlowsTextToSpeechGetParametersStatusSchema],
        Field(None, description="Only return generations with this lifecycle status."),
        Query(),
    ]
    model_id_: Annotated[
        Optional[str],
        Field(None, description="Only return generations of this model."),
        Query(),
        WireName("model_id"),
    ]


class FlowsTextToSpeechCreateRequest(PackModel):
    """Create Speech Generation

    Start a speech generation with the selected model. Charged per character via
    text-to-speech billing. Use this over `/v1/text-to-speech` for the asynchronous
    generation lifecycle or for models not offered there; for direct, synchronous speech
    synthesis, prefer `/v1/text-to-speech`.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    body: Annotated[
        Optional[TextToSpeechGenerationRequest],
        Field(None),
        Body(),
        Gloss("The generation: `model_id` picks the model and the fields it takes."),
    ]


class FlowsTextToSpeechGetRequest(PackModel):
    """Get Speech Generation

    Retrieve the status of a speech generation, and retrieve its output URL once completed.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    generation_id: Annotated[
        str,
        Field(...),
        Path(),
        Gloss("The generation's ID, as `flows_text_to_speech_create` returns it."),
    ]
