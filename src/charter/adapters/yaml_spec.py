# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
A spec published as YAML, read as the YAML 1.2 OpenAPI is written in.

``charter draft`` reads JSON with the standard library and YAML through this,
which is why it needs an extra: ``pip install 'charter-ai[yaml]'``. Microsoft
Graph's and Zendesk's specs are published only as YAML.
"""

from __future__ import annotations

import re
from typing import Any

try:
    import yaml  # type: ignore[import-untyped]
except ImportError as exc:  # pragma: no cover - exercised only without the extra
    raise ImportError(
        "The spec is not JSON, and reading it as YAML needs PyYAML: pip install 'charter-ai[yaml]'"
    ) from exc

__all__ = ["load"]


def load(text: str) -> Any:
    """``text`` as YAML 1.2, every mapping key a string."""
    # The C loader when PyYAML was built with it: Microsoft Graph's spec is 44MB
    # of YAML, minutes in the pure-Python one.
    base = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

    class Loader(base):  # type: ignore[misc, valid-type]
        pass

    # PyYAML reads YAML 1.1, where an unquoted `on`, `off`, `yes` or `no` is a
    # boolean: Graph has a property named `on`, and `enum: [on, off]` would
    # become [True, False]. OpenAPI is YAML 1.2, where only true and false are.
    # And `=` is YAML 1.1's value tag, which the safe loader cannot construct:
    # Zendesk's spec has `change: =` in an example, 53,000 lines in. Nor has
    # YAML 1.2 a timestamp: Canva's `version: 2024-06-18` is text, and Mollie's
    # and DataForSEO's examples hold dates no calendar has, which raised. And
    # numbers are YAML 1.2's: Marqeta's `9.9999999999999E11` is a float though
    # its exponent has no sign, and `10:30` is text, not 630 in base 60.
    dropped = ("bool", "value", "timestamp", "int", "float")
    Loader.yaml_implicit_resolvers = {
        first: [
            (tag, rx)
            for tag, rx in resolvers
            if tag not in tuple(f"tag:yaml.org,2002:{name}" for name in dropped)
        ]
        for first, resolvers in base.yaml_implicit_resolvers.items()
    }
    Loader.add_implicit_resolver(
        "tag:yaml.org,2002:bool",
        re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$"),
        list("tTfF"),
    )
    Loader.add_implicit_resolver(
        "tag:yaml.org,2002:int",
        re.compile(r"^(?:[-+]?[0-9]+|0o[0-7]+|0x[0-9a-fA-F]+)$"),
        list("-+0123456789"),
    )
    Loader.add_implicit_resolver(
        "tag:yaml.org,2002:float",
        re.compile(
            r"^(?:[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?"
            r"|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN))$"
        ),
        list("-+0123456789."),
    )
    # YAML 1.1 reads `010` as octal 8; YAML 1.2's core schema reads it as 10.
    Loader.add_constructor("tag:yaml.org,2002:int", _yaml_int)
    # And a key is a name: `200:` loads as the integer 200, which a lookup of
    # the response "200" never finds.
    return _string_keys(yaml.load(text, Loader=Loader))  # noqa: S506 - a safe loader


def _yaml_int(loader: Any, node: Any) -> int:
    text = loader.construct_scalar(node)
    bases = {"0o": 8, "0x": 16, "0b": 2}
    try:
        if text[:2] in bases:
            return int(text[2:], bases[text[:2]])
        return int(text, 10)
    except ValueError:
        # An explicit `!!int` in a spelling only YAML 1.1 has: PyYAML's own reading.
        from yaml.constructor import SafeConstructor

        return SafeConstructor.construct_yaml_int(loader, node)


def _string_keys(node: Any) -> Any:
    if isinstance(node, dict):
        return {str(key): _string_keys(value) for key, value in node.items()}
    if isinstance(node, list):
        return [_string_keys(item) for item in node]
    return node
