# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Shared credential plumbing for the shipped packs.

A pack builds its tools at import time so that ``from charter.packs.gmail import TOOLS``
works before anything is configured — schemas, ``llm_schema()`` and
``to_json_schema()`` are all available without a credential in sight.

Credentials arrive later, through the pack's ``configure()``. The indirection
below is what makes that possible: the tools hold a reference to a
``DeferredCredentialProvider`` (or a mutable header dict) from the start, and
``configure()`` fills it in. Tool identity never changes, so a reference taken
before configuration keeps working after it.
"""

from __future__ import annotations

import asyncio
import os
from typing import Dict, Optional, Protocol

from charter.auth import CredentialProvider, Credentials, StaticTokenProvider
from charter.auth.credentials import invalidate
from charter.types.errors import CredentialError

__all__ = [
    "DeferredCredentialProvider",
    "DeferredApiKeyHeaders",
    "EnvGrant",
    "StoredCredentials",
    "configure_key_or_provider",
    "read_stored_credentials",
    "stored_setting",
]

_UNSET = "CHARTER_UNCONFIGURED"


class StoredCredentials(Protocol):
    """What ``charter login`` stored, as the packs read it (:mod:`charter.cli.store`)."""

    def provider(self, credentials: DeferredCredentialProvider) -> Optional[CredentialProvider]:
        """The provider for what is stored for this pack, or ``None``."""
        ...

    def setting(self, account: str, name: str) -> Optional[str]:
        """A value stored beside the credential that is not one: Shopify's store."""
        ...


# Unset in a library: importing a pack reads what its docstring names and nothing
# else, so a process that never ran `charter` is not reading a keychain, nor
# waiting on the prompt a keychain can raise. The `charter` and `charter-mcp`
# commands set it, from charter.cli.store.
_stored: Optional[StoredCredentials] = None


def read_stored_credentials(store: Optional[StoredCredentials]) -> None:
    """Have every pack fall back to ``store`` after the environment, or stop.

    Process-wide, as the environment is: it is the commands' way to reach what
    ``charter login`` stored, and not a credential seam for an application, which
    passes a provider to the pack's ``configure()``.
    """
    global _stored
    _stored = store


def stored_setting(account: str, name: str) -> Optional[str]:
    """``name`` as stored for ``account`` by ``charter login``, when the commands read it."""
    return _stored.setting(account, name) if _stored is not None else None


class EnvGrant(Protocol):
    """A renewable credential a pack can find in the environment.

    Checked before the pack's raw-token variable, because a grant renews and a
    raw token expires. ``variables`` names what to set, for the error a pack
    raises when it finds nothing.
    """

    variables: str

    def is_set(self) -> bool: ...

    def provider(self) -> CredentialProvider: ...


class DeferredCredentialProvider:
    """A ``CredentialProvider`` whose real provider is supplied after import.

    Public as ``charter.packs.DeferredCredentialProvider``, because a pack drafted
    with ``charter draft`` is built on it. ``module`` is the pack's module, which
    its errors name: ``charter.packs.<pack>`` unless given, and a drafted pack
    passes its own ``__name__``.
    """

    def __init__(
        self,
        pack: str,
        env_var: Optional[str] = None,
        *,
        env_grant: Optional[EnvGrant] = None,
        module: Optional[str] = None,
    ) -> None:
        self._pack = pack
        self._env_var = env_var
        self._env_grant = env_grant
        self._module = module or f"charter.packs.{pack}"
        self._provider: Optional[CredentialProvider] = None

    def configure(self, provider: CredentialProvider) -> None:
        self._provider = provider

    @property
    def pack(self) -> str:
        """The pack this provider serves, for its error messages."""
        return self._pack

    @property
    def module(self) -> str:
        """The pack's module, as its errors name it."""
        return self._module

    @property
    def _docs(self) -> Optional[str]:
        # A shipped pack's own page; a pack drafted elsewhere has none.
        return f"packs/{self._pack}" if self._module == f"charter.packs.{self._pack}" else None

    @property
    def env_var(self) -> Optional[str]:
        """The environment variable this pack falls back to, for documentation."""
        return self._env_var

    @property
    def env_grant(self) -> Optional[EnvGrant]:
        """The renewable grant this pack also looks for, for documentation."""
        return self._env_grant

    @property
    def is_configured(self) -> bool:
        return (
            self._provider is not None
            or bool(self._env_grant and self._env_grant.is_set())
            or bool(self._env_var and os.environ.get(self._env_var))
            or (_stored is not None and _stored.provider(self) is not None)
        )

    def invalidate(self, credentials: Credentials) -> None:
        """Pass a rejection on to whichever provider supplied ``credentials``."""
        if self._provider is not None:
            invalidate(self._provider, credentials)
        elif self._env_grant is not None and self._env_grant.is_set():
            try:
                invalidate(self._env_grant.provider(), credentials)
            except CredentialError:
                # A grant that cannot be built now cannot be holding the token.
                pass
        elif not (self._env_var and os.environ.get(self._env_var)) and _stored is not None:
            stored = _stored.provider(self)
            if stored is not None:
                invalidate(stored, credentials)

    async def get_credentials(self, provider: str) -> Credentials:
        if self._provider is not None:
            return await self._provider.get_credentials(provider)

        # Fall back to the documented environment variables, so a script or the
        # MCP entry point works without writing any configuration code — a
        # renewable grant first, since a raw token outlives nothing.
        if self._env_grant is not None and self._env_grant.is_set():
            return await self._env_grant.provider().get_credentials(provider)
        if self._env_var:
            token = os.environ.get(self._env_var)
            if token:
                return Credentials(token=token)
        # What `charter login` stored, after the environment as `gh` reads
        # GH_TOKEN before its keychain: a variable set for one run is meant.
        if _stored is not None:
            # On a worker thread: a keychain can wait on a prompt to the user.
            stored = await asyncio.to_thread(_stored.provider, self)
            if stored is not None:
                return await stored.get_credentials(provider)

        # The slug is the pack's own page, which is where the three credential
        # shapes for this pack are written out. Two raise sites, twelve packs,
        # one link each: this is the first error a new adopter meets, and the
        # page it lands on is the one that answers it.
        variables = f"${self._env_var}"
        if self._env_grant is not None:
            variables = f"{self._env_grant.variables}, or {variables}"
        if _stored is not None:
            # Read by whoever runs the command, who has no configure() to call.
            raise CredentialError(
                f"{self._pack} has no credentials. Run `charter login {self._pack}`, "
                f"or set {variables}.",
                provider=provider,
                docs=self._docs,
            )
        raise CredentialError(
            f"{self._module} has no credentials. Either call "
            f"{self._module}.configure(credential_provider=...) or set "
            f"{variables}.",
            provider=provider,
            docs=self._docs,
        )


class DeferredApiKeyHeaders:
    """Auth headers for an API-key pack, resolved at request time.

    Passed to a factory as ``api_key_headers``; the runtime calls it on every
    request. That is what makes ``configure()`` reach tools built before it, and
    what makes an unconfigured pack fail locally instead of sending a sentinel —
    without any per-tool step a pack author could forget.
    """

    def __init__(
        self,
        pack: str,
        template: Dict[str, str],
        key_header: str,
        env_var: Optional[str] = None,
    ) -> None:
        self._pack = pack
        self._template = dict(template)
        self._key_header = key_header
        self._env_var = env_var
        self._api_key: Optional[str] = None

    def configure(self, api_key: str) -> None:
        if not api_key:
            raise CredentialError(f"charter.packs.{self._pack} was given an empty API key")
        self._api_key = api_key

    @property
    def key_header(self) -> str:
        """The header the key is sent in, for documentation."""
        return self._key_header

    @property
    def header_template(self) -> Dict[str, str]:
        """The headers with the key still a placeholder, for documentation.

        What a caller would have to write by hand instead of using this pack,
        which is what the generated wire block on each pack page shows.
        """
        return dict(self._template)

    @property
    def env_var(self) -> Optional[str]:
        """The environment variable this pack falls back to, for documentation."""
        return self._env_var

    @property
    def is_configured(self) -> bool:
        return self._api_key is not None

    def __call__(self) -> Dict[str, str]:
        if self._api_key is None:
            raise CredentialError(
                f"charter.packs.{self._pack} has no API key. Call "
                f"charter.packs.{self._pack}.configure(api_key=...) first.",
                provider=self._pack,
                docs=f"packs/{self._pack}",
            )
        return {key: value.replace(_UNSET, self._api_key) for key, value in self._template.items()}

    def __repr__(self) -> str:
        state = "configured" if self.is_configured else "unconfigured"
        return f"DeferredApiKeyHeaders({self._pack!r}, {state})"


def api_key_headers(
    pack: str, template: Dict[str, str], key_header: str, env_var: str
) -> DeferredApiKeyHeaders:
    """Build a deferred header dict, seeded from ``env_var`` when it is set."""
    headers = DeferredApiKeyHeaders(pack, template, key_header, env_var)
    from_env = os.environ.get(env_var)
    if from_env:
        headers.configure(from_env)
    return headers


def configure_key_or_provider(
    credentials: DeferredCredentialProvider,
    api_key: Optional[str],
    credential_provider: Optional[CredentialProvider],
) -> None:
    """The body of ``configure()`` for a pack whose credential is an API key.

    A key is one credential for the whole process, which is right for a script
    and wrong for an application whose users each connect their own account:
    every user's agent would act as whoever configured the pack. So these packs
    take the key the way the OAuth packs take a token, through a
    :class:`~charter.auth.CredentialProvider` read on every call, and
    ``api_key`` is shorthand for the one that never changes. A
    :class:`~charter.auth.SubjectProvider` in its place serves each user their
    own key, or their own OAuth token where the API issues one.
    """
    module = credentials.module
    if api_key is not None and credential_provider is not None:
        raise TypeError(
            f"{module}.configure() takes one credential: api_key or credential_provider, not both."
        )
    if credential_provider is not None:
        credentials.configure(credential_provider)
        return
    if api_key is None:
        raise TypeError(
            f"{module}.configure() needs a credential: api_key=... for "
            "one account, or credential_provider=... for many."
        )
    if not api_key:
        raise CredentialError(f"{module} was given an empty API key")
    credentials.configure(StaticTokenProvider(api_key))
