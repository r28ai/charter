# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
``charter``: call any pack's tools, or draft a pack from a spec.

    charter stripe                          # the pack's tools
    charter stripe customers_list --limit 3
    charter draft https://.../openapi.json --pack wise
    charter mcp --pack gmail,stripe         # the same as charter-mcp
"""

from __future__ import annotations

import sys
from typing import List, Optional

from charter.types.errors import CharterError

__all__ = ["main"]

_USAGE = """\
usage: charter <pack> [<tool> [--ARGUMENT VALUE ...]]
       charter {{draft,mcp}} ...

Call an API's tools, or draft a pack from a spec.

  charter <pack>                List a pack's tools
  charter <pack> <tool> ...     Call one: charter stripe customers_list --limit 3
  charter <pack> <tool> --help  Its arguments
  charter draft <spec> --pack NAME
                                Draft a pack from an OpenAPI, Swagger 2.0 or Google
                                discovery document, or a GraphQL schema, into ./NAME
  charter mcp --pack PACK       Serve packs over MCP (the same as charter-mcp)

Packs: {packs}.
A pack drafted into this folder works the same way: charter <name> <tool>.
"""


def main(argv: Optional[List[str]] = None) -> int:
    # A listing or a message is still printed where the terminal cannot show a
    # character of it; JSON results are escaped instead, losing nothing (tools.py).
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(errors="replace")
    try:
        return _main(argv)
    except KeyboardInterrupt:
        # Ctrl-C during a call or a draft: a stop, not a crash.
        print(file=sys.stderr)
        return 130


def _main(argv: Optional[List[str]]) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        from charter.mcp import PACKS

        print(_USAGE.format(packs=", ".join(PACKS)), end="")
        return 0
    if args[0] in ("-V", "--version"):
        from charter import __version__

        print(f"charter {__version__}")
        return 0

    command, rest = args[0], args[1:]
    if command == "draft":
        from charter.draft import main as draft

        return draft(rest, repo=False, prog="charter draft")
    if command == "mcp":
        from charter.mcp import main as serve

        return serve(rest, prog="charter mcp")

    from charter.cli.tools import run

    try:
        return run(command, rest)
    except CharterError as exc:
        print(f"charter: {exc}", file=sys.stderr)
        return 1
