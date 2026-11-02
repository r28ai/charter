# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs llm operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from charter.types.model import PackModel

__all__ = [
    "LlmListRequest",
]


class LlmListRequest(PackModel):
    """List Available Llms

    Returns a list of available LLM models that can be used with agents, including their
    capabilities and any deprecation status. The response is filtered based on the data
    residency of the deployment and any compliance requirements (e.g. HIPAA) of the
    workspace subscription.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """
