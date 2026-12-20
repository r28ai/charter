# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Google's consent screen from the command line: ``charter login gmail --client FILE``.

Charter ships no Google client of its own. Gmail's and Drive's scopes are
restricted, which means a yearly security assessment for whoever owns the client,
so each user brings theirs: a Desktop app client from Google Cloud Console, whose
JSON file is ``FILE``. This runs the consent once with it, the way Google's own
installed-app flow does, and hands back the grant for the keychain:

1. A listener on ``127.0.0.1`` at a free port, the redirect Google allows a
   Desktop client with any port.
2. The browser opened on the consent page: :class:`~charter.auth.OAuth2Flow`'s URL,
   with PKCE, ``access_type=offline`` and ``include_granted_scopes``, so a later
   login for another Google pack adds its scopes to the same grant.
3. The redirect's ``state`` checked, and its code traded for the refresh token.

The refresh token goes from Google's answer to the keychain, and no
``token.json`` is written on the way.
"""

from __future__ import annotations

import asyncio
import json
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import parse_qs, urlsplit

from charter.auth import OAuth2Flow
from charter.auth.flow import states_match
from charter.auth.scopes import missing_scopes, scopes_for
from charter.packs._google import GOOGLE
from charter.tool import Tool
from charter.types.errors import CredentialError

__all__ = ["google_consent", "read_client_file"]

_DOCS = "reference/cli#google-in-the-browser"

_PAGE = (
    "<!doctype html><meta charset=utf-8><title>Charter</title>"
    "<body style='font:16px system-ui;margin:3em'><p>{}</p></body>"
)


def read_client_file(path: Path) -> Tuple[str, str]:
    """The client ID and secret of a Desktop app client's JSON file."""
    where = f"--client {path}"
    try:
        data = json.loads(path.expanduser().read_text(encoding="utf-8"))
    except OSError as exc:
        raise CredentialError(
            f"{where} cannot be read: {exc.strerror or exc}", provider="google", docs=_DOCS
        ) from None
    except ValueError:
        raise CredentialError(f"{where} is not JSON.", provider="google", docs=_DOCS) from None
    if not isinstance(data, dict):
        raise CredentialError(f"{where} is not a JSON object.", provider="google", docs=_DOCS)
    if "web" in data:
        raise CredentialError(
            f"{where} is a Web application client, and Google sends its consent only to "
            "the redirect URLs registered for one. Create a Desktop app client "
            "(Google Cloud Console, APIs & Services, Credentials, OAuth client ID) and "
            "pass its JSON.",
            provider="google",
            docs=_DOCS,
        )
    if data.get("type") == "authorized_user" or "refresh_token" in data:
        raise CredentialError(
            f"{where} is a grant already, not a client. Give it on stdin instead: "
            "charter login gmail < token.json",
            provider="google",
            docs=_DOCS,
        )
    installed = data.get("installed")
    if not isinstance(installed, dict) or not (
        installed.get("client_id") and installed.get("client_secret")
    ):
        raise CredentialError(
            f"{where} is not an OAuth client file: expected the JSON Google Cloud Console "
            "downloads for a Desktop app client, with an `installed` client ID and secret.",
            provider="google",
            docs=_DOCS,
        )
    return str(installed["client_id"]), str(installed["client_secret"])


class _Listener(ThreadingHTTPServer):
    """One connection per thread: a browser opens sockets it never sends on
    (preconnects), and on a single-threaded server one of those, accepted first,
    would hold the redirect behind it until the browser gave up on it."""

    daemon_threads = True

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), _Callback)
        self.answer: Optional[Dict[str, str]] = None
        self.answered = threading.Event()

    def handle_error(self, request: Any, client_address: Any) -> None:
        # An idle socket timing out is not news; the default prints a traceback.
        return


class _Callback(BaseHTTPRequestHandler):
    """Takes the one redirect Google sends, and answers the browser in plain words."""

    # Per connection, so a socket the browser opened and never used is let go.
    timeout = 10

    def do_GET(self) -> None:  # noqa: N802 - the name BaseHTTPRequestHandler calls
        url = urlsplit(self.path)
        if url.path != "/":
            # The browser's favicon, and anything else that is not the redirect.
            self.send_response(404)
            self.end_headers()
            return
        query = {key: values[0] for key, values in parse_qs(url.query).items()}
        server = self.server
        if isinstance(server, _Listener) and not server.answered.is_set():
            server.answer = query
            server.answered.set()
        said = (
            "Charter has the grant, and keeps it in your keychain. You can close this tab."
            if "code" in query
            else f"Google did not grant access ({query.get('error', 'no code')}). "
            "Nothing was stored."
        )
        body = _PAGE.format(said).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # The request line holds the authorization code: it is not printed.
        return


def google_consent(
    client_file: Path,
    tools: Sequence[Tool],
    *,
    timeout: float = 300,
) -> Tuple[str, str, str]:
    """Run Google's consent for ``tools`` and return the grant to store.

    ``(client_id, client_secret, refresh_token)``. The scopes asked for are the
    fewest that run every one of ``tools``; what the user unticks on the consent
    screen is reported, and those tools will be refused with the scopes to add.
    """
    client_id, client_secret = read_client_file(client_file)
    scopes = scopes_for(tools)

    server = _Listener()
    serving = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.2})
    serving.daemon = True
    serving.start()
    try:
        redirect_uri = f"http://127.0.0.1:{server.server_port}/"
        flow = OAuth2Flow(
            GOOGLE, client_id=client_id, client_secret=client_secret, redirect_uri=redirect_uri
        )
        request = flow.authorize(scopes, extra_params={"include_granted_scopes": "true"})
        print(
            "Opening Google's consent page in your browser. If it does not open, visit "
            f"this URL on this machine:\n\n  {request.url}\n",
            file=sys.stderr,
        )
        webbrowser.open(request.url)

        if not server.answered.wait(timeout):
            raise CredentialError(
                f"No answer from Google's consent page within {int(timeout)} seconds. "
                "Run `charter login` again to retry.",
                provider="google",
                docs=_DOCS,
            )
        answer = server.answer or {}
    finally:
        server.shutdown()
        server.server_close()

    if "error" in answer:
        raise CredentialError(
            f"Google did not grant access: {answer['error']}. Nothing was stored.",
            provider="google",
            docs=_DOCS,
        )
    if not states_match(request.state, answer.get("state", "")):
        raise CredentialError(
            "The answer to the consent page carried another request's state, so it was "
            "refused. Run `charter login` again.",
            provider="google",
            docs=_DOCS,
        )
    grant = asyncio.run(flow.exchange(answer.get("code", ""), code_verifier=request.code_verifier))
    if not grant.refresh_token:  # exchange() raises first; this is for the type
        raise CredentialError("Google returned no refresh token.", provider="google", docs=_DOCS)

    unticked: List[str] = missing_scopes(tools, grant.scopes) if grant.scopes else []
    if unticked:
        print(
            f"Google granted less than was asked: {', '.join(unticked)} was left unticked. "
            "The tools that need it will be refused, naming it; log in again to add it.",
            file=sys.stderr,
        )
    _report_scopes(grant.scopes, scopes)
    return client_id, client_secret, grant.refresh_token


_AUTH = "https://www.googleapis.com/auth/"

# A scope as the product it reaches: Gmail's eight scopes are one product, and the
# narrower ones add nothing to the full mailbox. Identity scopes reach no data.
_PRODUCTS = (
    ("mail.google.com", "Gmail"),
    ("gmail.", "Gmail"),
    ("calendar", "Calendar"),
    ("drive", "Drive"),
    ("documents", "Docs"),
    ("spreadsheets", "Sheets"),
    ("forms.", "Forms"),
)
_IDENTITY = ("openid", "userinfo.", "email", "profile")


def _product(scope: str) -> Optional[str]:
    short = scope.removeprefix(_AUTH).removeprefix("https://")
    for prefix, name in _PRODUCTS:
        if short.startswith(prefix):
            return name
    return None if short.startswith(_IDENTITY) else short


def _listed(names: Sequence[str]) -> str:
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def _report_scopes(granted: Sequence[str], asked: Sequence[str]) -> None:
    """Say what the grant reaches, by product. With ``include_granted_scopes`` it is
    everything this client was granted before as well as what was asked, which on a
    client used for other things is far more."""
    reaches = sorted({p for p in map(_product, granted) if p}, key=str.lower)
    if not reaches:
        return
    print(f"The grant reaches {_listed(reaches)}.", file=sys.stderr)
    wanted = {p for p in map(_product, asked) if p}
    beyond = [p for p in reaches if p not in wanted]
    if beyond:
        verb = "comes" if len(beyond) == 1 else "come"
        print(
            f"{_listed(beyond)} {verb} from earlier grants to this client, not from this "
            "login: Google adds them. To drop them, remove the app's access at "
            "https://myaccount.google.com/permissions and log in again.",
            file=sys.stderr,
        )
