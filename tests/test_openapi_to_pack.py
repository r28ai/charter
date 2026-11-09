"""``scripts/openapi_to_pack.py`` — a pack transcribed from a spec, checked on the wire.

The Luma pack is one output of the generator; these tests are about the
generator, on small specs written to exercise one construct each, in the two
OpenAPI dialects it reads natively and the Swagger 2.0 one it converts. Each
generated pack is imported and called against ``respx``, because the claim is
not that the script writes Python but that the Python it writes sends what the
spec describes.

The generated packs are written to a temporary directory added to
``charter.packs.__path__``, so they import under their real module names (the
generated code imports itself absolutely) without touching the source tree.
"""

from __future__ import annotations

import base64
import copy
import importlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any, Dict, get_args

import httpx
import pydantic
import pytest
import respx

import charter.packs

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "openapi_to_pack.py"


def _load_script():
    spec = importlib.util.spec_from_file_location("openapi_to_pack", _SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["openapi_to_pack"] = module
    spec.loader.exec_module(module)
    return module


generator = _load_script()


@pytest.fixture
def packs_dir(tmp_path, monkeypatch):
    """A directory ``charter.packs`` also imports from, for the test's packs only."""
    root = tmp_path / "packs"
    root.mkdir()
    monkeypatch.setattr(charter.packs, "__path__", [*charter.packs.__path__, str(root)])
    yield root
    for name in [m for m in sys.modules if m.startswith("charter.packs.gen")]:
        del sys.modules[name]


def _generate(packs_dir: Path, pack: str, spec: Dict[str, Any], *extra: str) -> Any:
    source = packs_dir.parent / f"{pack}.json"
    source.write_text(json.dumps(spec))
    code = generator.main([str(source), "--pack", pack, "--out", str(packs_dir / pack), *extra])
    assert code == 0
    importlib.invalidate_caches()
    return importlib.import_module(f"charter.packs.{pack}")


# -----------------------------------------------------
# OpenAPI 3.0: camelCase, path and header parameters, recursion, OAuth
# -----------------------------------------------------

WIDGETS: Dict[str, Any] = {
    "openapi": "3.0.3",
    "info": {"title": "Widgets", "version": "1"},
    "servers": [{"url": "https://api.widgets.test/v2"}],
    "components": {
        "securitySchemes": {
            "oauth": {
                "type": "oauth2",
                "flows": {
                    "authorizationCode": {
                        "authorizationUrl": "https://widgets.test/authorize",
                        "tokenUrl": "https://widgets.test/token",
                        "scopes": {"widgets.read": "", "widgets.write": ""},
                    }
                },
            }
        },
        "schemas": {
            "Widget": {
                "type": "object",
                "description": "A widget.",
                "required": ["displayName"],
                "properties": {
                    "displayName": {"type": "string", "maxLength": 40, "description": "Shown."},
                    "htmlURL": {"type": "string", "description": "Where it lives."},
                    "from": {"type": "string", "description": "Origin."},
                    "kind": {
                        "type": "string",
                        "nullable": True,
                        "enum": ["round", "square", "oval", None],
                        "description": "Shape.",
                    },
                    "parent": {"$ref": "#/components/schemas/Widget"},
                    "id": {"type": "string", "readOnly": True, "description": "Server-set."},
                    "legacy": {"type": "boolean", "deprecated": True, "description": "Old."},
                    "payload": {"type": "string", "format": "byte", "description": "Bytes."},
                    "count": {
                        "type": "integer",
                        "minimum": 0,
                        "maximum": 10,
                        "default": 1,
                        "description": "How many.",
                    },
                },
            },
            "Shape": {
                "oneOf": [
                    {"$ref": "#/components/schemas/Circle"},
                    {"$ref": "#/components/schemas/Square"},
                ],
                "discriminator": {"propertyName": "shapeType"},
            },
            "Circle": {
                "type": "object",
                "required": ["shapeType", "radius"],
                "properties": {
                    "shapeType": {"type": "string", "enum": ["circle"]},
                    "radius": {"type": "number", "description": "Radius."},
                },
            },
            "Square": {
                "allOf": [
                    {"$ref": "#/components/schemas/Labelled"},
                    {
                        "type": "object",
                        "required": ["shapeType"],
                        "properties": {
                            "shapeType": {"type": "string", "enum": ["square"]},
                            "side": {"type": "number", "description": "Side."},
                        },
                    },
                ]
            },
            "Labelled": {
                "type": "object",
                "properties": {"label": {"type": "string", "description": "Label."}},
            },
        },
    },
    "paths": {
        "/widgets/{widgetId}": {
            "parameters": [
                {
                    "name": "widgetId",
                    "in": "path",
                    "required": True,
                    "schema": {"type": "string"},
                    "description": "The widget.",
                }
            ],
            "get": {
                "operationId": "getWidget",
                "summary": "Get a widget",
                "description": "Fetch one widget.",
                "security": [{"oauth": ["widgets.read"]}, {"oauth": ["widgets.write"]}],
                "parameters": [
                    {
                        "name": "X-Trace",
                        "in": "header",
                        "schema": {"type": "string"},
                        "description": "Trace id.",
                    },
                    {
                        "name": "pageSize",
                        "in": "query",
                        "schema": {"type": "integer"},
                        "description": "Page size.",
                    },
                ],
            },
            "patch": {
                "operationId": "updateWidget",
                "summary": "Update a widget",
                "description": "Change it.",
                "security": [{"oauth": ["widgets.write"]}],
                "requestBody": {
                    "content": {
                        "application/json": {"schema": {"$ref": "#/components/schemas/Widget"}}
                    }
                },
            },
        },
        "/shapes": {
            "post": {
                "operationId": "createShape",
                "summary": "Create a shape",
                "description": "Make one.",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {"schema": {"$ref": "#/components/schemas/Shape"}}
                    },
                },
            }
        },
        "/tokens": {
            "post": {
                "operationId": "createToken",
                "summary": "Create a token",
                "description": "Form-encoded.",
                "requestBody": {
                    "content": {
                        "application/x-www-form-urlencoded": {
                            "schema": {
                                "type": "object",
                                "required": ["grantType", "scope"],
                                "properties": {
                                    "grantType": {"type": "string", "description": "Grant."},
                                    "scope": {"type": "string", "description": "Scope."},
                                },
                            }
                        }
                    }
                },
            }
        },
    },
}


@pytest.fixture
def widgets(packs_dir):
    pack = _generate(packs_dir, "genwidgets", WIDGETS)
    pack.configure(api_key="token-1")
    return pack


def test_operations_become_tools_named_after_their_operation_ids(widgets):
    assert [t.name for t in widgets.TOOLS] == [
        "get_widget",
        "update_widget",
        "create_shape",
        "create_token",
    ]
    assert widgets.get_widget.url_template == "widgets/{widget_id}"
    assert widgets.BASE_URL == "https://api.widgets.test/v2/"
    assert widgets.get_widget.body_case == "camel"


@respx.mock
async def test_a_path_a_header_and_a_query_parameter_land_where_the_spec_puts_them(widgets):
    route = respx.get(url__startswith="https://api.widgets.test/v2/widgets/w-1").mock(
        return_value=httpx.Response(200, json={})
    )
    await widgets.get_widget.ainvoke(widget_id="w-1", x_trace="t-9", page_size=5)
    request = route.calls[0].request
    assert request.url.path == "/v2/widgets/w-1"
    assert dict(request.url.params) == {"pageSize": "5"}
    assert request.headers["x-trace"] == "t-9"
    assert request.headers["authorization"] == "Bearer token-1"


@respx.mock
async def test_a_name_no_convention_reaches_keeps_its_spelling_on_the_wire(widgets):
    """`htmlURL` is not what camelCase makes of `html_url`, and `from` is a keyword."""
    route = respx.patch("https://api.widgets.test/v2/widgets/w-1").mock(
        return_value=httpx.Response(200, json={})
    )
    await widgets.update_widget.ainvoke(
        widget_id="w-1",
        display_name="Gear",
        html_url="https://widgets.test/w-1",
        from_="factory",
        payload="hello",
    )
    assert json.loads(route.calls[0].request.content) == {
        "displayName": "Gear",
        "htmlURL": "https://widgets.test/w-1",
        "from": "factory",
        "payload": base64.b64encode(b"hello").decode(),
    }


def test_a_patch_body_mandates_nothing_whatever_the_resource_requires(widgets):
    required = [
        name
        for name, field in widgets.update_widget.llm_schema().model_fields.items()
        if field.is_required()
    ]
    assert required == ["widget_id"]


def test_server_set_and_deprecated_fields_never_reach_the_model(widgets):
    fields = widgets.update_widget.llm_schema().model_fields
    assert "id" not in fields
    assert "legacy" not in fields
    assert "display_name" in fields


def test_a_default_is_told_to_the_model_and_never_sent(widgets):
    schema = json.dumps(widgets.update_widget.to_json_schema())
    assert "Defaults to `1` when omitted." in schema
    assert widgets.update_widget.args_schema.model_fields["count"].default is None


def test_constraints_and_every_enum_member_are_carried(widgets):
    from charter.packs.genwidgets.types import Kind

    assert set(get_args(Kind)) == {"round", "square", "oval"}
    llm = widgets.update_widget.llm_schema()
    with pytest.raises(pydantic.ValidationError):
        llm(widget_id="w-1", count=11)
    with pytest.raises(pydantic.ValidationError):
        llm(widget_id="w-1", display_name="x" * 41)


def test_a_recursive_model_resolves(widgets):
    llm = widgets.update_widget.llm_schema()
    llm(widget_id="w-1", parent={"displayName": "outer", "parent": {"displayName": "inner"}})


@respx.mock
async def test_a_tagged_union_body_sends_the_member_its_tag_names(widgets):
    """`Square` is an `allOf` of a base and its own fields; both reach the wire."""
    route = respx.post("https://api.widgets.test/v2/shapes").mock(
        return_value=httpx.Response(200, json={})
    )
    await widgets.create_shape.ainvoke(body={"shapeType": "square", "side": 2, "label": "a"})
    assert json.loads(route.calls[0].request.content) == {
        "shapeType": "square",
        "side": 2,
        "label": "a",
    }
    with pytest.raises(pydantic.ValidationError):
        widgets.create_shape.llm_schema()(body={"shapeType": "circle", "side": 2})


@respx.mock
async def test_a_form_body_is_form_encoded(widgets):
    route = respx.post("https://api.widgets.test/v2/tokens").mock(
        return_value=httpx.Response(200, json={})
    )
    await widgets.create_token.ainvoke(grant_type="client_credentials", scope="widgets.read")
    request = route.calls[0].request
    assert request.headers["content-type"].startswith("application/x-www-form-urlencoded")
    assert request.content == b"grantType=client_credentials&scope=widgets.read"


def test_oauth_scopes_come_from_each_operation(widgets):
    """Two security requirements of one scope each are alternatives: `AnyOf`."""
    from charter.auth import scopes_for

    source = Path(widgets.__file__).read_text()
    assert 'scopes_override=[AnyOf("widgets.read", "widgets.write")]' in source
    assert 'scopes_override=["widgets.write"]' in source
    assert set(scopes_for([widgets.update_widget])) == {"widgets.write"}


# -----------------------------------------------------
# Swagger 2.0, converted first
# -----------------------------------------------------

PETS: Dict[str, Any] = {
    "swagger": "2.0",
    "info": {"title": "Pets", "version": "1"},
    "host": "pets.test",
    "basePath": "/api",
    "schemes": ["https"],
    "securityDefinitions": {"key": {"type": "apiKey", "in": "header", "name": "X-Api-Key"}},
    "definitions": {
        "Pet": {
            "type": "object",
            "required": ["name"],
            "properties": {
                "name": {"type": "string", "description": "Name."},
                "tag": {"type": "string", "x-nullable": True, "description": "Tag."},
            },
        }
    },
    "paths": {
        "/pets": {
            "get": {
                "operationId": "listPets",
                "summary": "List pets",
                "parameters": [
                    {
                        "name": "limit",
                        "in": "query",
                        "type": "integer",
                        "maximum": 100,
                        "description": "At most this many.",
                    }
                ],
            },
            "post": {
                "operationId": "addPet",
                "summary": "Add a pet",
                "parameters": [
                    {
                        "name": "body",
                        "in": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/Pet"},
                    }
                ],
            },
        }
    },
}


@respx.mock
async def test_swagger_2_reads_like_openapi_3(packs_dir):
    pets = _generate(packs_dir, "genpets", PETS)
    pets.configure(api_key="k-1")
    assert pets.BASE_URL == "https://pets.test/api/"

    listed = respx.get(url__startswith="https://pets.test/api/pets").mock(
        return_value=httpx.Response(200, json=[])
    )
    await pets.list_pets.ainvoke(limit=3)
    assert dict(listed.calls[0].request.url.params) == {"limit": "3"}
    assert listed.calls[0].request.headers["x-api-key"] == "k-1"
    with pytest.raises(pydantic.ValidationError):
        pets.list_pets.llm_schema()(limit=101)

    added = respx.post("https://pets.test/api/pets").mock(return_value=httpx.Response(200, json={}))
    await pets.add_pet.ainvoke(name="Rex")
    assert json.loads(added.calls[0].request.content) == {"name": "Rex"}


# -----------------------------------------------------
# OpenAPI 3.1, and drafting next to a pack that exists
# -----------------------------------------------------

NOTES: Dict[str, Any] = {
    "openapi": "3.1.0",
    "info": {"title": "Notes", "version": "1"},
    "servers": [{"url": "https://notes.test"}],
    "components": {
        "securitySchemes": {"key": {"type": "apiKey", "in": "header", "name": "x-notes-key"}}
    },
    "paths": {
        "/v1/notes/create": {
            "post": {
                "summary": "Create Note",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "required": ["title"],
                                "properties": {
                                    "title": {"type": "string"},
                                    "body": {"type": ["string", "null"], "description": "Text."},
                                    "pinned": {"type": "boolean", "description": "Pin it."},
                                    "archived": {
                                        "type": "boolean",
                                        "default": False,
                                        "description": "Archive it.",
                                    },
                                },
                            }
                        }
                    },
                },
            }
        },
        "/v1/notes/tags/add": {
            "post": {
                "summary": "Add Tags",
                "description": "Tag notes.",
                "requestBody": {
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "required": ["tags"],
                                "properties": {
                                    "tags": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                        "description": "Tags.",
                                    }
                                },
                            }
                        }
                    }
                },
            }
        },
    },
}


@respx.mock
async def test_openapi_3_1_type_arrays_and_a_lone_array_keeps_its_key(packs_dir):
    notes = _generate(packs_dir, "gennotes", NOTES)
    notes.configure(api_key="n-1")

    fields = notes.notes_create.args_schema.model_fields
    assert not fields["body"].is_required()
    assert "Defaults to `false` when omitted." in json.dumps(notes.notes_create.to_json_schema())

    # One property that is an array would unwrap to a bare array; it must not.
    route = respx.post("https://notes.test/v1/notes/tags/add").mock(
        return_value=httpx.Response(200, json={})
    )
    await notes.notes_tags_add.ainvoke(tags=["a", "b"])
    assert json.loads(route.calls[0].request.content) == {"tags": ["a", "b"]}
    assert route.calls[0].request.headers["x-notes-key"] == "n-1"


@respx.mock
async def test_a_key_declared_as_a_header_parameter_is_the_credential_not_an_argument(packs_dir):
    """ElevenLabs' spec has no security scheme: `xi-api-key` is a parameter of each call."""
    spec = copy.deepcopy(NOTES)
    del spec["components"]
    key = {"name": "xi-api-key", "in": "header", "required": False, "schema": {"type": "string"}}
    for item in spec["paths"].values():
        item["post"]["parameters"] = [key]
    notes = _generate(packs_dir, "genkeyed", spec, "--token-header", "xi-api-key")
    notes.configure(api_key="xi-1")

    for tool in notes.TOOLS:
        assert "xi_api_key" not in tool.args_schema.model_fields
        assert "xi-api-key" not in json.dumps(tool.to_json_schema()).lower()
    route = respx.post("https://notes.test/v1/notes/tags/add").mock(
        return_value=httpx.Response(200, json={})
    )
    await notes.notes_tags_add.ainvoke(tags=["a"])
    assert route.calls[0].request.headers["xi-api-key"] == "xi-1"
    assert "authorization" not in route.calls[0].request.headers


# The two recursive shapes in ElevenLabs' spec, cut down. A property schema whose
# `items` is a named union that names the property schema itself, and a run input
# that may be a list of run inputs: two aliases naming each other, no class between.
SCHEMAS: Dict[str, Any] = {
    "openapi": "3.1.0",
    "info": {"title": "Schemas", "version": "1"},
    "servers": [{"url": "https://schemas.test"}],
    "components": {
        "schemas": {
            "Literal": {
                "type": "object",
                "properties": {"type": {"type": "string", "enum": ["string", "number"]}},
            },
            "Array": {
                "type": "object",
                "properties": {
                    "items": {
                        "$ref": "#/components/schemas/ArrayItems",
                        "description": "Schema for array elements.",
                    }
                },
            },
            "ArrayItems": {
                "anyOf": [
                    {"$ref": "#/components/schemas/Literal"},
                    {"$ref": "#/components/schemas/Object"},
                    {"$ref": "#/components/schemas/Array"},
                ]
            },
            "Object": {
                "type": "object",
                "properties": {
                    "properties": {
                        "type": "object",
                        "additionalProperties": {
                            "anyOf": [
                                {"$ref": "#/components/schemas/Literal"},
                                {"$ref": "#/components/schemas/Object"},
                                {"$ref": "#/components/schemas/Array"},
                            ]
                        },
                        "description": "Properties.",
                    }
                },
            },
            "RunInput": {
                "oneOf": [
                    {"type": "string"},
                    {"type": "integer"},
                    {"$ref": "#/components/schemas/RunInputList"},
                ],
                "description": "One value bound to an input port.",
            },
            "RunInputList": {"type": "array", "items": {"$ref": "#/components/schemas/RunInput"}},
        }
    },
    "paths": {
        "/v1/tools": {
            "post": {
                "operationId": "tools_create",
                "summary": "Create Tool",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {"schema": {"$ref": "#/components/schemas/Object"}},
                            }
                        }
                    },
                },
            }
        },
        "/v1/runs": {
            "post": {
                "operationId": "runs_create",
                "summary": "Create Run",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "required": ["inputs"],
                                "properties": {
                                    "inputs": {
                                        "type": "object",
                                        "additionalProperties": {
                                            "$ref": "#/components/schemas/RunInput"
                                        },
                                        "description": "Inputs by port.",
                                    }
                                },
                            }
                        }
                    },
                },
            }
        },
    },
}


@respx.mock
async def test_recursive_unions_and_aliases_import_and_validate(packs_dir):
    """Both used to draft a pack that could not be imported."""
    pack = _generate(packs_dir, "genschemas", SCHEMAS)
    pack.configure(api_key="s-1")
    nested = {"properties": {"tags": {"items": {"properties": {"name": {"type": "string"}}}}}}
    pack.tools_create.llm_schema()(schema_=nested)
    pack.runs_create.llm_schema()(inputs={"a": "x", "b": 2, "c": ["y", 3]})

    route = respx.post("https://schemas.test/v1/runs").mock(
        return_value=httpx.Response(200, json={})
    )
    await pack.runs_create.ainvoke(inputs={"c": ["y", 3]})
    assert json.loads(route.calls[0].request.content) == {"inputs": {"c": ["y", 3]}}


@respx.mock
async def test_an_empty_body_is_not_an_argument_and_an_empty_default_is_not_a_gloss(packs_dir):
    """FastAPI writes `{"type": "object", "properties": {}}` for a body it hides."""
    spec = copy.deepcopy(NOTES)
    create = spec["paths"]["/v1/notes/create"]["post"]
    create["requestBody"]["content"]["application/json"]["schema"]["properties"]["body"][
        "default"
    ] = ""
    spec["paths"]["/v1/notes/rebase"] = {
        "post": {
            "summary": "Rebase Notes",
            "requestBody": {
                "content": {"application/json": {"schema": {"type": "object", "properties": {}}}}
            },
        }
    }
    notes = _generate(packs_dir, "genempty", spec)
    notes.configure(api_key="e-1")

    assert not notes.notes_rebase.args_schema.model_fields
    route = respx.post("https://notes.test/v1/notes/rebase").mock(
        return_value=httpx.Response(200, json={})
    )
    await notes.notes_rebase.ainvoke()
    assert not route.calls[0].request.content
    assert "Defaults to ``" not in json.dumps(notes.notes_create.to_json_schema())


UPLOADS: Dict[str, Any] = {
    "openapi": "3.1.0",
    "info": {"title": "Uploads", "version": "1"},
    "servers": [{"url": "https://uploads.test"}],
    "paths": {
        "/v1/transcribe": {
            "post": {
                "operationId": "transcribe",
                "summary": "Transcribe",
                "requestBody": {
                    "required": True,
                    "content": {
                        "multipart/form-data": {
                            "schema": {
                                "type": "object",
                                "required": ["model_id"],
                                "properties": {
                                    "model_id": {"type": "string", "description": "Model."},
                                    "keyterms": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                        "description": "Terms.",
                                    },
                                    "file": {
                                        "type": "string",
                                        "format": "binary",
                                        "description": "The recording.",
                                    },
                                },
                            }
                        }
                    },
                },
            }
        },
        "/v1/clone": {
            "post": {
                "operationId": "clone",
                "summary": "Clone",
                "requestBody": {
                    "required": True,
                    "content": {
                        "multipart/form-data": {
                            "schema": {
                                "type": "object",
                                "required": ["files"],
                                "properties": {
                                    "files": {
                                        "type": "array",
                                        "items": {"type": "string", "format": "binary"},
                                        "description": "Samples.",
                                    }
                                },
                            }
                        }
                    },
                },
            }
        },
    },
}


@respx.mock
async def test_a_multipart_body_sends_the_host_s_files_and_repeats_its_arrays(packs_dir):
    """A model cannot hold a file, so a binary field is the host's, through context."""
    from charter import Upload

    pack = _generate(packs_dir, "genuploads", UPLOADS)
    pack.configure(api_key="u-1")
    assert pack.transcribe.body_format == "multipart"
    assert "file" not in pack.transcribe.llm_schema().model_fields
    assert "files" not in pack.clone.llm_schema().model_fields

    route = respx.post("https://uploads.test/v1/transcribe").mock(
        return_value=httpx.Response(200, json={})
    )
    await pack.transcribe.ainvoke(
        {"model_id": "m", "keyterms": ["a", "b"]},
        context={"file": Upload(b"\x00ID3", "call.mp3", "audio/mpeg")},
    )
    request = route.calls[0].request
    assert request.headers["content-type"].startswith("multipart/form-data")
    body = request.content
    assert body.count(b'name="keyterms"') == 2
    assert b'name="file"; filename="call.mp3"' in body and b"\x00ID3" in body

    cloned = respx.post("https://uploads.test/v1/clone").mock(
        return_value=httpx.Response(200, json={})
    )
    await pack.clone.ainvoke({}, context={"files": [Upload(b"1", "a.wav"), Upload(b"2", "b.wav")]})
    assert cloned.calls[0].request.content.count(b'name="files"; filename=') == 2


def test_a_reviewed_pack_is_never_drafted_over(packs_dir):
    """The review edits the draft, so a second draft on top would erase it."""
    _generate(packs_dir, "gennotes", NOTES)
    source = packs_dir.parent / "gennotes.json"
    out = str(packs_dir / "gennotes")
    with pytest.raises(SystemExit, match="draft into another directory"):
        generator.main([str(source), "--pack", "gennotes", "--out", out])
    assert generator.main([str(source), "--pack", "gennotes", "--out", out, "--force"]) == 0


def test_drift_is_a_second_draft_beside_the_first(packs_dir, tmp_path):
    """What the vendor changed is what differs between two drafts of the spec."""
    _generate(packs_dir, "gennotes", NOTES)
    moved = copy.deepcopy(NOTES)
    create = moved["paths"]["/v1/notes/create"]["post"]
    props = create["requestBody"]["content"]["application/json"]["schema"]["properties"]
    props["color"] = {"type": "string", "enum": ["red", "blue"], "description": "Color."}
    source = tmp_path / "moved.json"
    source.write_text(json.dumps(moved))
    scratch = tmp_path / "scratch" / "gennotes"
    assert generator.main([str(source), "--pack", "gennotes", "--out", str(scratch)]) == 0

    before = (packs_dir / "gennotes" / "types" / "notes.py").read_text()
    after = (scratch / "types" / "notes.py").read_text()
    assert "color" not in before and "color" in after


# -----------------------------------------------------
# What drafting the shipped packs' own specs turned up
# -----------------------------------------------------
#
# Each spec below is a real one cut down to the construct that broke or misled
# the generator when every pack Charter ships was drafted from its vendor's
# document and compared with the reviewed pack.

_PING: Dict[str, Any] = {"get": {"operationId": "ping", "summary": "Ping"}}


def _spec(paths: Dict[str, Any], **extra: Any) -> Dict[str, Any]:
    return {
        "openapi": "3.0.3",
        "info": {"title": "T", "version": "1"},
        "servers": [{"url": "https://t.test"}],
        "paths": paths,
        **extra,
    }


def test_two_oauth_schemes_with_the_same_scopes_are_one_requirement(packs_dir):
    """Google's converted specs: an implicit flow and a code flow, scope for scope."""
    flows = {"implicit": {"authorizationUrl": "https://a", "scopes": {"s.read": "r"}}}
    spec = _spec(
        {
            "/v1/x": {
                "get": {
                    "operationId": "x",
                    "summary": "X",
                    "security": [{"Oauth2": ["s.read"]}, {"Oauth2c": ["s.read"]}],
                }
            }
        },
        components={
            "securitySchemes": {
                "Oauth2": {"type": "oauth2", "flows": flows},
                "Oauth2c": {"type": "oauth2", "flows": flows},
            }
        },
    )
    pack = _generate(packs_dir, "genscopes", spec)
    assert pack.x.scopes == ["s.read"]


def test_an_example_named_properties_is_not_a_schema(packs_dir):
    """GitHub's examples carry `properties: [...]`; the casing survey crashed on it."""
    body = {
        "type": "object",
        "properties": {"name": {"type": "string", "description": "N."}},
        "example": {"properties": [{"property_name": "x"}]},
    }
    spec = _spec(
        {
            "/v1/x": {
                "post": {
                    "operationId": "x",
                    "summary": "X",
                    "requestBody": {"content": {"application/json": {"schema": body}}},
                }
            }
        }
    )
    assert "name" in _generate(packs_dir, "genexample", spec).x.args_schema.model_fields


def test_a_union_member_never_takes_the_union_s_own_name(packs_dir):
    """Notion: `CheckboxPropertyFilter = Union[CheckboxPropertyFilter, ...]` named itself."""
    member = {
        "type": "object",
        "properties": {"equals": {"type": "boolean"}},
        "required": ["equals"],
    }
    other = {
        "type": "object",
        "properties": {"does_not_equal": {"type": "boolean"}},
        "required": ["does_not_equal"],
    }
    spec = _spec(
        {
            "/v1/x": {
                "post": {
                    "operationId": "x",
                    "summary": "X",
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "filter": {"$ref": "#/components/schemas/CheckboxFilter"}
                                    },
                                }
                            }
                        }
                    },
                }
            }
        },
        components={"schemas": {"CheckboxFilter": {"oneOf": [member, other]}}},
    )
    pack = _generate(packs_dir, "genselfname", spec)
    pack.x.llm_schema()(filter={"equals": True})


def test_a_credential_parameter_is_dropped_and_a_constant_is_the_factory_s(packs_dir):
    """Slack declares `token` on every operation; Notion its one `Notion-Version`."""
    params = [
        {"name": "token", "in": "header", "required": True, "schema": {"type": "string"}},
        {"name": "access_token", "in": "query", "schema": {"type": "string"}},
        {
            "name": "Notion-Version",
            "in": "header",
            "required": True,
            "schema": {"type": "string", "enum": ["2026-03-11"]},
        },
        {"name": "fields", "in": "query", "schema": {"type": "string"}},
    ]
    paths = {
        f"/v1/{n}": {"get": {"operationId": n, "summary": n, "parameters": params}}
        for n in ("a", "b", "c")
    }
    pack = _generate(packs_dir, "gencredential", _spec(paths), "--drop-param", "fields")
    for tool in pack.TOOLS:
        assert not set(tool.args_schema.model_fields) & {
            "token",
            "access_token",
            "notion_version",
            "fields",
        }
        assert tool.static_headers == {"Notion-Version": "2026-03-11"}


def test_an_object_under_an_upload_media_type_is_a_json_body(packs_dir):
    """Converted Gmail lists only `message/rfc822` and kin for send, each with `Message`."""
    message = {"type": "object", "properties": {"raw": {"type": "string", "description": "R."}}}
    spec = _spec(
        {
            "/v1/send": {
                "post": {
                    "operationId": "send",
                    "summary": "Send",
                    "requestBody": {
                        "content": {
                            "message/rfc822": {"schema": message},
                            "message/cpim": {"schema": message},
                        }
                    },
                }
            }
        }
    )
    pack = _generate(packs_dir, "genupload", spec)
    assert "raw" in pack.send.args_schema.model_fields
    assert pack.send.body_format == "json"


async def test_shared_fields_beside_a_oneof_are_in_every_variant(packs_dir):
    """Notion's markdown update was typed `Any`; it is `allOf: [shared, oneOf: [...]]`."""
    shared = {"type": "object", "properties": {"allow_async": {"type": "boolean"}}}
    insert = {
        "type": "object",
        "required": ["type", "insert"],
        "properties": {"type": {"type": "string", "const": "insert"}, "insert": {"type": "string"}},
    }
    replace = {
        "type": "object",
        "required": ["type", "replace"],
        "properties": {
            "type": {"type": "string", "const": "replace"},
            "replace": {"type": "string"},
        },
    }
    spec = _spec(
        {
            "/v1/md": {
                "post": {
                    "operationId": "md",
                    "summary": "Md",
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {"allOf": [shared, {"oneOf": [insert, replace]}]}
                            }
                        }
                    },
                }
            }
        }
    )
    pack = _generate(packs_dir, "genallof", spec)
    llm = pack.md.llm_schema()
    llm(body={"type": "replace", "replace": "x", "allow_async": True})
    with pytest.raises(pydantic.ValidationError):
        llm(body={"type": "replace", "insert": "x"})


def test_two_operations_whose_fallback_names_clash_are_both_kept(packs_dir):
    """Granola: one fallback name for two operations, so TOOLS held a name twice."""
    paths = {
        "/v1/holds/{id}": {"get": {"operationId": "holds_get", "summary": "A"}},
        "/v1/holds/{id}/x": {"get": {"operationId": "holds_get", "summary": "B"}},
        "/v1/holds/{id}/y": {"get": {"operationId": "holds_get", "summary": "C"}},
    }
    pack = _generate(packs_dir, "genclash", _spec(paths))
    names = [t.name for t in pack.TOOLS]
    assert len(names) == len(set(names)) == 3


def test_a_field_described_as_output_only_is_withheld(packs_dir):
    """Google's convention, which a converted spec does not mark `readOnly`."""
    props = {
        "id": {"type": "string", "description": "Output only. The ID."},
        "role": {"type": "string", "description": "The access role. Read-only."},
        "locked": {"type": "boolean", "description": "Whether to set the branch as read-only."},
        "name": {"type": "string", "description": "The name."},
    }
    spec = _spec(
        {
            "/v1/x": {
                "post": {
                    "operationId": "x",
                    "summary": "X",
                    "requestBody": {
                        "content": {
                            "application/json": {"schema": {"type": "object", "properties": props}}
                        }
                    },
                }
            }
        }
    )
    offered = set(_generate(packs_dir, "genoutput", spec).x.llm_schema().model_fields)
    assert offered == {"locked", "name"}


def test_yaml_is_read_as_yaml_1_2_with_string_keys(tmp_path):
    """PyYAML reads 1.1: Graph's property `on` became True, and `200:` the integer 200."""
    pytest.importorskip("yaml")
    source = tmp_path / "spec.yaml"
    source.write_text("a:\n  on: 1\n  enum: [on, off, yes]\n  flag: true\nresponses:\n  200: ok\n")
    assert generator.load_spec(str(source)) == {
        "a": {"on": 1, "enum": ["on", "off", "yes"], "flag": True},
        "responses": {"200": "ok"},
    }


def test_a_request_parameter_is_never_withheld_as_server_set(packs_dir):
    """GitHub's `alert_number` is a shared schema marked `readOnly`, since responses
    carry it; Vertex AI's path `name` reuses its resource field's "Output only." text.
    Withheld, each route could never be filled. A parameter is the caller's."""
    spec = _spec(
        {
            "/alerts/{alert_number}": {
                "get": {
                    "operationId": "getAlert",
                    "summary": "An alert.",
                    "parameters": [
                        {
                            "name": "alert_number",
                            "in": "path",
                            "required": True,
                            "schema": {"$ref": "#/components/schemas/AlertNumber"},
                        },
                        {
                            "name": "view",
                            "in": "query",
                            "description": "Output only. Which view.",
                            "schema": {"type": "string"},
                        },
                    ],
                }
            }
        },
    )
    spec.setdefault("components", {}).setdefault("schemas", {})["AlertNumber"] = {
        "type": "integer",
        "readOnly": True,
        "description": "The alert's number.",
    }
    pack = _generate(packs_dir, "genalerts", spec)
    shown = pack.get_alert.llm_schema().model_json_schema()
    assert {"alertNumber", "view"} <= set(shown["properties"]) or {"alert_number", "view"} <= set(
        shown["properties"]
    )
    assert pack.get_alert.args_schema.model_fields["alert_number"].is_required()


def test_a_bare_nullable_object_beside_a_type_is_its_null_not_a_second_type(packs_dir):
    """Graph's "X or null", since a $ref cannot be nullable in OpenAPI 3.0. Read as
    an object, any mapping passed for X; alone, it is still a free-form object."""
    placeholder = {"type": "object", "nullable": True}
    spec = _spec(
        {
            "/v1/report": {
                "post": {
                    "operationId": "makeReport",
                    "summary": "Make a report",
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "kind": {
                                            "anyOf": [
                                                {"type": "string", "enum": ["a", "b"]},
                                                placeholder,
                                            ]
                                        },
                                        "extra": {"anyOf": [placeholder]},
                                    },
                                }
                            }
                        }
                    },
                }
            }
        }
    )
    pack = _generate(packs_dir, "gennullable", spec)
    shown = pack.make_report.llm_schema()
    assert shown(kind="a").kind == "a" and shown(kind=None).kind is None
    with pytest.raises(pydantic.ValidationError):
        shown(kind={"any": "thing"})
    assert shown(extra={"free": "form"}).extra == {"free": "form"}


def test_a_host_declared_on_every_path_is_the_base_url(packs_dir):
    """Open-Meteo names its server on the path, not at the top of the spec."""
    spec = _spec({"/v1/forecast": {"servers": [{"url": "https://api.meteo.test"}], **_PING}})
    del spec["servers"]
    assert _generate(packs_dir, "genmeteo", spec).BASE_URL == "https://api.meteo.test/"
