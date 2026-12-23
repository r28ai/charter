# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
``charter``: call any pack's tools, keep their credentials, draft a pack from a spec.

    charter login stripe                    # once: the key goes to the OS keychain
    charter stripe                          # the pack's tools
    charter stripe customers_list --limit 3
    charter draft https://.../openapi.json --pack wise
    charter mcp --pack gmail,stripe         # the same as charter-mcp

``charter login`` reads the credential from stdin or a hidden prompt, never from
the command line, where it would be kept in the shell's history, and stores it in
the OS keychain (the ``keychain`` extra); ``--insecure-storage`` keeps it in a
plain-text file instead, and nothing else does. See :mod:`charter.cli.store`.
"""

from __future__ import annotations

import argparse
import getpass
import importlib
import json
import os
import sys
from pathlib import Path
from typing import List, Optional

from charter.types.errors import CharterError

__all__ = ["main"]

_USAGE = """\
usage: charter <pack> [<tool> [--ARGUMENT VALUE ...]]
       charter {{login,logout,packs,draft,mcp}} ...

Call an API's tools, keep their credentials, or draft a pack from a spec.

  charter <pack>                List a pack's tools
  charter <pack> <tool> ...     Call one: charter stripe customers_list --limit 3
  charter <pack> <tool> --help  Its arguments
  charter packs                 The shipped packs, and where each credential comes from
  charter login <pack>          Store a pack's credential in the OS keychain
  charter logout <pack>         Remove it
  charter draft <spec> --pack NAME
                                Draft a pack from an OpenAPI, Swagger 2.0 or Google
                                discovery document, or a GraphQL schema, into ./NAME
  charter mcp --pack PACK       Serve packs over MCP (the same as charter-mcp)

Packs: {packs}.
A pack drafted into this folder works the same way: charter <name> <tool>, and
charter mcp --pack <name>.
An environment variable a pack reads wins over what `charter login` stored.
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
        # Ctrl-C at a prompt or on the consent page: nothing was stored.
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

    from charter.cli import store

    try:
        if command == "login":
            return _login(rest)
        if command == "logout":
            return _logout(rest)
        store.install()
        if command == "packs":
            return _packs(rest)
        from charter.cli.tools import run

        return run(command, rest)
    except CharterError as exc:
        print(f"charter: {exc}", file=sys.stderr)
        return 1


# -----------------------------------------------------
# login, logout
# -----------------------------------------------------


def _login(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="charter login",
        description="Store a pack's credential in the OS keychain, where every charter "
        "and charter-mcp command finds it. It is read from stdin when one is piped in, "
        "and otherwise from a prompt that does not show it: never from the command line, "
        "which the shell keeps in its history.",
        epilog="Google: --client signs in through Google's consent page with your Desktop "
        "app client, or give an authorized-user file on stdin (charter login gmail < "
        "token.json). One grant serves all six Google packs. Shopify: the store goes with "
        "its credential, --shop my-store, and the credential is an access token or an "
        'app\'s pair, {"client_id": ..., "client_secret": ...}.',
    )
    parser.add_argument("pack", help="The pack, such as stripe, or google for the Google packs.")
    parser.add_argument(
        "--client",
        metavar="FILE",
        help="Google only: your Desktop app client's JSON. Opens Google's consent page and "
        "stores the grant it returns, asking for the scopes the pack's tools need.",
    )
    parser.add_argument(
        "--shop", metavar="STORE", help="Shopify only: the store, my-store or its domain."
    )
    parser.add_argument(
        "--insecure-storage",
        action="store_true",
        help="Keep it in a plain-text file instead, readable by anything that can "
        "read your files, an agent with a shell included.",
    )
    args = parser.parse_args(argv)

    from charter.cli import store
    from charter.mcp import PACKS

    # A typo would store a key under a name no pack reads, and the next call
    # would say there is none.
    drafted = (Path.cwd() / args.pack / "__init__.py").is_file()
    if args.pack not in (*PACKS, store.GOOGLE_ACCOUNT) and not drafted:
        parser.error(
            f"unknown pack {args.pack!r}: one of {', '.join(PACKS)}, google, or a pack "
            "drafted into this folder"
        )
    account = store.account_for(args.pack)
    if args.client and account != store.GOOGLE_ACCOUNT:
        parser.error("--client is for the Google packs, whose grant comes from a consent page")
    if args.shop and account != store.SHOPIFY_ACCOUNT:
        parser.error("--shop is Shopify's")
    if account == store.SHOPIFY_ACCOUNT and not (args.shop or os.environ.get("SHOPIFY_SHOP")):
        parser.error("Shopify's credential belongs to one store: --shop my-store")

    # Before the consent page or the prompt: a credential with nowhere to go is
    # one the user fetched for nothing.
    store.check_writable(args.insecure_storage)
    if args.client:
        from charter.cli.consent import google_consent

        client_id, client_secret, refresh_token = google_consent(
            Path(args.client), _google_tools(args.pack)
        )
    elif account == store.GOOGLE_ACCOUNT:
        client_id, client_secret, refresh_token = store.google_grant(
            _read_secret(account), f"`charter login {args.pack}` was given a file"
        )
    if account == store.GOOGLE_ACCOUNT:
        # Only what renews the grant: an access token stored beside it would be
        # stale within the hour.
        secret = json.dumps(
            {"client_id": client_id, "client_secret": client_secret, "refresh_token": refresh_token}
        )
    elif account == store.SHOPIFY_ACCOUNT:
        secret = store.shopify_secret(_read_secret(account), args.shop)
    else:
        secret = _read_secret(account)
    where = store.write(account, secret, insecure=args.insecure_storage)

    shared = " It serves all six Google packs." if account == store.GOOGLE_ACCOUNT else ""
    print(f"Stored the {account} credential in {where}.{shared}")
    if args.insecure_storage:
        print(
            "It is plain text: anything that can read your files can read it, an agent "
            "with a shell included. `charter logout` removes it.",
            file=sys.stderr,
        )
    environment = _from_environment(args.pack)
    if environment:
        print(
            f"The environment holds one too ({environment}), and it is used instead "
            "while it is set.",
            file=sys.stderr,
        )
    return 0


def _read_secret(account: str) -> str:
    from charter.cli import store

    if sys.stdin.isatty():
        if account == store.GOOGLE_ACCOUNT:
            raise CharterError(
                "Sign in through Google's consent page with your Desktop app client, "
                "charter login gmail --client client_secret.json, or give an "
                "authorized-user file on stdin: charter login gmail < token.json"
            )
        secret = getpass.getpass(f"Paste the {account} key or token (it is not shown): ")
    else:
        secret = sys.stdin.read()
    secret = secret.strip()
    if not secret:
        raise CharterError(
            f"No {account} credential was given. Pipe it in, or run `charter login "
            f"{account}` in a terminal to be prompted for it."
        )
    return secret


def _google_tools(pack: str) -> list:
    """The tools a Google login asks scopes for: the pack's, or all six packs' for google."""
    from charter.cli import store
    from charter.mcp import PACKS

    names = [pack] if pack in PACKS else [p for p in PACKS if store.account_for(p) == pack]
    return [
        tool for name in names for tool in importlib.import_module(f"charter.packs.{name}").TOOLS
    ]


def _from_environment(pack: str) -> Optional[str]:
    """What a shipped pack would read from the environment before the store, if any."""
    from charter.mcp import PACKS
    from charter.packs._config import DeferredCredentialProvider

    if pack not in PACKS:
        return None
    module = importlib.import_module(f"charter.packs.{pack}")
    credentials = getattr(module, "_credentials", None)
    if not isinstance(credentials, DeferredCredentialProvider):
        return None
    grant = credentials.env_grant
    if grant is not None and grant.is_set():
        return grant.variables
    if credentials.env_var and os.environ.get(credentials.env_var):
        return f"${credentials.env_var}"
    return None


def _logout(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="charter logout",
        description="Remove a pack's stored credential, from the OS keychain and from "
        "the plain-text file. It does not revoke it: the key or grant stays valid at "
        "the provider until you revoke it there.",
    )
    parser.add_argument("pack", help="The pack, such as stripe, or google for the Google packs.")
    args = parser.parse_args(argv)

    from charter.cli import store

    account = store.account_for(args.pack)
    removed = store.delete(account)
    if not removed:
        print(f"charter: no {account} credential is stored.", file=sys.stderr)
        return 1
    print(f"Removed the {account} credential from {' and '.join(removed)}.")
    return 0


# -----------------------------------------------------
# packs
# -----------------------------------------------------


def _packs(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="charter packs",
        description="The shipped packs, their tools, and where each one's credential "
        "would come from on the next call.",
    )
    parser.parse_args(argv)

    from charter.cli import store
    from charter.mcp import PACKS
    from charter.packs._config import DeferredCredentialProvider

    rows = []
    for pack in PACKS:
        module = importlib.import_module(f"charter.packs.{pack}")
        credentials = getattr(module, "_credentials", None)
        source = _from_environment(pack) or "-"
        if source == "-" and isinstance(credentials, DeferredCredentialProvider):
            found = store.read(store.account_of(credentials))
            if found is not None:
                source = found[1]
        rows.append((pack, f"{len(module.TOOLS)} tools", source))

    widths = [max(len(row[i]) for row in rows) for i in range(2)]
    for pack, count, source in rows:
        print(f"{pack.ljust(widths[0])}  {count.rjust(widths[1])}  {source}")
    print("\n`charter login <pack>` stores a credential; - means none was found.")
    return 0
