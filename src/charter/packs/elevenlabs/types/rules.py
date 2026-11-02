# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs rules operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyAddRulesToThePronunciationDictionaryV1PronunciationDictionariesPronunciationDictionaryIdAddRulesPostRulesItems,
    BodySetRulesOnThePronunciationDictionaryV1PronunciationDictionariesPronunciationDictionaryIdSetRulesPostRulesItems,
)
from charter.types import Body, Path
from charter.types.model import PackModel

__all__ = [
    "RulesSetRequest",
    "RulesAddRequest",
    "RulesRemoveRequest",
]


class RulesSetRequest(PackModel):
    """Set pronunciation dictionary rules

    Replaces all existing rules on the pronunciation dictionary with the provided ones.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    pronunciation_dictionary_id: Annotated[
        str,
        Field(..., description="The id of the pronunciation dictionary"),
        Path(),
    ]
    rules: Annotated[
        List[
            BodySetRulesOnThePronunciationDictionaryV1PronunciationDictionariesPronunciationDictionaryIdSetRulesPostRulesItems
        ],
        Field(
            ...,
            description=(
                "List of pronunciation rules. Rule can be either:\n"
                "    an alias rule: {'string_to_replace': 'a', 'type': 'alias', "
                "'alias': 'b', }\n"
                "    or a phoneme rule: {'string_to_replace': 'a', 'type': 'phoneme', "
                "'phoneme': 'b', 'alphabet': 'ipa' }"
            ),
        ),
        Body(envelop=True),
    ]


class RulesAddRequest(PackModel):
    """Add pronunciation dictionary rules

    Add rules to the pronunciation dictionary. If a rule with the same string_to_replace
    already exists, it will be replaced.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    pronunciation_dictionary_id: Annotated[
        str,
        Field(..., description="The id of the pronunciation dictionary"),
        Path(),
    ]
    rules: Annotated[
        List[
            BodyAddRulesToThePronunciationDictionaryV1PronunciationDictionariesPronunciationDictionaryIdAddRulesPostRulesItems
        ],
        Field(
            ...,
            description=(
                "List of pronunciation rules. Rule can be either:\n"
                "    an alias rule: {'string_to_replace': 'a', 'type': 'alias', "
                "'alias': 'b', }\n"
                "    or a phoneme rule: {'string_to_replace': 'a', 'type': 'phoneme', "
                "'phoneme': 'b', 'alphabet': 'ipa' }"
            ),
        ),
        Body(envelop=True),
    ]


class RulesRemoveRequest(PackModel):
    """Remove pronunciation dictionary rules

    Remove rules from the pronunciation dictionary

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    pronunciation_dictionary_id: Annotated[
        str,
        Field(..., description="The id of the pronunciation dictionary"),
        Path(),
    ]
    rule_strings: Annotated[
        List[str],
        Field(..., description="List of strings to remove from the pronunciation dictionary."),
        Body(envelop=True),
    ]
