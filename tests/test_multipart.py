"""Multipart bodies, files, and how a list is spelled in name=value pairs.

A model cannot hold a file, so an ``Upload`` is always the host's, passed per call
through ``context=`` and absent from the schema the model fills in. A multipart
body sends every field as a part, which keeps it multipart on a call with no
file. ``array_format`` is one fact per API, read by the query, a form body and a
multipart body alike.

Each multipart assertion parses the bytes with the standard library rather than
searching them, because the question is what a server reads back.
"""

from __future__ import annotations

import logging
from email import policy
from email.parser import BytesParser
from typing import Annotated, Any, Dict, List, Optional, Tuple

import httpx
import pytest
import respx
from pydantic import BaseModel

from charter import Body, Format, FromContext, Query, Tool, Upload
from charter.egress import egress_map
from charter.types.errors import ContextError, DeclarationError, ToolValidationError

BASE = "https://api.example.com/"
RECORDING = bytes(range(256)) * 4  # every byte value: nulls, CRLFs, invalid UTF-8


def _tool(args_schema: type, body_format: str = "multipart", **kw: Any) -> Tool:
    return Tool(
        name="t",
        method=kw.pop("method", "POST"),
        url_template="v1/x",
        args_schema=args_schema,
        base_url=BASE,
        api_key_headers={"xi-api-key": "k"},
        body_format=body_format,
        body_case="snake",
        **kw,
    )


def _parts(request: httpx.Request) -> List[Tuple[str, Optional[str], Optional[str], bytes]]:
    """(name, filename, content type, content) per part, as a server reads them."""
    head = f"Content-Type: {request.headers['content-type']}\r\n\r\n".encode()
    message = BytesParser(policy=policy.HTTP).parsebytes(head + request.content)
    return [
        (
            part.get_param("name", header="content-disposition"),
            part.get_filename(),
            part["content-type"],
            part.get_payload(decode=True) or b"",
        )
        for part in message.iter_parts()
    ]


def _fields(request: httpx.Request) -> List[Tuple[str, str]]:
    return [(n, c.decode()) for n, f, _, c in _parts(request) if f is None]


class Transcribe(BaseModel):
    model_id: Annotated[str, Body()]
    keyterms: Annotated[Optional[List[str]], Body()] = None
    diarize: Annotated[Optional[bool], Body()] = None
    num_speakers: Annotated[Optional[int], Body()] = None
    formats: Annotated[Optional[List[Dict[str, str]]], Body()] = None
    metadata: Annotated[Optional[Dict[str, str]], Body()] = None
    file: Annotated[Optional[Upload], Body(), FromContext()] = None


class Clone(BaseModel):
    files: Annotated[List[Upload], Body(), FromContext()]


@pytest.fixture
def route():
    with respx.mock:
        yield respx.post(f"{BASE}v1/x").mock(return_value=httpx.Response(200, json={}))


# -----------------------------------------------------
# The body
# -----------------------------------------------------


async def test_a_file_is_a_part_with_its_name_type_and_exact_bytes(route):
    await _tool(Transcribe).ainvoke(
        {"model_id": "m"}, context={"file": Upload(RECORDING, "call.mp3", "audio/mpeg")}
    )
    request = route.calls[0].request
    assert request.headers["content-type"].startswith("multipart/form-data; boundary=")
    assert _parts(request) == [
        ("model_id", None, None, b"m"),
        ("file", "call.mp3", "audio/mpeg", RECORDING),
    ]


async def test_scalars_repeat_and_structures_are_one_json_part(route):
    """OpenAPI's default for an object in a multipart body, and what FastAPI reads."""
    await _tool(Transcribe).ainvoke(
        model_id="m",
        keyterms=["a", "b"],
        diarize=False,
        num_speakers=2,
        formats=[{"format": "txt"}],
        metadata={"job": "j-1"},
    )
    assert _fields(route.calls[0].request) == [
        ("model_id", "m"),
        ("keyterms", "a"),
        ("keyterms", "b"),
        ("diarize", "false"),
        ("num_speakers", "2"),
        ("formats", '[{"format":"txt"}]'),
        ("metadata", '{"job":"j-1"}'),
    ]


async def test_bracket_flattens_a_multipart_structure_the_rack_way(route):
    await _tool(Transcribe, array_format="bracket").ainvoke(
        model_id="m", keyterms=["a"], metadata={"job": "j-1"}
    )
    assert _fields(route.calls[0].request) == [
        ("model_id", "m"),
        ("keyterms[0]", "a"),
        ("metadata[job]", "j-1"),
    ]


async def test_a_call_with_no_file_is_still_multipart(route):
    """httpx urlencodes when it has no file; a multipart-only server would refuse that."""
    await _tool(Transcribe).ainvoke(model_id="m")
    request = route.calls[0].request
    assert request.headers["content-type"].startswith("multipart/form-data")
    assert _fields(request) == [("model_id", "m")]


async def test_a_list_of_files_is_one_part_each_and_keeps_its_name(route):
    """A lone list body field unwraps into a bare list; a list of files must not."""
    await _tool(Clone).ainvoke(
        {}, context={"files": [Upload(b"one", "a.wav", "audio/wav"), Upload(b"two", "b.wav")]}
    )
    assert _parts(route.calls[0].request) == [
        ("files", "a.wav", "audio/wav", b"one"),
        ("files", "b.wav", "application/octet-stream", b"two"),
    ]


async def test_binary_bytes_survive_a_format_transform_beside_them(route):
    """The transform pass dumped the input as JSON, and JSON decodes bytes as UTF-8.

    Found by sending a real recording: every test before it used ASCII bytes.
    """

    class WithFormat(BaseModel):
        note: Annotated[str, Body(), Format("base64")]
        file: Annotated[Upload, Body(), FromContext()]

    await _tool(WithFormat).ainvoke(
        {"note": "hi"}, context={"file": Upload(RECORDING, "call.mp3", "audio/mpeg")}
    )
    assert _parts(route.calls[0].request) == [
        ("note", None, None, b"aGk="),
        ("file", "call.mp3", "audio/mpeg", RECORDING),
    ]


async def test_a_debug_log_names_the_file_and_never_holds_its_bytes(route, caplog):
    with caplog.at_level(logging.DEBUG, logger="charter"):
        await _tool(Transcribe).ainvoke(
            {"model_id": "m"}, context={"file": Upload(RECORDING, "call.mp3", "audio/mpeg")}
        )
    logged = " ".join(
        str(getattr(r, "charter_input", "")) + str(getattr(r, "charter_request", ""))
        for r in caplog.records
    )
    assert "Upload('call.mp3', 'audio/mpeg', 1024 bytes)" in logged
    assert "\\x00" not in logged and "\x00" not in logged


# -----------------------------------------------------
# What the model sees, and what the host is told
# -----------------------------------------------------


def test_a_file_is_never_in_the_schema_the_model_fills_in():
    tool = _tool(Transcribe)
    assert "file" not in tool.llm_schema().model_fields
    assert "file" not in str(tool.to_json_schema())
    assert {"field": "file", "reason": "context", "key": "file"} in egress_map([tool])["t"][
        "withheld"
    ]


async def test_a_model_cannot_pass_a_file_as_an_argument():
    with pytest.raises(ToolValidationError):
        await _tool(Transcribe).ainvoke(model_id="m", file={"content": "aGk=", "filename": "x.mp3"})


async def test_a_required_file_the_host_forgot_is_refused_before_sending():
    with respx.mock(assert_all_called=False) as mock:
        sent = mock.route(url__startswith=BASE)
        with pytest.raises(ContextError, match="'files'"):
            await _tool(Clone).ainvoke({})
        assert not sent.called


@pytest.mark.parametrize("value", [b"raw bytes", "/tmp/call.mp3"])
async def test_a_file_that_is_not_an_upload_is_refused_naming_upload(value):
    with pytest.raises(ContextError, match="Upload"):
        await _tool(Transcribe).ainvoke({"model_id": "m"}, context={"file": value})


def test_a_file_the_model_would_fill_in_is_refused_when_declared():
    class Offered(BaseModel):
        file: Annotated[Upload, Body()]

    with pytest.raises(DeclarationError, match="FromContext"):
        _tool(Offered)


def test_a_file_outside_a_multipart_body_is_refused_when_declared():
    with pytest.raises(DeclarationError, match='body_format="multipart"'):
        _tool(Transcribe, body_format="json")


async def test_a_file_nested_in_a_structure_is_refused(route):
    class Holder(BaseModel):
        upload: Upload

    class Nested(BaseModel):
        holder: Annotated[Dict[str, Upload], Body(), FromContext()]
        name: Annotated[str, Body()]

    with pytest.raises(DeclarationError, match="inside a structure"):
        await _tool(Nested).ainvoke({"name": "n"}, context={"holder": {"a": Upload(b"x", "x")}})


def test_an_upload_prints_its_size_not_its_bytes():
    assert repr(Upload(RECORDING, "call.mp3", "audio/mpeg")) == (
        "Upload('call.mp3', 'audio/mpeg', 1024 bytes)"
    )


# -----------------------------------------------------
# array_format, in the query and a form body
# -----------------------------------------------------


class Ids(BaseModel):
    ids: Annotated[List[str], Body()]
    tag: Annotated[Optional[str], Body()] = None


async def test_a_form_body_repeats_a_list_by_default(route):
    await _tool(Ids, body_format="form").ainvoke(ids=["a", "b"], tag="t")
    assert route.calls[0].request.content == b"ids=a&ids=b&tag=t"


async def test_a_form_body_brackets_a_list_under_bracket(route):
    await _tool(Ids, body_format="form", array_format="bracket").ainvoke(ids=["a", "b"])
    assert route.calls[0].request.content == b"ids%5B0%5D=a&ids%5B1%5D=b"


async def test_a_list_of_objects_keeps_its_index_under_repeat(route):
    """A repeated key cannot say which fields belong to the same element."""

    class Items(BaseModel):
        items: Annotated[List[Dict[str, str]], Body(envelop=True)]

    await _tool(Items, body_format="form").ainvoke(items=[{"p": "1"}, {"p": "2"}])
    assert route.calls[0].request.content == b"items%5B0%5D%5Bp%5D=1&items%5B1%5D%5Bp%5D=2"


@pytest.mark.parametrize(
    ("array_format", "query"), [("repeat", "ids=a&ids=b"), ("bracket", "ids%5B0%5D=a&ids%5B1%5D=b")]
)
async def test_the_query_follows_the_same_setting(array_format, query):
    class QueryIds(BaseModel):
        ids: Annotated[List[str], Query()]

    with respx.mock:
        route = respx.get(url__startswith=f"{BASE}v1/x").mock(
            return_value=httpx.Response(200, json={})
        )
        await _tool(QueryIds, body_format="json", method="GET", array_format=array_format).ainvoke(
            ids=["a", "b"]
        )
    assert route.calls[0].request.url.query.decode() == query
