# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""``charter draft``: a pack drafted into the drafter's own project, and called.

``tests/test_openapi_to_pack.py`` holds what the generator writes to the
standard of a shipped pack. This is what is different outside Charter's
repository: the draft lands in ``./<pack>``, is the drafter's code rather than
Charter's (no SPDX header naming Charter's owner), imports as a top-level package,
and is a command as soon as it is written.
"""

from __future__ import annotations

import ast
import importlib
import io
import json
import sys
from pathlib import Path
from typing import List

import httpx
import keyring
import pytest
import respx

from charter.cli import main
from charter.draft import openapi as generator
from charter.draft import source_of
from charter.types.errors import CredentialError

SPEC = {
    "openapi": "3.0.3",
    "info": {"title": "Gizmos", "version": "1"},
    "servers": [{"url": "https://api.gizmos.test/v1"}],
    "components": {"securitySchemes": {"key": {"type": "http", "scheme": "bearer"}}},
    "security": [{"key": []}],
    "paths": {
        "/gizmos": {
            "get": {
                "operationId": "listGizmos",
                "summary": "List gizmos.",
                "parameters": [
                    {
                        "name": "limit",
                        "in": "query",
                        "description": "How many to return.",
                        "schema": {"type": "integer"},
                    }
                ],
                "responses": {"200": {"description": "The gizmos."}},
            }
        }
    },
}


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A project folder of the drafter's, and the drafts it imports forgotten after."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", list(sys.path))
    before = set(sys.modules)
    yield tmp_path
    for name in set(sys.modules) - before:
        if name.split(".")[0] in ("gizmos", "yamlgizmos", "qlgizmos", "tools"):
            del sys.modules[name]


def _draft(project: Path, *extra: str, pack: str = "gizmos") -> int:
    source = project / "gizmos.json"
    source.write_text(json.dumps(SPEC))
    return main(["draft", str(source), "--pack", pack, "--no-format", *extra])


def test_a_draft_lands_in_the_folder_as_the_drafters_own_package(project, capsys):
    assert _draft(project) == 0
    out = capsys.readouterr().out
    assert "Wrote 1 tools" in out
    assert "charter login gizmos, and charter gizmos to list its tools" in out

    written = {p.relative_to(project): p.read_text() for p in (project / "gizmos").rglob("*.py")}
    assert Path("gizmos/__init__.py") in written
    for path, text in written.items():
        assert "SPDX" not in text, path  # the drafter's code, not Charter's
        assert "charter.packs.gizmos" not in text, path  # it imports itself relatively
    init = written[Path("gizmos/__init__.py")]
    assert "    import gizmos\n" in init
    assert "DRAFT: written by charter draft" in init

    sys.path.insert(0, str(project))
    module = importlib.import_module("gizmos")
    assert [tool.name for tool in module.TOOLS] == ["list_gizmos"]


def test_the_draft_is_a_command_at_once(project, monkeypatch, capsys):
    _draft(project)
    monkeypatch.setenv("GIZMOS_API_KEY", "gz_test")
    with respx.mock:
        route = respx.get("https://api.gizmos.test/v1/gizmos").mock(
            return_value=httpx.Response(200, json=[{"id": 1}])
        )
        assert main(["gizmos", "list_gizmos", "--limit", "2"]) == 0
    request = route.calls.last.request
    assert request.url.params["limit"] == "2"
    assert request.headers["Authorization"] == "Bearer gz_test"


def test_a_drafted_pack_reads_what_charter_login_stored(project, monkeypatch):
    from tests.test_cli_login import MemoryKeyring

    _draft(project)
    monkeypatch.delenv("GIZMOS_API_KEY", raising=False)
    previous = keyring.get_keyring()
    keyring.set_keyring(MemoryKeyring())
    try:
        # From the folder that holds it, `charter login` knows the pack.
        monkeypatch.setattr("sys.stdin", io.StringIO("gz_stored\n"))
        assert main(["login", "gizmos"]) == 0
        assert keyring.get_password("charter-ai", "gizmos") == "gz_stored"
        with respx.mock:
            route = respx.get("https://api.gizmos.test/v1/gizmos").mock(
                return_value=httpx.Response(200, json=[])
            )
            assert main(["gizmos", "list_gizmos"]) == 0
    finally:
        keyring.set_keyring(previous)
    assert route.calls.last.request.headers["Authorization"] == "Bearer gz_stored"


def test_the_draft_is_an_mcp_server_too(project, monkeypatch, capsys):
    import charter.adapters.mcp

    _draft(project)
    served = {}
    monkeypatch.setattr(
        charter.adapters.mcp, "serve", lambda session, name: served.update(tools=session.tools)
    )
    assert main(["mcp", "--pack", "gizmos,tavily"]) == 0
    assert "gizmos_list_gizmos" in served["tools"]
    assert len(served["tools"]) > 1  # beside a shipped pack's
    assert "from gizmos, tavily over MCP" in capsys.readouterr().err
    # The folder is a place to find the pack, not one the server's own imports are
    # looked for in: a project with an `mcp/` package would otherwise be served by it.
    assert str(project) not in sys.path


def test_a_server_is_refused_a_folder_that_is_no_pack(project, capsys):
    (project / "notes").mkdir()
    (project / "tools").mkdir()
    (project / "tools" / "__init__.py").write_text("")
    # No package, a package with no TOOLS, and an installed module.
    for name, said in (
        ("notes", "invalid pack: 'notes'"),
        ("tools", "it has no TOOLS"),
        ("os", "invalid pack: 'os'"),
    ):
        with pytest.raises(SystemExit) as refused:
            main(["mcp", "--pack", name])
        assert refused.value.code == 2
        assert said in capsys.readouterr().err


def test_a_second_draft_will_not_erase_the_review(project, capsys):
    assert _draft(project) == 0
    with pytest.raises(SystemExit) as refused:
        _draft(project)
    assert "would erase its review" in str(refused.value.code)
    assert _draft(project, "--force") == 0


def test_a_spec_published_as_yaml_is_read_through_the_extra(project):
    import yaml

    source = project / "gizmos.yaml"
    source.write_text(yaml.safe_dump(SPEC))
    code = main(["draft", str(source), "--pack", "yamlgizmos", "--no-format"])
    assert code == 0
    assert (project / "yamlgizmos" / "__init__.py").is_file()


def test_in_charters_repository_a_draft_is_a_shipped_pack(tmp_path):
    """The script's defaults: the header every source file carries, and charter.packs."""
    source = tmp_path / "gizmos.json"
    source.write_text(json.dumps(SPEC))
    out = tmp_path / "packs" / "gizmos"
    assert generator.main([str(source), "--pack", "gizmos", "--out", str(out), "--no-format"]) == 0
    init = (out / "__init__.py").read_text()
    assert init.startswith(generator.HEADER)
    assert generator.HEADER.startswith("# SPDX-FileCopyrightText: ")
    assert "    from charter.packs import gizmos\n" in init
    assert "DRAFT: written by scripts/openapi_to_pack.py" in init


SCHEMA = """
type Query {
  "List gizmos."
  gizmos(first: Int, after: String): GizmoConnection!
}
type GizmoConnection { nodes: [Gizmo!]! pageInfo: PageInfo! }
type PageInfo { hasNextPage: Boolean! endCursor: String }
type Gizmo { id: ID! name: String! }
"""


def test_a_graphql_schema_is_drafted_by_the_graphql_drafter(project, monkeypatch, capsys):
    (project / "gizmos.graphql").write_text(SCHEMA)
    argv = ["draft", "--pack", "qlgizmos", "gizmos.graphql", "--no-format"]
    assert main([*argv, "--endpoint", "https://api.gizmos.test/graphql"]) == 0
    assert "charter login qlgizmos, and charter qlgizmos" in capsys.readouterr().out
    for path in (project / "qlgizmos").rglob("*.py"):
        assert "SPDX" not in path.read_text(), path

    monkeypatch.setenv("QLGIZMOS_API_KEY", "ql_test")
    with respx.mock:
        route = respx.post("https://api.gizmos.test/graphql").mock(
            return_value=httpx.Response(
                200, json={"data": {"gizmos": {"nodes": [], "pageInfo": {"hasNextPage": False}}}}
            )
        )
        assert main(["qlgizmos", "gizmos", "--first", "2"]) == 0
    body = json.loads(route.calls.last.request.content)
    assert body["variables"] == {"first": 2}
    assert body["query"].lstrip().startswith("query")


@pytest.mark.parametrize(
    ("argv", "source"),
    [
        (["schema.graphql", "--pack", "x"], "schema.graphql"),
        (["--pack", "x", "schema.graphql"], "schema.graphql"),
        (["--pack=x", "--only", "issues", "https://api.test/graphql"], "https://api.test/graphql"),
        (["--reference-url", "https://docs.test/graphql/{slug}", "spec.json"], "spec.json"),
        (["--help"], None),
    ],
)
def test_the_source_is_found_wherever_it_is_given(argv, source):
    assert source_of(argv) == source


def _private_imports(path: Path) -> List[str]:
    """Imports of a Charter module or name whose own name says it is private."""
    found = []
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("charter"):
            parts = node.module.split(".")
            names = [alias.name for alias in node.names]
            if any(part.startswith("_") for part in parts) or any(
                name.startswith("_") for name in names
            ):
                found.append(f"{path.name}: from {node.module} import {', '.join(names)}")
    return found


def test_a_draft_imports_nothing_private_from_charter(project):
    """A draft lives in someone else's project, so a renamed internal would break it."""
    _draft(project)
    (project / "gizmos.graphql").write_text(SCHEMA)
    main(["draft", "gizmos.graphql", "--pack", "qlgizmos", "--no-format",
          "--endpoint", "https://api.gizmos.test/graphql"])  # fmt: skip
    drafted = [*(project / "gizmos").rglob("*.py"), *(project / "qlgizmos").rglob("*.py")]
    assert drafted
    assert [hit for path in drafted for hit in _private_imports(path)] == []


async def test_a_drafted_packs_errors_name_its_own_module(project):
    _draft(project)
    sys.path.insert(0, str(project))
    module = importlib.import_module("gizmos")
    with pytest.raises(CredentialError) as missing:
        await module.list_gizmos.ainvoke()
    assert "gizmos has no credentials. Either call gizmos.configure(" in str(missing.value)
    assert missing.value.docs is None  # no page of Charter's is about it


def test_graphql_forces_the_graphql_drafter_for_an_endpoint_that_does_not_say_so(monkeypatch):
    import charter.draft as drafting

    seen = []
    monkeypatch.setattr(drafting.graphql, "main", lambda argv, **kw: seen.append(argv) or 0)
    assert drafting.main(["https://api.example.com/v1/query", "--pack", "x", "--graphql"]) == 0
    assert seen == [["https://api.example.com/v1/query", "--pack", "x"]]


def test_a_draft_named_as_a_shipped_pack_is_warned_about(project, capsys):
    assert _draft(project, pack="stripe") == 0
    assert "stripe is also a shipped pack" in capsys.readouterr().err
