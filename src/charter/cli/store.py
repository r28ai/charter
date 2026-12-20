# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Where ``charter login`` keeps a credential, and how the packs find it again.

In the OS keychain (:mod:`charter.adapters.keychain`, the ``keychain`` extra) by
default, and in a plain-text file only when ``--insecure-storage`` asks for one:
``gh auth login``'s default, which GitLab's CLI is moving to as well. The file is
``credentials.json`` in Charter's config directory (``$XDG_CONFIG_HOME/charter``,
``~/.config/charter``, or ``%APPDATA%\\charter``), readable by its owner alone.

One secret per account: the pack's name, or ``google`` for the six Google packs,
whose tools share one grant. A token is stored as given. Google's is the client
id, secret and refresh token of the grant, so it renews. Shopify's is JSON holding
the store beside a token or an app's client ID and secret, since a token belongs
to the store that issued it.

The ``charter`` and ``charter-mcp`` commands call :func:`install`, and every pack
then reads what is stored here after its environment variables, which still win:
a variable set for one run is meant for that run. Nothing prints a stored secret
back. The packs read it, and a person who needs it again has it where they got it.
"""

from __future__ import annotations

import functools
import importlib
import json
import os
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional, Tuple

from charter.auth import CredentialProvider, OAuth2Client, StaticTokenProvider
from charter.packs._config import DeferredCredentialProvider, read_stored_credentials
from charter.packs._google import GOOGLE, GoogleEnvGrant, grant_from_data
from charter.types.errors import CredentialError

__all__ = [
    "GOOGLE_ACCOUNT",
    "SHOPIFY_ACCOUNT",
    "STORED",
    "account_for",
    "account_of",
    "check_writable",
    "delete",
    "file_path",
    "google_grant",
    "install",
    "lookup",
    "read",
    "shopify_secret",
    "write",
]

GOOGLE_ACCOUNT = "google"
SHOPIFY_ACCOUNT = "shopify"

_DOCS = "reference/cli#where-the-credential-is-kept"


class _Stored:
    """This module, as the packs read it (:class:`charter.packs._config.StoredCredentials`)."""

    def provider(self, credentials: DeferredCredentialProvider) -> Optional[CredentialProvider]:
        return lookup(credentials)

    def setting(self, account: str, name: str) -> Optional[str]:
        found = read(account)
        if found is None or not found[0].startswith("{"):
            return None
        try:
            value = json.loads(found[0]).get(name)
        except (ValueError, AttributeError):
            return None
        return str(value) if value else None


STORED = _Stored()


def install() -> None:
    """Have every pack fall back to what ``charter login`` stored."""
    read_stored_credentials(STORED)


# -----------------------------------------------------
# Accounts
# -----------------------------------------------------


def account_of(credentials: DeferredCredentialProvider) -> str:
    """The account a pack's credential is stored under."""
    if isinstance(credentials.env_grant, GoogleEnvGrant):
        return GOOGLE_ACCOUNT
    return credentials.pack


def account_for(pack: str) -> str:
    """The account ``charter login <pack>`` stores under: a shipped pack's own, or
    the name itself, for ``google`` and for a pack drafted into this folder."""
    from charter.mcp import PACKS

    if pack not in PACKS:
        return pack
    credentials = getattr(importlib.import_module(f"charter.packs.{pack}"), "_credentials", None)
    if isinstance(credentials, DeferredCredentialProvider):
        return account_of(credentials)
    return pack


# -----------------------------------------------------
# Reading and writing
# -----------------------------------------------------


@functools.lru_cache(maxsize=1)
def _keychain() -> Optional[ModuleType]:
    """The keychain adapter, or ``None`` without the extra. Looked up once: a
    long-running server would otherwise search for keyring on every call."""
    try:
        return importlib.import_module("charter.adapters.keychain")
    except ImportError:
        return None


def file_path() -> Path:
    """Where ``--insecure-storage`` keeps credentials."""
    if sys.platform == "win32" and os.environ.get("APPDATA"):
        root = Path(os.environ["APPDATA"])
    else:
        root = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return root / "charter" / "credentials.json"


def read(account: str) -> Optional[Tuple[str, str]]:
    """``(secret, where)`` for ``account``, the keychain before the file, or ``None``.

    A machine with no keychain is not an error here, since the file may hold the
    secret; a keychain that refuses is, rather than being passed over for a stale
    copy in the file.
    """
    keychain = _keychain()
    if keychain is not None:
        try:
            secret = keychain.read(account)
        except keychain.KeychainError as exc:
            if not exc.missing:
                raise
        else:
            if secret:
                return secret, keychain.backend_name()
    secret = _read_file().get(account)
    if secret:
        return secret, str(file_path())
    return None


def write(account: str, secret: str, *, insecure: bool = False) -> str:
    """Store ``secret`` for ``account`` and say where.

    In the keychain, unless ``insecure``, and the copy in the other place is
    removed, so the two cannot disagree: the keychain is read first, and a key left
    there would win over the one just written to the file. Raises
    :class:`CredentialError` when there is no keychain to use, naming both ways out.
    """
    if insecure:
        entries = _read_file()
        entries[account] = secret
        _write_file(entries)
        keychain = _keychain()
        if keychain is not None:
            try:
                keychain.delete(account)
            except keychain.KeychainError as exc:
                if not exc.missing:
                    raise
        return str(file_path())

    keychain = _keychain()
    if keychain is None:
        raise _without_the_extra()
    try:
        keychain.write(account, secret)
    except keychain.KeychainError as exc:
        if not exc.missing:
            raise
        raise _no_keychain(exc) from exc
    entries = _read_file()
    if entries.pop(account, None) is not None:
        _write_file(entries)
    return keychain.backend_name()


def _no_keychain(exc: CredentialError) -> CredentialError:
    # args[0], not str(exc): that would carry the link this error adds again.
    return CredentialError(
        f"{exc.args[0]} Pass --insecure-storage to keep it in a plain-text file, {file_path()}.",
        docs=_DOCS,
    )


def _without_the_extra() -> CredentialError:
    return CredentialError(
        "`charter login` keeps credentials in the OS keychain, which needs the "
        "keychain extra: pip install 'charter-ai[keychain]'. Or pass "
        f"--insecure-storage to keep it in a plain-text file, {file_path()}.",
        docs=_DOCS,
    )


def check_writable(insecure: bool = False) -> None:
    """Raise what :func:`write` would, before anything is asked of the user: a
    consent page clicked through for a grant with nowhere to go is wasted."""
    if insecure:
        return
    keychain = _keychain()
    if keychain is None:
        raise _without_the_extra()
    try:
        keychain.read("charter-probe")
    except keychain.KeychainError as exc:
        if not exc.missing:
            raise
        raise _no_keychain(exc) from exc


def delete(account: str) -> List[str]:
    """Remove ``account``'s secret wherever it is kept, and say where it was."""
    removed: List[str] = []
    keychain = _keychain()
    if keychain is not None:
        try:
            if keychain.delete(account):
                removed.append(keychain.backend_name())
        except keychain.KeychainError as exc:
            if not exc.missing:
                raise
    entries = _read_file()
    if entries.pop(account, None) is not None:
        _write_file(entries)
        removed.append(str(file_path()))
    return removed


def _read_file() -> Dict[str, str]:
    path = file_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        raise CredentialError(
            f"{path} holds Charter's credentials and cannot be read ({exc}). "
            "Fix it or delete it, then run `charter login` again.",
            docs=_DOCS,
        ) from None
    if not isinstance(data, dict):
        raise CredentialError(
            f"{path} holds Charter's credentials and is not a JSON object. "
            "Fix it or delete it, then run `charter login` again.",
            docs=_DOCS,
        )
    return {str(key): str(value) for key, value in data.items()}


def _write_file(entries: Dict[str, str]) -> None:
    """Replace the file whole, readable by its owner alone; none left, no file."""
    path = file_path()
    if not entries:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    staged = path.with_name(path.name + ".tmp")
    fd = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        if os.name == "posix":
            # O_CREAT's mode applies only to a file it creates: a leftover from an
            # interrupted write keeps whatever it had.
            os.fchmod(handle.fileno(), 0o600)
        json.dump(entries, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(staged, path)


# -----------------------------------------------------
# What the packs read
# -----------------------------------------------------


def lookup(credentials: DeferredCredentialProvider) -> Optional[CredentialProvider]:
    """The provider for what is stored for this pack, or ``None``.

    Read on every call, so a ``charter login`` reaches a server already running.
    """
    account = account_of(credentials)
    found = read(account)
    if found is None:
        return None
    secret, _ = found
    if account == GOOGLE_ACCOUNT:
        return _google_client(secret)
    if account == SHOPIFY_ACCOUNT:
        return _shopify_provider(secret)
    return StaticTokenProvider(secret)


def google_grant(secret: str, where: str) -> Tuple[str, str, str]:
    """The client id, secret and refresh token of a stored or given Google grant."""
    try:
        data = json.loads(secret)
    except ValueError:
        raise CredentialError(
            f"{where}, which is not JSON. Google's credential is an authorized-user "
            "file: charter login gmail < token.json",
            provider="google",
            docs="auth/setup/google",
        ) from None
    return grant_from_data(data, where)


@functools.lru_cache(maxsize=4)
def _client_for(client_id: str, client_secret: str, refresh_token: str) -> OAuth2Client:
    # One client per grant, kept: it holds the access token it renewed, so six
    # packs and many calls spend one refresh an hour. A new login is a new grant,
    # and so a new client.
    return OAuth2Client(
        GOOGLE, client_id=client_id, client_secret=client_secret, refresh_token=refresh_token
    )


def _google_client(secret: str) -> OAuth2Client:
    return _client_for(*google_grant(secret, "The Google grant `charter login` stored"))


def shopify_secret(given: str, shop: Optional[str]) -> str:
    """What ``charter login shopify`` stores: the store, and a token or an app's pair.

    ``given`` is an access token, or JSON holding a Dev Dashboard app's
    ``client_id`` and ``client_secret``, which the pack trades for a token that
    lasts a day and renews.
    """
    stored: Dict[str, str] = {}
    if shop:
        from charter.packs.shopify import _base_url

        stored["shop"] = _base_url.normalize(shop)
    if given.startswith("{"):
        try:
            pair = json.loads(given)
        except ValueError:
            pair = None
        if not (isinstance(pair, dict) and pair.get("client_id") and pair.get("client_secret")):
            raise CredentialError(
                "`charter login shopify` was given JSON without a client_id and "
                "client_secret. Give an access token, or an app's pair as "
                '{"client_id": "...", "client_secret": "..."}.',
                provider="shopify",
                docs="auth/setup/shopify",
            )
        stored["client_id"] = str(pair["client_id"])
        stored["client_secret"] = str(pair["client_secret"])
    else:
        stored["access_token"] = given
    return json.dumps(stored)


def _shopify_provider(secret: str) -> CredentialProvider:
    try:
        stored = json.loads(secret)
    except ValueError:
        stored = None
    if not isinstance(stored, dict):
        # A token stored on its own, the way every other pack's is.
        return StaticTokenProvider(secret)
    if stored.get("client_id") and stored.get("client_secret"):
        return _shopify_client(str(stored["client_id"]), str(stored["client_secret"]))
    return StaticTokenProvider(str(stored.get("access_token") or ""))


@functools.lru_cache(maxsize=4)
def _shopify_client(client_id: str, client_secret: str) -> CredentialProvider:
    # Kept per pair, as Google's client is per grant: it holds the day-long token
    # it minted. The store is read per call, from the environment or the store.
    from charter.packs.shopify import _base_url
    from charter.packs.shopify._grant import ShopifyClientCredentials

    return ShopifyClientCredentials(_base_url, client_id, client_secret)
