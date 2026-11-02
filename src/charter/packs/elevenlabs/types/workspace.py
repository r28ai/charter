# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs workspace operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Optional

from pydantic import Field

from charter.types import Body
from charter.types.model import PackModel

__all__ = [
    "WorkspaceSetThirdPartyPolicyRequest",
]


class WorkspaceSetThirdPartyPolicyRequest(PackModel):
    """Set Workspace Third-Party Disabling Policy

    Set the workspace-wide Third-Party Disabling policy. When set, it forces, for every API
    key in the workspace, whether the holder of a key (potentially a third party who found
    it) may disable it via the self-disable endpoint or when it leaks publicly — overriding
    each key's own setting. Pass `true` to allow it for all keys, `false` to forbid it for
    all keys, or `null` to clear the override so per-key values and the plan default apply
    again. Workspace admins only.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    third_party_disable_allowed: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "`true` forces every key in the workspace to be disable-able by its "
                "holder; `false` forbids it for every key; `null` clears the override "
                "(per-key values and the plan default apply)."
            ),
        ),
        Body(envelop=True),
    ]
