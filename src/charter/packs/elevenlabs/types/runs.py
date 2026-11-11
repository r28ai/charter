# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs runs operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Dict, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import TemplateRunInput, WebhookTarget
from charter.types import Body, Path, Query, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "RunsListRequest",
    "RunsCreateRequest",
    "RunsGetRequest",
]


class RunsListRequest(PackModel):
    """List Template Runs

    List this template's runs created through this API, newest first.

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
        Field(None, ge=1, le=100, description="How many runs to return per page."),
        Query(),
        ServerDefault(30),
    ]
    version_id: Annotated[
        Optional[str],
        Field(None, description="Only return runs of this template version id."),
        Query(),
    ]


class RunsCreateRequest(PackModel):
    """Create Template Run

    Start a run of a flows template. Pass `version_id` to pin a snapshot, or omit it / pass
    `latest` to run the latest published version. Set input values under `inputs`, keyed by
    input port id. The response is the run in its initial state, with every output already
    listed under its port id in `outputs`. Include `webhook` to receive a
    `flows_template_run` event carrying the finished run once its `status` is `completed` or
    `failed`; this is the recommended way to wait. Without one, fetch `GET
    /v1/flows/templates/{template_id}/runs/{run_id}` at a modest interval until the `status`
    is terminal.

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
    inputs: Annotated[
        Dict[str, TemplateRunInput],
        Field(
            ...,
            description=(
                "Input values keyed by input port id. Every input port of the version "
                "being run must be given; a missing or unknown id is rejected. Pass "
                "`{}` for a template with no inputs."
            ),
        ),
        Body(),
    ]
    version_id: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            description=(
                "The template snapshot to run. Pass a specific version id to pin that "
                "snapshot, or `latest` (the default when omitted) to run the template's"
                " most recently published version. Only published versions can be "
                "pinned, except by the template's owner, who may also pin an "
                "unpublished saved snapshot to try it out before publishing. The live "
                "draft is never run through this API."
            ),
        ),
        Body(),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the run's result to the workspace's configured flows "
                "webhooks once the run's `status` reaches `completed` or `failed`. One "
                "event for the whole run: the `flows_template_run` event's `data` "
                "matches the terminal response of `GET "
                "/v1/flows/templates/{template_id}/runs/{run_id}`."
            ),
        ),
        Body(),
    ]


class RunsGetRequest(PackModel):
    """Get Template Run

    Retrieve a template run: its `status`, rolled up from its outputs, and each output's own
    status and download URL once completed.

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
    run_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The run's ID, as `runs_create` or `runs_list` returns it."),
    ]
