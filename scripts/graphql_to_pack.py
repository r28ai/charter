#!/usr/bin/env python
"""``charter draft`` on a GraphQL schema, for this repository: the draft is a shipped pack.

The drafter is :mod:`charter.draft.graphql`, shipped so ``pip install charter-ai``
runs it as ``charter draft``. Run from here it keeps this repository's defaults: the
pack lands in ``src/charter/packs/<pack>`` with the SPDX header every source file
here carries. Same arguments::

    uv run python scripts/graphql_to_pack.py \\
        https://raw.githubusercontent.com/linear/linear/master/packages/sdk/src/schema.graphql \\
        --pack lineardraft --endpoint https://api.linear.app/graphql --only issues,issueCreate
"""

from __future__ import annotations

import sys

from charter.draft.graphql import main

if __name__ == "__main__":
    sys.exit(main(prog="graphql_to_pack.py"))
