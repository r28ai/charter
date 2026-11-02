# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs project operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    V1DubbingProjectGetParametersSortDirection,
    V1DubbingProjectPostRequestBodyContentMultipartFormDataSchemaModelId,
)
from charter.types import Body, FromContext, Gloss, Path, Query, Upload, WireName
from charter.types.model import PackModel

__all__ = [
    "DubbingProjectCreateRequest",
    "DubbingProjectListRequest",
    "DubbingProjectGetRequest",
    "DubbingProjectDeleteRequest",
]


class DubbingProjectCreateRequest(PackModel):
    """Create Dubbing Project

    Create a dubbing project from an uploaded file (`file`) or a source URL (`source_url`).

    Returns as soon as the project record exists, before the source has been fetched: the
    project starts `queued` and reaches `ready` once its source has been transcribed. Add a
    language target to it for each language you want, or pass `target_language` to queue the
    first one here.

    Creating a project incurs a minimum charge of one language: you are charged for at least
    one language's dubbing when the project is created, before any output exists. This
    charge prepays the first language target — the first target you add, or the one queued
    via `target_language`, consumes it — and each additional language is charged separately.

    Preparation can take minutes on a long source, so we recommend passing `webhook_ids` to
    be notified when the project turns `ready` or `failed`, rather than polling for it.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    file: Annotated[
        Optional[Upload],
        Field(
            None,
            description=(
                "The source media file to dub: an audio or video file of at most 3 GiB."
                " Provide this or `source_url`, not both."
            ),
        ),
        Body(),
        FromContext(),
    ]
    source_url: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Public HTTP(S) URL the source media is fetched from server-side, "
                "subject to the same size and format limits as an upload. Provide this "
                "or `file`, not both."
            ),
        ),
        Body(),
    ]
    reference: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Optional free-form string (at most 500 characters) to identify the "
                "project on your end. Stored and echoed back verbatim; it does not "
                "affect the dub."
            ),
        ),
        Body(),
    ]
    source_language: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "BCP-47 language tag of the source media; must be a language the "
                "transcription model supports. Any region or script subtag is ignored, "
                "since transcription is per-language. Omit to auto-detect."
            ),
        ),
        Body(),
    ]
    model_id_: Annotated[
        Optional[V1DubbingProjectPostRequestBodyContentMultipartFormDataSchemaModelId],
        Field(
            None,
            description=(
                "Dubbing model (`dubbing_v1` or `dubbing_v2`) every language target of "
                "this project is dubbed with. Defaults to `dubbing_v2`. Fixed at create"
                " time — the source is prepared for this model, so neither the project "
                "nor an individual target can change it later."
            ),
        ),
        Body(),
        WireName("model_id"),
    ]
    keyterms: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Key terms to bias transcription and translation toward (for example, "
                "product or brand names). At most 1,000 terms; each term at most 50 "
                "characters and 5 words; the characters `<>{}[]\\` are not allowed. "
                "Terms are trimmed and deduplicated. Repeat the field once per term, or"
                " pass a single JSON array."
            ),
        ),
        Body(),
    ]
    webhook_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "IDs of workspace webhooks to notify as this project progresses — the "
                "alternative to polling, and what we recommend. Each receives a "
                "`dubbing_project_ready` or `dubbing_project_failed` event for the "
                "project, and a `dubbing_language_completed` or "
                "`dubbing_language_failed` event for every language under it; "
                "`dubbing_language_completed` carries the output download URLs. At most"
                " 3 IDs, each already configured in your workspace — see "
                "[Webhooks](https://elevenlabs.io/docs/eleven-api/resources/webhooks) "
                "for how to create one and verify its signature. Repeat the field once "
                "per ID, or pass a single JSON array or comma-separated string. "
                "Delivery is best-effort and can repeat, so we recommend handling "
                "events idempotently."
            ),
        ),
        Body(),
    ]
    target_language: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Optional shortcut: also create a language target in this BCP-47 "
                "language, queued to start once the project is ready — equivalent to "
                "creating the project and then creating one language target. Must be "
                "one of the [languages the dubbing model "
                "supports](https://elevenlabs.io/docs/help-center/product/dubbing/which-languages-are-supported-in-dubbing),"
                " and a region-qualified tag must be one of the supported dialects. "
                "This is the first language target, so it consumes the project's "
                "minimum charge rather than adding to it. Its ID is returned in "
                "`language_ids`."
            ),
        ),
        Body(),
    ]
    transcript: Annotated[
        Optional[Upload],
        Field(
            None,
            description=(
                "Enterprise only. Optional JSON transcript to use instead of "
                'transcribing the source: a `{"segments": [...]}` document, at most '
                "20,000 segments and 4 MiB. See [Bring your own "
                "transcript](https://elevenlabs.io/docs/eleven-api/guides/how-to/dubbing/bring-your-own-transcript)"
                " for the segment fields and their constraints. `source_language` is "
                "required whenever a transcript is provided. If any segment carries a "
                "`translation`, `target_language` is required and every segment must "
                "carry one; those translations seed the target created via "
                "`target_language`, which then skips machine translation."
            ),
        ),
        Body(),
        FromContext(),
    ]


class DubbingProjectListRequest(PackModel):
    """List Dubbing Projects

    List the dubbing projects in your workspace that you can access, newest first,
    cursor-paginated. Listed projects carry no `language_ids`; fetch a project, or list its
    language targets, to see them.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    cursor: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Pass the `next_cursor` from a previous response to fetch the page "
                "after it. Omit for the first page."
            ),
        ),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Number of projects per page. Clamped to between 1 and 100 rather than "
                "rejected, so a larger value returns a full page."
            ),
        ),
        Query(),
        Gloss("Defaults to `20` when omitted."),
    ]
    status: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Filter to projects in this status: `queued`, `preparing`, `ready`, or "
                "`failed`. Omit to return every status."
            ),
        ),
        Query(),
    ]
    sort_direction: Annotated[
        Optional[V1DubbingProjectGetParametersSortDirection],
        Field(None, description="Sort by creation time; newest first by default."),
        Query(),
    ]


class DubbingProjectGetRequest(PackModel):
    """Get Dubbing Project

    Full project detail, including the IDs of every language target under it. To follow a
    project to `ready`, we recommend a `webhook_ids` subscription rather than polling this
    endpoint.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project to fetch."),
        Path(),
    ]


class DubbingProjectDeleteRequest(PackModel):
    """Delete Dubbing Project

    Delete a project, every language target under it, and their stored media and outputs.
    This cannot be undone, and a dub already running is still billed.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the dubbing project to delete."),
        Path(),
    ]
