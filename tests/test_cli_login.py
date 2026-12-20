# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""``charter login``: a credential kept in the OS keychain, and found again.

The keychain here is an in-memory ``keyring`` backend, reached through the real
library as the ``keychain`` extra reaches the macOS one; the plain-text file is in
a temporary ``$XDG_CONFIG_HOME``. What is asserted is where the secret lands, that
the next command sends it, and the order it is found in: the environment, then
the keychain, then the file, and in a library, none of what is stored.
"""

from __future__ import annotations

import io
import json
import os
import stat

import httpx
import keyring
import pytest
import respx
from keyring.backend import KeyringBackend
from keyring.errors import PasswordDeleteError

from charter.adapters.keychain import KeychainProvider
from charter.cli import main, store
from charter.packs import _config, gmail, is_configured, stripe
from charter.types.errors import CredentialError


class MemoryKeyring(KeyringBackend):
    priority = 1  # type: ignore[assignment]

    def __init__(self) -> None:
        super().__init__()
        self.items: dict = {}

    def get_password(self, service, username):
        return self.items.get((service, username))

    def set_password(self, service, username, password):
        self.items[(service, username)] = password

    def delete_password(self, service, username):
        if self.items.pop((service, username), None) is None:
            raise PasswordDeleteError(username)


class Terminal(io.StringIO):
    def isatty(self) -> bool:
        return True


@pytest.fixture
def keychain(monkeypatch, tmp_path):
    """An empty keychain and config directory, and packs as a fresh process has them."""
    previous = keyring.get_keyring()
    backend = MemoryKeyring()
    keyring.set_keyring(backend)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    for variable in (
        "STRIPE_API_KEY",
        "GOOGLE_TOKEN_FILE",
        "GOOGLE_REFRESH_TOKEN",
        "GOOGLE_ACCESS_TOKEN",
    ):
        monkeypatch.delenv(variable, raising=False)
    monkeypatch.setattr(stripe._credentials, "_provider", None)
    monkeypatch.setattr(gmail._credentials, "_provider", None)
    yield backend
    keyring.set_keyring(previous)


def _login(monkeypatch, *argv: str, given: str = "sk_test_stored\n") -> int:
    monkeypatch.setattr("sys.stdin", io.StringIO(given))
    return main(["login", *argv])


def _customers(code_only: bool = False):
    """Run `charter stripe customers_list` against a mock; the key it sent."""
    with respx.mock:
        route = respx.get("https://api.stripe.com/v1/customers").mock(
            return_value=httpx.Response(200, json={"object": "list", "data": [], "has_more": False})
        )
        code = main(["stripe", "customers_list"])
    if code_only:
        return code
    assert code == 0
    return route.calls.last.request.headers["Authorization"]


def test_login_stores_what_stdin_gives_in_the_keychain(keychain, monkeypatch, capsys, tmp_path):
    assert _login(monkeypatch, "stripe") == 0
    assert keychain.items == {("charter-ai", "stripe"): "sk_test_stored"}
    assert capsys.readouterr().out == "Stored the stripe credential in the MemoryKeyring keyring.\n"
    assert not (tmp_path / "charter").exists()


def test_the_next_command_sends_what_was_stored(keychain, monkeypatch):
    _login(monkeypatch, "stripe")
    assert _customers() == "Bearer sk_test_stored"


def test_the_environment_wins_and_login_says_so(keychain, monkeypatch, capsys):
    monkeypatch.setenv("STRIPE_API_KEY", "sk_test_env")
    _login(monkeypatch, "stripe")
    assert "$STRIPE_API_KEY" in capsys.readouterr().err
    assert _customers() == "Bearer sk_test_env"


def test_the_secret_is_never_an_argument(keychain, monkeypatch):
    # A key on the command line is in the shell's history and in `ps`.
    with pytest.raises(SystemExit) as exit:
        _login(monkeypatch, "stripe", "sk_live_typed")
    assert exit.value.code == 2
    assert keychain.items == {}


def test_a_name_no_pack_reads_is_refused(keychain, monkeypatch, capsys):
    with pytest.raises(SystemExit) as exit:
        _login(monkeypatch, "strpe")
    assert exit.value.code == 2
    assert "unknown pack 'strpe'" in capsys.readouterr().err
    assert keychain.items == {}


def test_nothing_given_is_refused(keychain, monkeypatch, capsys):
    assert _login(monkeypatch, "stripe", given="  \n") == 1
    assert "No stripe credential was given" in capsys.readouterr().err


def test_a_terminal_is_prompted_without_echo(keychain, monkeypatch):
    monkeypatch.setattr("sys.stdin", Terminal())
    asked = []
    monkeypatch.setattr("getpass.getpass", lambda prompt: asked.append(prompt) or "sk_test_typed")
    assert main(["login", "stripe"]) == 0
    assert asked == ["Paste the stripe key or token (it is not shown): "]
    assert keychain.items[("charter-ai", "stripe")] == "sk_test_typed"


def test_without_the_extra_login_names_the_extra_and_the_flag(
    keychain, monkeypatch, capsys, tmp_path
):
    monkeypatch.setattr(store, "_keychain", lambda: None)
    assert _login(monkeypatch, "stripe") == 1
    err = capsys.readouterr().err
    assert "pip install 'charter-ai[keychain]'" in err
    assert "--insecure-storage" in err
    assert not (tmp_path / "charter").exists()


def test_a_machine_without_a_keychain_names_the_flag(keychain, monkeypatch, capsys):
    from keyring.backends import fail

    keyring.set_keyring(fail.Keyring())
    assert _login(monkeypatch, "stripe") == 1
    err = capsys.readouterr().err
    assert "No OS keychain is available on this machine" in err
    assert "keyrings.alt" not in err  # keyring's advice: a plain-text backend
    assert "--insecure-storage" in err
    assert err.count("https://") == 1


def test_insecure_storage_is_a_file_only_its_owner_can_read(
    keychain, monkeypatch, capsys, tmp_path
):
    assert _login(monkeypatch, "stripe", "--insecure-storage") == 0
    path = tmp_path / "charter" / "credentials.json"
    assert json.loads(path.read_text()) == {"stripe": "sk_test_stored"}
    if os.name == "posix":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700
    out, err = capsys.readouterr()
    assert out == f"Stored the stripe credential in {path}.\n"
    assert "plain text" in err
    assert keychain.items == {}
    assert _customers() == "Bearer sk_test_stored"


def test_the_keychain_is_read_before_the_file_and_a_login_clears_the_file(
    keychain, monkeypatch, tmp_path
):
    _login(monkeypatch, "stripe", "--insecure-storage", given="sk_test_old")
    _login(monkeypatch, "stripe", given="sk_test_new")
    assert not (tmp_path / "charter" / "credentials.json").exists()
    assert _customers() == "Bearer sk_test_new"


def test_logout_removes_it_everywhere_and_says_where(keychain, monkeypatch, capsys, tmp_path):
    _login(monkeypatch, "stripe")
    _login(monkeypatch, "linear", "--insecure-storage", given="lin_api_x")
    keychain.items[("charter-ai", "linear")] = "lin_api_y"
    capsys.readouterr()

    assert main(["logout", "linear"]) == 0
    path = tmp_path / "charter" / "credentials.json"
    assert capsys.readouterr().out == (
        f"Removed the linear credential from the MemoryKeyring keyring and {path}.\n"
    )
    assert ("charter-ai", "linear") not in keychain.items
    assert not path.exists()  # its last entry went, so the file did
    assert ("charter-ai", "stripe") in keychain.items

    assert main(["logout", "linear"]) == 1
    assert "no linear credential is stored" in capsys.readouterr().err


def test_with_nothing_anywhere_the_error_names_the_login(keychain, capsys):
    assert _customers(code_only=True) == 1
    err = capsys.readouterr().err
    assert "Run `charter login stripe`, or set $STRIPE_API_KEY" in err


async def test_a_library_never_reads_what_is_stored(keychain):
    keychain.items[("charter-ai", "stripe")] = "sk_test_stored"
    assert is_configured("stripe") is False
    with pytest.raises(CredentialError, match="configure"):
        await stripe.customers_list.ainvoke()


def test_once_installed_is_configured_counts_what_is_stored(keychain):
    store.install()
    assert is_configured("stripe") is False
    keychain.items[("charter-ai", "stripe")] = "sk_test_stored"
    assert is_configured("stripe") is True


async def test_keychain_provider_reads_the_item_on_every_call(keychain, monkeypatch):
    monkeypatch.setattr(stripe._credentials, "_provider", stripe._credentials._provider)
    stripe.configure(credential_provider=KeychainProvider("stripe"))
    keychain.items[("charter-ai", "stripe")] = "sk_test_one"
    with respx.mock:
        route = respx.get("https://api.stripe.com/v1/customers").mock(
            return_value=httpx.Response(200, json={"object": "list", "data": [], "has_more": False})
        )
        await stripe.customers_list.ainvoke()
        keychain.items[("charter-ai", "stripe")] = "sk_test_two"
        await stripe.customers_list.ainvoke()
    sent = [call.request.headers["Authorization"] for call in route.calls]
    assert sent == ["Bearer sk_test_one", "Bearer sk_test_two"]

    del keychain.items[("charter-ai", "stripe")]
    with pytest.raises(CredentialError, match="charter login stripe"):
        await stripe.customers_list.ainvoke()


# -----------------------------------------------------
# Google: one grant for six packs
# -----------------------------------------------------

AUTHORIZED_USER = {
    "type": "authorized_user",
    "client_id": "client.apps.googleusercontent.com",
    "client_secret": "GOCSPX-secret",
    "refresh_token": "1//refresh",
    "token": "ya29.stale",
}


def test_a_google_grant_is_stored_once_and_renews_for_every_google_pack(
    keychain, monkeypatch, capsys
):
    assert _login(monkeypatch, "gmail", given=json.dumps(AUTHORIZED_USER)) == 0
    assert "It serves all six Google packs." in capsys.readouterr().out
    # What renews it, and not the access token that would be stale within the hour.
    assert json.loads(keychain.items[("charter-ai", "google")]) == {
        "client_id": "client.apps.googleusercontent.com",
        "client_secret": "GOCSPX-secret",
        "refresh_token": "1//refresh",
    }

    with respx.mock:
        token = respx.post("https://oauth2.googleapis.com/token").mock(
            return_value=httpx.Response(
                200, json={"access_token": "ya29.fresh", "expires_in": 3599}
            )
        )
        labels = respx.get("https://gmail.googleapis.com/gmail/v1/users/me/labels").mock(
            return_value=httpx.Response(200, json={"labels": []})
        )
        assert main(["gmail", "labels_list"]) == 0
    assert labels.calls.last.request.headers["Authorization"] == "Bearer ya29.fresh"
    assert b"refresh_token=1%2F%2Frefresh" in token.calls.last.request.content


def test_a_google_client_file_is_refused_at_login(keychain, monkeypatch, capsys):
    client_file = {"installed": {"client_id": "x", "client_secret": "y"}}
    assert _login(monkeypatch, "gcalendar", given=json.dumps(client_file)) == 1
    assert "an OAuth client file" in capsys.readouterr().err
    assert keychain.items == {}


def test_google_on_a_terminal_is_told_to_use_stdin(keychain, monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", Terminal())
    assert main(["login", "gmail"]) == 1
    assert "charter login gmail < token.json" in capsys.readouterr().err


# -----------------------------------------------------
# The other readers
# -----------------------------------------------------


def test_charter_mcp_reads_what_is_stored(keychain, monkeypatch):
    import charter.adapters.mcp
    from charter.mcp import main as serve

    monkeypatch.setattr(charter.adapters.mcp, "serve", lambda session, name: None)
    assert serve(["--pack", "stripe"]) == 0
    assert _config._stored is store.STORED


def test_packs_says_where_each_credential_comes_from(keychain, monkeypatch, capsys):
    from charter.mcp import PACKS

    keychain.items[("charter-ai", "stripe")] = "sk_test_stored"
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-x")
    assert main(["packs"]) == 0
    rows = {line.split()[0]: line for line in capsys.readouterr().out.splitlines() if line}
    assert set(PACKS) <= set(rows)
    assert rows["stripe"].endswith("the MemoryKeyring keyring")
    assert rows["tavily"].endswith("$TAVILY_API_KEY")


# -----------------------------------------------------
# Google in the browser: --client
# -----------------------------------------------------

DESKTOP_CLIENT = {
    "installed": {
        "client_id": "desktop.apps.googleusercontent.com",
        "client_secret": "GOCSPX-desktop",
        "redirect_uris": ["http://localhost"],
    }
}


def _browser(monkeypatch, answer=None, *, state=None):
    """A browser that follows Google's consent to its redirect, as the user's would."""
    import threading
    import urllib.parse
    import urllib.request

    opened = []

    def follow(url):
        opened.append(url)
        query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        given = answer or {"code": "4/consented"}
        params = {**given, "state": state or query["state"]}
        redirect = f"{query['redirect_uri']}?{urllib.parse.urlencode(params)}"

        def visit():
            with urllib.request.urlopen(redirect, timeout=10) as page:
                opened.append(page.read().decode())

        threading.Thread(target=visit, daemon=True).start()
        return True

    monkeypatch.setattr("webbrowser.open", follow)
    return opened


def _client_file(tmp_path, content=DESKTOP_CLIENT):
    path = tmp_path / "client_secret.json"
    path.write_text(json.dumps(content))
    return str(path)


def test_client_runs_googles_consent_and_stores_the_grant(keychain, monkeypatch, tmp_path, capsys):
    import urllib.parse

    from charter.auth import scopes_for

    opened = _browser(monkeypatch)
    with respx.mock:
        token = respx.post("https://oauth2.googleapis.com/token").mock(
            return_value=httpx.Response(
                200,
                json={"access_token": "ya29.new", "refresh_token": "1//new", "expires_in": 3599},
            )
        )
        assert main(["login", "gmail", "--client", _client_file(tmp_path)]) == 0

    query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(opened[0]).query))
    assert query["client_id"] == "desktop.apps.googleusercontent.com"
    assert query["redirect_uri"].startswith("http://127.0.0.1:")
    assert query["scope"].split() == scopes_for(gmail.TOOLS)
    assert query["access_type"] == "offline"
    assert query["include_granted_scopes"] == "true"
    assert query["code_challenge_method"] == "S256"
    assert "Charter has the grant" in opened[1]

    sent = dict(urllib.parse.parse_qsl(token.calls.last.request.content.decode()))
    assert sent["code"] == "4/consented" and sent["code_verifier"]
    assert json.loads(keychain.items[("charter-ai", "google")]) == {
        "client_id": "desktop.apps.googleusercontent.com",
        "client_secret": "GOCSPX-desktop",
        "refresh_token": "1//new",
    }
    out, err = capsys.readouterr()
    assert "It serves all six Google packs." in out
    assert "earlier grants" not in err  # Google's answer named no scope here


def test_scopes_beyond_what_was_asked_are_reported(keychain, monkeypatch, tmp_path, capsys):
    from charter.auth import scopes_for

    asked = scopes_for(gmail.TOOLS)
    _browser(monkeypatch)
    with respx.mock:
        respx.post("https://oauth2.googleapis.com/token").mock(
            return_value=httpx.Response(
                200,
                json={
                    "access_token": "ya29.new",
                    "refresh_token": "1//new",
                    "expires_in": 3599,
                    "scope": " ".join(
                        [
                            *asked,
                            # Covered by the full mailbox, and reaching no data:
                            # neither is beyond what was asked.
                            "https://www.googleapis.com/auth/gmail.readonly",
                            "openid",
                            "https://www.googleapis.com/auth/userinfo.email",
                            "https://www.googleapis.com/auth/drive",
                            "https://www.googleapis.com/auth/drive.file",
                            "https://www.googleapis.com/auth/calendar.events",
                        ]
                    ),
                },
            )
        )
        assert main(["login", "gmail", "--client", _client_file(tmp_path)]) == 0
    err = capsys.readouterr().err
    assert "The grant reaches Calendar, Drive and Gmail." in err
    assert "Calendar and Drive come from earlier grants to this client" in err


def test_a_refusal_on_the_consent_page_stores_nothing(keychain, monkeypatch, tmp_path, capsys):
    _browser(monkeypatch, {"error": "access_denied"})
    assert main(["login", "gmail", "--client", _client_file(tmp_path)]) == 1
    assert "Google did not grant access: access_denied" in capsys.readouterr().err
    assert keychain.items == {}


def test_an_answer_with_another_requests_state_is_refused(keychain, monkeypatch, tmp_path, capsys):
    _browser(monkeypatch, state="forged")
    with respx.mock:
        token = respx.post("https://oauth2.googleapis.com/token")
        assert main(["login", "gmail", "--client", _client_file(tmp_path)]) == 1
    assert not token.called
    assert "another request's state" in capsys.readouterr().err
    assert keychain.items == {}


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ({"web": {"client_id": "x", "client_secret": "y"}}, "Create a Desktop app client"),
        (AUTHORIZED_USER, "charter login gmail < token.json"),
        ({"something": "else"}, "not an OAuth client file"),
    ],
)
def test_a_file_that_is_not_a_desktop_client_is_refused(
    keychain, monkeypatch, tmp_path, capsys, content, message
):
    opened = _browser(monkeypatch)
    assert main(["login", "gmail", "--client", _client_file(tmp_path, content)]) == 1
    assert message in capsys.readouterr().err
    assert opened == []


def test_client_is_googles_alone(keychain, tmp_path, capsys):
    with pytest.raises(SystemExit) as exit:
        main(["login", "stripe", "--client", _client_file(tmp_path)])
    assert exit.value.code == 2
    assert "--client is for the Google packs" in capsys.readouterr().err


# -----------------------------------------------------
# Shopify: the store goes with its credential
# -----------------------------------------------------


@pytest.fixture
def shopify(keychain, monkeypatch):
    from charter.cli import store as cli_store
    from charter.packs import shopify as pack

    for variable in ("SHOPIFY_SHOP", "SHOPIFY_ACCESS_TOKEN"):
        monkeypatch.delenv(variable, raising=False)
    monkeypatch.setattr(pack._credentials, "_provider", None)
    monkeypatch.setattr(pack._base_url, "_shop", None)
    monkeypatch.setattr(pack._base_url, "_resolve", None)
    cli_store._shopify_client.cache_clear()
    return pack


def _shop_get(pack):
    with respx.mock:
        route = respx.post(f"https://my-store.myshopify.com/{pack.GRAPHQL_PATH}").mock(
            return_value=httpx.Response(200, json={"data": {"shop": {"name": "My Store"}}})
        )
        mint = respx.post("https://my-store.myshopify.com/admin/oauth/access_token").mock(
            return_value=httpx.Response(
                200, json={"access_token": "shpat_minted", "expires_in": 86399}
            )
        )
        assert main(["shopify", "shop_get"]) == 0
    return route.calls.last.request.headers["X-Shopify-Access-Token"], mint


def test_shopify_stores_its_store_beside_the_token(shopify, monkeypatch, keychain):
    assert _login(monkeypatch, "shopify", "--shop", "my-store.myshopify.com", given="shpat_x") == 0
    assert json.loads(keychain.items[("charter-ai", "shopify")]) == {
        "shop": "my-store",
        "access_token": "shpat_x",
    }
    sent, mint = _shop_get(shopify)
    assert sent == "shpat_x" and not mint.called


def test_shopify_takes_an_apps_pair_and_mints_its_own_token(shopify, monkeypatch):
    pair = json.dumps({"client_id": "cid", "client_secret": "csecret"})
    assert _login(monkeypatch, "shopify", "--shop", "my-store", given=pair) == 0
    sent, mint = _shop_get(shopify)
    assert sent == "shpat_minted"
    assert b"client_secret=csecret" in mint.calls.last.request.content


def test_shopify_without_a_store_is_refused(shopify, monkeypatch, capsys):
    with pytest.raises(SystemExit) as exit:
        _login(monkeypatch, "shopify", given="shpat_x")
    assert exit.value.code == 2
    assert "--shop my-store" in capsys.readouterr().err


def test_shop_is_shopifys_alone(keychain, monkeypatch, capsys):
    with pytest.raises(SystemExit):
        _login(monkeypatch, "stripe", "--shop", "my-store")
    assert "--shop is Shopify's" in capsys.readouterr().err


# -----------------------------------------------------
# What a review of the first version found
# -----------------------------------------------------


def test_insecure_storage_after_a_keychain_login_is_the_key_used(keychain, monkeypatch, tmp_path):
    # The keychain is read first, so a copy left there would win over the file's.
    _login(monkeypatch, "stripe", given="sk_test_keychain")
    _login(monkeypatch, "stripe", "--insecure-storage", given="sk_test_file")
    assert ("charter-ai", "stripe") not in keychain.items
    assert _customers() == "Bearer sk_test_file"


def test_without_a_keychain_the_consent_page_is_never_opened(
    keychain, monkeypatch, tmp_path, capsys
):
    opened = _browser(monkeypatch)
    monkeypatch.setattr(store, "_keychain", lambda: None)
    assert main(["login", "gmail", "--client", _client_file(tmp_path)]) == 1
    assert opened == []
    assert "pip install 'charter-ai[keychain]'" in capsys.readouterr().err


def test_a_browser_holding_an_idle_socket_does_not_stall_the_consent(
    keychain, monkeypatch, tmp_path
):
    """Browsers preconnect: a socket opened first and never sent on must not hold
    the redirect behind it."""
    import socket
    import threading
    import urllib.parse
    import urllib.request

    idle = []

    def follow(url):
        query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        port = urllib.parse.urlsplit(query["redirect_uri"]).port
        idle.append(socket.create_connection(("127.0.0.1", port)))  # sends nothing
        redirect = f"{query['redirect_uri']}?code=4%2Fok&state={query['state']}"
        threading.Thread(
            target=lambda: urllib.request.urlopen(redirect, timeout=10).read(), daemon=True
        ).start()
        return True

    monkeypatch.setattr("webbrowser.open", follow)
    with respx.mock:
        respx.post("https://oauth2.googleapis.com/token").mock(
            return_value=httpx.Response(
                200, json={"access_token": "ya29.a", "refresh_token": "1//r", "expires_in": 3599}
            )
        )
        assert main(["login", "gmail", "--client", _client_file(tmp_path)]) == 0
    idle[0].close()
    assert json.loads(keychain.items[("charter-ai", "google")])["refresh_token"] == "1//r"


def test_a_google_grant_that_is_not_json_is_named_plainly(keychain, monkeypatch, capsys):
    assert _login(monkeypatch, "gmail", given="ya29.just-a-token") == 1
    assert "`charter login gmail` was given a file, which is not JSON" in capsys.readouterr().err


def test_ctrl_c_at_the_prompt_stores_nothing(keychain, monkeypatch):
    def interrupted(prompt):
        raise KeyboardInterrupt

    monkeypatch.setattr("sys.stdin", Terminal())
    monkeypatch.setattr("getpass.getpass", interrupted)
    assert main(["login", "stripe"]) == 130
    assert keychain.items == {}


def test_an_item_another_program_keeps_under_charter_is_never_read(keychain):
    # This machine had one: service `charter`, account `github`, from no Charter
    # release. Read, it would have been sent as the GitHub token.
    keychain.items[("charter", "stripe")] = "someone else's"
    assert store.read("stripe") is None
    keychain.items[("charter-ai", "stripe")] = "sk_test_ours"
    assert store.read("stripe") == ("sk_test_ours", "the MemoryKeyring keyring")
