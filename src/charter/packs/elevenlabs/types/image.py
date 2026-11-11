# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs image operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    ImageGenerationRequest,
    V1FlowsImageGetParametersStatusSchema,
)
from charter.types import Body, Path, Query, ServerDefault, Undocumented, WireName
from charter.types.model import PackModel

__all__ = [
    "FlowsImageListRequest",
    "FlowsImageCreateRequest",
    "FlowsImageGetRequest",
]


class FlowsImageListRequest(PackModel):
    """List Image Generations

    List the image generations created through this API, newest first.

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
        ServerDefault(30),
    ]
    status: Annotated[
        Optional[V1FlowsImageGetParametersStatusSchema],
        Field(None, description="Only return generations with this lifecycle status."),
        Query(),
    ]
    model_id_: Annotated[
        Optional[str],
        Field(None, description="Only return generations of this model."),
        Query(),
        WireName("model_id"),
    ]


class FlowsImageCreateRequest(PackModel):
    """Create Image Generation

    Start an image generation with the selected model.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    body: Annotated[
        Optional[ImageGenerationRequest],
        Field(None),
        Body(),
        Undocumented("The generation: `model_id` picks the model and the fields it takes."),
    ]


class FlowsImageGetRequest(PackModel):
    """Get Image Generation

    Retrieve the status of an image generation, and retrieve its output URL once completed.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    generation_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The generation's ID, as `flows_image_create` returns it."),
    ]
