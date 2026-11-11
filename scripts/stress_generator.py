#!/usr/bin/env python
"""Draft real specs with ``openapi_to_pack.py`` and hold each draft to three things.

The generator's own tests run it on small specs written to exercise one construct
each. This runs it on the vendors' specs: every Google discovery document below,
the OpenAPI spec each shipped pack declares in ``SPEC_URL``, and Microsoft
Graph's with ``--graph``. Run it before a release, and after changing the
generator. Each spec is fetched once and kept in ``--cache``; the drafts are
written to a scratch directory and removed.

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

The GraphQL packs' schemas (Linear's, Shopify's) are drafted whole with
``graphql_to_pack.py`` and held to the same three.

A run of all of them takes about five minutes. It needs the network to fetch a
spec the cache does not hold; nothing else does.

Usage::

    uv run python scripts/stress_generator.py
    uv run python scripts/stress_generator.py gmail stripe
    uv run python scripts/stress_generator.py --graph --sample 2000
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import importlib
import io
import json
import random
import shutil
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

import compare_pack_to_spec as drift  # noqa: E402
import graphql_schema  # noqa: E402
import graphql_to_pack  # noqa: E402
import openapi_to_pack  # noqa: E402
from tests._wire_sample import call_everything  # noqa: E402

import charter.packs  # noqa: E402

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


def fetch_graphql(name: str, url: str, cache: Path) -> Path:
    """The schema, cached as a schema file or as an introspection result."""
    if url.lower().endswith((".graphql", ".gql")):
        return fetch(name, url, cache)
    target = cache / f"{name}.json"
    if not target.exists():
        body = json.dumps({"query": graphql_schema.INTROSPECTION_QUERY}).encode()
        request = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json", "User-Agent": "stress_generator"},
        )
        with urllib.request.urlopen(request, timeout=900) as response:  # noqa: S310
            target.write_bytes(response.read())
    return target


def check_graphql(name: str, spec: Path, scratch: Path, sample: Optional[int]) -> List[str]:
    """Every problem with the GraphQL draft of ``spec``."""
    module = f"stress{name}"
    endpoint = GRAPHQL_PACKS[name.removesuffix("graphql")]
    source = str(spec) if spec.suffix == ".json" else str(spec.with_suffix(".graphql"))
    if spec.suffix != ".json" and not Path(source).exists():
        shutil.copy(spec, source)
    argv = [source, "--pack", module, "--out", str(scratch / module), "--endpoint", endpoint]
    with contextlib.redirect_stdout(io.StringIO()):
        if graphql_to_pack.main([*argv, "--no-format", "--force"]) != 0:
            return ["the drafter refused the schema"]
    importlib.invalidate_caches()
    pack = importlib.import_module(f"charter.packs.{module}")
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

    problems = asyncio.run(call_all())
    report = drift.Report(module, source, None)
    drift.compare_graphql(report, list(pack.TOOLS), graphql_schema.load_schema(source))
    problems += [
        f"self-compare, {section}: {line}"
        for section, lines in report.findings.items()
        for line in lines
    ]
    print(f"  {len(pack.TOOLS)} tools drafted, {len(tools)} called", end="")
    return problems


def specs(graph: bool) -> Dict[str, str]:
    found = dict(GOOGLE)
    for pack in OPENAPI_PACKS:
        found[pack] = importlib.import_module(f"charter.packs.{pack}").SPEC_URL
    if graph:
        found["graph"] = importlib.import_module("charter.packs.outlook").SPEC_URL
    return found


def fetch(name: str, url: str, cache: Path) -> Path:
    target = cache / f"{name}.spec"
    if not target.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "stress_generator"})
        with urllib.request.urlopen(request, timeout=600) as response:  # noqa: S310
            target.write_bytes(response.read())
    return target


def check(name: str, spec: Path, scratch: Path, sample: Optional[int]) -> List[str]:
    """Every problem with the draft of ``spec``, as lines to print."""
    module = f"stress{name}"
    argv = [str(spec), "--pack", module, "--out", str(scratch / module), "--no-format", "--force"]
    with contextlib.redirect_stdout(io.StringIO()):
        if openapi_to_pack.main(argv) != 0:
            return ["the generator refused the spec"]
    importlib.invalidate_caches()
    pack = importlib.import_module(f"charter.packs.{module}")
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

    problems = asyncio.run(call_all())
    report = drift.compare(module, str(spec))
    problems += [
        f"self-compare, {section}: {line}"
        for section, lines in report.findings.items()
        for line in lines
    ]
    print(f"  {len(pack.TOOLS)} tools drafted, {len(tools)} called", end="")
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
        default=str(Path(tempfile.gettempdir()) / "charter-stress"),
        help="Where fetched specs are kept between runs.",
    )
    args = parser.parse_args(argv)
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
                if name in graphql_specs():
                    spec = fetch_graphql(name, url, cache)
                    problems = check_graphql(name, spec, scratch, args.sample)
                else:
                    problems = check(name, fetch(name, url, cache), scratch, args.sample)
            except Exception as exc:  # noqa: BLE001 - one spec's failure is reported, not fatal
                problems = [f"{type(exc).__name__}: {exc}"[:300]]
            print(f" ({time.time() - started:.0f}s)")
            for line in problems[:10]:
                print(f"    - {line}")
            if len(problems) > 10:
                print(f"    ... and {len(problems) - 10} more")
            failed += bool(problems)
    finally:
        charter.packs.__path__.remove(str(scratch))
        shutil.rmtree(scratch, ignore_errors=True)
    print(f"\n{len(chosen) - failed} of {len(chosen)} drafts held.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
