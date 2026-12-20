#!/usr/bin/env python
"""Draft real specs with ``openapi_to_pack.py`` and hold each draft to three things.

The generator's own tests run it on small specs written to exercise one construct
each. This runs it on the vendors' specs: every Google discovery document below,
the OpenAPI spec each shipped pack declares in ``SPEC_URL``, one spec for each
kind of input that once broke a draft, and Microsoft Graph's with ``--graph``.
Run it before a release, and after changing the generator. Each spec is fetched
once and kept in ``--cache``; the drafts are written to a scratch directory and
removed.

Each draft must:

* **draft and import**: no spec in the list may crash the generator or produce
  Python that does not load;
* **send what it is given**: every tool, called offline with every field filled,
  sends no value as Python's text and raises nothing before the request but its
  own rules (``tests/_wire_sample.py``, the same check the conformance suite
  makes of the shipped packs);
* **match its own spec**: ``compare_pack_to_spec.py`` comparing the draft with the
  spec it was drafted from finds nothing, so whatever it reports for a shipped
  pack is the vendor's change or the review's, never the script's.

A spec the generator refuses with a reason counts as held: a broken spec should
be refused, and the reason is printed for the reader to judge. A file the spec
names that could not be read does not: a run that did not read its input checked
nothing. An operation a draft holds for the review is counted in the output.

The GraphQL packs' schemas (Linear's, Shopify's) are drafted whole with
``graphql_to_pack.py`` and held to the same three, and a tool that pages must
select what it pages by.

``--corpus scripts/stress_corpus.json`` runs a wider set instead: the vendor's
own spec for 220 APIs, the first 100 chosen from Composio's toolkit list, and 100
of Google's discovery documents. It took 51 minutes on a 2016 dual-core laptop.
``--corpus scripts/stress_corpus_graphql.json`` runs 52 GraphQL schemas the same
way: 13 files vendors publish (GitHub's, Saleor's, Monday's) and 39 public
endpoints, introspected (GitLab's, Atlassian's, Entur's); about 25 minutes, 11 of
them Atlassian's 5,023 tools. Each entry keeps the sha256 of the copy last run,
and a run says which have moved since; Google's move daily. Read what fails by
kind and fix each kind once in the drafter, with a test; for OpenAPI, add a spec
of that kind to ``REGRESSIONS``.

The regular set takes about five minutes. It needs the network to fetch a
spec the cache does not hold; nothing else does.

Usage::

    uv run python scripts/stress_generator.py
    uv run python scripts/stress_generator.py gmail stripe
    uv run python scripts/stress_generator.py --graph --sample 2000
    uv run python scripts/stress_generator.py --corpus scripts/stress_corpus.json
    uv run python scripts/stress_generator.py --corpus scripts/stress_corpus_graphql.json
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import hashlib
import importlib
import io
import json
import random
import re
import shutil
import sys
import tempfile
import time
import typing
import urllib.parse
import urllib.request
import warnings
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

import compare_pack_to_spec as drift  # noqa: E402
from pydantic import BaseModel  # noqa: E402
from tests._wire_sample import call_everything, selected_paths  # noqa: E402

import charter.packs  # noqa: E402
from charter.draft import graphql as graphql_to_pack  # noqa: E402
from charter.draft import graphql_schema  # noqa: E402
from charter.draft import openapi as openapi_to_pack  # noqa: E402

# Google's discovery documents, by the name each draft is given. The shipped
# Google packs' own APIs, and a spread of the rest: the largest (Vertex AI), the
# deepest (BigQuery), the one with media uploads (Drive).
GOOGLE = {
    "gmail": "https://gmail.googleapis.com/$discovery/rest?version=v1",
    "gcalendar": "https://calendar-json.googleapis.com/$discovery/rest?version=v3",
    "gsheets": "https://sheets.googleapis.com/$discovery/rest?version=v4",
    "gdocs": "https://docs.googleapis.com/$discovery/rest?version=v1",
    "gdrive": "https://www.googleapis.com/discovery/v1/apis/drive/v3/rest",
    "gforms": "https://forms.googleapis.com/$discovery/rest?version=v1",
    "storage": "https://www.googleapis.com/discovery/v1/apis/storage/v1/rest",
    "youtube": "https://www.googleapis.com/discovery/v1/apis/youtube/v3/rest",
    "people": "https://www.googleapis.com/discovery/v1/apis/people/v1/rest",
    "chat": "https://www.googleapis.com/discovery/v1/apis/chat/v1/rest",
    "bigquery": "https://www.googleapis.com/discovery/v1/apis/bigquery/v2/rest",
    "pubsub": "https://www.googleapis.com/discovery/v1/apis/pubsub/v1/rest",
    "run": "https://run.googleapis.com/$discovery/rest?version=v2",
    "vertex": "https://aiplatform.googleapis.com/$discovery/rest?version=v1",
}

# The shipped packs drafted from an OpenAPI spec, read from their own SPEC_URL.
# Linear's and Shopify's are GraphQL (GRAPHQL_PACKS, below) and Slack's is none;
# Outlook's is Graph's, which is large enough to be an option.
OPENAPI_PACKS = (
    "github",
    "notion",
    "luma",
    "elevenlabs",
    "firecrawl",
    "granola",
    "tavily",
    "stripe",
)

# One vendor spec for each kind of input that once broke a draft, pinned to a
# commit so the shape cannot leave the set when the vendor tidies its file. Each
# kind also has a small spec in tests/test_openapi_to_pack.py; these are the real
# thing, run with the rest.
_RAW = "https://raw.githubusercontent.com"
REGRESSIONS = {
    # Path keys that carry a query string: `/responses?beta=true`.
    "openai": f"{_RAW}/openai/openai-openapi/ce5f4b535b105acd27ca1473c8906d85207cb0cc/openapi.yaml",
    # A path parameter the path spells another way, and a placeholder never declared.
    "miro": f"{_RAW}/miroapp/api-clients/1c61f315e70ce8af6326d33c857fd0229541230f/packages/generator/spec.json",
    # A spec published as several files, `paths` itself one of them.
    "splitwise": f"{_RAW}/splitwise/api-docs/f7bdbe2d639b74c649ad3971d68bc4b5262cbb2c/splitwise.yaml",
}


# The GraphQL packs, drafted from their own SPEC_URL and posting to the endpoint
# each pack calls.
GRAPHQL_PACKS = {
    "linear": "https://api.linear.app/graphql",
    "shopify": "https://example.myshopify.com/admin/api/2026-07/graphql.json",
}


def graphql_specs() -> Dict[str, str]:
    return {
        f"{pack}graphql": importlib.import_module(f"charter.packs.{pack}").SPEC_URL
        for pack in GRAPHQL_PACKS
    }


def fetch_graphql(
    name: str, url: str, cache: Path, headers: Optional[Dict[str, str]] = None, sdl: bool = False
) -> Path:
    """The schema, cached as a schema file or as an introspection result: ``url`` is
    a schema file (``sdl``, or named so) or the endpoint, which is introspected."""
    if sdl or urllib.parse.urlsplit(url).path.lower().endswith((".graphql", ".gql", ".graphqls")):
        return fetch(name, url, cache)
    target = cache / f"{name}-{hashlib.sha256(url.encode()).hexdigest()[:12]}.json"
    if not target.exists():
        answer = graphql_schema.introspect(url, headers=headers)
        target.write_text(json.dumps(answer), encoding="utf-8")
    return target


# The most models one tool's arguments may reach for the check to build its view
# (the `_LLM` models a schema shows the model). Pydantic gives every model in a
# cycle a validator of the whole cycle, so the cost is quadratic: PokeAPI's filters
# put 756 models behind each tool and passed 4 GB before one view was built. The
# largest the GraphQL corpus otherwise holds is Wix's 250, then DeSo's 187.
_LARGEST_VIEW = 500


def models_reached(model: type, limit: int) -> int:
    """How many models ``model``'s fields reach, itself included, counted to just
    past ``limit``."""
    seen: set = set()
    stack = [model]
    while stack and len(seen) <= limit:
        current = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        for info in current.model_fields.values():
            annotations = [info.annotation]
            while annotations:
                annotation = annotations.pop()
                if isinstance(annotation, type) and issubclass(annotation, BaseModel):
                    stack.append(annotation)
                else:
                    annotations += list(typing.get_args(annotation))
    return len(seen)


def check_graphql(
    name: str, spec: Path, scratch: Path, sample: Optional[int], endpoint: str
) -> List[str]:
    """Every problem with the GraphQL draft of ``spec``, whose tools post to ``endpoint``."""
    module = f"stress{name}"
    source = str(spec) if spec.suffix == ".json" else str(spec.with_suffix(".graphql"))
    if spec.suffix != ".json" and not Path(source).exists():
        shutil.copy(spec, source)
    argv = [source, "--pack", module, "--out", str(scratch / module), "--endpoint", endpoint]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            status = graphql_to_pack.main([*argv, "--no-format", "--force"])
    except SystemExit as refusal:
        if not isinstance(refusal.code, str):
            return [f"the drafter exited with {refusal.code}"]
        # Refused, saying why (Playbooks deprecates every field): for the reader.
        print(f"  refused: {refusal.code}"[:300], end="")
        return []
    if status != 0:
        return ["the drafter refused the schema"]
    importlib.invalidate_caches()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        pack = importlib.import_module(f"charter.packs.{module}")
    loading = [
        f"warns on import: {w.category.__name__}: {w.message}"[:240]
        for w in caught
        if issubclass(w.category, (SyntaxWarning, UserWarning))
    ]
    pack.configure(api_key="stress")
    tools = list(pack.TOOLS)
    if sample is not None and len(tools) > sample:
        tools = random.Random(7).sample(tools, sample)

    called = []

    async def call_all() -> List[str]:
        problems = []
        for tool in tools:
            if models_reached(tool.args_schema, _LARGEST_VIEW) > _LARGEST_VIEW:
                problems.append(
                    f"{tool.name}: over {_LARGEST_VIEW} models reach it, too many for a view "
                    "to be built (narrow it with keep/drop)"
                )
                continue
            _sent, found = await call_everything(tool)
            called.append(tool)
            problems += [f"{tool.name} {p}" for p in found]
            # What it pages by must come back: the conformance suite's rule.
            paging = tool.pagination
            if paging is not None and isinstance(tool.static_body, dict):
                paths = selected_paths(str(tool.static_body.get("query", "")))
                problems += [
                    f"{tool.name} pages by {field!r}, which its document does not select"
                    for field in (paging.cursor_field, paging.more_field)
                    if field and field not in paths
                ]
        return problems

    problems = loading + asyncio.run(call_all())
    report = drift.Report(module, source, None)
    drift.compare_graphql(report, list(pack.TOOLS), graphql_schema.load_schema(source))
    problems += [
        f"self-compare, {section}: {line}"
        for section, lines in report.findings.items()
        for line in lines
    ]
    print(f"  {len(pack.TOOLS)} tools drafted, {len(called)} called", end="")
    return problems


def specs(graph: bool) -> Dict[str, str]:
    found = dict(GOOGLE)
    for pack in OPENAPI_PACKS:
        found[pack] = importlib.import_module(f"charter.packs.{pack}").SPEC_URL
    found.update(REGRESSIONS)
    if graph:
        found["graph"] = importlib.import_module("charter.packs.outlook").SPEC_URL
    return found


def fetch(name: str, url: str, cache: Path) -> Path:
    # Keyed by the URL too: the corpus's `openai` is the spec's newest copy and
    # REGRESSIONS' a pinned one, and one cache holds both.
    target = cache / f"{name}-{hashlib.sha256(url.encode()).hexdigest()[:12]}.spec"
    if not target.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "stress_generator"})
        with urllib.request.urlopen(request, timeout=600) as response:  # noqa: S310
            target.write_bytes(response.read())
    return target


def read_corpus(path: str) -> Dict[str, Dict[str, Any]]:
    """A corpus file's specs by name: each a ``url`` and the ``sha256`` of the copy
    last run, so a run can say when a vendor's file has moved. A GraphQL schema also
    has the ``endpoint`` its tools post to; its ``url`` is a schema file, ``"sdl":
    true`` where its name does not say so (Monday's), or the endpoint itself, sent
    the introspection query with any ``headers`` it asks for (Entur's client name)."""
    return {entry["name"]: entry for entry in json.loads(Path(path).read_text())}


def check(
    name: str, spec: Path, scratch: Path, sample: Optional[int], base: Optional[str] = None
) -> List[str]:
    """Every problem with the draft of ``spec``, as lines to print; ``base`` is the
    URL the cached ``spec`` came from, which its references resolve from."""
    module = f"stress{name}"
    argv = [str(spec), "--pack", module, "--out", str(scratch / module), "--no-format", "--force"]
    argv += ["--base", base] if base else []
    printed = io.StringIO()
    try:
        with contextlib.redirect_stdout(printed):
            status = openapi_to_pack.main(argv)
    except SystemExit as refusal:
        if not isinstance(refusal.code, str):
            return [f"the generator exited with {refusal.code}"]
        if refusal.code.startswith("Could not read"):
            # A file the spec names that did not come: a timeout or a 429 as often
            # as a broken spec, and a run that did not read its input checked
            # nothing. Retried, or decided, never passed.
            return [refusal.code[:300]]
        # A spec the generator cannot draft is refused, saying why, which is the
        # right answer to a broken one: printed for the reader to judge.
        print(f"  refused: {refusal.code}"[:300], end="")
        return []
    if status != 0:
        return ["the generator refused the spec"]
    importlib.invalidate_caches()
    # A draft that warns as it loads is not clean: GitLab's escapes were a
    # SyntaxWarning, an error in a later Python, and Infisical's field `register`
    # a UserWarning while its default became a bound method. Both drafted and sent.
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        pack = importlib.import_module(f"charter.packs.{module}")
    loading = [
        f"warns on import: {w.category.__name__}: {w.message}"[:240]
        for w in caught
        if issubclass(w.category, (SyntaxWarning, UserWarning))
    ]
    pack.configure(api_key="stress")
    tools = list(pack.TOOLS)
    if sample is not None and len(tools) > sample:
        tools = random.Random(7).sample(tools, sample)

    async def call_all() -> List[str]:
        problems = []
        for tool in tools:
            _sent, found = await call_everything(tool)
            problems += [f"{tool.name} {p}" for p in found]
        return problems

    problems = loading + asyncio.run(call_all())
    report = drift.compare(module, str(spec), base=base)
    problems += [
        f"self-compare, {section}: {line}"
        for section, lines in report.findings.items()
        for line in lines
    ]
    # An operation the generator holds for the review is in no tool: said, so a
    # change that holds more than it should shows (one held three tools that send).
    held = re.search(
        r"Operations not drafted \(in the module, for the review\) \((\d+)\)", printed.getvalue()
    )
    print(
        f"  {len(pack.TOOLS)} tools drafted, {len(tools)} called"
        + (f", {held.group(1)} held for review" if held else ""),
        end="",
    )
    return problems


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("names", nargs="*", help="Specs to run, by name; all by default.")
    parser.add_argument("--graph", action="store_true", help="Add Microsoft Graph's spec.")
    parser.add_argument(
        "--sample", type=int, help="Call at most this many tools of a draft (Graph has 18,000)."
    )
    parser.add_argument(
        "--cache",
        # Not the temporary directory, which a restart empties: a corpus run then
        # fetched every spec again, and drafted the vendors' newer copies.
        default=str(Path.home() / ".cache" / "charter-stress"),
        help="Where fetched specs are kept between runs (default ~/.cache/charter-stress).",
    )
    parser.add_argument(
        "--corpus",
        help="Run the specs a JSON file lists instead: a name, a url and a sha256 each.",
    )
    args = parser.parse_args(argv)
    corpus = read_corpus(args.corpus) if args.corpus else {}
    if corpus:
        every = {name: entry["url"] for name, entry in corpus.items()}
    else:
        every = {**specs(args.graph or "graph" in args.names), **graphql_specs()}
    unknown = [n for n in args.names if n not in every]
    if unknown:
        parser.error(f"no spec named {', '.join(unknown)}; the names are {', '.join(every)}")
    chosen = {n: u for n, u in every.items() if not args.names or n in args.names}
    cache = Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix="stress_generator_"))
    charter.packs.__path__.append(str(scratch))
    failed = 0
    try:
        for name, url in chosen.items():
            started = time.time()
            print(f"{name}:", end="", flush=True)
            try:
                entry = corpus.get(name, {})
                if entry.get("endpoint") or (name in graphql_specs() and not corpus):
                    endpoint = entry.get("endpoint") or GRAPHQL_PACKS[name.removesuffix("graphql")]
                    spec = fetch_graphql(
                        name, url, cache, entry.get("headers"), bool(entry.get("sdl"))
                    )
                    if entry and hashlib.sha256(spec.read_bytes()).hexdigest() != entry["sha256"]:
                        print(" (changed since the corpus was last run)", end="")
                    problems = check_graphql(name, spec, scratch, args.sample, endpoint)
                else:
                    spec = fetch(name, url, cache)
                    if name in corpus:
                        digest = hashlib.sha256(spec.read_bytes()).hexdigest()
                        if digest != corpus[name]["sha256"]:
                            print(" (changed since the corpus was last run)", end="")
                    problems = check(name, spec, scratch, args.sample, base=url)
            except Exception as exc:  # noqa: BLE001 - one spec's failure is reported, not fatal
                problems = [f"{type(exc).__name__}: {exc}"[:300]]
            print(f" ({time.time() - started:.0f}s)")
            for line in problems[:10]:
                print(f"    - {line}")
            if len(problems) > 10:
                print(f"    ... and {len(problems) - 10} more")
            failed += bool(problems)
            # A draft is imported to be called: let it go before the next one, or
            # a corpus of 320 holds every one of them at once.
            drafted = f"charter.packs.stress{name}"
            for loaded in [m for m in sys.modules if m.split(".")[:3] == drafted.split(".")]:
                del sys.modules[loaded]
    finally:
        charter.packs.__path__.remove(str(scratch))
        shutil.rmtree(scratch, ignore_errors=True)
    print(f"\n{len(chosen) - failed} of {len(chosen)} drafts held.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
