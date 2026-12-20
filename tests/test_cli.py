# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""``charter <pack> <tool> --field value``: a pack's tools as commands.

The claim is that a command is the tool as the model sees it: the flags are its
schema's properties, read as the schema types them, and what goes out is what
``ainvoke`` would send for the same arguments. So each test runs the command and
asserts on the request, against ``respx``.
"""

from __future__ import annotations

import asyncio
import io
import json
from typing import Annotated, List, Literal, Optional

import httpx
import pytest
import respx
from pydantic import BaseModel

from charter import Body, FromContext, Mode, Query, Upload
from charter.cli import main
from charter.cli.tools import UsageError, parse_arguments
from charter.factories import api_key_tool_factory
from charter.packs import stripe
from charter.types.errors import CharterError


@pytest.fixture
def stripe_key(monkeypatch):
    """Stripe as a fresh process finds it: the key in its variable, nothing configured."""
    monkeypatch.setattr(stripe._credentials, "_provider", None)
    monkeypatch.setenv("STRIPE_API_KEY", "sk_test_cli")


class Args(BaseModel):
    name: Annotated[str, Body()]
    count: Annotated[Optional[int], Body()] = None
    tags: Annotated[Optional[List[str]], Body()] = None
    sizes: Annotated[Optional[List[int]], Body()] = None
    archived: Annotated[Optional[bool], Body()] = None
    colour: Annotated[Optional[Literal["red", "blue"]], Body()] = None
    zip_code: Annotated[Optional[str], Query()] = None


def _tool():
    factory = api_key_tool_factory(
        base_url="https://things.test/v1/", pack="things", api_key_headers={"x-api-key": "k"}
    )
    return factory(
        name="things_create",
        args_schema=Args,
        method="POST",
        url_template="things",
        description="Create a thing.",
    )


def test_each_flag_is_read_as_the_schema_types_it():
    arguments, headers, _ = parse_arguments(
        _tool(),
        [
            "--name", "007",  # a string stays text, though it reads as a number
            "--count", "3",
            "--tags", "a", "--tags", "b",  # a list of strings, a flag each
            "--sizes", "[1, 2]",  # or a JSON list in one
            "--archived",  # a boolean with no value is true
            "--colour=blue",
            "--zip-code", "02134",  # `-` for `_`, and text stays text
        ],
    )  # fmt: skip
    assert arguments == {
        "name": "007",
        "count": 3,
        "tags": ["a", "b"],
        "sizes": [1, 2],
        "archived": True,
        "colour": "blue",
        "zipCode": "02134",
    }
    assert headers == {}


def test_a_list_of_strings_takes_one_json_list_too_and_keeps_numbers_as_text():
    arguments, *_ = parse_arguments(_tool(), ["--name", "x", "--tags", '["a", "b"]', "--tags", "7"])
    assert arguments["tags"] == ["a", "b", "7"]


def test_a_tool_whose_arguments_are_one_object_takes_its_fields_as_flags():
    from charter.packs import linear

    # Every GraphQL tool's arguments are its `variables`; the flags go under it.
    arguments, *_ = parse_arguments(
        linear.issues_list,
        ["--json", '{"variables": {"after": "c1", "first": 9}}', "--first", "2",
         "--include-archived"],
    )  # fmt: skip
    assert arguments == {"variables": {"after": "c1", "first": 2, "includeArchived": True}}
    assert parse_arguments(linear.issues_list, ["--variables", '{"first": 3}'])[0] == {
        "variables": {"first": 3}
    }
    assert parse_arguments(linear.issues_list, [])[0] == {}


def test_json_takes_the_whole_object_and_a_flag_wins_over_its_key():
    arguments, *_ = parse_arguments(
        _tool(), ["--count", "5", "--json", '{"name": "x", "count": 1}']
    )
    assert arguments == {"name": "x", "count": 5}


def test_json_dash_reads_stdin(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO('{"name": "piped"}'))
    assert parse_arguments(_tool(), ["--json", "-"])[0] == {"name": "piped"}


def test_h_is_a_header_the_host_decides():
    _, headers, _ = parse_arguments(_tool(), ["--name", "x", "-H", "Idempotency-Key: abc-1"])
    assert headers == {"Idempotency-Key": "abc-1"}


@pytest.mark.parametrize(
    ("argv", "message"),
    [
        (["--nmae", "x"], "Did you mean --name"),
        (["--count"], "--count needs a value"),
        (["name", "x"], "Unexpected 'name'"),
        (["--json", "[1]"], "must be a JSON object"),
        (["-H", "no colon"], "'Name: value'"),
    ],
)
def test_a_command_line_that_says_nothing_callable_is_refused(argv, message):
    with pytest.raises(UsageError, match=message):
        parse_arguments(_tool(), argv)


def test_a_call_sends_what_ainvoke_would_and_prints_the_result(stripe_key, capsys):
    with respx.mock:
        customer = {"id": "cus_1", "object": "customer", "email": "ada@example.com"}
        route = respx.get("https://api.stripe.com/v1/customers").mock(
            return_value=httpx.Response(
                200, json={"object": "list", "data": [customer], "has_more": False}
            )
        )
        code = main(["stripe", "customers_list", "--limit", "3", "--email", "ada@example.com"])
    assert code == 0
    request = route.calls.last.request
    assert request.url.params["limit"] == "3"
    assert request.url.params["email"] == "ada@example.com"
    assert request.headers["Authorization"] == "Bearer sk_test_cli"
    # The pack's handler has run: what is printed is what the model would read.
    assert json.loads(capsys.readouterr().out) == {
        "data": [{"id": "cus_1", "email": "ada@example.com"}],
        "has_more": False,
    }


def test_the_qualified_name_finds_the_tool_too(stripe_key):
    with respx.mock:
        respx.get("https://api.stripe.com/v1/customers").mock(
            return_value=httpx.Response(200, json={"data": [], "has_more": False})
        )
        assert main(["stripe", "stripe_customers_list"]) == 0


def test_an_argument_the_schema_refuses_is_the_models_error_on_stderr(stripe_key, capsys):
    with respx.mock:
        code = main(["stripe", "customers_list", "--limit", "1000"])
    assert code == 1
    err = capsys.readouterr().err
    assert err.startswith("charter: ") and "limit" in err


def test_the_listing_and_the_help_come_from_the_tools(capsys):
    assert main(["stripe"]) == 0
    listing = capsys.readouterr().out
    assert listing.startswith(f"stripe: {len(stripe.TOOLS)} tools.")
    assert "\n  customers_list " in listing

    assert main(["stripe", "customers_list", "--help"]) == 0
    help_text = capsys.readouterr().out
    assert help_text.startswith("usage: charter stripe customers_list ")
    assert "--startingAfter  string" in help_text


def test_an_unknown_pack_or_tool_is_a_usage_error(capsys):
    assert main(["stripee"]) == 2
    assert "Unknown command or pack 'stripee'" in capsys.readouterr().err
    assert main(["stripe", "customer_list"]) == 2
    assert "Did you mean customers_list" in capsys.readouterr().err


def test_nothing_outside_this_folder_is_imported_by_name(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    # `json` is importable, but it is not a pack in this folder.
    assert main(["json", "dumps"]) == 2
    assert "Unknown command or pack 'json'" in capsys.readouterr().err


def test_the_usage_names_every_command_and_pack(capsys):
    from charter.mcp import PACKS

    assert main([]) == 0
    usage = capsys.readouterr().out
    assert usage.startswith("usage: charter <pack>")
    for word in ("login", "logout", "packs", "draft", "mcp", *PACKS):
        assert word in usage


class Withholding(BaseModel):
    name: Annotated[str, Body()]
    internal_note: Annotated[Optional[str], Body(), Mode("disabled")] = None


def test_json_cannot_reach_a_field_the_pack_withholds_from_the_model(capsys):
    factory = api_key_tool_factory(
        base_url="https://things.test/v1/", pack="things", api_key_headers={"x-api-key": "k"}
    )
    tool = factory(
        name="things_create",
        args_schema=Withholding,
        method="POST",
        url_template="things",
        description="Create a thing.",
    )
    # No flag for it, and the whole object is held to the model's schema too.
    with pytest.raises(UsageError, match="takes no --internal_note"):
        parse_arguments(tool, ["--name", "x", "--internal_note", "y"])
    call = parse_arguments(tool, ["--json", '{"name": "x", "internal_note": "y"}'])
    with respx.mock:
        route = respx.post("https://things.test/v1/things")
        with pytest.raises(CharterError, match="internal_note"):
            asyncio.run(tool.ainvoke(call.arguments))
    assert not route.called


class Transcribe(BaseModel):
    model_id: Annotated[str, Body()]
    file: Annotated[Upload, Body(), FromContext()]
    samples: Annotated[Optional[List[Upload]], Body(), FromContext()] = None
    customer_id: Annotated[Optional[str], FromContext()] = None


def _upload_tool():
    factory = api_key_tool_factory(
        base_url="https://audio.test/v1/",
        pack="audio",
        api_key_headers={"x-api-key": "k"},
        body_format="multipart",
    )
    return factory(
        name="transcribe",
        args_schema=Transcribe,
        method="POST",
        url_template="transcribe",
        description="Transcribe a file.",
    )


def test_f_sends_a_file_and_c_a_value_the_host_decides(tmp_path):
    audio = tmp_path / "call.wav"
    audio.write_bytes(b"RIFF....")
    sample = tmp_path / "voice.mp3"
    sample.write_bytes(b"ID3....")
    tool = _upload_tool()
    call = parse_arguments(
        tool,
        ["--model-id", "scribe", "-F", f"file={audio}", "-F", f"samples={sample}",
         "-F", f"samples={sample}", "-C", "customer_id=cus_42"],
    )  # fmt: skip
    assert call.arguments == {"modelId": "scribe"}
    assert call.context["file"] == Upload(b"RIFF....", "call.wav", "audio/x-wav")
    assert [u.filename for u in call.context["samples"]] == ["voice.mp3", "voice.mp3"]
    assert call.context["customer_id"] == "cus_42"
    with respx.mock:
        route = respx.post("https://audio.test/v1/transcribe").mock(
            return_value=httpx.Response(200, json={"text": "hi"})
        )
        asyncio.run(tool.ainvoke(call.arguments, context=call.context))
    body = route.calls.last.request.content
    assert b'filename="call.wav"' in body and b"RIFF...." in body


@pytest.mark.parametrize(
    ("argv", "message"),
    [
        (["-F", "audio=x.wav"], "does not take from its context. It takes: file, samples"),
        (["-C", "file=x"], "is a file: give it with -F"),
        (["-F", "customer_id=x"], "is not a file: give it with -C"),
        (["-F", "file=/nonexistent/call.wav"], "-F cannot read /nonexistent/call.wav"),
    ],
)
def test_a_host_value_given_the_wrong_way_is_refused(argv, message):
    with pytest.raises(UsageError, match=message):
        parse_arguments(_upload_tool(), ["--model-id", "x", *argv])


def test_the_help_names_what_the_host_gives(capsys):
    from charter.cli.tools import _help

    text = _help("audio", _upload_tool())
    assert " *-F file=PATH  a file" in text
    assert "  -F samples=PATH  a file, repeat it for each" in text
    assert "  -C customer_id=VALUE" in text


def test_an_output_that_cannot_hold_the_text_gets_it_escaped_or_replaced():
    """A Windows pipe or LANG=C: run for real, in a process whose stdout is ASCII."""
    import os
    import subprocess
    import sys

    env = {**os.environ, "PYTHONIOENCODING": "ascii"}
    listing = subprocess.run(
        [sys.executable, "-m", "charter.cli", "stripe"],
        capture_output=True, text=True, encoding="ascii", errors="strict", env=env, timeout=120,
    )  # fmt: skip
    assert listing.returncode == 0, listing.stderr
    assert listing.stdout.startswith("stripe: ")


def test_json_is_escaped_rather_than_changed_where_the_output_is_not_utf8(monkeypatch):
    from charter.cli.tools import _render

    class Ascii(io.StringIO):
        encoding = "ascii"

    monkeypatch.setattr("sys.stdout", Ascii())
    assert _render({"name": "Zoë 🇫🇷"}) == '{\n  "name": "Zo\\u00eb \\ud83c\\uddeb\\ud83c\\uddf7"\n}'
    monkeypatch.setattr("sys.stdout", type("Utf8", (io.StringIO,), {"encoding": "utf-8"})())
    assert "Zoë" in _render({"name": "Zoë"})
