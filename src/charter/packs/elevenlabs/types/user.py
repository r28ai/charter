# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs user operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from charter.types.model import PackModel

__all__ = [
    "UserGetRequest",
]


class UserGetRequest(PackModel):
    """Get user

    Gets information about the user

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """
