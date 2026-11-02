# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs models operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from charter.types.model import PackModel

__all__ = [
    "ModelsListRequest",
]


class ModelsListRequest(PackModel):
    """List models

    Gets a list of available models.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """
