# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs transcript operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Dict, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    DubbingSegmentUpdateRequest,
    DubbingTargetSegmentUpdateRequest,
)
from charter.types import Body, Path
from charter.types.model import PackModel

__all__ = [
    "TranscriptGetRequest",
    "TranscriptCreateSegmentRequest",
    "TranscriptUpdateSegmentRequest",
    "TranscriptDeleteSegmentRequest",
    "TranscriptUpdateSegmentsRequest",
    "TargetTranscriptGetRequest",
    "TargetTranscriptUpdateSegmentRequest",
    "TargetTranscriptUpdateSegmentsRequest",
    "TranscriptRegenerateRequest",
]


class TranscriptGetRequest(PackModel):
    """Get Dubbing Transcript

    The project's source transcript, as editable segments. Available once the project is
    `ready`.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project."),
        Path(),
    ]


class TranscriptCreateSegmentRequest(PackModel):
    """Add Dubbing Transcript Segment

    Enterprise only. Add a new source segment to the transcript. Its span must lie within
    the source media, last between 0.1 and 25 seconds, and not overlap another segment by
    the same speaker. Bumps the project's `revision`, discards the affected translations in
    every language target, and marks any target that had already completed `stale`. No audio
    changes until you regenerate a target.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project."),
        Path(),
    ]
    text: Annotated[
        str,
        Field(..., description="The text of the new segment."),
        Body(),
    ]
    speaker_id: Annotated[
        str,
        Field(..., description="Identifier of the segment's speaker."),
        Body(),
    ]
    start_s: Annotated[
        float,
        Field(..., description="Start time of the segment, in seconds."),
        Body(),
    ]
    end_s: Annotated[
        float,
        Field(..., description="End time of the segment, in seconds."),
        Body(),
    ]


class TranscriptUpdateSegmentRequest(PackModel):
    """Update Dubbing Transcript Segment

    Enterprise only. Edit a source segment's text, speaker, or timing. Omitted fields are
    left unchanged. Bumps the project's `revision`, discards the affected translations in
    every language target, and marks any target that had already completed `stale`. No audio
    changes until you regenerate a target.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project."),
        Path(),
    ]
    segment_id: Annotated[
        str,
        Field(..., description="Identifier of the segment to edit."),
        Path(),
    ]
    text: Annotated[
        Optional[str],
        Field(None, description="New text for the segment."),
        Body(),
    ]
    speaker_id: Annotated[
        Optional[str],
        Field(None, description="New speaker ID for the segment."),
        Body(),
    ]
    start_s: Annotated[
        Optional[float],
        Field(None, description="New start time, in seconds."),
        Body(),
    ]
    end_s: Annotated[
        Optional[float],
        Field(None, description="New end time, in seconds."),
        Body(),
    ]


class TranscriptDeleteSegmentRequest(PackModel):
    """Delete Dubbing Transcript Segment

    Enterprise only. Remove a source segment from the transcript so it is no longer dubbed.
    Bumps the project's `revision`, discards the affected translations in every language
    target, and marks any target that had already completed `stale`. No audio changes until
    you regenerate a target.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project."),
        Path(),
    ]
    segment_id: Annotated[
        str,
        Field(..., description="Identifier of the segment to remove."),
        Path(),
    ]


class TranscriptUpdateSegmentsRequest(PackModel):
    """Update Dubbing Transcript Segments

    Enterprise only. Edit several source segments' text, speaker, or timing in one atomic
    request: every edit applies or none does. Bumps the project's `revision`, discards the
    affected translations in every language target, and marks any target that had already
    completed `stale`. No audio changes until you regenerate a target.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project."),
        Path(),
    ]
    segments: Annotated[
        Optional[Dict[str, DubbingSegmentUpdateRequest]],
        Field(
            None,
            description=(
                "Map of segment ID to the partial update to apply to that segment. At "
                "least one entry and at most 500."
            ),
        ),
        Body(envelop=True),
    ]


class TargetTranscriptGetRequest(PackModel):
    """Get Dubbing Target Transcript

    A language target's transcript: source segments with their translations. Available once
    the target has produced an output. Returns a conflict while the target is still on its
    first dub, since it has no translations to return yet.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project."),
        Path(),
    ]
    language_id: Annotated[
        str,
        Field(..., description="Identifier of the language target."),
        Path(),
    ]


class TargetTranscriptUpdateSegmentRequest(PackModel):
    """Update Dubbing Target Transcript Segment

    Enterprise only. Edit a segment's translation for a language target. Omitted fields are
    left unchanged; an explicit null clears the field. Bumps the target's `revision` and
    marks it `stale` if it had already completed. The source transcript and the project's
    other languages are untouched, and no audio changes until you regenerate the target.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project."),
        Path(),
    ]
    language_id: Annotated[
        str,
        Field(..., description="Identifier of the language target."),
        Path(),
    ]
    segment_id: Annotated[
        str,
        Field(..., description="Identifier of the segment to edit."),
        Path(),
    ]
    translation: Annotated[
        Optional[str],
        Field(
            None, description="New translated text, or null to mark the segment for re-translation."
        ),
        Body(envelop=True),
    ]


class TargetTranscriptUpdateSegmentsRequest(PackModel):
    """Update Dubbing Target Transcript Segments

    Enterprise only. Edit several segments' translations for a language target in one atomic
    request: every edit applies or none does. Bumps the target's `revision` and marks it
    `stale` if it had already completed. The source transcript and the project's other
    languages are untouched, and no audio changes until you regenerate the target.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project."),
        Path(),
    ]
    language_id: Annotated[
        str,
        Field(..., description="Identifier of the language target."),
        Path(),
    ]
    segments: Annotated[
        Optional[Dict[str, DubbingTargetSegmentUpdateRequest]],
        Field(
            None,
            description=(
                "Map of segment ID to the translation edit to apply to that segment. At"
                " least one entry and at most 500."
            ),
        ),
        Body(envelop=True),
    ]


class TranscriptRegenerateRequest(PackModel):
    """Regenerate Dubbing Target

    Enterprise only. Re-dub a target from its edited transcript, re-synthesizing only the
    edited regions (charged like a generation, less the free-regeneration allowance).
    Accepted asynchronously: the target returns to `processing` and sends a
    `dubbing_language_completed` event to the project's `webhook_ids` when the re-dub lands,
    carrying the new output URLs. Returns a conflict when the target has no edits to apply —
    nothing is dispatched and nothing is charged.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project."),
        Path(),
    ]
    language_id: Annotated[
        str,
        Field(..., description="Identifier of the language target."),
        Path(),
    ]
