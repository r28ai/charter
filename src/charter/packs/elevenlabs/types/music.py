# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs music operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    AllowedOutputFormats,
    BodyComposeMusicV1MusicPostCompositionPlan,
    BodyComposeMusicWithADetailedResponseV1MusicDetailedPostCompositionPlan,
    MusicModelID,
    V1MusicDetailedPostParametersOutputFormat,
    V1MusicPostParametersOutputFormat,
    V1MusicStemSeparationPostRequestBodyContentMultipartFormDataSchemaStemVariationId,
    V1MusicUploadPostRequestBodyContentMultipartFormDataSchemaExtractCompositionPlan,
)
from charter.types import Body, FromContext, Gloss, Query, Upload, WireName
from charter.types.model import PackModel

__all__ = [
    "MusicSeparateStemsRequest",
    "MusicUploadRequest",
    "MusicVideoToMusicRequest",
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


class MusicVideoToMusicRequest(PackModel):
    """Video To Music

    Generate background music from one or more video files. Videos are combined in order.
    Optional description and style tags influence the generated music.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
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
    videos: Annotated[
        List[Upload],
        Field(
            ...,
            description=(
                "One or more video files sent via FormData array (multipart/form-data)."
                " They will be combined into one codec in order.\n"
                "            A maximum of 10 videos is allowed, where the total size of"
                " the combined video is limited to 200MB.\n"
                "            In total, the video can be up to 600 seconds long. Note "
                "that combining multiple videos may increase the request duration "
                "significantly. If possible, combine the videos beforehand."
            ),
        ),
        Body(),
        FromContext(),
    ]
    description: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=4100,
            description=(
                "Optional text description of the music you want. A maximum of 4100 "
                "characters is allowed."
            ),
        ),
        Body(),
    ]
    tags: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Optional list of style tags (e.g. ['upbeat', 'cinematic']). A maximum "
                "of 10 tags is allowed."
            ),
        ),
        Body(),
        Gloss("Defaults to `[]` when omitted."),
    ]
    model_id_: Annotated[
        Optional[MusicModelID],
        Field(None, description="The model to use for the generation."),
        Body(),
        WireName("model_id"),
        Gloss("Defaults to `music_v1` when omitted."),
    ]
    add_sfx: Annotated[
        Optional[bool],
        Field(None, description="When true, incorporate SFX cues from the video."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    separate_tracks: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, return a ZIP with separate music and SFX audio tracks "
                "instead of a single mixed file. Use this for more flexibility to layer"
                " the tracks."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    use_audio_as_reference: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, analyze the video's audio track and use its genres, BPM, "
                "instrumentation, mood, and arc as reference characteristics for music "
                "generation."
            ),
        ),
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


class MusicUploadRequest(PackModel):
    """Upload Music

    Upload a music file to be later used for inpainting. Price for uploading is the same as
    the one for song generation. All uploaded content gets inspected for copyright
    infringement. If copyrighted content is detected, half of the request cost is still
    charged.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    file: Annotated[
        Upload,
        Field(..., description="The audio file to upload."),
        Body(),
        FromContext(),
    ]
    extract_composition_plan: Annotated[
        Optional[V1MusicUploadPostRequestBodyContentMultipartFormDataSchemaExtractCompositionPlan],
        Field(
            None,
            description=(
                "Whether to generate and return the composition plan for the uploaded "
                "song. Pass a model id (`music_v1`, `music_v2` or `music_v2_5`) to "
                "control which composition plan format is returned. Passing "
                "`true`/`false` is deprecated; `true` defaults to the `music_v1` plan "
                "format. Enabling this will increase the latency."
            ),
        ),
        Body(),
    ]
    with_timestamps: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to transcribe the uploaded song and return word-level "
                "timestamps. If True, the response will include words_timestamps but "
                "will increase the latency."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    with_waveform_visual: Annotated[
        Optional[bool],
        Field(None, description="Whether to return the visual waveform of the uploaded song."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]


class MusicSeparateStemsRequest(PackModel):
    """Stem Separation

    Separate an audio file into individual stems. This endpoint might have high latency,
    depending on the length of the audio file.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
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
    file: Annotated[
        Upload,
        Field(..., description="The audio file to separate into stems."),
        Body(),
        FromContext(),
    ]
    stem_variation_id: Annotated[
        Optional[V1MusicStemSeparationPostRequestBodyContentMultipartFormDataSchemaStemVariationId],
        Field(None, description="The id of the stem variation to use."),
        Body(),
        Gloss("Defaults to `six_stems_v1` when omitted."),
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
