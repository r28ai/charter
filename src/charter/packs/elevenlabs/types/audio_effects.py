# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs audio effects operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from charter.types.model import PackModel

__all__ = [
    "AudioEffectsGetCatalogRequest",
]


class AudioEffectsGetCatalogRequest(PackModel):
    """Get Audio Effects Catalog

    Lists the filter presets, reverb environments, and background noises that
    `audio_effects` can reference in Text to Speech, Text to Dialogue, and agent
    configurations.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """
