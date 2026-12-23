# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
``charter-mcp --pack gmail`` — serve packs over MCP: the shipped ones, and any
drafted into the folder it runs in.

The console script and ``python -m charter.mcp`` are the same entry point. The
script is what a client config should name, because it does not depend on which
Python the client finds: ``uvx --from 'charter-ai[mcp]' charter-mcp --pack gmail``.

``--pack`` takes more than one (repeat it, or comma-separate), and one server
holding several is the shape to reach for. It is not only about the config being
shorter: an MCP host composes a tool name from the key the server is *configured
under*, so one server named ``charter`` publishes ``mcp__charter__<pack>_<tool>``
where a server per pack publishes ``mcp__charter-<pack>__<pack>_<tool>`` — the
pack spelled twice, for eight more of the 64 characters a function name is
allowed. ``ToolSearch`` spans everything loaded, so discovery does not suffer
for it.

Every schema is sent at startup, because that is the one thing every client
handles. ``--progressive`` offers a single ``ToolSearch`` instead and adds tools
as the model asks for them, which only a client that re-lists on
``notifications/tools/list_changed`` can follow: Claude Code and Hermes Agent
do; Codex never re-lists, and Google ADK only from the user's next message.

Credentials come from the environment, so nothing has to be written down:

- Google packs (gmail, gcalendar, gsheets, gdocs, gdrive, gforms) renew a grant
  from ``$GOOGLE_TOKEN_FILE`` (an authorized-user JSON file) or from
  ``$GOOGLE_REFRESH_TOKEN`` with ``$GOOGLE_CLIENT_ID`` and ``$GOOGLE_CLIENT_SECRET``,
  and otherwise read ``$GOOGLE_ACCESS_TOKEN``, which lasts about an hour
- slack reads ``$SLACK_BOT_TOKEN``
- github reads ``$GITHUB_TOKEN``
- stripe reads ``$STRIPE_API_KEY``
- linear reads ``$LINEAR_API_KEY``
- shopify reads ``$SHOPIFY_SHOP``, since its host is a property of the store,
  and renews a token from ``$SHOPIFY_CLIENT_ID`` and ``$SHOPIFY_CLIENT_SECRET``,
  or otherwise reads ``$SHOPIFY_ACCESS_TOKEN``
- firecrawl reads ``$FIRECRAWL_API_KEY``
- notion reads ``$NOTION_API_KEY``
- tavily reads ``$TAVILY_API_KEY``
- outlook reads ``$MICROSOFT_ACCESS_TOKEN``, which lasts about an hour

and otherwise what ``charter login <pack>`` stored, in the OS keychain or, with
``--insecure-storage``, in a plain-text file. Stored, a credential is in neither the
client's config nor the server's environment, both of which an agent can read.

A pack you have no credential for is inert rather than broken, so combining
packs costs nothing: the tool is listed, and calling it raises a
``CredentialError`` naming the variable to set and the login to run.
"""

from __future__ import annotations

import argparse
import importlib
import sys
from typing import List

from charter.tool import Tool

PACKS = (
    "gmail",
    "gcalendar",
    "gsheets",
    "gdocs",
    "gdrive",
    "gforms",
    "slack",
    "github",
    "stripe",
    "linear",
    "shopify",
    "firecrawl",
    "notion",
    "granola",
    "tavily",
    "outlook",
    "luma",
    "elevenlabs",
)


def load_pack(name: str) -> List[Tool]:
    """Import a shipped pack and return its tools.

    The packs read their credentials from the documented environment variables
    on first use, so no configure() call is needed here.
    """
    if name not in PACKS:
        raise SystemExit(f"Unknown pack {name!r}. Choose one of: {', '.join(PACKS)}")
    module = importlib.import_module(f"charter.packs.{name}")
    return list(module.TOOLS)


def resolve_packs(values: List[str]) -> List[str]:
    """``["gmail", "gsheets,stripe"]`` -> ``["gmail", "gsheets", "stripe"]``.

    A name is a shipped pack's or that of a pack drafted into this folder, as it is
    for ``charter <name>``.

    Repeated and comma-separated both work, because a client config is written
    by hand and neither spelling should be the wrong one. Order is the order
    given, and a pack named twice is loaded once.

    Raises ``ValueError`` rather than exiting, so ``main`` can route it through
    ``parser.error`` and a bad ``--pack`` stays a usage error — exit 2, with the
    usage line — which is what ``choices=PACKS`` gave before this took over the
    validation.
    """
    from charter.cli.tools import drafted_pack

    names: List[str] = []
    for value in values:
        for name in value.split(","):
            name = name.strip()
            if not name:
                continue
            if name not in PACKS and drafted_pack(name) is None:
                raise ValueError(
                    f"invalid pack: {name!r} (choose from {', '.join(PACKS)}, or a pack "
                    "drafted into the folder this runs in)"
                )
            if name not in names:
                names.append(name)
    if not names:
        raise ValueError("expected at least one pack name")
    return names


def main(argv: List[str] | None = None, *, prog: str = "charter-mcp") -> int:
    parser = argparse.ArgumentParser(
        prog=prog,
        description="Serve Charter packs over the Model Context Protocol (stdio).",
    )
    parser.add_argument(
        "--pack",
        action="append",
        required=True,
        metavar="PACK",
        help=(
            "Which pack to serve, one of: " + ", ".join(PACKS) + ", or a pack drafted "
            "into the folder this runs in. Repeat it, or "
            "comma-separate, to serve several from one server — which is worth "
            "doing: one server is one entry in your client config, one process, "
            "and a ToolSearch that spans the lot, and it keeps the pack out of "
            "the server name so tool names stay short."
        ),
    )
    parser.add_argument("--name", default="charter", help="Server name (default: charter).")
    parser.add_argument(
        "--progressive",
        dest="progressive",
        action="store_true",
        help=(
            "Offer one ToolSearch instead of every schema, and add tools as the "
            "model asks for them. Only for a client that re-lists on "
            "notifications/tools/list_changed (Claude Code, Hermes Agent); one that "
            "does not never sees the tools it loaded."
        ),
    )
    # The default since 0.2.6. Accepted so a config written for 0.2.5, when
    # progressive was the default, keeps working.
    parser.add_argument(
        "--no-progressive", dest="progressive", action="store_false", help=argparse.SUPPRESS
    )
    args = parser.parse_args(argv)

    from charter.cli.tools import UsageError, load_tools

    try:
        packs = resolve_packs(args.pack)
    except ValueError as exc:
        parser.error(f"argument --pack: {exc}")
    # Apart from the above: a ValueError raised while a drafted pack is imported is a
    # mistake in the pack, and its traceback says where.
    try:
        tools = [tool for name in packs for tool in load_tools(name)]
    except UsageError as exc:
        parser.error(f"argument --pack: {exc}")

    from charter.adapters.mcp import serve
    from charter.cli.store import install
    from charter.session import ToolSession

    install()

    session = ToolSession(tools, progressive=args.progressive)
    how = " (schemas on demand via ToolSearch)" if session.progressive else ""
    print(
        f"charter: serving {len(tools)} tools from {', '.join(packs)} over MCP (stdio){how}",
        file=sys.stderr,
    )
    serve(session, name=args.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
