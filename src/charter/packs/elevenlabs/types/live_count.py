# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs live count operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.types import Query
from charter.types.model import PackModel

__all__ = [
    "LiveCountGetRequest",
]


class LiveCountGetRequest(PackModel):
    """Get Live Count

    Get the live count of the ongoing conversations.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    agent_id: Annotated[
        Optional[str],
        Field(None, description="The id of an agent to restrict the analytics to."),
        Query(),
    ]
    agent_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Restrict analytics to the union of the given agents. Takes precedence "
                "over `agent_id` when both are supplied."
            ),
        ),
        Query(),
    ]
