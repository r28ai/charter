# Finding the source of truth

Step 1 of [`SKILL.md`](SKILL.md) says to close the documentation graph. This page is
about where to start, because the prose reference is rarely the best source available
and is never the only one.

The rule underneath everything here: **prefer a machine-readable source, then settle
the details against the prose.** A spec is complete about paths and field names and
wrong about nothing, because it is what the vendor's own tooling reads. Prose is
written by hand, relays the spec, and drops things when it does — most often enum
members, which is exactly the failure that costs you a 400 you cannot reproduce.

Neither source is authoritative alone. The traps below are the ones that have actually
bitten a pack in this repo.

## Look for a spec before you read a page

In rough order of how often it pays off:

- **`openapi.json` / `openapi.yaml`.** Try the documentation host and the API host.
  It is frequently published without being linked from anywhere a reader would look.
- **A GraphQL schema.** If the API is GraphQL, the SDL exists by definition. See below.
- **`llms.txt`.** A list of documentation URLs, meant for exactly this. Useful, and
  incomplete often enough that it cannot be your only path list.
- **A discovery document.** Google publishes one per API, and it is the source its own
  client libraries are generated from.

If none of those exist, crawl the prose, and expect to follow every link: one endpoint
routinely spans ten pages, because the request body references a resource, the resource
references an enum, and the enum is documented somewhere else entirely.

## GraphQL: build from the SDL, not from the docs

Introspect the schema and work from it. Then **validate every document you write
against it** before shipping — a field that does not exist is a runtime error the
schema would have caught for free.

This is not a preference. A GraphQL API's prose documentation is a curated subset of
its schema, and the parts it omits are the parts an agent eventually needs. Both
GraphQL packs here were built this way.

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
what reaches the wire, so the review's own edits stay out of it: the glosses on
about sixty parameters the spec leaves undescribed, the conflict rules, two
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
`speech_engine_update`): quote those in a `Gloss` before writing your own.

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
| Google (six) | The discovery document for the version, `https://<api>.googleapis.com/$discovery/rest?version=<v>`. Google publishes no OpenAPI; this is the source its client libraries are generated from, and the generator reads it directly. | Never a third party's OpenAPI conversion: APIs.guru's were last updated in April 2023, when Drive's had 48 of today's 64 methods. The discovery document lists Google's system parameters (`alt`, `fields`, `key`...) apart, and they are left out. A field required by one method only (Calendar's `Event.start`, on `insert`) is in `annotations.required`, which the draft reads. Uploads go to another path in `multipart/related`, which Charter does not send. A host's `$discovery/rest` with no `?version=` answers the API's default, which can be a beta (Vertex AI's is `v1beta1`). Many methods take a resource's name in the path and again in the body (Cloud Storage's `bucket`, 40 times); one value, drafted as one field sent to both. |
| Slack | None. `slackapi/slack-api-specs` was archived in September 2021 and describes the API as it was in October 2020. | The pack is built from the prose reference, and checking it means reading that. |
| GitHub | `api.github.com.<version>.json` in `github/rest-api-description`: one file per REST version (14MB, 1,259 operations). | The unversioned `api.github.com.json` beside it follows the newest version, not the pack's. `start_side` lists `side` beside `LEFT` and `RIGHT`, which is a typo, not a value. |
| Stripe | `latest/openapi.spec3.json` in `stripe/openapi`, at the commit titled "Update OpenAPI for <version>". | The files on `master` describe the newest release, not the pinned one, and `openapi/spec3.json` is the older layout, v1 only. Settle enums against the prose, as above. |
| Microsoft Graph | `openapi/v1.0/openapi.yaml` in `microsoftgraph/msgraph-metadata` (44MB, 17,911 operations, about a minute to draft), generated from the CSDL above. | YAML: the generator reads it as YAML 1.2, since Graph has a property named `on`. Functions are spelled `delta()` in paths. |
| Notion | `https://developers.notion.com/openapi.json`, which the Mintlify docs render; not linked from `llms.txt`. | It describes one version, named as the only value of `Notion-Version`, and moves to the next when Notion does; the comparison says so when the two differ. |
| Firecrawl | `https://docs.firecrawl.dev/api-reference/v2-openapi.json`, named in its reference pages, not in `llms.txt`. | The same pages name the v1 spec and a webhooks spec, in six locales. |
| Tavily | `https://docs.tavily.com/documentation/api-reference/openapi.json`, linked from `llms.txt`. | |
| Granola | `https://docs.granola.ai/api-reference/openapi.json`, linked from nowhere: it is where a Mintlify site keeps its spec. | `https://docs.granola.ai/openapi.json` is a 404. |
| Luma, ElevenLabs | Above. | |
| Linear | `packages/sdk/src/schema.graphql` in `linear/linear`; `https://api.linear.app/graphql` also answers introspection without a key. | GraphQL, which the comparison does not read yet. |
| Shopify | `https://shopify.dev/admin-graphql-direct-proxy/<version>`, the endpoint shopify.dev's own GraphiQL explorer queries, which answers introspection without a store or a token. | GraphQL, as above. Shopify's REST Admin API has been a legacy API since October 1, 2024. |

## Pointing the generator at a site

`openapi_to_pack.py` takes a docs site or an API host as well as a spec
(`docs.granola.ai`, `gmail.googleapis.com`) and looks for the spec itself: the
site's `llms.txt`, the paths a spec is usually kept at, a Google host's
`$discovery/rest`, and the spec links in the pages it fetched on the way, including
the reference root a docs site renders. Each candidate is kept only if it parses as
a spec, identical copies count once, and of several the one with the most operations
is used, with the others named. From their docs hosts it finds Granola's,
Tavily's, Notion's, Luma's, Firecrawl's, ElevenLabs' and Google's, in one to
fifteen seconds.

It finds less than exists. Run from the docs page of 84 vendors (2026-11-10), it found
31 specs, and 30 more vendors publish one it missed. When it reports nothing, look
here, in this order, before deciding there is none:

1. **A repository in the vendor's GitHub organisation.** 24 of the 30 were there:
   Stripe's `stripe/openapi`, GitHub's `github/rest-api-description`, Twilio's
   `twilio/twilio-oai`, OpenAI's `openai/openai-openapi`, Discord's, Figma's,
   Sentry's, PagerDuty's, Square's, Plaid's, Okta's, Microsoft Graph's
   `msgraph-metadata`. Search the org for `openapi`, `swagger` or `api-spec`.
2. **The API host, not the docs host.** Attio's is `api.attio.com/openapi/api`,
   Replicate's `api.replicate.com/openapi.json`; Mux's docs are at `docs.mux.com`
   and its spec at `www.mux.com/api-spec.json`. A Google API's is its
   `<api>.googleapis.com/$discovery/rest?version=<v>`, whatever its docs host.
3. **The docs platform's own path.** Mintlify keeps a spec at
   `/api-reference/openapi.json`, often linked from nowhere (Granola's).
4. **The SDK generator's config.** A Stainless SDK's `.stats.yml` may name its
   `openapi_spec_url`; Anthropic's and Groq's no longer do.
5. **A catalogue, as a lead.** Jentic's `jentic/jentic-public-apis` and APIs.guru
   record each spec's original URL (`import.source.resolvedOriginalUrl` in a
   version's `meta/meta.json`; `x-origin` in APIs.guru's `list.json`). Use the
   original, fetched live, and only when it is the vendor's own: their copies go
   stale (Jentic's Stripe is `2025-03-31.basil`), some originals are a stranger's
   gist, and where a vendor publishes nothing the "original" is a docs page the
   catalogue rebuilt a spec from.

Then check what you found: the vendor's, the version the pack pins, the whole API
rather than one of the pieces some vendors split it into (Twilio per product,
Brevo, Mixpanel), and not an archived copy (Slack's, from 2021). The script prints
the title and the operation count of what it found, so a wrong pick shows: from
cal.com's v2 reference it once took the site's own 3-operation spec.

When none of those exists, as for Slack, the next step is the prose, and reading
prose is a model's work, so it belongs in your coding agent with
[`SKILL.md`](SKILL.md), not in the script.

## When there is no spec

Use the next most machine-readable source the vendor maintains, in this order:

1. **An official spec somewhere the finder did not look**: a repository in the
   vendor's GitHub organisation, or the spec its SDK generator was run on. Pass its
   URL to the script.
2. **A typed official SDK.** Its request types are maintained by the vendor and are
   complete where prose is not. Read them before the reference pages.
3. **The prose reference**, crawled as step 1 of `SKILL.md` describes, following
   every link.

Then set `SPEC_URL = None` with a comment saying which of these the pack was built
from, and put the reference root in the docstring, so the next check starts there.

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
`--accept`. A line in the baseline has been seen, not approved, and the first
baseline (2026-11-10) records everything found that day, decided or not. The
operations a pack does not carry are left out of it: a pack is a chosen subset.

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
next author does not pay for it twice.
