# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs speech to text operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field, model_validator

from charter.packs.elevenlabs.types.common import (
    AdditionalFormats,
    V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaEntityDetection,
    V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaEntityRedaction,
    V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaFileFormat,
    V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaMultichannelOutputStyle,
    V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaTimestampsGranularity,
    V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaWebhookMetadata,
)
from charter.types import Body, FromContext, Gloss, Query, Upload, WireName
from charter.types.model import PackModel

__all__ = [
    "SpeechToTextConvertRequest",
]


class SpeechToTextConvertRequest(PackModel):
    """Create transcript

    Transcribe an audio or video file. If webhook is set to true, the request will be
    processed asynchronously and results sent to configured webhooks. When use_multi_channel
    is true and the provided audio has multiple channels, a 'transcripts' object with
    separate transcripts for each channel is returned; set
    multichannel_output_style='combined' to instead receive a single transcript with all
    channels merged and sorted by time. Otherwise, returns a single transcript. The optional
    webhook_metadata parameter allows you to attach custom data that will be included in
    webhook responses for request correlation and tracking.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    enable_logging: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enable_logging is set to false zero retention mode will be used "
                "for the request. This will mean log and transcript storage features "
                "are unavailable for this request. Zero retention mode may only be used"
                " by enterprise customers."
            ),
        ),
        Query(),
        Gloss("Defaults to `true` when omitted."),
    ]
    model_id_: Annotated[
        str,
        Field(..., description="The ID of the model to use for transcription."),
        Body(),
        WireName("model_id"),
    ]
    file: Annotated[
        Optional[Upload],
        Field(
            None,
            description=(
                "The file to transcribe (100ms minimum audio length). All major audio "
                "and video formats are supported. Exactly one of the file or "
                "cloud_storage_url parameters must be provided. The file size must be "
                "less than 5.0GB."
            ),
        ),
        Body(),
        FromContext(),
    ]
    language_code: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "An ISO-639-1 or ISO-639-3 language_code corresponding to the language "
                "of the audio file. Can sometimes improve transcription performance if "
                "known beforehand. Defaults to null, in this case the language is "
                "predicted automatically."
            ),
        ),
        Body(),
    ]
    transcript_edit: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Natural-language instruction applied to the final transcript (max 2000"
                " characters). The edited text is returned in 'edited_transcript' "
                "alongside the original transcript. Cannot be combined with "
                "entity_detection, entity_redaction or use_multi_channel. Usage of this"
                " parameter will incur an additional 30% surcharge on the base "
                "transcription cost, billed for at least 10 seconds of audio."
            ),
        ),
        Body(),
    ]
    tag_audio_events: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to tag audio events like (laughter), (footsteps), etc. in the "
                "transcription."
            ),
        ),
        Body(),
        Gloss("Defaults to `true` when omitted."),
    ]
    num_speakers: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=32,
            description=(
                "The maximum amount of speakers talking in the uploaded file. Can help "
                "with predicting who speaks when. The maximum amount of speakers that "
                "can be predicted is 32. Defaults to null, in this case the amount of "
                "speakers is set to the maximum value the model supports."
            ),
        ),
        Body(),
    ]
    timestamps_granularity: Annotated[
        Optional[V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaTimestampsGranularity],
        Field(
            None,
            description=(
                "The granularity of the timestamps in the transcription. 'word' "
                "provides word-level timestamps and 'character' provides "
                "character-level timestamps per word."
            ),
        ),
        Body(),
        Gloss("Defaults to `word` when omitted."),
    ]
    diarize: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to annotate which speaker is currently talking in the uploaded file."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    diarization_threshold: Annotated[
        Optional[float],
        Field(
            None,
            ge=0.1,
            le=0.4,
            description=(
                "Diarization threshold to apply during speaker diarization. A higher "
                "value means there will be a lower chance of one speaker being diarized"
                " as two different speakers but also a higher chance of two different "
                "speakers being diarized as one speaker (less total speakers "
                "predicted). A low value means there will be a higher chance of one "
                "speaker being diarized as two different speakers but also a lower "
                "chance of two different speakers being diarized as one speaker (more "
                "total speakers predicted). Can only be set when diarize=True and "
                "num_speakers=None. Defaults to None, in which case we will choose a "
                "threshold based on the model_id (0.22 usually)."
            ),
        ),
        Body(),
    ]
    additional_formats: Annotated[
        Optional[AdditionalFormats],
        Field(None, description="A list of additional formats to export the transcript to."),
        Body(),
    ]
    file_format: Annotated[
        Optional[V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaFileFormat],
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
    cloud_storage_url: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "[Deprecated] This parameter is deprecated and will be removed in the "
                "future. Use 'source_url' instead.The HTTPS URL of the file to "
                "transcribe. Exactly one of the file or cloud_storage_url parameters "
                "must be provided. The file must be accessible via HTTPS and the file "
                "size must be less than 2GB. Any valid HTTPS URL is accepted, including"
                " URLs from cloud storage providers (AWS S3, Google Cloud Storage, "
                "Cloudflare R2, etc.), CDNs, or any other HTTPS source. URLs can be "
                "pre-signed or include authentication tokens in query parameters."
            ),
        ),
        Body(),
    ]
    source_url: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The URL of an audio or video file to transcribe. Supports hosted video"
                " or audio files, YouTube video URLs, TikTok video URLs, and other "
                "video hosting services."
            ),
        ),
        Body(),
    ]
    webhook: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to send the transcription result to configured speech-to-text "
                "webhooks.  If set the request will return early without the "
                "transcription, which will be delivered later via webhook."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    webhook_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Optional specific webhook ID to send the transcription result to. Only"
                " valid when webhook is set to true. If not provided, transcription "
                "will be sent to all configured speech-to-text webhooks."
            ),
        ),
        Body(),
    ]
    temperature: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=2,
            description=(
                "Controls the randomness of the transcription output. Accepts values "
                "between 0.0 and 2.0, where higher values result in more diverse and "
                "less deterministic results. If omitted, we will use a temperature "
                "based on the model you selected which is usually 0."
            ),
        ),
        Body(),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            le=2147483647,
            description=(
                "If specified, our system will make a best effort to sample "
                "deterministically, such that repeated requests with the same seed and "
                "parameters should return the same result. Determinism is not "
                "guaranteed. Must be an integer between 0 and 2147483647."
            ),
        ),
        Body(),
    ]
    use_multi_channel: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether the audio file contains multiple channels where each channel "
                "contains a single speaker. When enabled, each channel is transcribed "
                "independently. By default a separate transcript is returned per "
                "channel; set multichannel_output_style='combined' to instead receive a"
                " single transcript with all channels merged and sorted by time. Each "
                "word in the response includes a 'channel_index' field indicating which"
                " channel it was spoken on. A maximum of 5 channels is supported. Each "
                "channel is billed independently at the full audio duration, so cost "
                "scales linearly with the number of channels."
            ),
        ),
        Body(),
    ]
    multichannel_output_style: Annotated[
        Optional[
            V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaMultichannelOutputStyle
        ],
        Field(
            None,
            description=(
                "Controls the response shape when use_multi_channel is enabled. "
                "'separate' (default) returns one transcript per channel under "
                "'transcripts'. 'combined' merges all channels into a single transcript"
                " whose words are sorted by start time, each carrying a 'channel_index'"
                " - matching the single-channel response shape. 'combined' requires "
                "timestamps (timestamps_granularity must not be 'none') and does not "
                "support entity detection or redaction."
            ),
        ),
        Body(),
    ]
    webhook_metadata: Annotated[
        Optional[V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaWebhookMetadata],
        Field(
            None,
            description=(
                "Optional metadata to be included in the webhook response. This should "
                "be a JSON string representing an object with a maximum depth of 2 "
                "levels and maximum size of 16KB. Useful for tracking internal IDs, job"
                " references, or other contextual information."
            ),
        ),
        Body(),
    ]
    entity_detection: Annotated[
        Optional[V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaEntityDetection],
        Field(
            None,
            description=(
                "Detect entities in the transcript. Can be 'all' to detect all "
                "entities, a single entity type or category string, or a list of entity"
                " types/categories. Categories include 'pii', 'phi', 'pci', 'other', "
                "'offensive_language'. When enabled, detected entities will be returned"
                " in the 'entities' field with their text, type, and character "
                "positions."
            ),
        ),
        Body(),
    ]
    no_verbatim: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, the transcription will not have any filler words, false "
                "starts and non-speech sounds. Only supported with scribe_v2 model."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    use_speaker_library: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to use the speaker library for identifying known speakers "
                "during diarization. When enabled and diarize is true, detected "
                "speakers will be matched against registered speakers in the "
                "workspace's speaker library."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    detect_speaker_roles: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to detect speaker roles (agent vs customer). Requires "
                "diarize=true. Cannot be used with use_multi_channel=true. When "
                "enabled, speaker_id values will be 'agent' and 'customer' instead of "
                "'speaker_0', 'speaker_1', etc. Usage incurs an additional 10% "
                "surcharge on base transcription cost."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    entity_redaction: Annotated[
        Optional[V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaEntityRedaction],
        Field(
            None,
            description=(
                "Redact entities from the transcript text. Accepts the same format as "
                "entity_detection: 'all', a category ('pii', 'phi'), or specific entity"
                " types. Must be a subset of entity_detection. When redaction is "
                "enabled, the entities field will not be returned."
            ),
        ),
        Body(),
    ]
    entity_redaction_mode: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "How to format redacted entities. 'redacted' replaces with {REDACTED}, "
                "'entity_type' replaces with {ENTITY_TYPE}, 'enumerated_entity_type' "
                "replaces with {ENTITY_TYPE_N} where N enumerates each occurrence. Only"
                " used when entity_redaction is set."
            ),
        ),
        Body(),
        Gloss("Defaults to `enumerated_entity_type` when omitted."),
    ]
    keyterms: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of keyterms to bias the transcription towards.           The "
                "keyterms are words or phrases you want the model to recognise more "
                "accurately.           The number of keyterms cannot exceed 1000."
                "           The length of each keyterm must be less than 50 characters."
                "           Keyterms can contain at most 5 words (after normalisation)."
                '           For example ["hello", "world", "technical term"].'
                "           The following characters are not supported: `<`, `>`, `{`, "
                "`}`, `[`, `]`, `\\`.           Usage of this parameter will incur an "
                "additional 20% surcharge on the base transcription cost.           "
                "When more than 100 keyterms are provided, a minimum billable duration "
                "of 20 seconds applies per request."
            ),
        ),
        Body(),
        Gloss("Defaults to `[]` when omitted."),
    ]

    @model_validator(mode="after")
    def _speaker_roles_need_diarization(self) -> SpeechToTextConvertRequest:
        """ElevenLabs: "Requires diarize=true. Cannot be used with use_multi_channel=true." """
        if self.detect_speaker_roles:
            if not self.diarize:
                raise ValueError(
                    "detect_speaker_roles requires diarize=true. Set diarize to true as "
                    "well, or drop detect_speaker_roles."
                )
            if self.use_multi_channel:
                raise ValueError(
                    "detect_speaker_roles cannot be used with use_multi_channel=true. "
                    "Drop one of them."
                )
        return self
