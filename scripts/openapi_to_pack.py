#!/usr/bin/env python
"""``charter draft`` for this repository: the draft is a shipped pack.

The generator is :mod:`charter.draft.openapi`, shipped so ``pip install charter-ai`` runs it
as ``charter draft``. Run from here it keeps this repository's defaults: the pack
lands in ``src/charter/packs/<pack>`` with the SPDX header every source file here
carries, and its docstring imports it from ``charter.packs``. Same arguments::

    uv run python scripts/openapi_to_pack.py https://public-api.luma.com/openapi.json \\
        --pack luma --cursor-param pagination_cursor --cursor-field next_cursor \\
        --more-field has_more \\
        --reference-url 'https://docs.luma.com/reference/{method}_{slug}'
"""

from __future__ import annotations

import sys

from charter.draft.openapi import main

if __name__ == "__main__":
    sys.exit(main(prog="openapi_to_pack.py"))
