"""ElevenLabs pack — drafted from ElevenLabs' OpenAPI document, then reviewed.

``scripts/openapi_to_pack.py`` wrote the draft and the review edited it, so these
tests pin both halves: that the transcription lands on the wire the way
ElevenLabs documents it, and that what the review changed — the credential taken
out of every schema, the multipart endpoints sent as forms, the rules the spec
states in prose, the cursors three list endpoints name their own way — reaches
the request and the input a model fills.

ElevenLabs is snake_case in the query and the body alike, reads its key from
``xi-api-key`` and refuses it as a bearer token, and answers a missing permission
with ``403 insufficient_permissions``.
"""

from __future__ import annotations

import json
import typing
from email import policy as email_policy
from email.parser import BytesParser
from typing import Any, Dict, List, Literal, Optional, Tuple, Union, get_args, get_origin

import annotated_types
import httpx
import pydantic
import pytest
import respx
from pydantic import BaseModel

from charter import CredentialError, Upload
from charter.packs import elevenlabs
from charter.types import Body, FromContext, Header, Path, Query, WireName
from charter.types.errors import ContextError, InsufficientScope, ToolValidationError

API = "https://api.elevenlabs.io/"


@pytest.fixture(autouse=True)
def _configured(monkeypatch):
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)
    elevenlabs.configure(api_key="secret-elevenlabs-test-key")


# -----------------------------------------------------
# The credential
# -----------------------------------------------------


@respx.mock
async def test_the_key_goes_out_bare_in_xi_api_key():
    """ElevenLabs answers `Authorization: Bearer` with `invalid_authorization_header`."""
    route = respx.get(f"{API}v1/user").mock(return_value=httpx.Response(200, json={}))
    await elevenlabs.user_get.ainvoke()
    headers = route.calls[0].request.headers
    assert headers["xi-api-key"] == "secret-elevenlabs-test-key"
    assert "authorization" not in headers


def test_no_tool_offers_the_model_a_credential():
    """The spec declares `xi-api-key` on every operation, as a parameter."""
    for tool in elevenlabs.TOOLS:
        fields = tool.llm_schema().model_fields
        assert "xi_api_key" not in fields, tool.name
    # Speech to text's single-use token is a browser client's credential.
    assert "token" not in elevenlabs.speech_to_text_convert.llm_schema().model_fields


async def test_an_unconfigured_pack_refuses_before_sending(monkeypatch):
    from charter.packs.elevenlabs import _credentials

    monkeypatch.setattr(_credentials, "_provider", None)
    with respx.mock(assert_all_called=False) as mock:
        route = mock.route(url__startswith=API)
        with pytest.raises(CredentialError, match="ELEVENLABS_API_KEY"):
            await elevenlabs.user_get.ainvoke()
        assert not route.called


async def test_each_user_s_call_carries_that_user_s_key():
    """One key per process would make every user act as whoever configured the pack."""
    from charter.auth import StaticTokenProvider, SubjectProvider, use_subject

    keys = {"ada": "key-for-ada", "grace": "key-for-grace"}
    elevenlabs.configure(
        credential_provider=SubjectProvider(lambda s: StaticTokenProvider(keys[s]))
    )
    with respx.mock:
        route = respx.get(f"{API}v1/user").mock(return_value=httpx.Response(200, json={}))
        for subject in ("ada", "grace", "ada"):
            with use_subject(subject):
                await elevenlabs.user_get.ainvoke()
        sent = [call.request.headers["xi-api-key"] for call in route.calls]
    assert sent == ["key-for-ada", "key-for-grace", "key-for-ada"]


@respx.mock
async def test_a_missing_permission_is_a_scope_refusal_not_a_bad_key():
    """ElevenLabs' errors page: `insufficient_permissions`, an `authorization_error`, 403."""
    respx.get(url__startswith=f"{API}v1/voices/").mock(
        return_value=httpx.Response(
            403,
            json={
                "detail": {
                    "type": "authorization_error",
                    "code": "insufficient_permissions",
                    "message": "You do not have the required permissions for this action.",
                    "request_id": "r-1",
                }
            },
        )
    )
    with pytest.raises(InsufficientScope):
        await elevenlabs.voices_get.ainvoke(voice_id="v-1")


# -----------------------------------------------------
# The wire
# -----------------------------------------------------


@respx.mock
async def test_the_query_parameter_names_are_the_ones_elevenlabs_documents():
    route = respx.get(url__startswith=f"{API}v1/convai/conversations").mock(
        return_value=httpx.Response(200, json={"conversations": [], "has_more": False})
    )
    await elevenlabs.conversations_list.ainvoke(
        agent_id="agent-1", page_size=5, call_start_after_unix=1700000000, text_only=True
    )
    assert dict(route.calls[0].request.url.params) == {
        "agent_id": "agent-1",
        "page_size": "5",
        "call_start_after_unix": "1700000000",
        "text_only": "true",
    }


@respx.mock
async def test_a_json_body_is_snake_case_with_its_nested_objects():
    route = respx.post(f"{API}v1/convai/batch-calling/submit").mock(
        return_value=httpx.Response(200, json={"id": "batch-1"})
    )
    await elevenlabs.batch_calls_create.ainvoke(
        call_name="Delivery notice",
        agent_id="agent-1",
        agent_phone_number_id="phnum-1",
        recipients=[{"phone_number": "+14155552671"}],
        scheduled_time_unix=1800000000,
    )
    assert json.loads(route.calls[0].request.content) == {
        "call_name": "Delivery notice",
        "agent_id": "agent-1",
        "agent_phone_number_id": "phnum-1",
        "recipients": [{"phone_number": "+14155552671"}],
        "scheduled_time_unix": 1800000000,
    }


def _parts(request: httpx.Request) -> List[Tuple[str, Optional[str], bytes]]:
    """A multipart body as (name, filename, content) per part, read by the stdlib."""
    head = f"Content-Type: {request.headers['content-type']}\r\n\r\n".encode()
    message = BytesParser(policy=email_policy.HTTP).parsebytes(head + request.content)
    return [
        (
            part.get_param("name", header="content-disposition"),
            part.get_filename(),
            part.get_payload(decode=True) or b"",
        )
        for part in message.iter_parts()
    ]


def _fields(request: httpx.Request) -> Dict[str, Any]:
    """The parts that are not files, as name -> text, or a list where a name repeats."""
    fields: Dict[str, Any] = {}
    for name, filename, content in _parts(request):
        if filename is not None:
            continue
        text = content.decode()
        if name in fields:
            held = fields[name]
            fields[name] = [*held, text] if isinstance(held, list) else [held, text]
        else:
            fields[name] = text
    return fields


@respx.mock
async def test_a_file_the_host_passes_is_a_file_part_beside_the_model_s_fields():
    """The model chose the model and the terms; the host supplied the recording."""
    route = respx.post(f"{API}v1/speech-to-text").mock(
        return_value=httpx.Response(200, json={"text": "Hello."})
    )
    recording = bytes(range(256)) * 4
    await elevenlabs.speech_to_text_convert.ainvoke(
        {
            "model_id": "scribe_v2",
            "keyterms": ["Charter", "ElevenLabs"],
            "diarize": True,
            "num_speakers": 2,
            "additional_formats": [{"format": "txt"}],
        },
        context={"file": Upload(recording, "call.mp3", "audio/mpeg")},
    )
    request = route.calls[0].request
    assert request.headers["content-type"].startswith("multipart/form-data")
    files = [(name, filename, content) for name, filename, content in _parts(request) if filename]
    assert files == [("file", "call.mp3", recording)]
    assert _fields(request) == {
        "model_id": "scribe_v2",
        "keyterms": ["Charter", "ElevenLabs"],
        "diarize": "true",
        "num_speakers": "2",
        # A structure is one JSON part: ElevenLabs ignores `additional_formats[0][format]`.
        "additional_formats": '[{"format":"txt"}]',
    }


@respx.mock
async def test_a_url_in_place_of_the_file_is_still_multipart():
    route = respx.post(f"{API}v1/speech-to-text").mock(return_value=httpx.Response(200, json={}))
    await elevenlabs.speech_to_text_convert.ainvoke(
        model_id="scribe_v2", cloud_storage_url="https://example.com/call.mp3"
    )
    request = route.calls[0].request
    assert request.headers["content-type"].startswith("multipart/form-data")
    assert _fields(request) == {
        "model_id": "scribe_v2",
        "cloud_storage_url": "https://example.com/call.mp3",
    }


@respx.mock
async def test_several_files_are_one_part_each_under_one_name():
    route = respx.post(f"{API}v1/voices/add").mock(
        return_value=httpx.Response(200, json={"voice_id": "v-1"})
    )
    await elevenlabs.ivc_create.ainvoke(
        {"name": "Ada"},
        context={
            "files": [
                Upload(b"RIFF-one", "one.wav", "audio/wav"),
                Upload(b"RIFF-two", "two.wav", "audio/wav"),
            ]
        },
    )
    parts = _parts(route.calls[0].request)
    assert [(n, f, c) for n, f, c in parts if f] == [
        ("files", "one.wav", b"RIFF-one"),
        ("files", "two.wav", b"RIFF-two"),
    ]


def test_every_file_is_the_host_s_and_never_the_model_s():
    """26 tools take a file; in each one it is withheld, for context, and named for it."""
    from charter.egress import egress_map
    from charter.naming import qualified_name

    multipart = [t for t in elevenlabs.TOOLS if t.body_format == "multipart"]
    assert len(multipart) == 26
    for tool in multipart:
        files = [
            name
            for name, field in tool.args_schema.model_fields.items()
            if "Upload" in str(field.annotation)
        ]
        assert files, f"{tool.name} is multipart and takes no file"
        offered = tool.llm_schema().model_fields
        withheld = egress_map([tool])[qualified_name(tool)]["withheld"]
        for name in files:
            assert name not in offered, f"{tool.name}.{name} is offered to the model"
            assert {"field": name, "reason": "context", "key": name} in withheld


async def test_a_required_file_the_host_forgot_is_refused_before_sending():
    with respx.mock(assert_all_called=False) as mock:
        route = mock.route(url__startswith=API)
        with pytest.raises(ContextError, match="'audio'"):
            await elevenlabs.audio_isolation_convert.ainvoke({})
        assert not route.called


@respx.mock
async def test_audio_comes_back_as_bytes_with_its_type():
    audio = b"ID3\x04\x00\x00\x00\x00\x00\x00\xff\xfb"
    route = respx.post(url__startswith=f"{API}v1/text-to-speech/voice-1").mock(
        return_value=httpx.Response(200, content=audio, headers={"content-type": "audio/mpeg"})
    )
    result = await elevenlabs.text_to_speech_convert.ainvoke(
        voice_id="voice-1", text="Hello.", model_id="eleven_v4"
    )
    assert json.loads(route.calls[0].request.content) == {
        "text": "Hello.",
        "model_id": "eleven_v4",
    }
    assert result["content_type"] == "audio/mpeg"
    assert result["size_bytes"] == len(audio)


@respx.mock
async def test_a_constant_the_api_requires_is_sent_and_never_asked_for():
    """`type` takes one value on a secret's create and one on its update."""
    assert "type" not in elevenlabs.secrets_create.llm_schema().model_fields
    created = respx.post(f"{API}v1/convai/secrets").mock(return_value=httpx.Response(200, json={}))
    await elevenlabs.secrets_create.ainvoke(name="crm", value="s3cret")
    assert json.loads(created.calls[0].request.content) == {
        "type": "new",
        "name": "crm",
        "value": "s3cret",
    }
    updated = respx.patch(f"{API}v1/convai/secrets/sec-1").mock(
        return_value=httpx.Response(200, json={})
    )
    await elevenlabs.secrets_update.ainvoke(secret_id="sec-1", value="n3w")
    assert json.loads(updated.calls[0].request.content) == {"type": "update", "value": "n3w"}


@respx.mock
async def test_a_rebase_sends_no_body_because_it_declares_none():
    route = respx.post(url__startswith=f"{API}v1/convai/agents/agent-1/branches/b-1/rebase").mock(
        return_value=httpx.Response(200, json={})
    )
    await elevenlabs.branches_rebase.ainvoke(agent_id="agent-1", branch_id="b-1")
    assert not route.calls[0].request.content
    assert list(elevenlabs.branches_rebase.llm_schema().model_fields) == [
        "agent_id",
        "branch_id",
        "source_branch_id",
    ]


# -----------------------------------------------------
# The no-argument call, for every tool
# -----------------------------------------------------


def _strip(annotation: Any) -> Any:
    while get_origin(annotation) is typing.Annotated:
        annotation = get_args(annotation)[0]
    return annotation


def _bound(metadata: Any, *kinds: type) -> Any:
    return next((m for m in metadata if isinstance(m, kinds)), None)


def _minimal(annotation: Any, name: str, metadata: Any = ()) -> Any:
    """A value the field accepts, with nothing in it that was not required."""
    annotation = _strip(annotation)
    origin = get_origin(annotation)
    if annotation is str or annotation is Any:
        least = _bound(metadata, annotated_types.MinLen)
        return f"{name}-1".ljust(least.min_length if least else 0, "x")
    if annotation is bool:
        return True
    if annotation in (int, float):
        floor = _bound(metadata, annotated_types.Ge, annotated_types.Gt)
        start = 0 if floor is None else getattr(floor, "ge", getattr(floor, "gt", 0))
        return annotation(start + 1) if annotation is int else start + 1.5
    if annotation is Upload:
        return Upload(f"{name} bytes".encode(), f"{name}.bin")
    if origin is Literal:
        return get_args(annotation)[0]
    if origin is list:
        least = _bound(metadata, annotated_types.MinLen)
        return [_minimal(get_args(annotation)[0], name)] * max(1, least.min_length if least else 1)
    if origin is dict:
        return {}
    if origin is Union:
        return _minimal(next(a for a in get_args(annotation) if a is not type(None)), name)
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return {
            key: _minimal(field.annotation, key, field.metadata)
            for key, field in annotation.model_fields.items()
            if field.is_required()
        }
    raise AssertionError(f"no minimal value for {annotation!r}")


def _wire_name(name: str, field: Any) -> str:
    marker = next((m for m in field.metadata if isinstance(m, WireName)), None)
    return marker.name if marker is not None else name


@pytest.mark.parametrize("tool", elevenlabs.TOOLS, ids=lambda t: t.name)
@respx.mock
async def test_the_no_argument_call_sends_nothing_it_was_not_asked_to(tool):
    """Everything a schema defaults into the request shows up here.

    ElevenLabs documents defaults on hundreds of fields — `output_format`,
    `page_size`, `enable_logging` — and the generator put none of them on a field:
    a default on the schema goes out on every call, which is a different request
    from the one the spec describes. They reach the model as a `Gloss` instead.
    """
    route = respx.route(method=tool.method, url__startswith=API).mock(
        return_value=httpx.Response(200, json={})
    )
    args, query, body, headers, context = {}, {}, {}, {}, {}
    for name, field in tool.args_schema.model_fields.items():
        if not field.is_required():
            continue
        wire = _wire_name(name, field)
        value = _minimal(field.annotation, name, field.metadata)
        markers = field.metadata
        # A file is the host's to pass, not an argument.
        if any(isinstance(m, FromContext) for m in markers):
            context[name] = value
        else:
            args[name] = value
        if any(isinstance(m, Path) for m in markers):
            continue
        if any(isinstance(m, Query) for m in markers):
            query[name] = value
        elif any(isinstance(m, Header) for m in markers):
            headers[name] = value
        else:
            body[wire] = value
    await tool.ainvoke(args, context=context)

    request = route.calls[0].request
    params = request.url.params
    assert {k: params.get_list(k) for k in params} == {
        k: [str(x).lower() if isinstance(x, bool) else str(x) for x in v]
        if isinstance(v, list)
        else [str(v).lower() if isinstance(v, bool) else str(v)]
        for k, v in query.items()
    }, f"{tool.name} sends {dict(params)}"
    # A lone Body() field unwraps: its value is the body. Counted over the schema,
    # never over what this call happened to fill in.
    declared = [
        (_wire_name(name, field), marker)
        for name, field in tool.args_schema.model_fields.items()
        for marker in field.metadata
        if isinstance(marker, Body)
    ]
    expected = {**(tool.static_body or {}), **body}
    if len(declared) == 1 and not declared[0][1].envelop and declared[0][0] in body:
        expected = {**(tool.static_body or {}), **body[declared[0][0]]}
    if not expected:
        assert not request.content, f"{tool.name} sends {request.content!r}"
    elif tool.body_format == "multipart":
        sent: Dict[str, Any] = {}
        for name, filename, content in _parts(request):
            sent.setdefault(name, []).append(
                Upload(content, filename) if filename else content.decode()
            )
        want: Dict[str, Any] = {}
        for name, value in expected.items():
            for item in value if isinstance(value, list) else [value]:
                if isinstance(item, Upload):
                    want.setdefault(name, []).append(Upload(item.content, item.filename))
                else:
                    want.setdefault(name, []).append(
                        str(item).lower() if isinstance(item, bool) else str(item)
                    )
        assert sent == want, f"{tool.name} sends {sent}"
    else:
        assert json.loads(request.content) == expected, f"{tool.name} sends {request.content!r}"


# -----------------------------------------------------
# Pages
# -----------------------------------------------------


def test_the_list_tools_page_on_has_more_not_on_the_cursor():
    pagination = elevenlabs.agents_list.pagination
    assert pagination is elevenlabs.ELEVENLABS_PAGINATION
    more = {"agents": [{}], "has_more": True, "next_cursor": "c2"}
    last = {"agents": [{}], "has_more": False, "next_cursor": "c3"}
    assert pagination.next_page_args(more, {}) == {"cursor": "c2"}
    assert pagination.next_page_args(last, {}) is None


@pytest.mark.parametrize(
    ("tool", "cursor_field", "cursor_param"),
    [
        (elevenlabs.voices_search, "next_page_token", "next_page_token"),
        (elevenlabs.history_list, "last_history_item_id", "start_after_history_item_id"),
        (elevenlabs.batch_calls_list, "next_doc", "last_doc"),
    ],
    ids=lambda v: getattr(v, "name", v),
)
def test_three_list_tools_name_their_cursor_their_own_way(tool, cursor_field, cursor_param):
    pagination = tool.pagination
    assert pagination is not None
    assert cursor_param in tool.args_schema.model_fields
    more = {cursor_field: "c2", "has_more": True}
    assert pagination.next_page_args(more, {}) == {cursor_param: "c2"}
    assert pagination.next_page_args({cursor_field: "c3", "has_more": False}, {}) is None


def test_only_reads_page():
    """Thirty-nine tools take `cursor`; three name it their own way."""
    paging = [t for t in elevenlabs.TOOLS if t.pagination]
    assert len(paging) == 42
    # Dependent agents are looked up by a list of documents in the body: a read
    # sent as a POST, and named as such in the conformance suite.
    posts = [t.name for t in paging if t.method != "GET"]
    assert posts == ["documents_get_bulk_agents"]


# -----------------------------------------------------
# What the review added, checked on the model's input
# -----------------------------------------------------


def test_a_tool_parameter_takes_its_value_from_one_place():
    """ElevenLabs: description, dynamic_variable, constant_value... "mutually exclusive".

    The rule sits on nested models, so it must survive into the nested LLM view.
    """
    llm = elevenlabs.tools_create.llm_schema()
    webhook = {
        "type": "webhook",
        "name": "lookup",
        "description": "Look up an order.",
        "api_schema": {
            "url": "https://example.com/orders",
            "query_params_schema": {
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The order to look up.",
                        "dynamic_variable": "order_id",
                    }
                }
            },
        },
    }
    with pytest.raises(pydantic.ValidationError, match="mutually exclusive"):
        llm(tool_config=webhook)
    del webhook["api_schema"]["query_params_schema"]["properties"]["order_id"]["description"]
    llm(tool_config=webhook)


def test_a_constant_of_false_is_still_a_constant():
    from charter.packs.elevenlabs.types import LiteralJsonSchemaProperty

    with pytest.raises(pydantic.ValidationError, match="mutually exclusive"):
        LiteralJsonSchemaProperty(type="boolean", description="Flag.", constant_value=False)
    LiteralJsonSchemaProperty(type="boolean", constant_value=False, is_omitted=False)


async def test_speaker_roles_need_diarization_and_one_channel():
    """Checked on the call: a tool with a host-fed file runs its rules on the whole call,
    the host's values merged in, before anything is sent."""
    tool = elevenlabs.speech_to_text_convert
    base = {"model_id": "scribe_v2", "cloud_storage_url": "https://example.com/a.mp3"}
    with respx.mock(assert_all_called=False) as mock:
        route = mock.post(f"{API}v1/speech-to-text").mock(return_value=httpx.Response(200, json={}))
        with pytest.raises(ToolValidationError, match="requires diarize"):
            await tool.ainvoke({**base, "detect_speaker_roles": True})
        with pytest.raises(ToolValidationError, match="use_multi_channel"):
            await tool.ainvoke(
                {**base, "detect_speaker_roles": True, "diarize": True, "use_multi_channel": True}
            )
        assert not route.called
        await tool.ainvoke({**base, "detect_speaker_roles": True, "diarize": True})
        assert route.called


def test_hold_audio_is_the_server_s_to_set():
    """ "Read-only: set it by uploading a file through the agent hold-audio endpoint.\""""
    from charter.packs.elevenlabs.types import AgentQueueingConfig

    assert "hold_audio" in AgentQueueingConfig.model_fields
    schema = json.dumps(elevenlabs.agents_create.to_json_schema())
    assert "Custom hold audio played to queued callers" not in schema


def test_deprecated_fields_are_withheld_from_the_model():
    assert (
        "optimize_streaming_latency" in elevenlabs.text_to_speech_convert.args_schema.model_fields
    )
    assert (
        "optimize_streaming_latency"
        not in elevenlabs.text_to_speech_convert.llm_schema().model_fields
    )
    assert "with_settings" not in elevenlabs.voices_get.llm_schema().model_fields


def test_a_whatsapp_recipient_is_told_the_number_format():
    schema = json.dumps(elevenlabs.whatsapp_outbound_message.to_json_schema())
    assert "Digits only" in schema and "14155552671" in schema


def test_a_template_run_takes_a_value_or_a_list_of_values():
    llm = elevenlabs.runs_create.llm_schema()
    llm(
        template_id="tpl-1",
        inputs={
            "script": "Hello.",
            "takes": 3,
            "clips": ["a", {"type": "asset", "asset_id": "a-1"}],
        },
    )


def test_the_streamed_twins_and_the_deprecated_operations_are_not_offered():
    names = {t.name for t in elevenlabs.TOOLS}
    for here in ("ivc_create", "speech_to_speech_convert", "forced_alignment_create"):
        assert here in names
    for gone in (
        "speech_to_speech_stream",
        "audio_isolation_stream",
        "text_to_speech_stream",
        "music_stream",
        # Deprecated, each with a replacement that is offered.
        "dubbing_create",
        "voices_get_all",
        "agents_simulate_conversation",
        "usage_get",
    ):
        assert gone not in names
    for replacement in ("dubbing_project_create", "voices_search", "tests_create"):
        assert replacement in names
    assert len(elevenlabs.TOOLS) == 373


def test_the_numbered_operation_ids_are_named_for_what_they_act_on():
    names = {t.name for t in elevenlabs.TOOLS}
    # Dubbing projects and Studio projects are different things.
    assert not [n for n in names if n.startswith("project_") and "snapshots" not in n]
    assert not [n for n in names if n[-1].isdigit() and n.rsplit("_", 1)[-1].isdigit()]
    assert (
        elevenlabs.pvc_samples_audio_get.url_template
        == "v1/voices/pvc/{voice_id}/samples/{sample_id}/audio"
    )
    assert elevenlabs.flows_text_to_speech_create.url_template == "v1/flows/text-to-speech"


# -----------------------------------------------------
# The enums, against ElevenLabs' values rather than their own
# -----------------------------------------------------


def test_the_closed_sets_hold_every_value_elevenlabs_lists():
    source = elevenlabs.conversations_list.args_schema.model_fields[
        "conversation_initiation_source"
    ].annotation
    values = set(get_args(next(a for a in get_args(source) if a is not type(None))))
    # 31 on 2026-12-01, 27 on 2026-11-02: ElevenLabs adds integrations, and a
    # redraft that moves this number is that, to be read and re-pinned.
    assert len(values) == 31
    assert {"widget", "sip_trunk", "twilio", "whatsapp", "python_sdk", "unknown"} <= values

    permissions = elevenlabs.api_keys_create.args_schema.model_fields["permissions"].annotation
    named = {
        v
        for member in get_args(permissions)
        for inner in get_args(member) or (member,)
        for v in get_args(inner)
    }
    assert {"text_to_speech", "speech_to_text", "voices_read", "voices_write"} <= named
