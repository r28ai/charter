# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs service accounts operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import DefaultSharingGroupConfig
from charter.types import Body, Undocumented
from charter.types.model import PackModel

__all__ = [
    "ServiceAccountsListRequest",
    "ServiceAccountsCreateRequest",
]


class ServiceAccountsListRequest(PackModel):
    """Get service accounts

    List all service accounts in the workspace

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """


class ServiceAccountsCreateRequest(PackModel):
    """Create Service Account

    Create a new service account in the workspace. By default, a workspace can have up to 20
    service accounts. Enterprise customers may request an increase to this limit, up to 100.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("A name for the service account."),
    ]
    default_sharing_groups: Annotated[
        Optional[List[DefaultSharingGroupConfig]],
        Field(
            None,
            description=(
                "List of groups with their permission levels to share with by default. "
                "Each entry should specify a group_id and a permission_level (admin, "
                "editor, or viewer)."
            ),
        ),
        Body(),
    ]
