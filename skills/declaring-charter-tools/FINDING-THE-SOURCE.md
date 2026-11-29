# Finding the source of truth

Step 1 of [`SKILL.md`](SKILL.md) starts from a machine-readable source. This page is
how to find one, how to check it is the right one, and what to do when there is
none. It is written to be followed in order, by a coding agent or a person: each
step says where to look, how to look, and what a hit looks like.

The rule underneath everything here: **prefer a machine-readable source, then settle
the details against the prose.** A spec is complete about paths and field names and
wrong about nothing, because it is what the vendor's own tooling reads. Prose is
written by hand, relays the spec, and drops things when it does — most often enum
members, which is exactly the failure that costs you a 400 you cannot reproduce.

Neither source is authoritative alone. The traps below are the ones that have actually
bitten a pack in this repo.

## The procedure

Work down the steps and stop at the first hit, then check it (next section). A miss
at one step says nothing about the next: most published specs are not where the docs
site points. From their docs sites alone, step 3 finds the spec of 6 of this repo's
16 REST packs; Google's come from step 2, and Stripe's, GitHub's and Microsoft
Graph's from step 5.

### 1. Is it GraphQL?

One endpoint (`/graphql`, or Shopify's `.../graphql.json`), and a reference that
talks about queries, mutations, types and an explorer. If so, go to
[GraphQL](#graphql-find-the-schema-then-build-from-it).

### 2. Is it a Google API?

Its host is `<api>.googleapis.com`. Google publishes no OpenAPI; each API has a
discovery document, the source its client libraries are generated from, and the
generator reads it directly. Ask Google's directory for its URL rather than guessing:

```
curl -s 'https://www.googleapis.com/discovery/v1/apis?name=drive' | python3 -c \
  "import json,sys; [print(i['id'], i['discoveryRestUrl'], i['preferred']) for i in json.load(sys.stdin)['items']]"
# drive:v2 https://www.googleapis.com/discovery/v1/apis/drive/v2/rest False
# drive:v3 https://www.googleapis.com/discovery/v1/apis/drive/v3/rest True
```

Many APIs also answer at `https://<api>.googleapis.com/$discovery/rest?version=<v>`,
but not all: Drive's host answers 404 there. Always name the version, since with none
a host answers the API's default, which can be a beta (Vertex AI's is `v1beta1`).
Never use a third party's OpenAPI conversion: APIs.guru's were last updated in April
2023, when Drive's had 48 of today's 64 methods.

### 3. The docs site's own files

Docs platforms keep the spec they render from, often linked from nowhere. Under the
reference URL you were given, and under its origin, try:

- **`llms.txt`**, and any link in it ending in `openapi` or `swagger` and `.json` or
  `.yaml`. Tavily's spec is linked there.
- **The paths a spec is usually kept at**: `openapi.json`, `openapi.yaml`,
  `api-reference/openapi.json` and `api-reference/openapi.yaml` (where a Mintlify
  site keeps it: Granola's is linked from nowhere else), `swagger.json`,
  `v3/api-docs` (Spring), `api/openapi.json`, `docs/openapi.json`.
- **The spec paths a reference page embeds.** Firecrawl's pages name
  `api-reference/v2-openapi.json`; ElevenLabs' index page names
  `openapi/api-reference-2.json`:

  ```
  curl -sL https://docs.firecrawl.dev/api-reference/introduction \
    | grep -oE '[A-Za-z0-9_./:-]*(openapi|swagger)[A-Za-z0-9_./-]*\.(json|ya?ml)' | sort -u
  ```

A host that answers 403 may be refusing your client's default `User-Agent` (ElevenLabs'
refuses Python's): send one.

### 4. The API host, not the docs host

Try step 3's paths on the API's base URL. Attio's spec is `api.attio.com/openapi/api`,
Replicate's `api.replicate.com/openapi.json`; Mux's docs are at `docs.mux.com` and its
spec at `www.mux.com/api-spec.json`.

### 5. The vendor's GitHub organisation

This is where most specs a docs site does not point to are: 24 of the 30 that a search
of docs sites missed, in a survey of 84 vendors (2026-11-10). Stripe's
`stripe/openapi`, GitHub's `github/rest-api-description`, Twilio's
`twilio/twilio-oai`, OpenAI's `openai/openai-openapi`, Microsoft Graph's
`microsoftgraph/msgraph-metadata`, and Discord's, Figma's, Sentry's, PagerDuty's,
Square's, Plaid's and Okta's.

Find the repository, then list its largest JSON, YAML and GraphQL files:

```
gh search repos openapi --owner <org>     # also swagger, api-spec, sdk
gh api 'repos/<org>/<repo>/git/trees/HEAD?recursive=1' --jq \
  '.tree[] | select(.path | test("\\.(json|ya?ml|graphqls?)$")) | "\(.size)\t\(.path)"' | sort -n | tail
```

The spec is among them, beside variants that are not it: Stripe's `preview/` and
`canary/` files, GitHub's `dereferenced/` copies and its Enterprise (`ghec`, `ghes`)
descriptions, Twilio's one file per product. The repository's README says which is
which. Code search misses specs: it found neither GitHub's (14MB) nor Linear's schema
(1.4MB), because GitHub does not index files that large. Take the file at the
commit or tag of the version the pack pins, not the moving branch: Stripe's at the
commit titled "Update OpenAPI for <version>", GitHub's from the file named for its
version (`api.github.com.2022-11-28.json`).

### 6. The SDK generator's config

A Stainless SDK's `.stats.yml` may name its `openapi_spec_url`; Anthropic's and Groq's
no longer do.

### 7. A catalogue, as a lead

Jentic's `jentic/jentic-public-apis` and APIs.guru record each spec's original URL
(`import.source.resolvedOriginalUrl` in a version's `meta/meta.json`; `x-origin` in
APIs.guru's `list.json`). In the same survey they gave a live official spec for 14 of
the 30 missed. Use the original, fetched live, and only when it is the vendor's own:
their copies go stale (Jentic's Stripe is `2025-03-31.basil`), some originals are a
stranger's gist (Zoom's) or a random SwaggerHub user's (Zoho's), and where a vendor
publishes nothing the "original" is a docs page the catalogue rebuilt a spec from.

### 8. None of these

Use the next most machine-readable source the vendor maintains:

1. **A typed official SDK.** Its request types are maintained by the vendor and are
   complete where prose is not. Read them before the reference pages.
2. **The prose reference**, crawled as step 1 of [`SKILL.md`](SKILL.md) describes,
   following every link.

Then set `SPEC_URL = None` with a comment saying which of these the pack was built
from, and put the reference root in the docstring, so the next check starts there.
Slack's pack is built this way: `slackapi/slack-api-specs` was archived in September
2021.

## Check what you found

Before drafting from it:

- **It is a spec**: an `openapi: 3.x`, `swagger: "2.0"` or
  `kind: discovery#restDescription` document. A page that only mentions one is not.
- **It is the whole API**, not one of the pieces some vendors split it into. Compare
  its operations with the reference's navigation. A search of cal.com's v2 reference
  once took the site's own 3-operation spec instead of the 426-operation v2 one;
  ElevenLabs serves its agents platform alone (193 operations) beside the whole API
  (395); Twilio, Brevo and Mixpanel publish one spec per product.

  ```
  python3 -c "import json,sys; d=json.load(open(sys.argv[1])); i=d.get('info',{}); \
  print(i.get('title'), i.get('version'), sum(m in ('get','post','put','patch','delete') \
  for p in d.get('paths',{}).values() for m in p))" openapi.json
  ```

  Or draft it into a scratch directory (`--out /tmp/<pack>`): the script prints how
  many tools it wrote, for any of the three formats.
- **It is the version the pack pins.** `info.version`, a version in the file name, or
  the only value a version header takes (Notion's `Notion-Version`). A file on a
  moving branch describes the newest release.
- **It is the vendor's own** and current, not a conversion, a community copy or an
  archive (Slack's, from 2021).

`openapi_to_pack.py` takes the spec itself, as a path or a URL, and refuses anything
else; it does not look for one. A spec published as several files (Splitwise's
`paths` is a `$ref` to `./paths/index.yaml`; Directus keeps each path in a file) is
read whole, each file relative to the one naming it: give the root file's URL, or
for a copy saved elsewhere, `--base` with the URL it came from.

## GraphQL: find the schema, then build from it

A GraphQL API's prose documentation is a curated subset of its schema, and the parts
it omits are the parts an agent eventually needs. So build from the schema, and
**validate every document you write against it** before shipping: a field that does
not exist is a runtime error the schema would have caught for free. Both GraphQL
packs here were built this way.

Where the schema is, in order:

1. **A schema file the vendor publishes**, usually in its SDK's repository, because
   the SDK is generated from it. Linear's is `packages/sdk/src/schema.graphql` in
   `linear/linear`.

   ```
   gh search repos sdk --owner <org>
   gh api 'repos/<org>/<repo>/git/trees/HEAD?recursive=1' --jq \
     '.tree[] | select(.path | test("\\.(json|ya?ml|graphqls?)$")) | "\(.size)\t\(.path)"' | sort -n | tail
   ```

   For `linear/linear` that lists `packages/sdk/src/schema.graphql` and, beside it,
   `schema.json`, the same schema as an introspection result. A repository search
   for `graphql` does not find Linear's; one for `sdk` does.
2. **Introspection on the endpoint.** Ask it first whether it answers:

   ```
   curl -s -X POST https://api.linear.app/graphql -H 'Content-Type: application/json' \
     --data '{"query":"{ __schema { queryType { name } } }"}'
   ```

   A `data.__schema` in the answer means introspection is open, and
   `scripts/graphql_to_pack.py <endpoint>` sends the full introspection query
   itself. Linear's answers without a key. Many need the token any call needs, and
   some turn introspection off in production; then look for the file.
3. **The endpoint the docs' own explorer queries.** An interactive explorer has to
   introspect something. shopify.dev's queries
   `https://shopify.dev/admin-graphql-direct-proxy/<version>`, which answers without
   a store or a token. Open the explorer and read the request it sends.

A versioned API puts the version in the URL (Shopify's `admin/api/2026-07/graphql.json`):
fetch the schema of the version the pack pins.

A full introspection result can be large and slow. Shopify's is 6.7MB, and one request
answered in about a minute while another on the same day timed out after fifteen. Save
it once and pass the file, a `.json` holding the answer as returned. This runs from a
Charter checkout; elsewhere, fetch
[`scripts/graphql_schema.py`](https://github.com/r28ai/charter/blob/main/scripts/graphql_schema.py)
into `scripts/` first (it needs only the standard library):

```
python3 - <<'PY'
import json, sys, urllib.request
sys.path.insert(0, "scripts")
from graphql_schema import INTROSPECTION_QUERY
url = "https://shopify.dev/admin-graphql-direct-proxy/2026-07"
body = json.dumps({"query": INTROSPECTION_QUERY}).encode()
request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
open("shopify.json", "wb").write(urllib.request.urlopen(request, timeout=1800).read())
PY
```

`scripts/graphql_to_pack.py` drafts a pack from a schema file, a saved introspection
result or the endpoint: one tool per root field, each sending a fixed document whose
variables are the only thing the model fills. The selection set is the choice the
schema does not make: the draft takes up to fifteen fields of each type, leads with
the identifying ones, and names what it left out. Then
`scripts/compare_pack_to_spec.py` checks the pack against the schema as it does an
OpenAPI one, including that every field a document selects still exists, and that
nothing it selects or sends is deprecated.

A schema can say in prose what it does not publish. Linear opens some 900
descriptions with `[Internal]` or `[DEPRECATED]` rather than using the directive;
both scripts read that as the directive, so the draft leaves those fields out and
the comparison never asks for them. A pack that sends one anyway, as Linear's does
with a document's `teamId`, has made that choice on purpose.

## Google: append `.md.txt`

Any Google REST reference page has a plain-markdown mirror at the same URL with
`.md.txt` appended. It is far easier to parse than the rendered page and it carries the
same content.

Three things to watch for in the mirror:

- Tables lose their alignment and can run together. Read them carefully rather than
  pattern-matching on column position.
- Enum values and their descriptions are in the same cell, so splitting naively
  mangles both.
- A `oneof` union's members are listed in the parent's table, not given their own
  section. Miss it and you will ship a union with the popular members and silently no
  others.

## Notion: the spec beats the prose

`openapi.json` is ground truth. The prose reference relays it and **drops enum
values** when it does. Take field names, types and enums from the spec, and read the
prose only for behaviour the spec cannot express.

## Stripe: the spec lags the prose

The opposite failure, so the two sources swap roles:

- **Sweep paths and field names with the OpenAPI spec.** It is complete about what
  exists.
- **Settle enums against the `.md` prose.** The spec's enum lists trail the
  documentation, so a value the prose documents may be absent from the spec entirely.

Carrying a closed `Literal` from a stale spec rejects a valid call, and the model
cannot tell that apart from the API refusing it, so it has no way to recover.

It fails the other way too: an enum the spec shares between operations lists values
the prose rules out for one of them. `subscriptions.create` takes neither
`pending_if_incomplete` ("exclusive to Subscription updates") nor `always_invoice`
("Unsupported for subscription creation"), and the spec offers both. Settle each
enum against the operation's own page, in both directions.

## Microsoft Graph: the CSDL with descriptions, then the markdown

Graph publishes its v1.0 schema as OData CSDL at
`https://graph.microsoft.com/v1.0/$metadata`, which is what Graph validates
against — types, enum members, and every bound action's parameters. The copy at
`msgraph-metadata/clean_v10_metadata/cleanMetadataWithDescriptionsv1.0.xml` on
GitHub is the same schema with each property's description attached, which is
most of a pack's field text in one file. The reference pages are markdown in
`microsoftgraph/microsoft-graph-docs-contrib` under `api-reference/v1.0/api/`
and `.../resources/`; fetch them raw rather than the rendered site.

Four traps:

- **Required is not in the schema.** CSDL marks almost nothing non-nullable, so
  what a create needs comes from the prose ("Required." in a parameter table, or
  "At minimum, specify..." in the intro).
- **"Read-only" in a CSDL description is not always true.** `internetMessageHeaders`
  and an extended property's `id` say it and are written on create; a category's
  `displayName` says it and is required on create. Read the operation's own page.
- **Action parameters are documented in two casings.** The CSDL spells them
  `DestinationId`; most pages and examples send `destinationId`. `getMailTips`
  and `createUploadSession` are the exceptions whose examples keep PascalCase
  (`EmailAddresses`, `AttachmentItem`); follow the example.
- **A summary that names an endpoint may name the wrong one.** "Permanently
  delete" is the `permanentDelete` action, not `DELETE`, which moves to Deleted
  Items; the MIME reply is `/reply` with `text/plain`, not `sendMail`. Each page
  lists its own HTTP requests; that list is the endpoint.

## Luma: the spec is the reference

`https://public-api.luma.com/openapi.json` (OpenAPI 3.1, no auth needed) is what
docs.luma.com renders: each reference page's `.md` mirror embeds the same
operation. So generate from the spec, and read only the overview pages
(getting started, rate limits, conventions, formats). Three facts live there and
nowhere in the spec:

- **A key is one calendar.** A calendar key reaches the calendar it was made on.
- **An organization key picks a calendar with `x-luma-calendar-id`.** That is a
  per-call header the host sets, never a tool argument.
- **Arrays in the query repeat the key** (`?platforms=luma&platforms=external`).

The spec moves often (two event themes were added on the day the pack was
drafted). It was drafted with:

```
uv run python scripts/openapi_to_pack.py https://public-api.luma.com/openapi.json \
    --pack luma --cursor-param pagination_cursor \
    --cursor-field next_cursor --more-field has_more \
    --reference-url 'https://docs.luma.com/reference/{method}_{slug}'
```

To see what changed since, run `scripts/compare_pack_to_spec.py luma`. It compares
what reaches the wire, so the review's own edits stay out of it: the
descriptions of about sixty parameters the spec leaves undescribed, the conflict rules, two
validators, and the tool descriptions and docstring.

## ElevenLabs: two documents, and the larger one

ElevenLabs' docs serve `https://elevenlabs.io/docs/openapi/api-reference.json`
and `.../api-reference-2.json`, and the names say nothing. The first is the
ElevenAgents platform alone (`/v1/convai`, 193 operations); the second is the
whole API (395), those included, and it keeps constraints the first drops. Draft
from the second. The API host's own `https://api.elevenlabs.io/openapi.json` is
FastAPI's raw output, with 83 operations no reference page documents; it is not
the public surface.

Three traps, none of them visible in the spec's prose:

- **The key is a parameter, not a security scheme.** `xi-api-key` is declared on
  every operation, so a plain draft offers the model the credential as an
  argument. Draft with `--token-header xi-api-key`. A bearer token is refused.
- **A structured multipart field is JSON.** The server is FastAPI: a list is a
  repeated part, and an object or a list of them is one part holding JSON.
  `additional_formats` arrives as `[{"format": "txt"}]`; the bracketed spelling is
  ignored without an error. That is the default under `array_format="repeat"`,
  and the generator drafts every `multipart/form-data` endpoint as
  `body_format="multipart"` with its files as host-fed `Upload`s.
- **Operation IDs are flat and numbered** (`audio_get` to `audio_get_5`). Rename
  the ones that collide after the resource they act on; the SDK's nesting is in
  `llms.txt`'s "API reference > ..." breadcrumbs.

The spec leaves about 150 parameters undescribed. ElevenLabs' guides (batch
calling, WhatsApp outbound) describe many of them, and the same field is often
described on a sibling operation (`speech_engine_create` for
`speech_engine_update`): quote those in an `Undocumented` before writing your own.

```
uv run python scripts/openapi_to_pack.py \
    https://elevenlabs.io/docs/openapi/api-reference-2.json \
    --pack elevenlabs --out /tmp/elevenlabs --env-var ELEVENLABS_API_KEY \
    --token-header xi-api-key --cursor-param cursor --cursor-field next_cursor \
    --more-field has_more
```

## Where each shipped pack's spec is

Each pack names its version and that version's source in `API_VERSION` and
`SPEC_URL`, and `scripts/compare_pack_to_spec.py` compares the pack with it (see
below). These are the sources, and the trap in each.

| Pack | `SPEC_URL` | The trap |
|---|---|---|
| Google (six) | The discovery document for the version, from step 2: `https://<api>.googleapis.com/$discovery/rest?version=<v>`, or Drive's `https://www.googleapis.com/discovery/v1/apis/drive/v3/rest`. | The discovery document lists Google's system parameters (`alt`, `fields`, `key`...) apart, and they are left out. A field required by one method only (Calendar's `Event.start`, on `insert`) is in `annotations.required`, which the draft reads. Uploads go to another path in `multipart/related`, which Charter does not send. Many methods take a resource's name in the path and again in the body (Cloud Storage's `bucket`, 40 times); one value, drafted as one field sent to both. |
| Slack | None. `slackapi/slack-api-specs` was archived in September 2021 and describes the API as it was in October 2020. | The pack is built from the prose reference, and checking it means reading that. |
| GitHub | `api.github.com.<version>.json` in `github/rest-api-description`: one file per REST version (14MB, 1,259 operations). | The unversioned `api.github.com.json` beside it follows the newest version, not the pack's. `start_side` lists `side` beside `LEFT` and `RIGHT`, which is a typo, not a value. |
| Stripe | `latest/openapi.spec3.json` in `stripe/openapi`, at the commit titled "Update OpenAPI for <version>". | The files on `master` describe the newest release, not the pinned one, and `openapi/spec3.json` is the older layout, v1 only. Settle enums against the prose, as above. |
| Microsoft Graph | `openapi/v1.0/openapi.yaml` in `microsoftgraph/msgraph-metadata` (44MB, 17,911 operations, about a minute to draft), generated from the CSDL above. | YAML: the generator reads it as YAML 1.2, since Graph has a property named `on`. Functions are spelled `delta()` in paths. |
| Notion | `https://developers.notion.com/openapi.json`, which the Mintlify docs render; not linked from `llms.txt`. | It describes one version, named as the only value of `Notion-Version`, and moves to the next when Notion does; the comparison says so when the two differ. |
| Firecrawl | `https://docs.firecrawl.dev/api-reference/v2-openapi.json`, named in its reference pages, not in `llms.txt`. | The same pages name the v1 spec and a webhooks spec, in six locales. |
| Tavily | `https://docs.tavily.com/documentation/api-reference/openapi.json`, linked from `llms.txt`. | |
| Granola | `https://docs.granola.ai/api-reference/openapi.json`, linked from nowhere: it is where a Mintlify site keeps its spec. | `https://docs.granola.ai/openapi.json` is a 404. |
| Luma, ElevenLabs | Above. | |
| Linear | `packages/sdk/src/schema.graphql` in `linear/linear`; `https://api.linear.app/graphql` also answers introspection without a key. | Unversioned, so the file on `master` moves under the pack; the weekly comparison is what says when. |
| Shopify | `https://shopify.dev/admin-graphql-direct-proxy/<version>`, the endpoint shopify.dev's own GraphiQL explorer queries, which answers introspection without a store or a token. | It can take minutes to answer; save the result. Shopify's REST Admin API has been a legacy API since October 1, 2024. |

## Checking a pack against its spec

```
uv run python scripts/compare_pack_to_spec.py granola
uv run python scripts/compare_pack_to_spec.py --all --json drift.json
```

It drafts the pack's `SPEC_URL` into a scratch package and compares the two, tool
by tool and at every depth of the request: parameters and nested fields the spec
added, enum values either side lacks, required and location differences, what is
only in the pack, operations the pack does not have, and tools no operation matches.
If the spec says it describes another version than `API_VERSION`, that comes first,
and the rest is an upgrade to decide rather than drift. Neither side is right by
default; settle each line against the operation's reference page.

Most of what it reports is the review's: a field the pack leaves out, a value it
refuses on purpose (Stripe's `''`), a parameter it requires that the spec leaves
optional. Those come back on every run, so `--baseline` compares the findings with
`scripts/drift_baseline.json` and prints only what is new since, or recorded there
and no longer found:

```
uv run python scripts/compare_pack_to_spec.py --all --baseline
uv run python scripts/compare_pack_to_spec.py luma --baseline --accept
```

`.github/workflows/drift.yml` runs the first weekly. When it reports a line, the
vendor moved: fix the pack, or decide to leave it, and record either with
`--accept`. What it reports comes in three kinds, by what it does to a call:

- **What can make a call fail**: a field the spec requires that the pack leaves
  out or optional, one the pack sends that the spec lacks, a type or location
  that differs, a selected field that is gone, something deprecated. Fix the
  pack. Where the spec is wrong instead, `--accept` records the line with an
  empty reason and the job fails until you write one, saying what the reference
  page shows. A reason is a claim a reviewer will check; do not write one you
  have not checked.
- **What the review decided**: a value the pack refuses, a field it requires
  that the spec leaves optional. Recorded, and reported again only if it moves.
- **What the vendor offers beyond the pack**: an optional field, an operation.
  Printed, never recorded, never a failure: a pack is a chosen subset.

## `llms.txt` is a starting point, not a path list

Granola's omits `/v1/audit`. Assume any `llms.txt` is missing endpoints, cross-check
against the spec or the navigation, and never conclude an endpoint does not exist
because it is not listed there.

## Record what you used

Set `API_VERSION` and `SPEC_URL` on the pack — the conformance suite requires both —
and put the reference root in the module docstring. Two reasons:

1. **It is how the pack gets checked later.** A declaration can be diffed against the
   source it came from: do the fields still exist, are the enums still these values,
   are there new required fields the pack does not carry. Without the URL, that check
   starts with an archaeology problem.
2. **It is how the next person regenerates it.** The same reason every model's
   docstring carries its reference URL, one level up.

## When a pack is added

Extend this page. The knowledge here is per-provider and accumulates; the rules in
[`SKILL.md`](SKILL.md) are provider-agnostic and should stay that way. If you found a
vendor's machine-readable source, or found the trap in it, that belongs here so the
next author does not pay for it twice: which step found it, and what the steps before
it missed.
