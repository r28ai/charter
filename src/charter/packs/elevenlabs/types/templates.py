# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs templates operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "TemplatesListRequest",
    "TemplatesGetRequest",
]


class TemplatesListRequest(PackModel):
    """List Templates

    List the published flows templates in your workspace, together with each runnable
    version's inputs and outputs. Use the ids here as `template_id` / `version_id` on `POST
    /v1/flows/templates/{template_id}/runs`. Versions built on models that are not available
    to you through the API are left out, so `versions` is empty when none of a template's
    published versions is runnable through this API. Templates shared with you by link, or
    published to Explore from another workspace, are not listed but can still be fetched and
    run by `template_id`.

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
        Field(
            None,
            ge=1,
            le=25,
            description=(
                "How many templates to return per page. Lower than the run list's "
                "ceiling because each row expands its versions' input and output "
                "schemas."
            ),
        ),
        Query(),
        Gloss("Defaults to `10` when omitted."),
    ]
    versions_per_template: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=10,
            description=(
                "How many of each template's published versions to return, newest "
                "first. `has_more_versions` tells you when a template has more."
            ),
        ),
        Query(),
        Gloss("Defaults to `3` when omitted."),
    ]
    search: Annotated[
        Optional[str],
        Field(
            None,
            max_length=100,
            description="Only return templates whose name or description contains this text.",
        ),
        Query(),
    ]


class TemplatesGetRequest(PackModel):
    """Get Template

    Retrieve one flows template, together with each runnable version's inputs and outputs.
    `versions` is empty when no published version is runnable through this API. Works for
    any template you can open, including templates shared with you by link or published to
    Explore from another workspace, which `GET /v1/flows/templates` does not list.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    template_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the template, as shown in the ElevenLabs app or by `GET "
                "/v1/flows/templates`."
            ),
        ),
        Path(),
    ]
    versions_per_template: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=10,
            description=(
                "How many of each template's published versions to return, newest "
                "first. `has_more_versions` tells you when a template has more."
            ),
        ),
        Query(),
        Gloss("Defaults to `10` when omitted."),
    ]
