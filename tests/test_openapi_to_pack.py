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
# A Google discovery document, converted first
# -----------------------------------------------------

_SYSTEM = {
    name: {"type": "string", "location": "query", "description": f"System {name}."}
    for name in ("alt", "fields", "key", "prettyPrint", "quotaUser", "upload_protocol")
}

TASKS_DISCOVERY: Dict[str, Any] = {
    "kind": "discovery#restDescription",
    "discoveryVersion": "v1",
    "name": "tasks",
    "version": "v2",
    "revision": "20261101",
    "title": "Tasks API",
    "rootUrl": "https://tasks.googleapis.test/",
    "servicePath": "",
    "parameters": _SYSTEM,
    "auth": {
        "oauth2": {
            "scopes": {"https://www.googleapis.com/auth/tasks": {"description": "Manage tasks"}}
        }
    },
    "schemas": {
        "Task": {
            "id": "Task",
            "type": "object",
            "description": "A task.",
            "properties": {
                "id": {"type": "string", "readOnly": True, "description": "Server-set."},
                "title": {
                    "type": "string",
                    "description": "Title.",
                    "annotations": {"required": ["tasks.lists.tasks.insert"]},
                },
                "status": {
                    "type": "string",
                    "description": "Status.",
                    "enum": ["STATUS_UNSPECIFIED", "OPEN", "DONE"],
                    "enumDescriptions": ["Unused.", "Not done yet.", "Finished."],
                },
                "position": {"type": "string", "format": "int64", "description": "Order."},
                "parentTask": {"$ref": "TaskRef", "description": "The parent."},
            },
        },
        "TaskRef": {
            "id": "TaskRef",
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Name.",
                    "annotations": {"required": ["tasks.lists.tasks.insert"]},
                }
            },
        },
        "TaskList": {
            "id": "TaskList",
            "type": "object",
            "properties": {
                "items": {"type": "array", "items": {"$ref": "Task"}, "description": "Tasks."},
                "nextPageToken": {"type": "string", "description": "Next."},
            },
        },
    },
    "resources": {
        "lists": {
            "resources": {
                "tasks": {
                    "methods": {
                        "list": {
                            "id": "tasks.lists.tasks.list",
                            "path": "v2/{+parent}/tasks",
                            "httpMethod": "GET",
                            "description": "Lists tasks.",
                            "parameterOrder": ["parent"],
                            "parameters": {
                                "pageSize": {
                                    "type": "integer",
                                    "format": "int32",
                                    "location": "query",
                                    "minimum": "1",
                                    "maximum": "100",
                                    "description": "Page size.",
                                },
                                "labels": {
                                    "type": "string",
                                    "location": "query",
                                    "repeated": True,
                                    "description": "Only these labels.",
                                },
                                "parent": {
                                    "type": "string",
                                    "location": "path",
                                    "required": True,
                                    "pattern": "^lists/[^/]+$",
                                    "description": "The list, `lists/{list}`.",
                                },
                            },
                            "response": {"$ref": "TaskList"},
                            "scopes": ["https://www.googleapis.com/auth/tasks"],
                        },
                        "insert": {
                            "id": "tasks.lists.tasks.insert",
                            "path": "v2/{+parent}/tasks",
                            "httpMethod": "POST",
                            "description": "Creates a task.",
                            "parameterOrder": ["parent"],
                            "parameters": {
                                "parent": {
                                    "type": "string",
                                    "location": "path",
                                    "required": True,
                                    "description": "The list.",
                                }
                            },
                            "request": {"$ref": "Task"},
                            "response": {"$ref": "Task"},
                            "supportsMediaUpload": True,
                            "mediaUpload": {
                                "protocols": {"simple": {"path": "/upload/v2/{+parent}/tasks"}}
                            },
                        },
                        "patch": {
                            "id": "tasks.lists.tasks.patch",
                            "path": "v2/{+name}",
                            "httpMethod": "PATCH",
                            "description": "Updates a task.",
                            "parameterOrder": ["name"],
                            "parameters": {
                                "name": {
                                    "type": "string",
                                    "location": "path",
                                    "required": True,
                                    "description": "The task.",
                                }
                            },
                            "request": {"$ref": "Task"},
                            "response": {"$ref": "Task"},
                        },
                    }
                }
            }
        }
    },
}


@respx.mock
async def test_a_google_discovery_document_drafts_with_no_flags(packs_dir, capsys):
    """Google's own source, read directly: no third-party conversion to go stale,
    and none of its system parameters offered to the model."""
    tasks = _generate(packs_dir, "gentasks", TASKS_DISCOVERY)
    report = capsys.readouterr().out
    tasks.configure(api_key="t-1")
    assert tasks.BASE_URL == "https://tasks.googleapis.test/"
    # Drafted from a local file, so where it is published is the reviewer's to say.
    assert (tasks.API_VERSION, tasks.SPEC_URL) == ("v2", None)

    listing = tasks.lists_tasks_list
    assert not {"alt", "fields", "key", "pretty_print", "quota_user"} & set(
        listing.args_schema.model_fields
    )
    assert "On every operation" not in report
    with pytest.raises(pydantic.ValidationError):
        listing.llm_schema()(parent="lists/a", page_size=101)

    listed = respx.get(url__startswith="https://tasks.googleapis.test/v2/lists/abc/tasks").mock(
        return_value=httpx.Response(200, json={"items": []})
    )
    await listing.ainvoke(parent="lists/abc", labels=["a", "b"], page_size=5)
    sent = listed.calls[0].request.url
    # `{+parent}` keeps its slash rather than becoming `lists%2Fabc`.
    assert sent.raw_path.decode().startswith("/v2/lists/abc/tasks")
    assert sent.params.get_list("labels") == ["a", "b"]
    assert sent.params["pageSize"] == "5"


@respx.mock
async def test_a_field_google_requires_on_one_method_is_required_on_that_one_only(packs_dir):
    """`annotations.required` names the methods: `title` is required to insert a
    task and not to patch one, though both send a `Task`."""
    tasks = _generate(packs_dir, "gentasks", TASKS_DISCOVERY)
    tasks.configure(api_key="t-1")
    insert, patch = tasks.lists_tasks_insert, tasks.lists_tasks_patch
    assert insert.args_schema.model_fields["title"].is_required()
    assert not patch.args_schema.model_fields["title"].is_required()
    # Server-set, so never offered.
    assert "id" not in insert.llm_schema().model_fields

    created = respx.post("https://tasks.googleapis.test/v2/lists/abc/tasks").mock(
        return_value=httpx.Response(200, json={})
    )
    await insert.ainvoke(parent="lists/abc", title="Ship it")
    assert json.loads(created.calls[0].request.content) == {"title": "Ship it"}
    with pytest.raises(pydantic.ValidationError):
        insert.llm_schema()(parent="lists/abc")


VARIABLES: Dict[str, Any] = {
    "openapi": "3.0.3",
    "info": {"title": "Variables", "version": "1"},
    "servers": [{"url": "https://api.vars.test"}],
    "paths": {
        "/repos/{repo}/variables/{name}": {
            "patch": {
                "operationId": "updateVariable",
                "description": "Update a variable.",
                "parameters": [
                    {"name": "repo", "in": "path", "required": True, "schema": {"type": "string"}},
                    {
                        "name": "name",
                        "in": "path",
                        "required": True,
                        "description": "The name of the variable.",
                        "schema": {"type": "string"},
                    },
                    {"name": "value", "in": "query", "schema": {"type": "string"}},
                ],
                "requestBody": {
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "name": {
                                        "type": "string",
                                        "description": "The name of the variable.",
                                    },
                                    "value": {
                                        "type": "string",
                                        "description": "The value of the variable.",
                                    },
                                    "id": {"type": "string", "readOnly": True},
                                },
                            }
                        }
                    }
                },
            }
        }
    },
}


@respx.mock
async def test_two_inputs_the_api_names_the_same_are_both_offered_and_both_sent(packs_dir, capsys):
    """GitHub's variable update: the path `name` picks the variable, the body `name`
    renames it. The model must be able to fill both, and each must reach its place.

    The path keeps the name (its placeholder is the URL's), then the query; the
    body's is shown as `bodyName` and sent as `name`. A server-set field cannot
    clash, since the model never sees it.
    """
    variables = _generate(packs_dir, "genvars", VARIABLES)
    assert "update_variable: name -> body_name" in capsys.readouterr().out
    variables.configure(api_key="v-1")
    tool = variables.update_variable
    shown = tool.llm_schema().model_json_schema()["properties"]
    assert {"name", "bodyName", "value", "bodyValue"} <= set(shown)
    assert "id" not in shown
    assert shown["bodyName"]["description"] == (
        "The name of the variable. Sent as `name` in the body. `name` is the one in the path."
    )
    assert shown["name"]["description"].endswith(
        "The `name` in the path; `bodyName` is the `name` in the body."
    )

    route = respx.patch(url__startswith="https://api.vars.test/repos/r/variables/OLD").mock(
        return_value=httpx.Response(204)
    )
    await tool.ainvoke(repo="r", name="OLD", bodyName="NEW", value="q", bodyValue="v")
    sent = route.calls[0].request
    assert sent.url.params["value"] == "q"
    assert json.loads(sent.content) == {"name": "NEW", "value": "v"}


def test_enum_descriptions_and_what_is_not_drafted_reach_the_review(packs_dir, capsys):
    tasks = _generate(packs_dir, "gentasks", TASKS_DISCOVERY)
    report = capsys.readouterr().out
    status = tasks.lists_tasks_patch.args_schema.model_fields["status"]
    assert status.description == (
        "Status. `STATUS_UNSPECIFIED`: Unused. `OPEN`: Not done yet. `DONE`: Finished."
    )
    assert "lists.tasks.insert: /upload/v2/{+parent}/tasks" in report
    # Required on insert, but inside a model every method shares.
    assert "TaskRef.name: tasks.lists.tasks.insert" in report
    assert "alt, fields, key, prettyPrint, quotaUser, upload_protocol" in report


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
    with pytest.raises(SystemExit, match="already holds a pack"):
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


@pytest.mark.parametrize(
    "spec, version",
    [
        ({"info": {"version": "2026-08-26.dahlia"}}, "2026-08-26.dahlia"),
        ({"info": {"version": "1.0.0"}}, None),
        (
            {
                "info": {"version": "1.0.0"},
                "components": {
                    "parameters": {
                        "v": {
                            "name": "Notion-Version",
                            "in": "header",
                            "schema": {"type": "string", "enum": ["2026-03-11"]},
                        }
                    }
                },
            },
            "2026-03-11",
        ),
        (generator.discovery_to_openapi3(TASKS_DISCOVERY), "v2"),
    ],
    ids=["dated info.version", "a document revision", "a one-value version header", "discovery"],
)
def test_the_version_a_spec_states_is_read_and_a_revision_is_not(spec, version):
    """`1.0.0` is the document's revision; Stripe's `info.version` is the API's."""
    assert generator.stated_version(spec) == version


# -----------------------------------------------------
# The source is the spec itself
# -----------------------------------------------------


def test_what_is_not_a_spec_is_refused_with_where_to_look(monkeypatch, tmp_path):
    """The script once looked for the spec from a docs site and found 6 of the 16
    REST packs' that way. Finding it is the agent's, with FINDING-THE-SOURCE.md."""
    asked: list = []

    def fetch(url: str, timeout: int = 60) -> str:
        asked.append(url)
        return "<html>Docs</html>"

    monkeypatch.setattr(generator, "_fetch_text", fetch)
    with pytest.raises(SystemExit, match="No such file: .*spec.json.*FINDING-THE-SOURCE.md"):
        generator.read_source(str(tmp_path / "spec.json"))
    with pytest.raises(SystemExit, match="is not a spec.*FINDING-THE-SOURCE.md"):
        generator.read_source("https://docs.x.test")
    assert asked == ["https://docs.x.test"]


def _clash_spec(params: list, body: Any = None) -> Dict[str, Any]:
    op: Dict[str, Any] = {"operationId": "doIt", "description": "Do it.", "parameters": params}
    if body is not None:
        schema = {"type": "object", "properties": body}
        op["requestBody"] = {"content": {"application/json": {"schema": schema}}}
    return {
        "openapi": "3.0.3",
        "info": {"title": "T", "version": "1"},
        "servers": [{"url": "https://api.t.test"}],
        "paths": {"/things/{id}": {"patch": op}},
    }


def _param(name: str, where: str = "query") -> Dict[str, Any]:
    return {
        "name": name,
        "in": where,
        "required": where == "path",
        "description": f"The {where} {name}.",
        "schema": {"type": "string"},
    }


@respx.mock
@pytest.mark.parametrize(
    "params, body, call, query, header, sent",
    [
        # One name in three places: the path keeps it.
        (
            [_param("id", "path"), _param("id")],
            {"id": {"type": "string", "description": "Body id."}},
            {"id": "P", "queryId": "Q", "bodyId": "B"},
            {"id": "Q"},
            {},
            {"id": "B"},
        ),
        # Two keys on the wire, one name to the model: a header and a query
        # parameter that differ only in case.
        (
            [_param("id", "path"), _param("Prefer", "header"), _param("prefer")],
            None,
            {"id": "P", "prefer": "Q", "headerPrefer": "H"},
            {"prefer": "Q"},
            {"prefer": "H"},
            None,
        ),
        # Two query parameters whose names snake to one field.
        (
            [_param("id", "path"), _param("user_id"), _param("userId")],
            None,
            {"id": "P", "userId": "A", "queryUserId": "B"},
            {"user_id": "A", "userId": "B"},
            {},
            None,
        ),
    ],
    ids=["three places", "header and query by case", "one location, two spellings"],
)
async def test_every_input_the_model_would_see_under_one_name_reaches_its_own_place(
    packs_dir, params, body, call, query, header, sent
):
    """Grouped by the name the model sees, not by the wire name, which is how the
    second and third cases slipped through to the schema's refusal."""
    pack = _generate(packs_dir, "genclash", _clash_spec(params, body))
    pack.configure(api_key="c-1")
    route = respx.patch(url__startswith="https://api.t.test/things/P").mock(
        return_value=httpx.Response(200, json={})
    )
    await pack.do_it.ainvoke(call)
    request = route.calls[0].request
    assert dict(request.url.params) == query
    assert {k: v for k, v in request.headers.items() if k == "prefer"} == header
    assert (json.loads(request.content) if request.content else None) == sent


def _named_task_patch() -> Dict[str, Any]:
    """The discovery fixture, with the `name` a Google resource carries: the same
    value as the `{+name}` its update is addressed by."""
    spec = copy.deepcopy(TASKS_DISCOVERY)
    spec["schemas"]["Task"]["properties"]["name"] = {
        "type": "string",
        "description": "Identifier. Must match the task in the URL.",
    }
    return spec


@respx.mock
async def test_one_value_google_wants_in_the_path_and_the_body_is_one_field(packs_dir, capsys):
    """Google binds path variables to the request's fields, so a discovery
    document's path `name` and body `name` are one value. The model fills it once,
    under the path's own words, and the runtime sends it to both: the body's text
    ("must match the task in the URL") describes an input the model no longer has."""
    tasks = _generate(packs_dir, "gentasks", _named_task_patch())
    report = capsys.readouterr().out
    assert "lists_tasks_patch.name: one field, path and body (a discovery document)" in report
    tasks.configure(api_key="t-1")
    patch = tasks.lists_tasks_patch
    shown = patch.llm_schema().model_json_schema()["properties"]
    assert "bodyName" not in shown
    assert shown["name"]["description"] == "The task."

    route = respx.patch(url__startswith="https://tasks.googleapis.test/v2/lists/a/tasks/b").mock(
        return_value=httpx.Response(200, json={})
    )
    await patch.ainvoke(name="lists/a/tasks/b", status="DONE")
    assert json.loads(route.calls[0].request.content) == {
        "name": "lists/a/tasks/b",
        "status": "DONE",
    }


def test_same_value_none_keeps_two_fields_even_for_google(packs_dir, capsys):
    tasks = _generate(packs_dir, "gentasks", _named_task_patch(), "--same-value", "none")
    assert "lists_tasks_patch.name: two fields, path and body (--same-value none;" in (
        capsys.readouterr().out
    )
    assert {"name", "body_name"} <= set(tasks.lists_tasks_patch.args_schema.model_fields)


@respx.mock
async def test_an_openapi_spec_says_nothing_so_its_pairs_stay_two_unless_named(packs_dir, capsys):
    """GitHub's `name` is two values; the report says how to declare one that is not."""
    _generate(packs_dir, "genvars", VARIABLES)
    assert (
        "update_variable.name: two fields, path and body (the spec does not say; "
        "--same-value name if they are one value)"
    ) in capsys.readouterr().out
    one = _generate(packs_dir, "genvarsone", VARIABLES, "--same-value", "name")
    assert "update_variable.name: one field, path and body (--same-value name)" in (
        capsys.readouterr().out
    )
    one.configure(api_key="v-1")
    tool = one.update_variable
    shown = tool.llm_schema().model_json_schema()["properties"]
    # `value` was not named, so it is still two: the query's and the body's.
    assert {"name", "value", "bodyValue"} <= set(shown) and "bodyName" not in shown
    route = respx.patch(url__startswith="https://api.vars.test/repos/r/variables/X").mock(
        return_value=httpx.Response(204)
    )
    await tool.ainvoke(repo="r", name="X", value="q", bodyValue="v")
    assert json.loads(route.calls[0].request.content) == {"name": "X", "value": "v"}


@respx.mock
async def test_a_placeholder_the_spec_never_declares_is_a_required_path_field(packs_dir, capsys):
    """The URL needs a value for it, and a route naming something no field fills is
    refused when the tool is built, so the draft declares it and says so."""
    paths = {"/v1/holds/{hold_id}": {"get": {"operationId": "holds_get", "summary": "A hold."}}}
    pack = _generate(packs_dir, "genholds", _spec(paths))
    assert "holds_get: {hold_id}" in capsys.readouterr().out
    pack.configure(api_key="h-1")
    field = pack.holds_get.args_schema.model_fields["hold_id"]
    assert field.is_required()
    route = respx.get(url__startswith="https://t.test/v1/holds/h1").mock(
        return_value=httpx.Response(200, json={})
    )
    await pack.holds_get.ainvoke(hold_id="h1")
    assert route.called


def test_a_body_field_joins_the_path_parameter_of_its_name_and_keeps_its_requiredness(packs_dir):
    """With a path and a query parameter of one name, the body's copy is the path
    value's; and a body field the API requires stays required once it is one with
    an optional parameter."""
    spec = _clash_spec(
        [_param("id", "path"), _param("id"), _param("tag")],
        {"id": {"type": "string"}, "tag": {"type": "string"}},
    )
    # A POST: a PATCH body mandates nothing, so it would have no required field.
    operation = spec["paths"]["/things/{id}"].pop("patch")
    spec["paths"]["/things/{id}"]["post"] = operation
    operation["requestBody"]["content"]["application/json"]["schema"]["required"] = ["tag"]
    pack = _generate(packs_dir, "genjoin", spec, "--same-value", "all")
    fields = pack.do_it.args_schema.model_fields
    path_markers = [type(m).__name__ for m in fields["id"].metadata]
    assert "Path" in path_markers and "Body" in path_markers
    assert "Body" not in [type(m).__name__ for m in fields["query_id"].metadata]
    assert fields["tag"].is_required()


def test_two_methods_a_discovery_document_serves_at_one_path_are_both_drafted(packs_dir):
    """Chat's `GET v1/{+name}` is the get of a space and of a message, told apart by
    what `name` must match. Keyed by the path, the second replaced the first, and
    Chat drafted 34 of its 55 methods."""
    spec = copy.deepcopy(TASKS_DISCOVERY)
    resources = spec["resources"]["lists"]["resources"]
    get = {
        "path": "v2/{+name}",
        "httpMethod": "GET",
        "description": "Gets one.",
        "parameterOrder": ["name"],
        "response": {"$ref": "Task"},
    }
    resources["tasks"]["methods"]["get"] = {
        **get,
        "id": "tasks.lists.tasks.get",
        "flatPath": "v2/lists/{listsId}/tasks/{tasksId}",
        "parameters": {
            "name": {
                "type": "string",
                "location": "path",
                "required": True,
                "pattern": "^lists/[^/]+/tasks/[^/]+$",
                "description": "A task.",
            }
        },
    }
    resources["notes"] = {
        "methods": {
            "get": {
                **get,
                "id": "tasks.lists.notes.get",
                "flatPath": "v2/lists/{listsId}/notes/{notesId}",
                "parameters": {
                    "name": {
                        "type": "string",
                        "location": "path",
                        "required": True,
                        "pattern": "^lists/[^/]+/notes/[^/]+$",
                        "description": "A note.",
                    }
                },
            }
        }
    }
    tasks = _generate(packs_dir, "gentasks", spec)
    task_get, note_get = tasks.lists_tasks_get, tasks.lists_notes_get
    # Both call the path Google publishes, not the flat one they are keyed by.
    assert task_get.url_template == note_get.url_template == "v2/{name}"
    assert set(task_get.args_schema.model_fields) == {"name"}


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


def test_a_discovery_query_parameter_spelled_like_a_body_field_stays_two(packs_dir, capsys):
    """Google binds its path variables to the request; a query parameter of the same
    name may be the request's own field beside the resource's, so `auto` keeps two."""
    spec = copy.deepcopy(TASKS_DISCOVERY)
    patch = spec["resources"]["lists"]["resources"]["tasks"]["methods"]["patch"]
    patch["parameters"]["status"] = {"type": "string", "location": "query", "description": "Q."}
    _generate(packs_dir, "gentasks", spec)
    assert "lists_tasks_patch.status: two fields, query and body" in capsys.readouterr().out


def test_a_same_value_name_that_is_no_pair_is_reported(packs_dir, capsys):
    """A typo in the list would otherwise change nothing, silently."""
    _generate(packs_dir, "genvars", VARIABLES, "--same-value", "nmae,name")
    out = capsys.readouterr().out
    assert "--same-value names no pair in this spec: nmae" in out
    assert "update_variable.name: one field, path and body (--same-value nmae,name)" in out


# -----------------------------------------------------
# How a list is spelled: what the spec's style says
# -----------------------------------------------------


def _lists_spec(style: Dict[str, Any], body_style: Dict[str, Any]) -> Dict[str, Any]:
    """Stripe's shape: a list in the query and one in a urlencoded body."""
    expand = {
        "name": "expand",
        "in": "query",
        "schema": {"type": "array", "items": {"type": "string"}},
    }
    return _spec(
        {
            "/v1/charges": {
                "post": {
                    "operationId": "createCharge",
                    "summary": "Create a charge",
                    "parameters": [{**expand, **style}],
                    "requestBody": {
                        "content": {
                            "application/x-www-form-urlencoded": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "tags": {"type": "array", "items": {"type": "string"}},
                                        "metadata": {
                                            "type": "object",
                                            "additionalProperties": {"type": "string"},
                                        },
                                    },
                                },
                                "encoding": {
                                    "tags": body_style,
                                    "metadata": {"style": "deepObject", "explode": True},
                                },
                            }
                        }
                    },
                }
            }
        }
    )


@respx.mock
async def test_a_spec_that_spells_its_lists_deep_object_is_drafted_bracketed(packs_dir, capsys):
    """Stripe answers `expand=a&expand=b` with 400 "Invalid array": the default
    repeated key is wrong for an API whose spec says deepObject, and says so."""
    deep = {"style": "deepObject", "explode": True}
    pack = _generate(packs_dir, "gencharges", _lists_spec(deep, deep))
    pack.configure(api_key="k")
    assert pack.create_charge.array_format == "bracket"
    route = respx.post(url__startswith="https://t.test/v1/charges").mock(
        return_value=httpx.Response(200, json={})
    )
    await pack.create_charge.ainvoke(expand=["a", "b"], tags=["x"], metadata={"k": "v"})
    request = route.calls[0].request
    assert request.url.params.get_list("expand[0]") == ["a"]
    assert request.url.params.get_list("expand[1]") == ["b"]
    assert request.content.decode() == "tags%5B0%5D=x&metadata%5Bk%5D=v"
    out = capsys.readouterr().out
    assert "Lists spelled two ways" not in out and "cannot send" not in out


def test_a_spec_that_spells_lists_both_ways_takes_the_majority_and_says_so(packs_dir, capsys):
    deep, form = {"style": "deepObject", "explode": True}, {"style": "form", "explode": True}
    pack = _generate(packs_dir, "genmixed", _lists_spec(form, deep))
    out = capsys.readouterr().out
    # One each: a tie keeps the default, and the review names the other one.
    assert pack.create_charge.array_format == "repeat"
    assert "Lists spelled more than one way" in out and "create_charge.tags" in out
    pack = _generate(packs_dir, "genmixedb", _lists_spec(form, deep), "--array-format", "bracket")
    assert pack.create_charge.array_format == "bracket"


@respx.mock
@pytest.mark.parametrize(
    "style, spelling, sent",
    [
        ({"style": "form", "explode": False}, "comma", "expand=a,b"),
        ({"style": "spaceDelimited", "explode": False}, "space", "expand=a%20b"),
        ({"style": "pipeDelimited", "explode": False}, "pipe", "expand=a%7Cb"),
    ],
)
async def test_a_list_spelled_as_one_value_is_joined_by_its_delimiter(
    packs_dir, capsys, style, spelling, sent
):
    """Graph declares `$select` unexploded on six thousand operations: `$select=a,b`.
    Repeated, Microsoft's TripPin OData service answers 500; joined, 200."""
    pack = _generate(packs_dir, f"genjoined{spelling}", _lists_spec(style, style))
    pack.configure(api_key="k")
    assert pack.create_charge.array_format == spelling
    out = capsys.readouterr().out
    assert "more than one way" not in out and "cannot send" not in out
    route = respx.post(url__startswith="https://t.test/v1/charges").mock(
        return_value=httpx.Response(200, json={})
    )
    await pack.create_charge.ainvoke(expand=["a", "b"], tags=["x", "y"])
    request = route.calls[0].request
    assert request.url.query.decode() == sent
    joined = {"comma": "x%2Cy", "space": "x+y", "pipe": "x%7Cy"}[spelling]
    assert request.content.decode() == f"tags={joined}"


def test_a_spelling_charter_cannot_send_is_reported_once_per_parameter(packs_dir, capsys):
    """An object in a `form` query is its keys at the top level (`type=account`), and
    a `label` path is `.a.b`: neither has a Charter spelling."""
    spec = _lists_spec({"style": "form"}, {"style": "form"})
    operation = spec["paths"]["/v1/charges"]["post"]
    operation["parameters"].append(
        {
            "name": "scope",
            "in": "query",
            "schema": {"type": "object", "properties": {"type": {"type": "string"}}},
        }
    )
    spec["paths"]["/v1/charges/{ids}"] = {
        "get": {
            "operationId": "getCharges",
            "summary": "Get charges",
            "parameters": [
                {
                    "name": "ids",
                    "in": "path",
                    "required": True,
                    "style": "label",
                    "schema": {"type": "array", "items": {"type": "string"}},
                }
            ],
        }
    }
    _generate(packs_dir, "genunsent", spec)
    out = capsys.readouterr().out
    assert (
        "scope: an object, style=form explode=True, sent bracketed; 1 operation, e.g. create_charge"
    ) in out
    assert "ids (path): an array, style=label explode=False, sent comma-joined" in out


@respx.mock
async def test_a_swagger_collection_format_is_the_style_that_replaced_it(packs_dir, capsys):
    """An array that names no `collectionFormat` is `csv`, comma-joined; `multi`
    is a repeated key."""
    spec = copy.deepcopy(PETS)
    spec["paths"]["/pets"]["get"]["parameters"] += [
        {"name": "ids", "in": "query", "type": "array", "items": {"type": "string"}},
        {
            "name": "kinds",
            "in": "query",
            "type": "array",
            "items": {"type": "string"},
            "collectionFormat": "csv",
        },
    ]
    pets = _generate(packs_dir, "genpetlists", spec)
    pets.configure(api_key="k")
    assert pets.list_pets.array_format == "comma"
    route = respx.get(url__startswith="https://pets.test/api/pets").mock(
        return_value=httpx.Response(200, json=[])
    )
    await pets.list_pets.ainvoke(ids=["a", "b"])
    assert route.calls[0].request.url.query.decode() == "ids=a,b"

    spec["paths"]["/pets"]["get"]["parameters"][-2]["collectionFormat"] = "multi"
    spec["paths"]["/pets"]["get"]["parameters"][-1]["collectionFormat"] = "multi"
    pets = _generate(packs_dir, "genpetmulti", spec)
    assert pets.list_pets.array_format == "repeat"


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


def test_the_spellings_the_generator_drafts_are_the_runtime_s():
    from charter.execution.http import ArrayFormat

    assert generator.ARRAY_FORMATS == get_args(ArrayFormat)


def test_the_stress_script_holds_a_draft_to_its_three_checks(
    packs_dir, tmp_path, capsys, monkeypatch
):
    """`scripts/stress_generator.py` runs on the vendors' specs, which needs the
    network; its check runs here on one of ours, so the script cannot rot unseen."""
    spec = importlib.util.spec_from_file_location(
        "stress_generator", _SCRIPT.parent / "stress_generator.py"
    )
    assert spec and spec.loader
    stress = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(stress)
    source = tmp_path / "widgets.json"
    source.write_text(json.dumps(WIDGETS))
    assert stress.check("genwidgets", source, packs_dir, None) == []
    assert "tools drafted" in capsys.readouterr().out
    # A spec refused with a reason is held: the reason is printed, not failed.
    empty = tmp_path / "empty.json"
    empty.write_text(json.dumps(_spec({})))
    assert stress.check("genempty", empty, packs_dir, None) == []
    assert "refused: The document declares no operations" in capsys.readouterr().out

    # But a file the spec names that did not come (a timeout, after three tries)
    # fails: the run read nothing of it, so checked nothing.
    def timing_out(url: str, timeout: int = 60) -> str:
        raise TimeoutError("The read operation timed out")

    slow = tmp_path / "slow.json"
    slow.write_text(json.dumps({**_spec({}), "paths": {"$ref": "https://x.test/paths.yaml"}}))
    monkeypatch.setattr(generator, "_fetch_text", timing_out)
    monkeypatch.setattr(generator.time, "sleep", lambda seconds: None)
    generator._fetch_shared.cache_clear()
    assert stress.check("genslow", slow, packs_dir, None)[0].startswith("Could not read")
    generator._fetch_shared.cache_clear()
    for pack in stress.OPENAPI_PACKS:
        assert importlib.import_module(f"charter.packs.{pack}").SPEC_URL


def test_a_body_that_only_names_which_fields_are_required_is_its_properties(packs_dir, capsys):
    """GitHub's reviewer request is `properties` beside `anyOf` of `required` lists.
    Read as a union it drafted as one opaque `body: Any`, which also hid the pack's
    fields from the drift check; it is the properties, with the rule for review."""
    body = {
        "type": "object",
        "properties": {
            "reviewers": {"type": "array", "items": {"type": "string"}, "description": "R."},
            "team_reviewers": {"type": "array", "items": {"type": "string"}, "description": "T."},
        },
        "anyOf": [{"required": ["reviewers"]}, {"required": ["team_reviewers"]}],
    }
    spec = _spec(
        {
            "/reviews": {
                "post": {
                    "operationId": "requestReviewers",
                    "description": "Ask.",
                    "requestBody": {"content": {"application/json": {"schema": body}}},
                }
            }
        }
    )
    pack = _generate(packs_dir, "genreview", spec)
    fields = pack.request_reviewers.args_schema.model_fields
    assert {"reviewers", "team_reviewers"} <= set(fields) and "body" not in fields
    assert "one of these must be sent: reviewers; team_reviewers" in capsys.readouterr().out


def test_a_body_declared_without_a_schema_sends_nothing(packs_dir):
    """GitHub lists `application/json` with nothing in it on `GET /contents`."""
    spec = _spec(
        {
            "/files/{path}": {
                "get": {
                    "operationId": "getFile",
                    "description": "Read.",
                    "parameters": [
                        {
                            "name": "path",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                        }
                    ],
                    "requestBody": {"content": {"application/json": {}}},
                }
            }
        }
    )
    pack = _generate(packs_dir, "genfile", spec)
    assert "body" not in pack.get_file.args_schema.model_fields


# -----------------------------------------------------
# Shapes that crashed a draft of a real spec (2026-11-10: 19 of 51)
# -----------------------------------------------------


def _one_op(body: Any = None, parameters: Any = None, method: str = "post", **op: Any):
    operation: Dict[str, Any] = {"operationId": "doIt", "description": "Do.", **op}
    if parameters:
        operation["parameters"] = parameters
    if body is not None:
        operation["requestBody"] = {"content": body}
    return {"/things": {method: operation}}


def test_names_python_cannot_spell_are_drafted_and_keep_their_wire_name(packs_dir):
    """Jira's `16x16`, Cloudflare's `600`, DigitalOcean's `1-Click Applications` tag
    and Perplexity's `async` tag each made a draft that did not import."""
    body = {
        "application/json": {
            "schema": {"type": "object", "properties": {"16x16": {"type": "string"}}}
        }
    }
    paths = _one_op(body, tags=["async"])
    paths["/other"] = {
        "get": {"operationId": "other", "description": "O.", "tags": ["1-Click Applications"]}
    }
    pack = _generate(packs_dir, "gennames", _spec(paths))
    field = pack.do_it.args_schema.model_fields["n16x16"]
    assert any(getattr(m, "name", None) == "16x16" for m in field.metadata)


def test_a_file_outside_a_multipart_part_is_a_string(packs_dir):
    """Mistral, Plaid, Trello, Front and PostHog declare `format: binary` in a JSON or
    form body, Resend inside a JSON array and Jira inside a multipart object: an
    Upload can only be a top-level multipart part, so each tool was refused."""
    binary = {"type": "string", "format": "binary"}
    body = {
        "application/json": {
            "schema": {
                "type": "object",
                "properties": {
                    "file": binary,
                    "attachments": {
                        "type": "array",
                        "items": {"type": "object", "properties": {"content": binary}},
                    },
                },
            }
        }
    }
    pack = _generate(packs_dir, "genbinary", _spec(_one_op(body)))
    import typing

    fields = pack.do_it.args_schema.model_fields
    assert fields["file"].annotation == typing.Optional[str]


def test_a_pattern_pydantic_cannot_compile_is_dropped_for_review(packs_dir, capsys):
    """Sentry's `^(?![0-9]+$)...` lookahead and Asana's `(,\\1)*` backreference made
    the tool impossible to build."""
    params = [
        {
            "name": "slug",
            "in": "query",
            "schema": {"type": "string", "pattern": "^(?![0-9]+$)[a-z0-9_-]+$"},
        }
    ]
    pack = _generate(packs_dir, "genpattern", _spec(_one_op(parameters=params, method="get")))
    pack.do_it.to_json_schema()
    assert "Patterns pydantic cannot check" in capsys.readouterr().out


def test_a_union_naming_itself_drafts(packs_dir):
    """Algolia's `FacetFilters`, OpenAI's `VoiceIdsShared` and Exa's `JsonValue` named
    themselves, and the module failed with a NameError on import."""
    schemas = {
        "Facet": {
            "anyOf": [
                {"type": "array", "items": {"$ref": "#/components/schemas/Facet"}},
                {"type": "string"},
            ]
        },
        "Voice": {"anyOf": [{"type": "string"}, {"$ref": "#/components/schemas/Voice"}]},
    }
    body = {
        "application/json": {
            "schema": {
                "type": "object",
                "properties": {
                    "facet": {"$ref": "#/components/schemas/Facet"},
                    "voice": {"$ref": "#/components/schemas/Voice"},
                },
            }
        }
    }
    pack = _generate(
        packs_dir, "genrecursive", _spec(_one_op(body), components={"schemas": schemas})
    )
    pack.do_it.to_json_schema()


def test_shapes_that_crashed_the_generator_itself_draft(packs_dir):
    """Square's security requirement with no scope list, PagerDuty's `$ref` into an
    array, Square's `$ref` to a definition it never declares, and Vercel's
    `Content-Length` declared as a parameter."""
    components = {
        "securitySchemes": {
            "o": {
                "type": "oauth2",
                "flows": {"implicit": {"authorizationUrl": "https://a", "scopes": {}}},
            }
        },
        "schemas": {
            "Base": {"allOf": [{"type": "object", "properties": {"a": {"type": "string"}}}]}
        },
    }
    body = {
        "application/json": {
            "schema": {
                "type": "object",
                "properties": {
                    "first": {"$ref": "#/components/schemas/Base/allOf/0"},
                    "gone": {"$ref": "#/components/schemas/Missing"},
                },
            }
        }
    }
    params = [{"name": "Content-Length", "in": "header", "schema": {"type": "integer"}}]
    paths = _one_op(body, parameters=params, security=[{"o": None}])
    pack = _generate(packs_dir, "gencrash", _spec(paths, components=components))
    assert "content_length" not in pack.do_it.args_schema.model_fields


def test_a_header_that_takes_a_list_is_one_joined_string(packs_dir):
    """OpenAI's `OpenAI-Beta` header is an array; a header carries one value."""
    params = [
        {
            "name": "OpenAI-Beta",
            "in": "header",
            "schema": {"type": "array", "items": {"type": "string"}},
        }
    ]
    pack = _generate(packs_dir, "genheader", _spec(_one_op(parameters=params, method="get")))
    import typing

    (field,) = [
        f
        for f in pack.do_it.args_schema.model_fields.values()
        if any(getattr(m, "name", None) == "OpenAI-Beta" for m in f.metadata)
    ]
    assert field.annotation == typing.Optional[str]


def test_yaml_s_value_tag_reads_as_a_string():
    """Zendesk's spec has `change: =` in an example, which PyYAML's safe loader
    cannot construct as YAML 1.1's value tag."""
    assert generator.parse_spec("example:\n  change: =\n") == {"example": {"change": "="}}


def test_a_date_in_yaml_is_text():
    """YAML 1.2 has no timestamp. Read as YAML 1.1, Canva's `version: 2024-06-18`
    was a `date`, and the dates in Mollie's and DataForSEO's examples that no
    calendar has (`2024-02-30`) raised before a line was drafted."""
    text = "version: 2024-06-18\nexample: 2024-02-30\nenum: [2024-01-01T00:00:00Z]\n"
    assert generator.parse_spec(text) == {
        "version": "2024-06-18",
        "example": "2024-02-30",
        "enum": ["2024-01-01T00:00:00Z"],
    }


# -----------------------------------------------------
# Shapes that broke a draft of a real spec (2026-11-11: 4 of 200, and Strava's)
# -----------------------------------------------------


async def test_a_pattern_python_cannot_compile_is_still_checked_on_the_wire(packs_dir):
    """Cloudflare's `(?<type>...)` is a named group to pydantic's Rust engine and an
    error to Python's `re`, which the wire check guesses a matching value with: it
    took the check of all 3,794 of Cloudflare's tools down with it."""
    from tests._wire_sample import call_everything

    pattern = "^(?<type>[a-z]+)$"
    params = [{"name": "kind", "in": "query", "schema": {"type": "string", "pattern": pattern}}]
    pack = _generate(packs_dir, "genjsgroup", _spec(_one_op(parameters=params, method="get")))
    assert pattern in json.dumps(pack.do_it.to_json_schema())
    pack.configure(api_key="k")
    _sent, problems = await call_everything(pack.do_it)
    assert problems == []


def test_a_path_parameter_the_path_never_names_is_kept_whole_for_review(packs_dir, capsys):
    """Strava declares `weight` in the path of `PUT /athlete`; Fireworks' `keyId` and
    Miro's `board_id` are declared beside paths that spell the slot another way. A
    `Path()` field must fill a placeholder, so each draft was refused when built;
    where the value goes instead is the review's to say, so nothing the spec says
    of it is dropped: the declaration stays in the model and the report."""
    weight = {"type": "number", "format": "float"}
    params = [
        {"name": "thing_id", "in": "path", "required": True, "schema": {"type": "string"}},
        {
            "name": "weight",
            "in": "path",
            "required": True,
            "description": "The weight, in kilograms.",
            "schema": weight,
        },
    ]
    operation = {"operationId": "doIt", "description": "Do.", "parameters": params}
    pack = _generate(packs_dir, "genpathparam", _spec({"/things/{thing_id}": {"put": operation}}))
    assert set(pack.do_it.args_schema.model_fields) == {"thing_id"}
    declared = (
        "`weight` (number, float, required), declared in the path of PUT /things/{thing_id}, "
        'which has no {weight}. "The weight, in kilograms."'
    )
    out = capsys.readouterr().out
    assert f"do_it: {declared}" in out
    source = " ".join(
        line.strip().lstrip("# ")
        for line in (packs_dir / "genpathparam" / "types" / "things.py").read_text().splitlines()
        if line.strip().startswith("#")
    )
    assert f"Not placed: {declared}" in source


async def test_a_query_string_or_a_fragment_in_a_path_key_is_not_the_route(packs_dir):
    """OneSignal keys operations as `/templates?app_id={app_id}`, OpenAI as
    `/responses?beta=true`, Box and Mistral as `/oauth2/token#refresh`. The first
    made a route no field could fill; the second's `beta=true` was lost whenever
    another query parameter went with it, and is the tool's constant, not a field
    the model must set to its only value; a fragment is never sent."""

    def query(name: str) -> Dict[str, Any]:
        return {"name": name, "in": "query", "schema": {"type": "string"}}

    def op(name: str, *params: str) -> Dict[str, Any]:
        return {"operationId": name, "description": "Do.", "parameters": [query(p) for p in params]}

    paths = {
        "/templates?app_id={app_id}": {"get": op("listTemplates", "app_id", "name")},
        "/notes?c=email": {"post": op("sendEmail", "lang")},
        "/notes?c=sms": {"post": op("sendSms")},
        "/token#refresh": {"post": op("refreshToken")},
    }
    pack = _generate(packs_dir, "genpathquery", _spec(paths))
    pack.configure(api_key="k")
    with respx.mock() as router:
        route = router.route().mock(return_value=httpx.Response(200, json={}))
        await pack.list_templates.ainvoke({"app_id": "a", "name": "n"})
        await pack.send_email.ainvoke({"lang": "en"})
        await pack.send_sms.ainvoke({})
        await pack.refresh_token.ainvoke({})
    sent = [(c.request.url.path, dict(c.request.url.params)) for c in route.calls]
    assert sent == [
        ("/templates", {"app_id": "a", "name": "n"}),
        ("/notes", {"c": "email", "lang": "en"}),
        ("/notes", {"c": "sms"}),
        ("/token", {}),
    ]
    # The channel is the operation's constant, not a field the model fills.
    assert "c" not in pack.send_email.to_json_schema()["parameters"]["properties"]


def _files(root: Path, files: Dict[str, Any]) -> Path:
    """``files`` written under ``root``, each a document or a text; the first one's path."""
    first = None
    for name, content in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content))
        first = first or path
    assert first is not None
    return first


def _draft_files(packs_dir: Path, pack: str, files: Dict[str, Any], *extra: str) -> Any:
    source = _files(packs_dir.parent / f"{pack}-src", files)
    code = generator.main([str(source), "--pack", pack, "--out", str(packs_dir / pack), *extra])
    assert code == 0
    importlib.invalidate_caches()
    return importlib.import_module(f"charter.packs.{pack}")


def _splitwise_like() -> Dict[str, Any]:
    """A spec published as the files a bundler reads, as Splitwise's, Directus's and
    Snowflake's are: paths in one file, each path in another, a parameter and a
    model elsewhere again, a model naming itself, and a description in Markdown."""
    return {
        "spec.json": {**_spec({}), "paths": {"$ref": "./paths/index.json"}},
        "paths/index.json": {"/things/{id}": {"$ref": "./thing.json"}},
        "paths/thing.json": {
            "parameters": [{"$ref": "../common.json#/components/parameters/id"}],
            "get": {"operationId": "getThing", "description": "Get."},
            "post": {
                "operationId": "updateThing",
                "description": "Update.",
                "requestBody": {
                    "content": {"application/json": {"schema": {"$ref": "../schemas/thing.json"}}}
                },
            },
        },
        "common.json": {
            "components": {
                "parameters": {
                    "id": {
                        "name": "id",
                        "in": "path",
                        "required": True,
                        "schema": {"type": "string"},
                    }
                }
            }
        },
        "schemas/thing.json": {
            "type": "object",
            "description": {"$ref": "../docs/thing.md"},
            "properties": {"name": {"type": "string"}, "parent": {"$ref": "./thing.json"}},
        },
        "docs/thing.md": "A thing: in *Markdown*.\n\n- one\n- two\n",
    }


async def test_a_spec_kept_in_several_files_is_drafted_whole(packs_dir):
    """Splitwise's `paths` is `$ref: ./paths/index.yaml`, and Directus keeps each of
    its 246 operations in a file of its own: the generator crashed on the first
    and drafted nothing of the second. Each file is read relative to the one
    naming it, a model is brought in under its own name, and a cycle through a
    file closes on that name."""
    pack = _draft_files(packs_dir, "genfiles", _splitwise_like())
    assert {t.name for t in pack.TOOLS} == {"get_thing", "update_thing"}
    from charter.packs.genfiles.types import common

    assert common.Thing.__doc__.startswith("A thing: in *Markdown*.")
    assert set(common.Thing.model_fields) == {"name", "parent"}
    pack.configure(api_key="k")
    with respx.mock() as router:
        route = router.post("https://t.test/things/7").mock(
            return_value=httpx.Response(200, json={})
        )
        await pack.update_thing.ainvoke({"id": "7", "name": "n", "parent": {"name": "p"}})
    assert json.loads(route.calls[0].request.content) == {"name": "n", "parent": {"name": "p"}}


def test_a_saved_copy_reads_its_references_from_where_it_was_published(packs_dir, tmp_path):
    """The stress script and the drift check draft a spec they saved elsewhere: its
    references resolve from where it was published, which `--base` names."""
    files = _splitwise_like()
    published = _files(tmp_path / "published", files)
    saved = tmp_path / "cache" / "copy.json"
    saved.parent.mkdir()
    saved.write_text(published.read_text())
    out = packs_dir / "gensaved"
    assert (
        generator.main(
            [str(saved), "--pack", "gensaved", "--out", str(out), "--base", str(published)]
        )
        == 0
    )
    with pytest.raises(SystemExit, match=r"paths are in .*paths/index\.json.*--base"):
        generator.main([str(saved), "--pack", "gensaved", "--out", str(out), "--force"])
    # And as the drift check reads one.
    spec = generator.read_spec(str(saved), base=str(published))
    assert set(spec["paths"]["/things/{id}"]) >= {"get", "post"}


def test_swagger_definitions_kept_elsewhere_and_a_named_anchor_are_followed(packs_dir):
    """Strava keeps its models in one Swagger file per resource
    (`activity.json#/DetailedActivity`), and Square names a model by an anchor,
    `common.json#squareup.common.String`, an `$id` rather than a pointer."""
    files = {
        "swagger.json": {
            "swagger": "2.0",
            "info": {"title": "T", "version": "1"},
            "host": "t.test",
            "schemes": ["https"],
            "paths": {
                "/athlete": {
                    "put": {
                        "operationId": "updateAthlete",
                        "parameters": [
                            {
                                "name": "body",
                                "in": "body",
                                "schema": {"$ref": "athlete.json#/Athlete"},
                            }
                        ],
                        "responses": {"200": {"description": "OK"}},
                    }
                }
            },
        },
        "athlete.json": {
            "Athlete": {
                "type": "object",
                "properties": {"name": {"$ref": "common.json#text"}, "weight": {"type": "number"}},
            }
        },
        "common.json": {
            "definitions": {"Text": {"$id": "#text", "type": "string", "maxLength": 9}}
        },
    }
    pack = _draft_files(packs_dir, "genanchor", files)
    shown = pack.update_athlete.to_json_schema()["parameters"]
    assert set(shown["properties"]) == {"name", "weight"}
    assert shown["properties"]["name"]["anyOf"][0] == {"maxLength": 9, "type": "string"}


def test_a_path_item_the_spec_refers_to_is_drafted(packs_dir):
    """A path item may be a reference within the spec: the generator read its
    `$ref` as a method and drafted none of its operations."""
    spec = _spec({"/ping": {"$ref": "#/x-shared/ping"}})
    spec["x-shared"] = {"ping": _PING}
    pack = _generate(packs_dir, "genlocalitem", spec)
    assert [t.name for t in pack.TOOLS] == ["ping"]


def test_a_document_whose_paths_were_never_followed_is_refused():
    """`convert` takes a document as it was read; one whose paths still point at a
    file was handed over without its references followed."""
    whole = {**_spec({}), "paths": {"$ref": "./paths/index.yaml"}}
    with pytest.raises(SystemExit, match=r"\./paths/index\.yaml.*read_spec"):
        generator.convert(whole)


# -----------------------------------------------------
# Shapes that broke a draft of a real spec (2026-11-12: 10 of 108 more)
# -----------------------------------------------------


def test_text_from_the_spec_is_written_as_python_it_reads_back(packs_dir):
    """Aiven names a field `\\`, which ended its `WireName("\\")` early; Auth0's and
    incident.io's `^[^\\u0000]*$` put a NUL in a raw string, which Python refuses in
    source; and a description can hold one too."""
    body = {
        "application/json": {
            "schema": {
                "type": "object",
                "properties": {
                    "\\": {"type": "string"},
                    "name": {"type": "string", "pattern": "^[^\u0000]*$"},
                },
            }
        }
    }
    paths = _one_op(body)
    paths["/things"]["post"]["description"] = "Do.\u0000 Then\rstop."
    pack = _generate(packs_dir, "genquoted", _spec(paths))
    fields = pack.do_it.args_schema.model_fields
    assert {getattr(m, "name", None) for f in fields.values() for m in f.metadata} >= {"\\"}
    shown = pack.do_it.to_json_schema()
    assert shown["parameters"]["properties"]["name"]["anyOf"][0]["pattern"] == "^[^\u0000]*$"
    assert shown["description"] == "Do.\u0000 Then\rstop."


@pytest.mark.parametrize(
    "text", ['Send a message. Scope: "account"', '"quoted"', "a backslash \\", 'both \\"', "plain"]
)
def test_a_docstring_reads_back_as_the_text_it_was_given(text):
    """Open Collective's `Send a message. Scope: "account"` and Aptos's `table "..."`
    ended in a quote, which closed a one-line docstring early: neither GraphQL
    draft parsed. The writer is shared, so the OpenAPI drafter's docstrings too."""
    namespace: Dict[str, Any] = {}
    exec("class A:\n" + generator.docstring(text), namespace)
    assert namespace["A"].__doc__ == text


def test_yaml_numbers_are_yaml_1_2_s():
    """Marqeta's `le: 9.9999999999999E11` read as text under YAML 1.1, which wants a
    sign on an exponent, and a text bound on a float stopped the model building;
    1.1 also reads `10:30` as 630 and `010` as 8."""
    text = "a: 9.9999999999999E11\nb: 10:30\nc: 010\nd: 1_000\ne: 0x1F\nf: .5\ng: -3\n"
    assert generator.parse_spec(text) == {
        "a": 9.9999999999999e11,
        "b": "10:30",
        "c": 10,
        "d": "1_000",
        "e": 31,
        "f": 0.5,
        "g": -3,
    }


def test_an_upload_is_a_type_not_a_word_in_a_value(packs_dir):
    """Zuora's task `action_type` lists `"Upload::FTP"`, and every task was marked
    the host's to fill, a FromContext the tool then refused as nested."""
    action = {"type": "string", "enum": ["Upload::FTP", "Email"]}
    body = {
        "application/json": {
            "schema": {
                "type": "object",
                "properties": {
                    "tasks": {
                        "type": "array",
                        "items": {"type": "object", "properties": {"action_type": action}},
                    }
                },
            }
        }
    }
    pack = _generate(packs_dir, "genuploadword", _spec(_one_op(body)))
    assert "tasks" in pack.do_it.to_json_schema()["parameters"]["properties"]


def test_one_header_declared_in_two_casings_is_one_field(packs_dir):
    """Mollie declares `Idempotency-Key` and `idempotency-key` on one operation: two
    fields for one header, which the tool refuses when built."""
    params = [
        {"name": "Idempotency-Key", "in": "header", "schema": {"type": "string"}},
        {"name": "idempotency-key", "in": "header", "schema": {"type": "string"}},
    ]
    pack = _generate(packs_dir, "genheadercase", _spec(_one_op(parameters=params)))
    assert list(pack.do_it.args_schema.model_fields) == ["idempotency_key"]


def test_a_key_header_that_is_no_header_name_is_the_default(packs_dir, capsys):
    """Voyage names its key's header `Authorization: Bearer`, which the factory
    refuses as a header name; it is the default the factory sends anyway."""
    components = {
        "securitySchemes": {
            "k": {"type": "apiKey", "in": "header", "name": "Authorization: Bearer"}
        }
    }
    pack = _generate(packs_dir, "genkeyname", _spec({"/ping": _PING}, components=components))
    assert pack.ping
    assert "which is no header name" in capsys.readouterr().out


def test_a_union_under_a_string_is_strings(packs_dir):
    """Checkout.com's customer `identifier` is `type: string`, an ID or an email, and
    gives the email `properties`: drafted as an object, a path cannot send it."""
    schema = {
        "type": "string",
        "oneOf": [
            {"pattern": "^cus_[a-z0-9]{26}$"},
            {"format": "email", "properties": {"email": {"type": "string"}}},
        ],
    }
    params = [{"name": "identifier", "in": "path", "required": True, "schema": schema}]
    paths = {
        "/customers/{identifier}": {"get": {"operationId": "getCustomer", "parameters": params}}
    }
    pack = _generate(packs_dir, "genstrunion", _spec(paths))
    shown = pack.get_customer.to_json_schema()["parameters"]["properties"]["identifier"]
    members = shown.get("anyOf", [shown])
    assert [m.get("type") for m in members] == ["string"] * len(members)


def test_a_field_named_like_a_model_attribute_is_renamed(packs_dir):
    """Infisical's `register` is ABCMeta's, which every model answers to: pydantic
    warned, and took the bound method as the field's default."""
    import warnings

    body = {
        "application/json": {
            "schema": {"type": "object", "properties": {"register": {"type": "boolean"}}}
        }
    }
    with warnings.catch_warnings():
        warnings.simplefilter("error", UserWarning)
        pack = _generate(packs_dir, "genregister", _spec(_one_op(body)))
    field = pack.do_it.args_schema.model_fields["register_"]
    assert field.default is None
    assert any(getattr(m, "name", None) == "register" for m in field.metadata)


def test_a_name_quoted_in_an_alias_an_alias_holds_is_imported(packs_dir):
    """Auth0's `FlowAction` is a union holding `FlowActionFlow`, a union quoting a
    condition model defined after it. The request module imported `FlowAction`
    and not the condition, and the tool could not build."""
    ref = "#/components/schemas/"
    schemas = {
        "Action": {"oneOf": [{"$ref": ref + "Flow"}, {"$ref": ref + "Http"}]},
        "Flow": {"oneOf": [{"$ref": ref + "Condition"}, {"$ref": ref + "Delay"}]},
        "Condition": {
            "type": "object",
            "properties": {"then": {"type": "array", "items": {"$ref": ref + "Action"}}},
        },
        "Delay": {"type": "object", "properties": {"seconds": {"type": "integer"}}},
        "Http": {"type": "object", "properties": {"url": {"type": "string"}}},
    }
    actions = {"type": "array", "items": {"$ref": ref + "Action"}}
    body = {"application/json": {"schema": {"type": "object", "properties": {"actions": actions}}}}
    paths = _one_op(body, tags=["flows"])
    paths["/other"] = {
        "post": {
            "operationId": "other",
            "description": "O.",
            "tags": ["other"],
            "requestBody": {"content": body},
        }
    }
    pack = _generate(packs_dir, "gennestedquote", _spec(paths, components={"schemas": schemas}))
    pack.do_it.to_json_schema()


# -----------------------------------------------------
# Tools the wire check reached once it reached every tool (2026-11-12)
# -----------------------------------------------------


async def test_a_pattern_written_as_a_javascript_literal_is_its_body(packs_dir, capsys):
    """Zeplin's `/^[0-9a-f]{24}$/i`, UptimeRobot's `/^\\d{1,20}$/` and Teable's
    `^[a-z_]\\w{0,62}$/i`: read as written, none matches anything, and each tool
    refused every value. Once the wire check sent every tool, it said so."""
    from tests._wire_sample import call_everything

    params = [
        {"name": "id", "in": "query", "schema": {"type": "string", "pattern": "/^[0-9a-f]{24}$/i"}},
        {
            "name": "n",
            "in": "query",
            "schema": {"type": "string", "pattern": "^[a-z_]\\w{0,62}$/i"},
        },
    ]
    pack = _generate(packs_dir, "genjsliteral", _spec(_one_op(parameters=params, method="get")))
    shown = pack.do_it.to_json_schema()["parameters"]["properties"]
    assert shown["id"]["anyOf"][0]["pattern"] == "(?i)^[0-9a-f]{24}$"
    assert shown["n"]["anyOf"][0]["pattern"] == "(?i)^[a-z_]\\w{0,62}$"
    assert "Patterns written as JavaScript literals" in capsys.readouterr().out
    pack.configure(api_key="k")
    _sent, problems = await call_everything(pack.do_it)
    assert problems == []


def test_a_spec_model_named_like_a_charter_import_is_renamed(packs_dir):
    """Vimeo's and GitLab's specs name a model `Upload`: it shadowed Charter's file
    type, and a field of it was marked the host's to pass."""
    upload = {"type": "object", "properties": {"link": {"type": "string"}}}
    body = {
        "application/json": {
            "schema": {
                "type": "object",
                "properties": {"upload": {"$ref": "#/components/schemas/Upload"}},
            }
        }
    }
    spec = _spec(_one_op(body), components={"schemas": {"Upload": upload}})
    pack = _generate(packs_dir, "genuploadname", spec)
    from charter.types.markers import FromContext

    field = pack.do_it.args_schema.model_fields["upload"]
    assert not any(isinstance(m, FromContext) for m in field.metadata)
    assert "upload" in pack.do_it.to_json_schema()["parameters"]["properties"]


async def test_an_object_in_a_path_is_text_and_its_declaration_is_kept(packs_dir, capsys):
    """Trello's `idOrganizations` is "an array of IDs" its spec types as a list of
    Organization objects, which a path cannot hold: every call raised. Drafted as
    a list of text, comma-joined as a path list is, and what the spec declared
    stays in the model for the review."""
    org = {"type": "object", "properties": {"id": {"type": "string"}}}
    params = [
        {
            "name": "ids",
            "in": "path",
            "required": True,
            "description": "An array of IDs.",
            "schema": {"type": "array", "items": {"anyOf": [{"$ref": "#/components/schemas/Org"}]}},
        }
    ]
    paths = {"/orgs/{ids}": {"get": {"operationId": "getOrgs", "parameters": params}}}
    pack = _generate(packs_dir, "genpathobject", _spec(paths, components={"schemas": {"Org": org}}))
    pack.configure(api_key="k")
    with respx.mock() as router:
        route = router.route().mock(return_value=httpx.Response(200, json={}))
        await pack.get_orgs.ainvoke({"ids": ["a1", "b2"]})
    assert route.calls[0].request.url.path == "/orgs/a1,b2"
    source = (packs_dir / "genpathobject" / "types" / "orgs.py").read_text()
    assert "is declared as a list of Org, which" in " ".join(
        line.strip().lstrip("# ") for line in source.splitlines() if line.strip().startswith("#")
    )
    assert "Objects declared in a path" in capsys.readouterr().out


def test_a_multipart_body_that_names_no_parts_is_held_whole(packs_dir, capsys):
    """Jira's attachment upload is a multipart body of `array` of MultipartFile, no
    part named: the drafted tool raised on every call, and one sent without its
    body would send the wrong request. The operation is kept, as the spec
    declares it, in the module and the report."""
    body = {
        "multipart/form-data": {
            "schema": {"type": "array", "items": {"$ref": "#/components/schemas/File"}}
        }
    }
    lang = {
        "name": "lang",
        "in": "query",
        "description": "Its language.",
        "schema": {"type": "string"},
    }
    paths = _one_op(body, parameters=[lang])
    paths["/things"]["parameters"] = [{"$ref": "#/components/parameters/Tenant"}]
    paths["/ping"] = _PING
    files = {"File": {"type": "object", "properties": {"name": {"type": "string"}}}}
    tenant = {"name": "tenant", "in": "header", "required": True, "schema": {"type": "string"}}
    components = {"schemas": files, "parameters": {"Tenant": tenant}}
    pack = _generate(packs_dir, "genheldop", _spec(paths, components=components))
    assert [t.name for t in pack.TOOLS] == ["ping"]
    module = (packs_dir / "genheldop" / "__init__.py").read_text()
    held = " ".join(line[2:] for line in module.splitlines() if line.startswith("# "))
    assert "POST /things (do_it): a multipart body that names no parts, an array of File." in held
    # The operation whole, its parameters with the path's own: what a tool needs.
    declared = json.loads(held.split("Declared: ", 1)[1].split(" TOOLS", 1)[0].strip())
    assert declared["parameters"] == [tenant, lang]
    assert declared["requestBody"] == {"content": body}
    assert "Operations not drafted (in the module, for the review)" in capsys.readouterr().out


async def test_the_wire_check_reaches_a_pattern_with_a_minimum_length(packs_dir):
    """Increase's routing number is nine digits long: the check built `0`, which
    the length refused, and the tool was never sent."""
    from tests._wire_sample import call_everything

    number = {"type": "string", "pattern": "^[0-9]*$", "minLength": 9, "maxLength": 9}
    params = [{"name": "routing", "in": "query", "required": True, "schema": number}]
    pack = _generate(packs_dir, "genminlength", _spec(_one_op(parameters=params, method="get")))
    pack.configure(api_key="k")
    sent, problems = await call_everything(pack.do_it)
    assert sent and problems == []


def test_every_name_a_drafted_module_imports_is_reserved():
    """A model of the spec's named like an import shadows it: Vimeo's and GitLab's
    `Upload` took the place of Charter's file type, because the reserved names were
    a list kept apart from the imports and had drifted. Whatever `_imports` writes,
    for a module using every name it knows, is reserved."""
    text = " ".join(
        [
            *(f"{name}[x] {name}," for name in generator._TYPING_NAMES),
            *(f"{name}()" for name in generator._MARKER_NAMES),
            "Upload resolve_forward_refs(",
        ]
    )
    imported = set()
    for line in generator._imports(text, set()).splitlines():
        if line.startswith("from ") and " import " in line:
            imported |= {name.strip() for name in line.split(" import ", 1)[1].split(",")}
    named = {name for name in imported if name[:1].isupper()}
    assert named | generator._CLASS_KEYWORDS == generator._RESERVED_CLASS_NAMES
    assert generator._CLASS_KEYWORDS == {"False", "None", "True"}


async def test_spec_models_named_like_imports_or_keywords_draft_and_send(packs_dir):
    """Each name a draft imports, and the keywords `None`, `True` and `False`, as
    the name of one of the spec's models: the draft imports, each model keeps the
    spec's name in its docstring, and the tool sends."""
    from tests._wire_sample import call_everything

    imported = {*generator._TYPING_NAMES, *generator._MARKER_NAMES, *generator._OTHER_IMPORTS}
    names = sorted(imported | {"None", "True", "False"})
    component = {"type": "object", "properties": {"id": {"type": "string"}}}
    schemas = {name: component for name in names}
    properties = {f"p{i}": {"$ref": f"#/components/schemas/{n}"} for i, n in enumerate(names)}
    body = {"application/json": {"schema": {"type": "object", "properties": properties}}}
    pack = _generate(
        packs_dir, "genimportnames", _spec(_one_op(body), components={"schemas": schemas})
    )
    from charter.packs.genimportnames.types import common

    drafted = {
        cls.__doc__.split("``")[1]: name
        for name, cls in vars(common).items()
        if isinstance(cls, type) and (cls.__doc__ or "").endswith("in the spec.")
    }
    assert set(drafted) == set(names)
    assert not set(drafted.values()) & set(names)
    pack.configure(api_key="k")
    _sent, problems = await call_everything(pack.do_it)
    assert problems == []


def test_a_multipart_body_that_is_a_mapping_is_drafted_however_its_parts_are_named(packs_dir):
    """Holding every multipart body without `properties` held three that send:
    Cloudflare's assets upload, free-form parts (`additionalProperties`); Telnyx's
    clone from an upload, a union of objects; and an object declaring nothing, which
    drafts as a body with nothing in it. Only a list or a plain value names no part."""
    shapes = {
        "freeForm": {"type": "object", "additionalProperties": {"type": "string"}},
        "union": {
            "oneOf": [
                {"type": "object", "properties": {"a": {"type": "string"}}},
                {"type": "object", "properties": {"b": {"type": "string"}}},
            ]
        },
        "nothing": {"type": "object"},
    }
    paths = {
        f"/{name}": {
            "post": {
                "operationId": name,
                "description": "Upload.",
                "requestBody": {"content": {"multipart/form-data": {"schema": schema}}},
            }
        }
        for name, schema in shapes.items()
    }
    pack = _generate(packs_dir, "genmultipartmap", _spec(paths))
    assert {t.name for t in pack.TOOLS} == {"free_form", "union", "nothing"}


def test_a_declaration_kept_for_review_is_whole(packs_dir):
    """The line kept for a parameter the draft could not place names the component
    it refers to, and carries the declaration itself, not a summary that dropped
    what did not fit: `any` for a `$ref`, an inline schema cut at 120 characters."""
    schemas = {"Weight": {"type": "number", "minimum": 0, "description": "Kilograms."}}
    params = [
        {"name": "thing_id", "in": "path", "required": True, "schema": {"type": "string"}},
        {
            "name": "weight",
            "in": "path",
            "required": True,
            "schema": {"$ref": "#/components/schemas/Weight"},
        },
    ]
    paths = {"/things/{thing_id}": {"put": {"operationId": "doIt", "parameters": params}}}
    _generate(packs_dir, "genwhole", _spec(paths, components={"schemas": schemas}))
    source = (packs_dir / "genwhole" / "types" / "things.py").read_text()
    comment = " ".join(
        line.strip().lstrip("# ") for line in source.splitlines() if line.strip().startswith("#")
    )
    assert "`weight` (Weight, required)" in comment
    assert (
        'Declared: {"required": true, "schema": {"$ref": "#/components/schemas/Weight"}}' in comment
    )


def _pets(mapping, tag=None, pet_type=None):
    """A body field `pet`: one of Cat or Dog, told apart by `petType`."""
    kind = pet_type or {"type": "string"}
    schemas = {
        "Cat": {"type": "object", "properties": {"petType": kind, "meow": {"type": "string"}}},
        "Dog": {"type": "object", "properties": {"petType": kind, "bark": {"type": "string"}}},
    }
    pet = {
        "oneOf": [{"$ref": "#/components/schemas/Cat"}, {"$ref": "#/components/schemas/Dog"}],
        "discriminator": {
            "propertyName": tag or "petType",
            **({"mapping": mapping} if mapping else {}),
        },
    }
    body = {"application/json": {"schema": {"type": "object", "properties": {"pet": pet}}}}
    return _spec(_one_op(body), components={"schemas": schemas})


@pytest.mark.parametrize(
    "mapping, pet_type, tags",
    [
        # The tags only in the discriminator's mapping, as Checkout.com's are.
        ({"cat": "#/components/schemas/Cat", "dog": "Dog"}, None, ("cat", "dog")),
        # No mapping: each member's tag is its schema's name.
        (None, None, ("Cat", "Dog")),
        # The property an enum of every tag, the mapping saying whose is whose.
        (
            {"c": "#/components/schemas/Cat", "d": "#/components/schemas/Dog"},
            {"type": "string", "enum": ["c", "d"]},
            ("c", "d"),
        ),
    ],
)
async def test_a_tag_the_spec_gives_apart_from_the_member_is_pinned(
    packs_dir, mapping, pet_type, tags
):
    """261 of the corpus's discriminated unions gave each member's tag in the
    discriminator's `mapping`, or left it the schema's name, and drafted untagged:
    the model could send any tag, and pydantic picked a member by its shape."""
    pack = _generate(packs_dir, "genmapped", _pets(mapping, pet_type=pet_type))
    pack.configure(api_key="k")
    view = pack.do_it.llm_schema()
    cat, dog = tags
    view(pet={"petType": dog, "bark": "woof"})
    for wrong in ({"petType": "fish", "bark": "woof"}, {"petType": cat, "bark": "woof"}):
        with pytest.raises(pydantic.ValidationError):
            view(pet=wrong)
    with respx.mock() as router:
        route = router.route().mock(return_value=httpx.Response(200, json={}))
        await pack.do_it.ainvoke({"pet": {"petType": cat, "meow": "x"}})
    assert json.loads(route.calls[0].request.content) == {"pet": {"petType": cat, "meow": "x"}}


async def test_a_mapping_that_names_another_file_is_followed(packs_dir):
    """A discriminator's `mapping` value is a string, not a `$ref`, so bundling did
    not read it: 12 in the corpus named another file, and the tag was lost."""
    files = {
        "spec.json": {
            **_spec(
                _one_op(
                    {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "pet": {
                                        "oneOf": [{"$ref": "./cat.json"}, {"$ref": "./dog.json"}],
                                        "discriminator": {
                                            "propertyName": "petType",
                                            "mapping": {
                                                "kitty": "./cat.json",
                                                "puppy": "./dog.json",
                                            },
                                        },
                                    }
                                },
                            }
                        }
                    }
                )
            )
        },
        "cat.json": {
            "type": "object",
            "properties": {"petType": {"type": "string"}, "meow": {"type": "string"}},
        },
        "dog.json": {
            "type": "object",
            "properties": {"petType": {"type": "string"}, "bark": {"type": "string"}},
        },
    }
    pack = _draft_files(packs_dir, "genmappedfile", files)
    view = pack.do_it.llm_schema()
    view(pet={"petType": "puppy", "bark": "woof"})
    # The files' own names are not the tags: only the mapping says `puppy`.
    with pytest.raises(pydantic.ValidationError):
        view(pet={"petType": "dog", "bark": "woof"})


def test_a_file_a_spec_names_is_read_again_after_a_timeout_not_after_a_404(monkeypatch):
    """Directus's spec names 139 files, and one read timing out failed the draft: a
    timeout or a 5xx is tried again, as the drift check's own fetch does; a file
    that is not there is not."""
    import urllib.error

    calls: list = []

    def flaky(url: str, timeout: int = 60) -> str:
        calls.append(url)
        if url.endswith("slow.yaml") and len(calls) < 3:
            raise TimeoutError("The read operation timed out")
        if url.endswith("gone.yaml"):
            raise urllib.error.HTTPError(url, 404, "Not Found", None, None)  # type: ignore[arg-type]
        return "x: 1"

    monkeypatch.setattr(generator, "_fetch_text", flaky)
    monkeypatch.setattr(generator.time, "sleep", lambda seconds: None)
    generator._fetch_shared.cache_clear()
    assert generator._fetch_shared("https://x.test/slow.yaml") == "x: 1"
    assert len(calls) == 3
    calls.clear()
    with pytest.raises(urllib.error.HTTPError):
        generator._fetch_shared("https://x.test/gone.yaml")
    assert len(calls) == 1
    generator._fetch_shared.cache_clear()


def test_a_reference_to_what_is_not_there_is_left_as_written_and_named(packs_dir, capsys):
    """Linode's bundled spec keeps its source tree's discriminator `mapping`
    (`../schemas/payment-method-credit-card.yaml`), a file no longer published:
    following it refused all 556 operations. A reference to a file, or a place in
    one, that is not there is left as written: a schema is Any, a path is not
    drafted, a mapping value is not used, and each is named for the review."""
    union = {
        "oneOf": [
            {"type": "object", "properties": {"kind": {"type": "string", "enum": ["a"]}}},
            {"type": "object", "properties": {"kind": {"type": "string", "enum": ["b"]}}},
        ],
        "discriminator": {"propertyName": "kind", "mapping": {"a": "../gone/a.yaml"}},
    }
    props = {"thing": {"$ref": "./gone.json"}, "pick": union}
    body = {"application/json": {"schema": {"type": "object", "properties": props}}}
    paths = {**_one_op(body), "/gone": {"$ref": "./gone-path.json"}}
    pack = _draft_files(packs_dir, "genleft", {"spec.json": _spec(paths)})
    assert [t.name for t in pack.TOOLS] == ["do_it"]
    out = capsys.readouterr().out
    assert "References to what is not there" in out
    for ref in ("./gone.json", "../gone/a.yaml", "./gone-path.json"):
        assert ref in out


def test_two_tags_mapping_to_one_schema_are_one_variant_taking_both(packs_dir):
    """Baserow's exporter options map `json` and `xml` to one schema, which its
    `oneOf` lists once for each: read as two members sharing both tags, the union
    drafted untagged. One member, taking either tag."""
    spec = _pets({"cat": "Cat", "dog": "Dog", "puppy": "Dog"})
    pet = spec["paths"]["/things"]["post"]["requestBody"]["content"]["application/json"]
    pet["schema"]["properties"]["pet"]["oneOf"].append({"$ref": "#/components/schemas/Dog"})
    pack = _generate(packs_dir, "gentwotags", spec)
    view = pack.do_it.llm_schema()
    for tag in ("dog", "puppy"):
        view(pet={"petType": tag, "bark": "woof"})
    with pytest.raises(pydantic.ValidationError):
        view(pet={"petType": "cat", "bark": "woof"})


def test_a_discriminator_no_member_pins_reaches_the_review(packs_dir, capsys):
    """PagerDuty's runners each take `runner_type` from an enum of both values and
    map neither, so the spec does not say whose tag is whose: a plain union, noted."""
    _generate(packs_dir, "gennopin", _pets(None, pet_type={"type": "string", "enum": ["c", "d"]}))
    out = capsys.readouterr().out
    assert "Discriminators the spec does not tie to each member" in out
    assert ".pet: petType" in out


def test_a_member_that_is_a_union_pinning_the_tag_needs_no_review(packs_dir, capsys):
    """Coda's `syncPage` is two variants told apart by `mode`, both pinning `type`:
    every member pins the tag, so the union is settled and nothing is noted."""

    def variant(tag, mode=None):
        props = {"type": {"type": "string", "enum": [tag]}, "x": {"type": "string"}}
        if mode:
            props["mode"] = {"type": "string", "enum": [mode]}
        return {"type": "object", "required": ["type"], "properties": props}

    pet = {
        "discriminator": {"propertyName": "type"},
        "oneOf": [
            variant("canvas"),
            {
                "discriminator": {"propertyName": "mode"},
                "oneOf": [variant("sync", "page"), variant("sync", "doc")],
            },
        ],
    }
    body = {"application/json": {"schema": {"type": "object", "properties": {"pet": pet}}}}
    pack = _generate(packs_dir, "gennested", _spec(_one_op(body)))
    assert "Discriminators the spec does not tie" not in capsys.readouterr().out
    view = pack.do_it.llm_schema()
    view(pet={"type": "sync", "mode": "doc"})
    for wrong in ({"type": "canvas", "mode": "doc", "x": "y"}, {"type": "sync", "mode": "x"}):
        with pytest.raises(pydantic.ValidationError):
            view(pet=wrong)


def _inherited(mapping, pet_enum=None, body_is_pet=False):
    """`Pet`, a base Cat and Dog extend with `allOf`, its `petType` telling them
    apart: OpenAPI's inheritance, with no `oneOf` anywhere."""
    pet_type = {"type": "string", **({"enum": pet_enum} if pet_enum else {})}
    discriminator = {"propertyName": "petType", **({"mapping": mapping} if mapping else {})}
    pet = {"$ref": "#/components/schemas/Pet"}
    schemas = {
        "Pet": {
            "type": "object",
            "required": ["petType"],
            "properties": {"petType": pet_type, "name": {"type": "string"}},
            "discriminator": discriminator,
        },
        "Cat": {"allOf": [pet, {"type": "object", "properties": {"meow": {"type": "string"}}}]},
        "Dog": {
            "allOf": [
                pet,
                {
                    "type": "object",
                    "required": ["bark"],
                    "properties": {"bark": {"type": "string"}},
                },
            ]
        },
    }
    schema = (
        pet
        if body_is_pet
        else {"type": "object", "properties": {"pets": {"type": "array", "items": pet}}}
    )
    return _spec(_one_op({"application/json": {"schema": schema}}), components={"schemas": schemas})


@pytest.mark.parametrize(
    "mapping, tags, own",
    [
        # No mapping: each schema's tag is its name, the base's too.
        (None, ("Cat", "Dog"), "Pet"),
        # Graph's mapping spells each tag `#` and the name: so is the base's.
        ({"#Cat": "#/components/schemas/Cat", "#Dog": "Dog"}, ("#Cat", "#Dog"), "#Pet"),
        # Tags not spelled from the names: the base's own is not known.
        ({"cat": "#/components/schemas/Cat", "dog": "Dog"}, ("cat", "dog"), None),
    ],
    ids=["implicit", "spelled", "unspelled"],
)
async def test_a_value_typed_by_a_base_may_be_any_schema_extending_it(
    packs_dir, capsys, mapping, tags, own
):
    """Dropbox Sign's form fields are a `SubFormFieldsPerDocumentBase`, whose `type`
    maps to a text, a dropdown, a checkbox: drafted as the base, a dropdown's
    `options` could not be sent, and pydantic dropped them unsent. The base is a
    value too (Graph's `timeZoneBase`, a zone by name), under the tag the spec
    spells for it; where it spells none, under any tag no other schema takes."""
    name = {None: "geninheritany", "Pet": "geninheritname", "#Pet": "geninheritspelled"}[own]
    pack = _generate(packs_dir, name, _inherited(mapping))
    out = capsys.readouterr().out
    pack.configure(api_key="k")
    view = pack.do_it.llm_schema()
    cat, dog = tags
    view(pets=[{"petType": dog, "bark": "woof"}, {"petType": cat, "meow": "m"}])
    with pytest.raises(pydantic.ValidationError):
        view(pets=[{"petType": cat, "bark": "woof"}])
    if own is not None:
        view(pets=[{"petType": own, "name": "Nemo"}])
        for wrong in ({"petType": "fish"}, {"petType": dog}):
            with pytest.raises(pydantic.ValidationError):
                view(pets=[wrong])
        assert "Bases whose own tag is any text" not in out
    else:
        view(pets=[{"petType": "fish", "name": "Nemo"}])
        assert "Bases whose own tag is any text" in out and "Pet: petType" in out
    with respx.mock() as router:
        route = router.route().mock(return_value=httpx.Response(200, json={}))
        await pack.do_it.ainvoke({"pets": [{"petType": dog, "bark": "woof", "name": "Rex"}]})
    sent = json.loads(route.calls[0].request.content)
    assert sent == {"pets": [{"petType": dog, "bark": "woof", "name": "Rex"}]}


async def test_a_body_that_is_a_base_is_the_union_of_what_extends_it(packs_dir):
    """Okta's application create takes an `Application`, whose `signOnMode` maps to
    each kind of app: its body was the base's fields, and no kind's could be sent."""
    mapping = {"cat": "#/components/schemas/Cat", "dog": "#/components/schemas/Dog"}
    pack = _generate(packs_dir, "geninheritbody", _inherited(mapping, body_is_pet=True))
    pack.configure(api_key="k")
    with respx.mock() as router:
        route = router.route().mock(return_value=httpx.Response(200, json={}))
        await pack.do_it.ainvoke({"body": {"petType": "dog", "bark": "woof"}})
    assert json.loads(route.calls[0].request.content) == {"petType": "dog", "bark": "woof"}


@pytest.mark.parametrize("composed", [False, True])
def test_a_base_keeps_the_tags_no_schema_extending_it_takes(packs_dir, composed):
    """A base whose own enum allows a value no subtype is mapped to is a member for
    that value: a `fish` is a Pet and nothing more, and stays sendable. So too when
    the base is itself composed with `allOf`, its enum in what it composes."""
    mapping = {"cat": "#/components/schemas/Cat", "dog": "#/components/schemas/Dog"}
    spec = _inherited(mapping, ["cat", "dog", "fish"])
    if composed:
        schemas = spec["components"]["schemas"]
        pet = schemas["Pet"]
        schemas["PetCore"] = {k: v for k, v in pet.items() if k != "discriminator"}
        schemas["Pet"] = {
            "allOf": [{"$ref": "#/components/schemas/PetCore"}],
            "discriminator": pet["discriminator"],
        }
    pack = _generate(packs_dir, f"geninheritrest{int(composed)}", spec)
    view = pack.do_it.llm_schema()
    view(pets=[{"petType": "fish", "name": "Nemo"}, {"petType": "dog", "bark": "woof"}])
    with pytest.raises(pydantic.ValidationError):
        view(pets=[{"petType": "fish", "bark": "woof"}])


@pytest.mark.parametrize(
    "code", [{"type": "integer"}, {"enum": [10003, 10021]}], ids=["integer", "untyped-enum"]
)
async def test_a_tag_the_mapping_spells_as_text_is_sent_as_the_property_types_it(packs_dir, code):
    """Cloudflare's errors are told apart by an integer `code` their mapping spells
    "10016", as a mapping's keys always are: pinned as written, the tag was text
    where the API holds a number. An enum with no type holds its own values."""
    schemas = {
        name: {
            "type": "object",
            "properties": {"code": code, field: {"type": "string"}},
        }
        for name, field in (("Missing", "param"), ("Invalid", "reason"))
    }
    error = {
        "oneOf": [
            {"$ref": "#/components/schemas/Missing"},
            {"$ref": "#/components/schemas/Invalid"},
        ],
        "discriminator": {
            "propertyName": "code",
            "mapping": {
                "10003": "#/components/schemas/Missing",
                "10021": "#/components/schemas/Invalid",
            },
        },
    }
    body = {"application/json": {"schema": {"type": "object", "properties": {"error": error}}}}
    pack = _generate(
        packs_dir,
        f"genintegertag{len(code)}",
        _spec(_one_op(body), components={"schemas": schemas}),
    )
    pack.configure(api_key="k")
    with pytest.raises(pydantic.ValidationError):
        pack.do_it.llm_schema()(error={"code": 10021, "param": "p"})
    with respx.mock() as router:
        route = router.route().mock(return_value=httpx.Response(200, json={}))
        await pack.do_it.ainvoke({"error": {"code": 10003, "param": "p"}})
    assert json.loads(route.calls[0].request.content) == {"error": {"code": 10003, "param": "p"}}


def test_a_mapping_the_property_cannot_hold_reaches_the_review(packs_dir, capsys):
    """A mapping to `kitty` beside a `petType` whose enum is `cat` and `dog`: which
    the API takes, the spec does not say, so the union stays plain and is named."""
    mapping = {"kitty": "#/components/schemas/Cat", "puppy": "#/components/schemas/Dog"}
    _generate(
        packs_dir,
        "genoutsideenum",
        _pets(mapping, pet_type={"type": "string", "enum": ["cat", "dog"]}),
    )
    assert ".pet: petType" in capsys.readouterr().out


def test_a_bare_name_in_another_file_names_the_entry_documents_schema(packs_dir, capsys):
    """A mapping's bare name is read in the entry document's components, as OpenAPI
    recommends, and a file that refers back to one of those names it, not a copy:
    read in the file it sat in, the name was missing, and the copy took another."""
    cat = {
        "type": "object",
        "properties": {"petType": {"type": "string"}, "meow": {"type": "string"}},
    }
    dog = {
        "type": "object",
        "properties": {"petType": {"type": "string"}, "bark": {"type": "string"}},
    }
    body = {
        "application/json": {
            "schema": {"type": "object", "properties": {"pet": {"$ref": "./pet.json"}}}
        }
    }
    files = {
        "spec.json": _spec(_one_op(body), components={"schemas": {"Cat": cat, "Dog": dog}}),
        "pet.json": {
            "oneOf": [
                {"$ref": "./spec.json#/components/schemas/Cat"},
                {"$ref": "./spec.json#/components/schemas/Dog"},
            ],
            "discriminator": {
                "propertyName": "petType",
                "mapping": {"kitty": "Cat", "puppy": "Dog"},
            },
        },
    }
    pack = _draft_files(packs_dir, "genbarename", files)
    out = capsys.readouterr().out
    assert "not there" not in out and "Cat_2" not in out
    view = pack.do_it.llm_schema()
    view(pet={"petType": "puppy", "bark": "woof"})
    with pytest.raises(pydantic.ValidationError):
        view(pet={"petType": "kitty", "bark": "woof"})


def test_a_held_operation_is_declared_as_its_path_key_and_its_own_parameters(packs_dir, capsys):
    """OpenAI keys operations as `/files?beta=true`: the comment named the path
    without its constant. An operation's parameter replaces the path's of the same
    name and place, as OpenAPI says, where the comment listed both. And notes were
    written for the tool before it was held, which was then never there."""
    body = {"multipart/form-data": {"schema": {"type": "array", "items": {"type": "string"}}}}
    own = {
        "name": "lang",
        "in": "query",
        "description": "The operation's.",
        "schema": {"type": "string"},
    }
    shared = {**own, "description": "The path's."}
    operation = _one_op(body, parameters=[own])["/things"]
    operation["post"]["x-codeSamples"] = [{"lang": "curl", "source": "curl -F file=@a"}]
    paths = {"/things/{id}?beta=true": {"parameters": [shared], **operation}}
    paths["/ping"] = _PING
    _generate(packs_dir, "genheldkey", _spec(paths))
    out = capsys.readouterr().out
    module = (packs_dir / "genheldkey" / "__init__.py").read_text()
    held = " ".join(line[2:] for line in module.splitlines() if line.startswith("# "))
    assert "POST /things/{id}?beta=true (do_it): a multipart body" in held
    declared = json.loads(held.split("Declared: ", 1)[1].split(" TOOLS", 1)[0].strip())
    assert declared["parameters"] == [own]
    # What a tool reads, not the vendor's extensions.
    assert "x-codeSamples" not in declared
    assert "Path placeholders the spec does not declare" not in out


def test_a_declaration_names_what_the_published_spec_names(packs_dir, capsys):
    """Strava's `weight` is a `$ref` to another file. Bundled, it is a schema only
    the bundled copy has, and a declaration kept for the review named that: the
    reviewer, reading the published spec, found nothing by the name."""
    params = [
        {"name": "id", "in": "path", "required": True, "schema": {"type": "string"}},
        {
            "name": "weight",
            "in": "path",
            "required": True,
            "schema": {"$ref": "./models/weight.json"},
        },
    ]
    files = {
        "spec.json": _spec(
            {
                "/things/{id}": {
                    "put": {"operationId": "doIt", "description": "Do.", "parameters": params}
                }
            }
        ),
        "models/weight.json": {"type": "number"},
    }
    _draft_files(packs_dir, "genorigin", files)
    out = capsys.readouterr().out
    assert 'Declared: {"required": true, "schema": {"$ref": "models/weight.json"}}' in out
