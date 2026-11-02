# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs language operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Dict, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import VoiceSettings
from charter.types import Body, Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "LanguageCreateRequest",
    "LanguageListRequest",
    "LanguageGetRequest",
    "LanguageDeleteRequest",
]


class LanguageCreateRequest(PackModel):
    """Create Dubbing Language Target

    Add a language to dub a project into, and queue the dub.

    This is the call that produces dubbed audio, and it is billed per generation. The target
    is created `queued` and starts as soon as the project is `ready`, so it can be added at
    any point after the project is created. It inherits the project's dubbing model and
    cannot pick another.

    A project created with `webhook_ids` sends a `dubbing_language_completed` event carrying
    the output download URLs, so we recommend subscribing rather than polling this target to
    completion.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the parent dubbing project."),
        Path(),
    ]
    target_language: Annotated[
        str,
        Field(
            ...,
            description=(
                "BCP-47 language tag to dub the project into (for example, `fr` or "
                "`es-MX`). Must be one of the [languages the project's dubbing model "
                "supports](https://elevenlabs.io/docs/help-center/product/dubbing/which-languages-are-supported-in-dubbing),"
                " and a region-qualified tag must be one of the supported dialects."
            ),
        ),
        Body(),
    ]
    voice_settings: Annotated[
        Optional[VoiceSettings],
        Field(
            None,
            description=(
                "Voice settings applied to every speaker in this language. Omit to use "
                "the defaults."
            ),
        ),
        Body(),
    ]
    translations: Annotated[
        Optional[Dict[str, str]],
        Field(
            None,
            description=(
                "Enterprise only. Optional translations to use instead of machine "
                "translation. A map from each source segment's `external_id` (or its "
                "`id`, if you supplied none) to the translated text; every source "
                "segment must be covered exactly once. At most 20,000 entries, totaling"
                " at most 4 MiB of text. See [Bring your own "
                "transcript](https://elevenlabs.io/docs/eleven-api/guides/how-to/dubbing/bring-your-own-transcript)."
            ),
        ),
        Body(),
    ]


class LanguageListRequest(PackModel):
    """List Dubbing Language Targets

    List a project's language targets, cursor-paginated, each with signed output URLs once
    it has produced an output.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the parent dubbing project."),
        Path(),
    ]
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
                "Number of language targets per page. Clamped to between 1 and 100 "
                "rather than rejected, so a larger value returns a full page."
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
                "Filter to targets in this status: `queued`, `processing`, `completed`,"
                " `stale`, or `failed`. Omit to return every status."
            ),
        ),
        Query(),
    ]


class LanguageGetRequest(PackModel):
    """Get Dubbing Language Target

    Full language-target detail. Once the target reports `completed`, `outputs` carries the
    signed download URLs. To learn when that happens, we recommend the project's
    `webhook_ids` subscription rather than polling this endpoint; fetch here when a
    delivered URL has expired, or to reconcile after an edit.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the parent dubbing project."),
        Path(),
    ]
    language_id: Annotated[
        str,
        Field(..., description="Identifier of the language target to fetch."),
        Path(),
    ]


class LanguageDeleteRequest(PackModel):
    """Delete Dubbing Language Target

    Delete a language target and its outputs, leaving the project and its other languages
    intact. This cannot be undone, and a dub already running is still billed.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    project_id: Annotated[
        str,
        Field(..., description="Identifier of the parent dubbing project."),
        Path(),
    ]
    language_id: Annotated[
        str,
        Field(..., description="Identifier of the language target to delete."),
        Path(),
    ]
