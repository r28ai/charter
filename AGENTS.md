# AGENTS.md

Instructions for a coding agent working in this repository.

## What this library is

Charter turns an API endpoint into a Pydantic schema. The schema says where each field
goes on the wire (`Path`/`Query`/`Body`), how it is encoded (`Format`), who may see
it (`Mode`), how its key is spelled (`Case`), and what the model is told about it
beyond the API's own description (`Gloss`). A deterministic runtime does the
rest. There is no LLM inside Charter and no network call except the one the schema
describes, and the spec URL `charter draft` is handed.

The packs under `src/charter/packs/` are examples of the result: any HTTP API is
declared the same way, with [the skill](skills/declaring-charter-tools/SKILL.md).

## Rules

1. **Core dependencies are pydantic and httpx. That is the whole budget.**
   Anything else lives behind an extra, under `src/charter/adapters/`.
   `tests/test_package.py` enforces this per-module; if you need a third
   dependency, the answer is almost always a stdlib implementation.
2. **No telemetry, ever.** No analytics, no version checks, no phone-home. The
   only network calls are the API calls the user defined.
3. **No secrets in the repo.** No `.env`, no tokens in tests, no real user data in
   fixtures. Every test runs offline against `respx`.
4. **Type-checked and tested.** `uv run pytest -n auto`, `uv run ruff check src
   tests examples`, and `uv run pyright --project . --pythonpath .venv/bin/python
   src` must all be clean before you are done. While working, run the test file
   for what you changed (`uv run pytest tests/test_wire_contract.py`); the whole
   suite, one worker per core, once at the end. `--project .` is not optional: pyright
   walks *up* from the working directory for a config file, so a
   `pyrightconfig.json` in any parent silently replaces this project's settings.
   One in the r28 monorepo turned `reportArgumentType` off for two weeks of
   Charter development, and the 55 errors it was hiding only surfaced when the
   tree was copied somewhere else.
5. **Python floor is 3.10.** Test against it if you touch typing.
6. **Never widen egress silently.** `Mode("response_only")` / `Mode("disabled")`
   fields must stay absent from the generated LLM schema at every nesting depth —
   that guarantee is what `egress.py` reports and what `tests/test_egress.py`
   pins. A change that lets a withheld field reach the model is a breaking change
   to the product's central claim, not a schema tweak.

## Layout

```
src/charter/
  types/       markers, semantic types, protobuf models, errors
  transforms/  the Format registry and its built-ins
  execution/   casing, http, schema generation, validation, executor
  tool.py      the framework-free Tool
  factories.py api_key_tool_factory, oauth_tool_factory
  auth/        the whole of authentication, and the only place it lives:
               credentials.py (CredentialProvider + shipped providers),
               oauth.py (OAuth2Server/Client, Revocation), flow.py
               (OAuth2Flow), revocation.py (revoke_token), scopes.py
               (AnyOf, Kind, Unavailable, scopes_for), refusals.py
               (ScopeRefusal, read into InsufficientScope).
               Import from `charter.auth`; nothing here is re-exported
               from `charter`.
  egress.py    the egress map — what each tool can expose to the model
  derive.py    projections — Tool.derived's keep/drop/pin, resolved by path
  types/envelope.py    Envelope — how an API reports failure inside a 200
  types/pagination.py  Pagination — where an API keeps its cursor
  text.py      decode_base64url / html_to_text, for response handlers
  mcp.py       the `charter-mcp` command
  cli/         the `charter` command: a pack's tools as commands (tools.py),
               `charter login`'s store (store.py), Google's consent (consent.py)
  draft/       `charter draft`: openapi.py and graphql.py (with graphql_schema.py),
               chosen by the source; scripts/openapi_to_pack.py and
               scripts/graphql_to_pack.py run them with this repo's defaults
  adapters/    openai, langchain, mcp, keychain (`charter login`), yaml_spec
               (`charter draft` on YAML)  (extras)
  packs/       gmail, gcalendar, gsheets, gdocs, gdrive, gforms, slack, github,
               stripe, linear, shopify, firecrawl, notion, granola, tavily,
               outlook, luma, elevenlabs (generated: scripts/openapi_to_pack.py)
```

## Common tasks

**A form-encoded API (Stripe, Twilio, OAuth2 token endpoints).** Set
`body_format="form"` on the factory — do not hand-encode a body. How it spells a
list is `array_format`, one setting for the query and every urlencoded or
multipart body: `"repeat"` (`a=x&a=y`, Google, FastAPI), `"bracket"`
(`a[0]=x`, Stripe), or a list joined into one value, `"comma"` (`a=x,y`, Graph's
`$select`), `"space"` or `"pipe"`. A list in a path is always comma-joined.

**An endpoint that takes a file.** `body_format="multipart"`, and the file field
is `Annotated[Upload, Body(), FromContext()]`: the host passes the bytes in
`context=` per call, and the model never sees the field. A model cannot hold a
recording, and offering it a `content` string to fill invites an invented one —
which is why a tool with an `Upload` that is not `FromContext()` is refused when
it is built. Never fetch a URL for the file inside Charter: that is a network
call the schema does not describe.

**A value the host decides per call** (an idempotency key, a tenant or
connected-account selector). That is `ainvoke(args, headers={...})` — not a schema
field, and not something Charter generates. See [docs/tools/wire-contract.md](docs/tools/wire-contract.md).

**A rule that depends on whom the agent acts for** ("only this customer's
orders", "no write before they're verified", "no change without their
confirmation"). Declare the fact as a field marked `FromContext()`, and the host
passes it per call as `ainvoke(args, context={...})`; the rule reads
`self.customer_id` on a `model_validator`. A required one the host leaves out is a
`ContextError` before any rule runs, so the rule cannot be written to fail open,
and there is no list of keys to keep in step with it. Add `Query()` (or another
location) and it is also sent: a pin whose value arrives per call. Never a schema
field the model fills in (it would be vouching for itself), and never a
module-level `ContextVar` a validator reaches for: that is ambient state. The
τ²-bench harness did that once, before `context` existed, and now passes its
session as `context` instead; `harness/bench/tau/replay_rules.py` replays the
recorded runs through it to show no refusal moved. `info.context` is for a rule
on a nested model, which cannot see its parent's fields, or for a live object a
rule reads, as the harness's session is.

**An argument the model decides that the API takes as a header** (Graph's
`Prefer: odata.maxpagesize`). That *is* a schema field: mark it
`Header("Prefer", template="odata.maxpagesize={}")`. Do not route it through a
`Query()` field that `build_request` deletes and re-sends as a header — the docs
list it as a query parameter and the next reader has to find the override.

**An OAuth token the API reads from its own header** (Shopify's
`X-Shopify-Access-Token`). Set `token_header` on `oauth_tool_factory`. Do not
move the token into `api_key_headers`: those are resolved synchronously and
cannot wait on a renewal.

**A pack whose credential is an API key.** Build it on `oauth_tool_factory`
with a `DeferredCredentialProvider`, and have `configure()` call
`configure_key_or_provider` (`packs/_config.py`) so it takes `api_key=` or
`credential_provider=`. A key held in `api_key_headers` is one key for the
process, which no application serving its own users can use.

**One operation at several paths** (Graph's `/me/messages` and
`/me/mailFolders/{id}/messages`, GitLab's `/issues` and `/projects/:id/issues`).
One tool: give `url_template` the routes most specific first and make the scope
an optional `Path()` field. The runtime calls the first route the arguments
fill, and the model never sees a URL. Two near-identical tools make the model
choose the URL. See [routes](docs/tools/wire-contract.md#routes).

**One operation, two body formats** (Graph's `sendMail`, JSON or base64 MIME).
One tool: mark the second format `Body(media_type="text/plain")`. Set, it is the
whole body and excludes every other body field — the rule is derived from the
marker, so do not write a `ConflictsWith` list beside it.

**One name in two places.** Decide which of three things the API means, and
declare that; see [one value in two places](docs/tools/wire-contract.md#one-value-in-two-places).
One value it wants in both (Cloud Storage's `bucket`, in the path and the body, as
most Google APIs do): one field, `Path(), Body()`, which the model fills once and
the runtime sends to both. Two values that share a name (GitHub's variable update:
the path `name` picks the variable, the body `name` renames it): two fields, one of
them `WireName("name", wire_only=True)`, which is sent as `name` and shown to the
model under its own field name, with a `Gloss` on each saying which is which. Two
values where the second falls back to the first: those two fields and a validator
that copies. Never nest the body to dodge the clash, and never group arguments by
location: a model fills one flat object per tool. The schema refuses the clash
undeclared.

**A constant the API wants on every request** (Azure `api-version`, a
`Notion-Version` header). Use `static_query` / `static_headers` on the factory;
one endpoint's own (OpenAI's `beta=true`) is `static_query_extra` or
`static_body` on the tool, never a `?` in its route. Never put it in the schema:
the model would see a field it must not set.

**An API that says a grant is too narrow in its own words.** Declare a
`ScopeRefusal` on the factory's `scope_refusals`, so every tool raises
`InsufficientScope` with the scopes to add. The standard `WWW-Authenticate:
Bearer error="insufficient_scope"` header needs nothing. Do not match the
sentence in a response handler: handlers only ever see successes.

**A provider with more than one kind of credential** (GitHub's OAuth apps and
Apps, Stripe's secret and restricted keys). Declare each as a `Kind` constant in
the pack and give every tool `scopes={KIND: [...], ...}`, with `Unavailable(...)`
where a kind cannot run it. Packs that do this read each tool's names from a
table keyed by tool name, so a new tool fails at import until it has an answer;
`test_every_tool_answers_for_every_kind_of_credential_its_pack_declares` checks
the rest.

**An API that returns 200 on failure.** Do not write a per-tool check. Declare an
`Envelope` on the factory — see [docs/tools/envelopes.md](docs/tools/envelopes.md). If the
API's convention fits neither shape, extend `Envelope`; the point is that it stays
declared in one place per API.

**One resource, several operations, different field contracts.** `PUT` replaces
and `PATCH` merges, so the resource model is right for one and wrong for the
other: Gmail's `Label` needs a `name` to be created or replaced and needs
nothing to be patched. Derive the patch body with `partial_of(Label,
name="PatchLabelRequest")` rather than writing a second model beside the first,
which copies every description into a place nothing keeps in sync.
`tests/test_conformance.py::test_a_patch_body_mandates_nothing` refuses a
`PATCH` whose body mandates a field, however it was built. Requiredness and
visibility are separate axes and `Mode` only moves the second, so a field one
operation requires and another cannot see (`drafts.send` reading only a
`Draft.id`) still needs a hand-written body.

**A model that keeps getting one field wrong.** Declare a `Gloss` on the field.
Descriptions hold the API's own words so they can be diffed against the reference
page; a `Gloss` is the pack's own sentence, appended to the description in
`llm_schema()` only, and it is for a lesson: a mistake models make, or behaviour
the docs do not state. The API's documented default is a `ServerDefault`, and the
pack's description of a field the API leaves undescribed is an `Undocumented`;
a rewording of the API's text is nothing at all. A gloss for every sentence a
review wrote once took the packs to 1,704, of which about 45 were lessons. Stripe's refund `amount` is the case: a 3B model read
`15.00` off a spreadsheet and sent `15`, which is a valid request for fifteen
cents. Prefer a constraint where one fits, since `ge`/`le`/`pattern` are checked
and a gloss is only read.

**Adding a transform.** Register it in `src/charter/transforms/registry.py` with its
semantic type, then add a round-trip test. The semantic type is what the LLM will
see, so it must be a type a model can fill in sensibly.

**Adding a pack.** See [skills/declaring-charter-tools/SKILL.md](skills/declaring-charter-tools/SKILL.md).
Add it to `PACK_NAMES` in `tests/test_conformance.py`; the cross-pack checks then
apply to it automatically.

**A pack from a spec.** Draft it with `scripts/openapi_to_pack.py` rather than
transcribing fields: it reads OpenAPI, Swagger 2.0 and Google discovery documents,
given as a path or a URL. The generator is `src/charter/draft/openapi.py`, shipped
as `charter draft` so a user drafts a pack of their own into `./<pack>`; the script
runs it with this repo's defaults (`src/charter/packs/<pack>`, the SPDX header, a
docstring importing from `charter.packs`). A draft imports its own modules
relatively, which is what lets one file layout serve both, and from Charter only
public names (`charter.packs` exports `DeferredCredentialProvider` and
`configure_key_or_provider` for it), since a user's draft breaks when an internal
it imports moves. Keep both: `tests/test_cli_draft.py` checks them. Then review the draft by editing it like any other pack,
starting from the list the script prints; the script refuses to write over one. Luma
and ElevenLabs were built this way. Finding the spec is not the script's job:
[`FINDING-THE-SOURCE.md`](skills/declaring-charter-tools/FINDING-THE-SOURCE.md) is
the procedure, for a coding agent. A finder that guessed was built and removed: from
the docs site a person would type, it found 6 of the 16 REST packs' specs, and a miss
read as there being none. Where the vendor publishes no spec, the pack is built from
the prose with the skill, in a coding agent. Charter itself uses no model. After changing the generator, run `scripts/stress_generator.py`: it drafts
the vendors' real specs (every shipped pack's, fourteen of Google's, one for each
kind of input that once broke a draft, Graph's with `--graph`) and fails unless
each draft imports, sends nothing as Python's text and compares with its own spec
as equal. Its tests run on small specs; this is where the crashes were.
`--corpus scripts/stress_corpus.json` runs 320 more, for a change that could move
many drafts: read what fails by kind, fix each kind once, and add a spec of that
kind to the script's `REGRESSIONS`. `--corpus scripts/stress_corpus_graphql.json`
is the same for `graphql_to_pack.py`: 52 schemas, published files and public
endpoints.

**A pack from a GraphQL schema.** Draft it with `scripts/graphql_to_pack.py`
(`src/charter/draft/graphql.py`, which `charter draft` runs for a GraphQL source): one tool
per root field, each sending a fixed document (`static_body`) whose variables are
all the model fills, as the Linear and Shopify packs do. Review the selection sets
first: they are the one thing the schema does not decide, and an API that prices
queries by complexity charges for every field. `compare_pack_to_spec.py` reads the
schema through `charter.draft.graphql_schema`, so a GraphQL pack is checked for drift
like any other.

**A pack's version, and checking it for drift.** Every pack declares `API_VERSION`
(`None` for an unversioned API) and `SPEC_URL`, the source of exactly that version
(`None` where there is none, with a comment saying why); the conformance suite
requires both. `scripts/compare_pack_to_spec.py <pack>` compares the pack with that
spec and lists what moved. Never compare against a vendor's default spec: it
describes the newest version, and the Stripe and GitHub packs pin older ones.
Moving a pin is a deliberate, breaking change: draft from the new version's spec,
compare, read the vendor's changelog, and say so in the CHANGELOG.

Most findings are the review's own decisions and stay true for the pack's life, so
`.github/workflows/drift.yml` runs `--all --baseline` weekly and fails only on what
is not in `scripts/drift_baseline.json`, or is there and no longer found. When it
fails, fix the pack or decide the finding, then record it with `<pack> --baseline
--accept`, in the same commit as the fix. A line in the baseline has been seen,
not approved, except where a call can fail: there `--accept` records an empty
reason and the job fails until one is written. Write it only after checking the
operation's reference page, saying what it shows ("the spec marks it required;
the page and a live call say it is optional"); never write one to make the job
pass. What the vendor offers beyond a pack is never recorded. A change to the
generator or to the comparison can move lines without any vendor changing
anything: rerun `--accept` and read the diff.

**Conformance.** `tests/test_conformance.py` checks the properties every pack must
have, across all of them at once. Most of its checks exist because the property was
violated in a shipped pack and nothing raised.
`tests/test_conformance_is_not_vacuous.py` breaks each property on purpose and
asserts the check catches it — add a mutation whenever you add a check.

**Changing execution.** `src/charter/execution/` is the deterministic core. Behaviour
there is pinned by `tests/test_execution.py`; if a change makes one of those tests
fail, that is a finding, not an obstacle.

## Recursive schemas, and where the cost actually is

Linear's GraphQL filters are mutually referential: 56 of the 78 models generated
for one tool sit in a cycle. Seventeen of that pack's 128 tools reach it, each
coming to roughly 47,000 tokens of schema, and the other 111 are all under 1,793.
Anything that walks a schema has to survive that, and two different things go
wrong here with opposite fixes. Confusing them is how the wrong fix gets written.

**Building one expanded document: memoise globally.** Expanding each `$ref` at
each reference site re-expands a shared definition once per site, which is pure
waste — the output is one document and a definition expands the same way
everywhere it appears. Getting this wrong turned a 188 KB Linear schema into
115 MB in the harness's old inliner, and `langchain_core`'s `dereference_refs`
still does it (its `processed_refs` set is added to and removed around the
recursion, so it guards per branch): on `linear.teams_list` it had not returned
after 45 seconds and had allocated 1.92 GB.

**Enumerating addressable paths: do not memoise, bound the walk.** Here the
per-branch guard in `walk_paths` is correct and a global one would be a bug. A
model reached from two fields is addressable under both, and collapsing that
makes the second unselectable by a projection. The path set is genuinely that
large — `search_issues` has 1,998,446 paths — so the fix is to stop asking for
all of them:

- `schema_paths(schema, under=..., depth=...)` starts the walk where you asked
  instead of filtering a whole-schema walk afterwards. `Tool.paths()` used to
  build 2.3 million paths and return eight. `depth` counts from `under`, not from
  the root, so drilling reaches children rather than a `_MAX_DEPTH` ceiling
  already spent. The *cycle guard* does not restart, though: `_descend` returns
  the models passed through to reach `under` and they are seeded into the walk.
  Without that, `under` was a third way to get the per-branch guard wrong —
  starting fresh reopened a cycle the root walk closes, and one tool gave two
  answers about the same prefix.

  **A listing and a lookup are not the same question.** `schema_paths` is the
  listing and applies that guard. `_siblings`, which is how `keep` works out what
  to prune, must not: the caller already holds a concrete path and is asking what
  sits beside it. Routing it through the listing turned `keep` into a silent
  no-op below any cycle — `keep={"body.filter.and_.checkbox"}` handed back the
  whole tool instead of a projection. It reads the parent model's fields
  directly, which is one level and so has nothing to guard against. Anything new
  that asks "what is at this path" belongs on that side of the line.
- `resolve_path` confirms a full dotted path with `_field_at`, one dict lookup
  per segment, rather than searching a list for it.
- `find_paths` answers the short-name and class forms by working out on the model
  *graph* (78 nodes) which models can reach a match, then walking only those.
  Pruning a branch that holds no match cannot lose one, so the paths that come
  back, and their order, are what a full walk would have produced.

`_AMBIGUITY_LIMIT = 200` is where that search stops counting. Two matches settle
"is this ambiguous", but *nineteen fields named `index`* is a more useful error
than *several*, and 200 keeps the exact count for every schema in the catalogue
that terminates while bounding one that does not.

The same mistake has now been made five times in this repo, twice in code that
walks a *published* schema rather than the models: the harness's old `inline_refs`,
`langchain_core`'s `dereference_refs`, two drafts of `charter_arm.recursive_paths`,
and `tests/test_conformance.py::_described_leaves`, which produced **13,936,305
leaves in 30 seconds without finishing** on `linear.teams_list` and left the
conformance suite unable to complete for any pack after Linear. That one wanted a
single visited set: it asks whether any offered field is described as read-only,
so one route to a definition answers it and a million only bury the answer.

**Where the cost is not.** `to_json_schema()` is cached on first use: 0.24s to
generate and 0.01s to copy, and the copy is deliberate because adapters hand
`parameters` out by reference. It is not a hot spot and caching it again buys
nothing. Profile before changing anything here — the answer has been
`schema_paths` both times it has been asked.

**Import is the other place, and it is per model, not per tool.** Pydantic
builds a model when its class statement runs, so importing a pack once built all
of its models: 5.2s of the 5.9s the engineering family took to list its 59
tools, most of it in Linear's filters, Notion's blocks and pages and Sheets'
models, and Codex — which starts its turn
before its servers have listed tools — saw none. Every pack model is now a
`PackModel` (`charter.types.model`), deferred until first use, which halves it.
What is left is the recursive modules' `resolve_forward_refs`: a model whose
fields name a class defined later must be rebuilt to resolve them, and with
pydantic's public API a rebuild is a full build of the whole cycle. Linear's
filters need 40 of those. Resolving fields without building exists only as a
pydantic internal whose shape changed in 2.13; do not reach for it.

**The store is shared, so it is threaded.** A pack factory owns one
`SchemaStore`, every tool it builds reads it, and views are derived on first use
— so the readers are whichever threads reach those tools. Two rules follow, and
both have been broken once:

- Nothing enters the store until it can validate. A generated model holds
  unresolved forward refs until `_rebuild_generated` runs at the end of the root
  walk, so the walk stages its models in `_pending` and publishes once, only the
  complete ones. Publishing as it went let a reader memoise a model that raises
  `not fully defined` on every call for the life of the process.
- One root walk per store at a time. `create_llm_schema` holds the store's lock
  across the whole walk, not around each access — two interleaved walks each
  build their own copy of a shared subtree and then read each other's, and the
  view that comes out holds two generations of one graph. That is a correctness
  bug that reads as a size bug (193KB → 382KB on `custom_view_create`), and
  serialising is also about 2.5× faster, because the second thread stops
  rebuilding what the first is already building.

A `Tool` also guards its own memo, which matters where there is no store at all —
a `Tool` built outside a factory. Lock order is always tool then store; nothing
inside a walk reaches back into a `Tool`.

## Things that look like bugs but are not

- **`model_dump()` returns snake_case** even though the wire gets camelCase. That
  is deliberate — the casing conversion happens at serialization, in `call_api`.
- **Custom `Mode` values are inert when the tool declares no mode.** Only
  `response_only` / `request_only` / `disabled` are unconditional.
- **`bytes` and `base64url` encode identically.** The separate name exists for
  fidelity with Google API specs.
- **The body shape follows the schema, not the call.** Unwrapping a single
  `Body()` field is decided by how many the *schema* declares, never by how many
  happen to be populated — otherwise the same tool would send different shapes on
  different calls.
- **A trimming handler must preserve the paging signal.** Dropping `has_more`
  leaves pagination with only the cursor to stop on, and some APIs (Stripe) always
  have one.
- **Response handlers only ever see successes.** HTTP errors and envelope
  failures both raise before the handler runs, so a handler needs no defensive
  check at the top.
- **A model from `partial_of` needs a `# type: ignore[valid-type]` where it is
  named as a type.** It is built by `create_model` at import, so a static
  checker cannot follow it into an annotation. Pydantic resolves it fine. The
  comment above `partial_of` in `execution/schema.py` records the alternative
  shape and the count at which it becomes worth building.
- **An unset field is omitted, never sent as `null`.** Bodies are dumped with
  `exclude_none=True`. That is Google-style patch, where absent means unchanged.
  An API using RFC 7396 merge-patch, where `null` deletes a field, cannot be
  expressed today.
- **A generated schema's property names are wire names.** `to_json_schema()`
  emits `filterData`; a projection selector names the field, `filter_data`. A
  path read off the JSON schema and passed to `keep`/`drop` is rejected as a
  field of no model. Walk `args_schema.model_fields` when the output feeds a
  projection.
- **`to_json_schema()` copies on every call, on purpose.** Adapters hand
  `parameters` out by reference, so a shared dict would let one caller's edit
  corrupt the tool for every later one. The copy is 0.08 ms on a small tool and
  **10.9 ms on a 188 KB Linear tool**, so an adapter rebuilding 20 fat tools per
  turn spends a quarter of a second copying. Projected, the same twenty cost
  2 ms. Do not remove the copy; narrow the tool.
- **`Tool.paths(by_cost=True)` is slow on purpose.** It prunes each path for real
  and regenerates the schema, so the number it reports is what `drop` will
  produce rather than an estimate from subtree size. One level of
  `search_issues` is about 15 seconds. That is the measurement being honest, not
  a regression; price a level, not a subtree.
- **`quota_cost` does nothing at runtime.** It records what one call costs against
  the provider's own rate limit, in that provider's units. It is metadata for a
  future budget policy, and it is expensive to re-derive, so it is carried now.

## What not to do

- Do not add orchestration — pagination loops, retries, multi-call compositions.
  They belong in the calling agent. See "What this can't express" in the README.
- Do not add a global config object or read ambient state. Everything the runtime
  needs arrives as an argument. The packs' fallbacks are the exception, and only in
  `packs/_config.py`: the documented environment variables, and what `charter login`
  stored, which `charter` and `charter-mcp` switch on (`read_stored_credentials`)
  and a library never does.
- Do not swallow a transform or validation failure. A silently untransformed value
  reaches the API as a confusing 400 that nobody can trace.
- Do not keep a pack's rules, glosses or descriptions in a separate layer that is
  synced into the models — a rules module, an overlay file, a config the generator
  reads. A validator, a `Gloss` or a `ConflictsWith` goes on the model, beside the
  fields it reads, where it cannot drift from them. A Luma review file and a
  `rules.py` were built this way once and removed. If a genuine reason for a
  separate layer comes up, raise it before building one.
