# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
The operating system's keychain, where ``charter login`` keeps a credential.

    pip install 'charter-ai[keychain]'

Keychain on macOS, Credential Manager on Windows, the Secret Service (GNOME
Keyring, KWallet) on Linux: whichever one :mod:`keyring` finds. Every item is
filed under the service ``charter-ai``, the package's name, with the account named
for what it unlocks: ``stripe``, or ``google`` for the six Google packs, which
share one grant. Not ``charter``: a name that short is already taken by other
programs' items, which a login would overwrite and a call would send.

What this keeps a credential out of is a file in the folder an agent works in,
and the environment it can print: the leak that happens by accident, when an
agent with a shell reads files while it debugs. It is not a wall against code
running as you that sets out to read the keychain, and nothing on one machine is.
macOS does ask before a program other than the one that stored an item reads it.

:class:`KeychainProvider` reads one item on every call, for code of your own::

    from charter.adapters.keychain import KeychainProvider
    from charter.packs import stripe

    stripe.configure(credential_provider=KeychainProvider("stripe"))
"""

from __future__ import annotations

import asyncio
from typing import Optional

from charter.auth import Credentials
from charter.types.errors import CredentialError

try:
    import keyring
    from keyring.errors import KeyringError, NoKeyringError, PasswordDeleteError
except ImportError as exc:  # pragma: no cover - exercised only without the extra
    raise ImportError(
        "Keeping a credential in the OS keychain needs the keychain extra: "
        "pip install 'charter-ai[keychain]'"
    ) from exc

__all__ = [
    "SERVICE",
    "KeychainError",
    "KeychainProvider",
    "backend_name",
    "delete",
    "read",
    "write",
]

SERVICE = "charter-ai"

_DOCS = "reference/cli#where-the-credential-is-kept"


class KeychainError(CredentialError):
    """The keychain could not be used: there is none, or it refused.

    ``missing`` is true when there is no keychain at all (a Linux machine with
    no Secret Service, a container), as opposed to one that refused this request.
    """

    def __init__(self, message: str, *, missing: bool = False) -> None:
        super().__init__(message, docs=_DOCS)
        self.missing = missing


def backend_name() -> str:
    """The keychain in use, as its owner would name it."""
    backend = keyring.get_keyring()
    module = type(backend).__module__
    for part, name in (
        ("macOS", "the macOS Keychain"),
        ("Windows", "Windows Credential Manager"),
        ("SecretService", "the Secret Service keyring"),
        ("kwallet", "KWallet"),
    ):
        if part in module:
            return name
    return f"the {type(backend).__name__} keyring"


# keyring's own sentence for this suggests installing a plain-text backend, which
# is the one thing a keychain is here to avoid; this says what is missing instead.
_NONE = (
    "No OS keychain is available on this machine: keyring found no backend. On Linux "
    "that is the Secret Service (GNOME Keyring, KWallet), which a server or a "
    "container rarely runs."
)


def read(account: str) -> Optional[str]:
    """The secret stored for ``account``, or ``None`` when there is none."""
    try:
        return keyring.get_password(SERVICE, account)
    except NoKeyringError as exc:
        raise KeychainError(_NONE, missing=True) from exc
    except KeyringError as exc:
        raise KeychainError(f"The OS keychain refused to read {account!r}: {exc}") from exc


def write(account: str, secret: str) -> None:
    """Store ``secret`` for ``account``, over whatever was there."""
    try:
        keyring.set_password(SERVICE, account, secret)
    except NoKeyringError as exc:
        raise KeychainError(_NONE, missing=True) from exc
    except KeyringError as exc:
        raise KeychainError(f"The OS keychain refused to store {account!r}: {exc}") from exc


def delete(account: str) -> bool:
    """Remove ``account``'s secret. ``False`` when there was none to remove."""
    try:
        keyring.delete_password(SERVICE, account)
    except PasswordDeleteError:
        return False
    except NoKeyringError as exc:
        raise KeychainError(_NONE, missing=True) from exc
    except KeyringError as exc:
        raise KeychainError(f"The OS keychain refused to remove {account!r}: {exc}") from exc
    return True


class KeychainProvider:
    """A bearer token read from the OS keychain on every call.

    Read per call, as :class:`~charter.auth.EnvTokenProvider` reads its variable,
    so ``charter login`` replacing the item reaches a process already running.
    The read happens on a worker thread: on macOS it can wait on a prompt.
    """

    def __init__(self, account: str) -> None:
        if not account:
            raise CredentialError("KeychainProvider requires an account name")
        self.account = account

    async def get_credentials(self, provider: str) -> Credentials:
        secret = await asyncio.to_thread(read, self.account)
        if not secret:
            raise CredentialError(
                f"The OS keychain holds no {self.account!r} credential. "
                f"Store one with `charter login {self.account}`.",
                provider=provider,
                docs=_DOCS,
            )
        return Credentials(token=secret)

    def __repr__(self) -> str:
        return f"KeychainProvider({self.account!r})"
