# Changelog

Notable changes to Charter. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Pre-1.0, minor versions may break the public API. Anything that does will say so
here, with the migration in the same entry.

## [Unreleased]

## [0.8.0] — 2026-12-23

### Added

- **`charter`, a command for every pack's tools.** `charter stripe` lists the
  pack's tools, `charter stripe customers_list --limit 3` calls one and prints the
  result as JSON, and `--help` shows a tool's arguments. The flags are the tool's
  schema as the model sees it, so a command run from a shell is held to the same
  contract and validation as the tool over MCP; a GraphQL tool's `variables` are
  flags of their own. What the host decides goes beside the arguments: `-H` a
  header, `-F key=path` a file the tool takes from its context (ElevenLabs'
  uploads), `-C key=value` any other context value. A pack drafted into the
  current folder is called the same way. `charter mcp` is `charter-mcp`.
- **`charter-mcp --pack` serves a drafted pack**, by its name, from the folder it was
  drafted into, alone or beside shipped ones.
- **`charter login <pack>` keeps a credential in the OS keychain**: the macOS
  Keychain, Windows Credential Manager or the Secret Service, through the new
  `keychain` extra. It is read from stdin or a hidden prompt, never from the
  command line, and kept in a plain-text file (`~/.config/charter/credentials.json`,
  mode 600) only with `--insecure-storage`. `charter` and `charter-mcp` read it
  after a pack's environment variable, which still wins, so an MCP client's config
  needs no key in it. For Google, `--client client_secret.json` signs in through
  Google's consent page with your own Desktop app client and stores the grant with
  no `token.json` on disk; an authorized-user file on stdin works too. One grant
  serves the six Google packs, and a login for another adds its scopes. For
  Shopify, `--shop` stores the store beside a token or an app's client ID and
  secret. `charter logout` removes a credential, and `charter packs` says where
  each pack's comes from. A program of your own reads none of this unless given
  `charter.adapters.keychain.KeychainProvider`.
- **`charter draft <source> --pack <name>`**: both drafters ship in the package
  (`charter.draft`), so drafting a pack takes `pip install charter-ai` and not a
  clone. An OpenAPI, Swagger 2.0 or Google discovery document drafts one tool per
  operation; a GraphQL schema, its introspection or its endpoint, one per root
  field. The draft lands in `./<name>`, imports its own modules relatively and
  only public names from Charter, and carries no Charter copyright header. A spec
  published as YAML needs the new `yaml` extra. In this repository
  `scripts/openapi_to_pack.py` and `scripts/graphql_to_pack.py` run the same
  drafters with the old defaults.
- **`charter.packs.DeferredCredentialProvider` and `configure_key_or_provider` are
  public**, as what a drafted pack is built on. The provider takes `module=`, the
  pack's module, which its errors name.

## [0.7.0] — 2026-12-14

### Changed

- **A field's `description` is the API's own text again, and the packs' own
  sentences are `Gloss`es.** About 1,450 descriptions, across twelve packs, were
  the pack's words rather than the vendor's: 148 written in this release, the rest
  since 0.1.0. Where the vendor's spec describes the field, its text is back,
  cut to its leading sentences so a schema stays near its old size, and a pack
  sentence that adds something (a default, a limit, how to find an ID) is a gloss
  beside it. A field the spec does not describe keeps its text unless the same
  sentence is the pack's elsewhere, since an older version of the vendor's own
  wording looks the same. Schemas grew 2% across the packs, most in Tavily (+23%)
  and Shopify (+17%); Google Docs' write tool is 7,590 tokens, from 7,302.
- **`FINDING-THE-SOURCE.md` is a procedure a coding agent can follow**: where to look
  for a spec, in order and with the command for each step, how to check that what
  was found is the vendor's whole API at the pinned version, and where a GraphQL
  schema is. `openapi_to_pack.py` takes the spec itself, as a path or a URL.
- **Breaking: Linear's filters take the shapes Linear accepts.** Found by the new
  GraphQL comparison; each was refused by Linear, not by the pack.
  - A set of teams (a project's `accessible_teams`, an initiative's `teams`, a
    team's `ancestors`) took every team condition, and Linear's takes only `id`,
    the dates, `parent`, `ancestors` and `some`/`every`/`length`: a condition on
    a team's name goes under `some`.
  - A customer's `domains` and `external_ids` are lists, matched with
    `some`/`every`/`length` rather than a string comparator.
  - `null` is not offered where Linear refuses it: a customer's `revenue`, `size`
    and `slack_channel_id`, a workflow state's `description`.
  - Deprecated by Linear and removed: the project `state` filter, which
    `status.type` replaces, and a notification's `project_id`. The customer
    statuses list no longer selects their deprecated `type`.
  - `comments_list` takes `order_by`, as the other lists do.
- **Shopify's product status takes `UNLISTED`, and variant bulk create takes
  `PRESERVE_STANDALONE_VARIANT`.** The pack refused both before the call. The
  strategy's description now says what each does in Shopify's terms, including
  that `DEFAULT` keeps a custom standalone variant.
- **Breaking: Notion's requests take what Notion's spec accepts, and no more.** The
  pack reused its response models for requests, so a model following the schema
  could build calls Notion refuses; the drift comparison found 166 such places.
  - A table holds only rows, a tab only the paragraphs that label its tabs, and a
    column list two or more columns, at every depth. They were typed as any block.
  - Block update has its own body: no `children` and no `table_width`, which
    Notion's reference says cannot be updated, and rich text optional where the
    spec leaves it so, since a field not sent keeps its value.
  - Each call takes only its own parents: a page is created under a page, a data
    source or the workspace, moved under a page or a data source, a comment goes
    on a page or a block, and a data source belongs to a database.
  - Block append places blocks at `start` or `end`; `page_start` and `page_end`
    are a new page's.
  - Filters nest two levels, as Notion allows, in the schema rather than in a
    sentence.
  - The type of a block, a property, a filter and a column is a closed list, as
    are a rollup's `function` and a native icon's `color`.
  - A data source update no longer offers `button`, `verification`, `location` or
    `last_visited_time`, and a new column's options need a `name` and take no
    `id`.
  - Smaller changes: mentions take `custom_emoji` and no longer offer
    `link_preview`; a people property takes groups; pages take a `place`;
    verification cannot be set to `expired`; a page update's template is `default`
    or `template_id`; media `type` is `external` or `file_upload`; the markdown
    update requires its `type` and takes `markdown_version` and
    `replace_all_matches`, as comments take `markdown_version`; a verification
    filter takes `does_not_equal`.

  A call that relied on any of these was refused by Notion already. Left out on
  purpose: status group filters, which need a beta header the pack does not send.
- **Breaking: `calendar_list_list` no longer takes `user_id`.** Its own description
  said other values than `me` "are not supported by the REST API", so the field
  could only fail. The URL is `users/me/calendarList`.
- **Google Docs' bullet presets are Google's sixteen.** The list held seventeen
  glyph names (`ARROW`, `ALPHA`, `DECIMAL`, ...) that are not presets, and
  `NEXT_COLUMN` among section types; Google refuses each. A paragraph's
  `alignment` is a closed list.
- **Breaking: an empty path value is refused**, with a `ToolValidationError`
  before any request. It left an empty segment: `users//items` is another
  endpoint to a server that merges slashes, and `DELETE users/u1/items/` is the
  collection rather than the item. A field whose empty value means something
  declares `Path(allow_empty=True)`, as GitHub's `repos_get_content.path` now
  does, where `""` is the repository's root (checked live). No other shipped
  pack's field has a meaningful empty value.
- **Tavily's `include_domains_mode` takes `restrict` or `prefer`**, the names
  Tavily documents and names in its own error ("Must be 'restrict' or
  'prefer'"). It was `filter` or `boost`, which Tavily still accepts as the same
  two modes (checked live: `boost` behaves as `prefer`), so a call that passed
  them worked and now has to use the new names.

- **Breaking: `query_format` is now `array_format`**, on `Tool`, both factories and
  `call_api`, and `QueryFormat` is `ArrayFormat`. It says how an API spells a list
  in name=value pairs, and it now governs form and multipart bodies as well as the
  query, since that is one fact about an API: Stripe brackets in both, FastAPI
  servers repeat in both. Rename the argument; nothing else changes for a JSON API.
- **Breaking: a form body's lists follow `array_format`**, so under the default
  `"repeat"` `ids=["a", "b"]` is sent as `ids=a&ids=b` rather than
  `ids[0]=a&ids[1]=b`. Mappings and lists of objects are bracketed as before. An
  API that reads brackets in its body sets `array_format="bracket"`, as the Stripe
  pack already does, so no shipped pack's requests change.

- **Breaking: a route holding a query or a fragment is refused when the tool is
  built.** `url_template="responses/{id}?beta=true"` lost `beta=true` whenever the
  call sent a query parameter of its own, since httpx replaces a URL's query with
  the params it is given, and a fragment is never sent. A constant is
  `static_query`, or `static_query_extra` for one tool (below). No shipped pack
  had one.

### Added

- **One endpoint's query constant: `static_query_extra` on a tool.** Sent beside
  the factory's `static_query`, verbatim, and never a field the model sees:
  OpenAI's response endpoints take `beta=true` and its others do not. Both
  factories' builders take it.
- **`ServerDefault` and `Undocumented`, beside `Gloss`.** What a pack tells the
  model beyond the API's description now has one marker per kind. `ServerDefault`
  is the API's documented default, told to the model as "Defaults to `x` when
  omitted." and never sent; the draft script writes it from the spec, and the
  drift comparison reports one the spec no longer matches. `Undocumented` is the
  pack's description of a field the API leaves undescribed, refused beside a
  description, and reported once the spec describes the field. `Gloss` is left
  for lessons: a mistake models make, or behaviour the docs do not state. The
  packs' 1,704 glosses became 785 defaults, 372 descriptions and 349 lessons; 195
  that only reworded the API's own description were dropped.
- **A GraphQL reader, and the drift check reads GraphQL packs.**
  `scripts/graphql_schema.py` reads a schema in the definition language (Linear's
  `schema.graphql`) or as an introspection result (Shopify's explorer endpoint, sent
  the introspection query), and the documents a pack sends. Stdlib only.
  - `compare_pack_to_spec.py` compares a GraphQL pack with its schema: each tool's
    document is matched by the root field it selects, then its arguments, the
    variables its model sends, every input object and enum below them, and every
    field it selects, under new sections for a selected field the schema no longer
    has, which fails the whole query, one it deprecates or a pack sends deprecated,
    and types that differ. What a description calls `[Internal]`, as some 900 of
    Linear's do, is not reported as missing: it was half of Linear's findings.
    Linear and Shopify had never been checked; both now are, in the weekly job.
  - `scripts/graphql_to_pack.py` drafts a pack from a schema: one tool per root
    field, each sending a fixed document whose variables are all the model fills,
    with input objects and enums as models, `@oneOf` as a validator, a default as a
    `Gloss`, `@deprecated` withheld, `[Internal]` left out, and a Relay connection
    paged by its cursor. The selection set, which the schema does not decide,
    takes up to fifteen fields a type, identifying ones first, and the report
    names what it left out. A draft of Linear's whole public schema (471 tools)
    and of Shopify's (736) imports, sends what it is given, and compares with its
    own schema as equal; `stress_generator.py` now checks both.
- **What the packs were missing beside what the vendors added.** Google Calendar:
  `event_label_id`, refused unless `event_label_version` is 1 (Google drops it
  otherwise), and a `color_id` refused at version 1, where Google ignores it;
  conference add-on `parameters` and entry point features. Google Docs and Sheets:
  `comments_view_mode`, with Docs' three rules for it checked. Gmail:
  classification labels on modify and batch modify. GitHub: a Dependabot alert's
  `agent_assignment`, and the rule that an update sends `state` or `assignees`.
  Tavily: a top-level `output_schema` property needs its `description`, which the
  field said and nothing checked.
- **`graphql_to_pack.py` holds 51 of a 52-schema corpus, where it held 46.**
  `scripts/stress_corpus_graphql.json` lists the vendors' own schemas: 13 files
  they publish (GitHub's, Saleor's, Monday's, Dagster's) and 39 public endpoints,
  introspected (GitLab's, Atlassian's 5,023 root fields, Entur's, Open Targets').
  `stress_generator.py --corpus` runs it as it runs the OpenAPI one. Fixed, each
  with a test:
  - an endpoint that predates the introspection query's newer fields is asked
    again without the newest it refused, `isOneOf` and then deprecated arguments
    and input fields: 15 of the 39 refused the whole query (AniList's,
    Sourcegraph's, Apollo's, gnomAD's), and nothing could be drafted from them.
    Stepping down one field at a time keeps what a server has: asked the oldest
    form at once, Wix's 44 deprecated arguments and input fields and Apollo's 3
    went unseen, and the drift check could not say a pack sent one;
  - every page selects its items and its `pageInfo`: a Relay connection's
    `edges { node }` where it has no `nodes`, and a page that names its items for
    what they are (Atlassian's `services`, `rows`) one level of each. 1,417 tools
    in 12 schemas (every list of Saleor's, Braintree's, Artsy's and Railway's,
    1,242 of Atlassian's) selected the page's scalars alone, returning no items,
    and paged by a cursor the document never asked for;
  - a tool's own models never take a schema type's name: Lens and Aave name their
    inputs `<Operation>Request`, and the tool's request model took the input's
    place, its fields lost and its `@oneOf` rule on the wrong model;
  - `pageInfo` is selected as Relay's `hasNextPage endCursor` only where its type
    has them, and only then does the tool page: Atlassian's analytics counts have
    a page type of their own, and every document naming `endCursor` was refused;
  - a one-line docstring ending in a quote is escaped (Open Collective's `Scope:
    "account"`, Aptos's and PokeAPI's `table "..."`), in both drafters;
  - a schema whose every root field is deprecated (Mattermost's Playbooks, for
    REST) is refused saying so, not as having no root fields;
  - an endpoint that answers a web page (Hashnode's) says so.

  PokeAPI drafts and imports, and fails the check: 290 of its 327 tools reach
  over 500 models of Hasura's filters (its first, 756), and building that one
  tool's view passed 4 GB, since
  pydantic gives every model in a cycle a validator of the whole cycle. The check
  now names a tool over 500 models (the corpus's largest otherwise is Wix's 250)
  as a failure rather than building it. Such a tool needs narrowing with
  `keep`/`drop` before a model can be given it.
- **A GraphQL tool must select what it pages by**, a conformance check with its
  mutation, which the stress script holds drafts to as well: the 1,417 tools
  above passed every check there was.
- **The wire check fills deep `@oneOf` inputs, and fills a model whole once.** A
  sparse input, one field an object, went to required fields only below eight
  levels, so Aave's amounts, ten levels down and each exactly one of `native` or
  `erc20`, were sent with neither; it now goes to 64. A full input filled a model whole at every
  route to it, which on PokeAPI's filters made billions of values; one route
  answers whether each field sends. `stress_generator.py` keeps fetched specs in
  `~/.cache/charter-stress` by default, not the temporary directory, which a
  restart empties: a run then drafted every vendor's newer copy.
- **`openapi_to_pack.py` holds 320 of a 320-spec corpus, where it held 298.**
  `scripts/stress_corpus.json` lists the vendor's own spec for 220 APIs, the first
  100 chosen from Composio's toolkit list, and 100 of Google's discovery documents,
  each with the hash of the copy last run, and `stress_generator.py --corpus` runs
  them (51 minutes on a dual-core laptop). What failed, by kind:
  - a spec published as several files is read whole: each `$ref` to another file
    is read relative to the one naming it, a model, parameter, response or body
    brought in under its own name, a path item or a Markdown description put where
    it was named, and `--base` says where a saved copy was published. Splitwise's
    and Directus's drafted nothing, Grist's dropped 13 paths, and Snowflake's
    parameters and Strava's models were `Any`. A file that is not there is left
    as written and named for the review (Linode's bundled spec keeps its source
    tree's `mapping` paths); one that did not come is tried three times, then
    stops the draft;
  - a path parameter the path does not name is kept, its whole declaration in the
    request model and the report, for the review to place, where the tool was
    refused when built (Fireworks, Miro, Strava, LangSmith, Fitbit, Baserow,
    Teable); an object in a path, or a list of them, is drafted as text, or a list
    of it comma-joined, its declaration kept the same way (Trello's
    `idOrganizations`, "an array of IDs" typed as Organization objects);
  - an operation whose multipart body names no parts is kept whole, in the module
    and the report, rather than drafted as a tool that cannot send it (Jira's
    attachment upload, an `array` of Spring's `MultipartFile`): its path key as
    the spec writes it, query constant and all, its parameters, the path's and
    its own (which replaces the path's of the same name), its body and the rest
    of the operation but responses and `x-` extensions. Nothing else is drafted
    or noted for it;
  - a declaration kept for the review names what the published spec names: in a
    spec split across files, a reference is to the file, not to a schema only the
    bundled copy has;
  - a discriminated union takes each member's tag from the discriminator's
    `mapping`, or the schema's own name where it maps none, when the member does
    not pin the tag itself, and drafts a variant pinning it: 261 such unions in the
    corpus drafted untagged, and a model could send any tag (Checkout.com, MongoDB,
    Baserow, whose `oneOf` lists one schema once for each of its two tags). A tag
    is the type its property holds: Cloudflare's integer error `code`, which its
    mapping spells as text. A `mapping` value naming another file is followed like
    a `$ref`, and a bare name is the entry document's schema, as OpenAPI
    recommends. A union whose spec does not say which member takes which tag
    (PagerDuty's runners), or maps a tag its property's enum leaves out, is listed
    for the review;
  - a value typed by a base that other schemas extend with `allOf`, told apart by
    its discriminator (OpenAPI's inheritance, with no `oneOf`), is any of them:
    Dropbox Sign's form fields were the base, and a dropdown's `options` were
    dropped unsent. 72 bases in the corpus typed a request field, Okta's
    application create its whole body. The base is a value too (Graph's
    `timeZoneBase`, a zone by name): for what its own enum allows and no schema
    extending it takes, or under its name spelled as the mapping spells the
    others' (`#microsoft.graph.timeZoneBase`), or, where it spells none, last and
    under any tag, named for the review. Outlook's drift baseline loses three
    fields only the pack had (the custom time zone's, which the draft now has) and
    gains two: Graph's spec requires `@odata.type` on a zone's offsets, which the
    pack does not send, recorded without a reason until one is written;
  - a path key that carries a query or a fragment calls its path: in
    `?app_id={app_id}` the pair is the query parameter (OneSignal), `?beta=true` is
    the tool's `static_query_extra` (OpenAI's, dropped whenever another query
    parameter went with it), and `#refresh` is not sent (Box, Mistral);
  - text from the spec is written as Python that reads it back: GitLab's
    `FindPackagesById\(\)` was an invalid escape, Aiven's field named `\` ended
    its string, and the NUL in Auth0's and incident.io's patterns was refused in
    source;
  - a pattern written as a JavaScript literal is read as its body and flags:
    Zeplin's `/^[0-9a-f]{24}$/i`, UptimeRobot's and Teable's matched nothing, and
    each tool refused every value;
  - YAML is read as YAML 1.2: a date is text (Canva's `version`, and Mollie's and
    DataForSEO's examples, whose impossible dates raised), Marqeta's
    `9.9999999999999E11` is a number, and `10:30` is not 630;
  - a field is an `Upload` only where its type names one, not where a value quotes
    the word (Zuora's `"Upload::FTP"`); a spec model named like a name the draft
    imports is renamed (Vimeo's and GitLab's `Upload`, which took the place of
    Charter's), the reserved names now read from the draft's own imports, where a
    list kept by hand had drifted, and taking in `None`, `True` and `False`, which
    drafted `class False(PackModel)`; and a field named like a model attribute is
    renamed (Infisical's `register`, whose default became a bound method);
  - a header declared in two casings is one field (Mollie), a key header that is no
    header name is the default `Authorization: Bearer`, for review (Voyage), and a
    union under `type: string` is strings (Checkout.com's customer `identifier`);
  - a name quoted by an alias another alias holds is imported where it is read
    (Auth0's flow actions);
  - the wire check reaches every tool, as above, and a draft that warns as it
    imports is a failure; a run says how many operations each draft holds for
    the review, and a file a spec names that could not be read fails it rather
    than passing as a refusal.

  Each kind has a test, and the first three a pinned vendor spec in the stress
  script's regular set. Elasticsearch's draft, which needed more stack than Python
  gives, holds since deep cycles build (under Fixed).
- **`openapi_to_pack.py` drafts all 51 vendor specs tried, where it drafted 25.**
  From one session's run over specs no pack is built on:
  - a file outside a top-level multipart part is a string for review, not an
    `Upload` the tool then refused (Mistral, Plaid, Trello, Front, PostHog,
    Resend, Jira), and a named file component is typed where it is used (Mistral,
    Ramp), so a multipart one is marked `FromContext()`;
  - a value that is text or a file is the text (Cloudflare);
  - a pattern pydantic cannot compile, a lookahead or a backreference, is dropped
    and named for a validator (Sentry, Cohere, Supabase, Webflow, Asana);
  - an alias naming itself drafts (Algolia, OpenAI, Exa), `X = Any` imports `Any`
    (Brevo), and a request module imports the names an alias quotes (Close);
  - names Python cannot spell: a field starting with a digit (Jira, Cloudflare)
    and a tag that is a keyword or starts with one (Perplexity, DigitalOcean);
  - a security requirement with no scope list (Square), a `$ref` into an array
    (PagerDuty) or to nothing (Square), a header httpx sets declared as a
    parameter (Vercel), a list header (OpenAI), and YAML 1.1's `=` (Zendesk);
  - a body that only says which fields are required (GitHub's reviewer request)
    is its properties with the rule for review, and a body with no schema sends
    nothing. Both had been one opaque `body`, which also hid the pack's fields
    from the drift comparison: it found the Dependabot field above.
- **A weekly drift check, and a baseline so it reports only what moved.**
  `.github/workflows/drift.yml` compares every pack with its `SPEC_URL` each
  Monday. `compare_pack_to_spec.py --baseline` prints only the findings not in
  `scripts/drift_baseline.json`, and those recorded there and no longer found, and
  `--accept` records them. Most findings are the review's own decisions and come
  back every run, about 1,000 across the packs, so a vendor's change was only
  visible to someone who remembered every decision. What the vendor offers beyond
  a pack, an optional field or an operation, is printed and never recorded: it
  was 726 of the 883 lines, and it hid 31 saying a field the spec requires is
  never sent. What can make a call fail is accepted only with a reason written
  beside it in the baseline, and the run fails while one is missing. A spec that
  does not answer is fetched three times before the run fails.
- **What the vendors added since the packs last caught up.** ElevenLabs:
  `gpt-6.1-terra` in every `llm` list (refused in twelve places),
  `agents_architect` among API key permissions, the audit log's `class_name` and
  `activity_name` now closed lists, noisy-environment detection on an agent's turn
  and its overrides, a speech engine's `auth`, a document's auto-sync settings, a
  triage ticket's `qa_comment`, a widget's `transcript_speech_sync_enabled`, a
  workflow edge's `reroutes`, a tool-call test's `guardrail_trigger`, and
  `created_by_user_id` on test invocations. Firecrawl: the `attributes`
  format with its `selectors`, and `sort` on research paper search. Luma: the
  `ascii-dark` and `ascii-light` themes and a ticket type's `tint_color`. And
  ElevenLabs again, the day the weekly check first ran: `PS256`, `PS384` and
  `PS512` among JWT signing algorithms, `last_reported` as a ticket sort, an
  environment variable reference in a webhook's request headers, and no
  `audio/pcma` in a realtime session's audio formats, which its spec dropped.
- **A list sent as one value: `array_format="comma"`, `"space"` and `"pipe"`.**
  Microsoft Graph reads `$select=id,subject`, OpenAPI's `explode: false`, and
  Charter could only repeat the key or bracket it: a Graph draft sent
  `$select=id&$select=subject`. Microsoft's TripPin OData service answers that
  with 500 and the joined form with 200 (checked live; Graph itself needs a
  token, and was not). The
  three joined spellings are OpenAPI's `explode: false`, `spaceDelimited` and
  `pipeDelimited`, on the same factory-wide setting as `"repeat"` and
  `"bracket"`. In the URL the comma is sent as itself and each item
  percent-encoded around it, as OpenAPI and RFC 6570 spell it, since a server that
  splits before it decodes reads `%2C` as part of one item. An item holding the
  delimiter is refused before the request, because the API would read it as two,
  past the schema's check on each item. An `array_format` Charter does not know is
  refused, by `Tool` when it is built and by `call_api`; misspelled, it repeated
  every list.
- **`openapi_to_pack.py` reads a host declared on every path**, for a spec with no
  top-level `servers` (Open-Meteo's), rather than drafting `BASE_URL = "/"`.
- **A conformance property: no value reaches the wire as Python's text.** Every
  shipped tool is called offline with every field filled, and each value it sends
  in the path, the query, a header or a body must be the API's spelling of it,
  never `True`, `{'type': 'account'}` or `{'b', 'a'}`: each of those shipped, and
  none raised. The inputs satisfy each field's pattern, format, bounds and
  lengths, and a tool whose own rules refuse a full input is called with its
  required fields alone, then with one optional field at a time; five whose rules
  tie fields together have a valid input written beside the check. A tool no
  input reaches fails: 175 of the 1,061 once passed without a request going out.
  Two mutations in `test_conformance_is_not_vacuous.py` break it on purpose. And
  a query constant, the factory's or a tool's own, is checked never to be an
  argument too, as the conformance page already said it was.
- **`scripts/stress_generator.py`** drafts the vendors' own specs, every shipped
  pack's and fourteen of Google's (Graph's with `--graph`), and fails unless each
  draft imports, sends nothing as Python's text, and compares with its own spec
  as equal. For a change to the generator, whose tests run on small specs.
- **`compare_pack_to_spec.py` reports a list spelled another way**: a pack tool
  that sends a list under an `array_format` its spec contradicts. No shipped pack
  has one.

- **One field can be sent to several places: `Path(), Body()`.** Cloud Storage takes
  the bucket in the path and again in the body, and most Google APIs bind their path
  variables to the request's fields the same way. Declared as one field marked for
  both, the model fills it once, so it cannot send two that disagree, and the runtime
  sends it to every place it is marked for. Before, the second marker was ignored
  and the body copy dropped without a word. A place marked twice, or a
  `Body(media_type=...)` also sent somewhere else, is refused when the tool is
  built. `openapi_to_pack.py --same-value` decides which of a spec's pairs are one
  value: by default a Google discovery document's path parameter and body field
  (all 92 such pairs across fourteen Google APIs were), never an OpenAPI
  document's, where GitHub's variable update takes two; the report lists every
  pair and what was decided.
- **`openapi_to_pack.py` reads Google discovery documents**, the source Google's
  own client libraries are generated from, served live per API and version. The
  third-party OpenAPI conversions the Google packs were checked against had not
  been updated since April 2023 (Drive's had 48 of today's 64 methods). Google's
  system parameters are left out without `--drop-param`, a field one method
  requires (`annotations.required`) is required on that method only, and `{+name}`
  drafts as `Path(allow_slash=True)`.
- **Every pack declares `API_VERSION` and `SPEC_URL`**, the source of exactly the
  version it declares — GitHub's per-version description, the Stripe commit for
  `2026-08-26.dahlia`, Google's discovery document — or `None` with the reason.
  The conformance suite requires both, and drafts set them.
- **`scripts/compare_pack_to_spec.py`** compares a pack with its `SPEC_URL`, tool by
  tool and at every depth of the request: new parameters and fields, enum values
  either side lacks, required and location differences, what only the pack has,
  operations it lacks, and tools no operation matches. It says first when the spec
  describes another version than the pack declares. On today's specs it found
  Firecrawl's `attributes` format, the `tint_color` a Luma event's ticket types
  take, and the nine operations Granola has added.
- **A cursor kept in a `Link` header: `Pagination(link_param=...)`.** GitHub's
  cursor endpoints, GitLab, Shopify's REST API and Sentry put the next page in an
  RFC 8288 `Link` header, which neither a response handler nor the model ever
  sees. `link_param` names the query parameter of the `rel="next"` URL that holds
  it, and the runtime copies it into the result at `cursor_field` after the
  handler has run, moving a bare array under `items_field`. A next link without
  that parameter raises rather than ending the walk. GitHub's
  `dependabot_list_alerts`, which GitHub pages only this way and which could not
  page at all, now returns `{"alerts": [...], "next_cursor": ...}` and takes
  `after`.
- **File uploads: `body_format="multipart"` and `Upload`.** A file field is
  `Annotated[Upload, Body(), FromContext()]`, and the host passes
  `Upload(content, filename, media_type)` per call in `context=`: a model has no
  file to give, so the field is absent from its schema and the egress map reports
  it withheld for `context`. Every other field is a part, a list of scalars one
  part per item and a structure one part holding JSON (OpenAPI's default, and what
  FastAPI reads), so the body stays multipart on a call with no file. An `Upload`
  that is not `FromContext()`, or on a tool that is not multipart, is refused when
  the tool is built. A debug log shows a file by name, type and size, never its
bytes. Built on httpx's own multipart encoding: no new dependency.
- **An ElevenLabs pack, `charter.packs.elevenlabs`: 373 tools**, drafted from
  ElevenLabs' OpenAPI document and then reviewed by hand: text to speech, speech
  to text, voices and voice cloning, dubbing, music, Studio, the ElevenAgents
  platform and the workspace, the twenty-six that take a file among them. Not
  included: the thirteen operations ElevenLabs deprecates, each of which has a
  replacement in the pack, and the streamed twins of tools that are. Charter now
  ships 1061 tools across eighteen APIs.
- **What six vendors added since their packs were written**, found by drafting
  each spec and comparing it with the pack. GitHub: issue `type`, sub-issues
  (`parent_issue_id`), `duplicate_issue_id` and issue field values, which on an
  update can carry a rationale, a confidence and `suggest` to leave the change
  for human review; `committer` on commits, `check_suite_id` on workflow runs,
  and five secret-scanning filters. Firecrawl: `check_prompt_injection`, the
  `alexandria` search source with `domain_tools` and `tool_detail`, ad blocking
  and a location for interact sessions, and `valuable_results` on search
  feedback. Notion: `notifications` on page and block writes, `markdown_version`,
  `show_data_source_title`, and `filter_properties` on search. Tavily:
  `max_age_hours`. Granola: `space_id` on note listings, and `spaces_list` to
  find one. Luma: a ticket type's `tint_color`.
- **`openapi_to_pack.py` drafts multipart endpoints**, as `body_format="multipart"`
  with each `format: binary` field an `Upload` marked `FromContext()`, and takes
  **`--token-header`** for a spec that declares its API key as a header parameter
  of every operation instead of as a security scheme. The header becomes the
  credential and is dropped from every tool.

### Fixed

- **The weekly drift check passes.** By its own rule it had been failing since
  Outlook's baseline was recorded: 51 lines that can make a call fail had no
  reason. Each now has one, written from the operation's reference page. Graph's
  spec requires `@odata.type` on every type, and the pages' requests send it only
  to name a subtype (a custom time zone, a file attachment, a search folder).
  The fields only the pack has are a subtype's (`contentBytes`, a search folder's
  `filterQuery`), a MIME body the pages document, or `next_link`, which is never
  sent as a parameter. The vendors' own changes are caught up:
  - Linear removed 17 input fields from its schema, and the pack drops them: a
    comment's subscribers and resolution, a document's team, cycle, initiative and
    subscribers, a customer need's project, a favorite's initiative, and a team
    membership's `owner`. `team_membership_update` now only reorders a
    member's teams, in Linear's words.
  - ElevenLabs: four new models in every `llm` list and no `grok-beta`, two
    `scribe_v3_live` speech engines and the new default, `agent_speaker` events,
    `criminal_record` redaction, two API key permissions, thirteen audit
    activities, four conversation sources, `turn_stopped`, `support_ticket`
    webhooks, a `start_procedure` workflow node, Creatify Aurora 2.0 at up to
    `2K`, and `4k` for Seedance 2.5. No `mcp` tool where its spec has none, and no
    `issue_type` on a ticket list. A test run's config override no longer
    requires its conversation config or platform settings.
  - Luma: the `lights`, `glow-dark` and `glow-light` themes.
- **`compare_pack_to_spec.py` compares two union bodies member by member.** A
  tool whose body is one of several shapes was compared with every member's
  fields pooled, so a value one member gained hid behind another member that
  had it: Seedance 2.5 refusing the `4k` its spec allows went unreported. Each
  member is now paired with the one it stands for, as a nested union's already
  was, and a member only one side has is named by its tag, for nested unions
  too: ElevenLabs' new `start_procedure` node surfaced that way. A pack that
  spreads one shape's fields out is still compared with the members merged.
- **A cycle of models too deep for Python's default stack builds.** Pydantic builds
  a cycle depth-first, some seven frames a model, and Elasticsearch's 156
  mutually referring query models need more than the 1,000 Python allows: the
  pack could not be imported, nor its schema shown. A rebuild, a deferred model's
  first build, the model's view and its JSON schema that fail for depth now run
  again on a thread of their own with a large stack and a raised limit, which is
  put back after the last such build; no lock is held while one runs, since it may
  wait on a schema store's. Only a build that has failed for depth does.
- **`compare_pack_to_spec.py` reported inputs that are the same as different.** A
  path parameter is matched by its place in the URL, since only its value is sent
  (Stripe's `{intent}` is the pack's `{payment_intent}`); a union with a plain
  string beside its literals takes any string (Notion's date filter is a date or
  `today`); and a tool serving several routes may leave its scope optional.
- **The wire check took Postmark's `None` for Python's.** A value the tool's schema
  lists itself is the API's spelling, whatever it looks like.
- **`compare_pack_to_spec.py` reported a Google pack's findings in a different
  place on every run.** Google serves a discovery document's properties in another
  order on each fetch, and a model several fields share is reported under the first
  one reached, so Docs' missing `Range.tab_id` moved between
  `update_text_style.range` and `create_paragraph_bullets.range`. Fields are walked
  by name now.
- **A field with both `WireName` and `Format` reached the model under its Python
  name.** A `Format` field's markers move onto its annotation, and pydantic rebuilt
  the field without the alias set after it, so the model was shown `val` while the
  documentation published `theKey`. It is shown the wire name now.
- **A mapping in the query was sent as Python's text for it under `"repeat"`.**
  `scope: {"type": "account"}` went out as `scope={'type': 'account'}`; it is
  bracketed, `scope[type]=account`, as `array_format` always said, and lists still
  repeat their key.
- **A `FromContext()` fact with nowhere to be sent counted as a body field**, so
  adding one to a tool turned its body from `{"a": "x"}` into `{"body": {"a": "x"}}`.
- **A route placeholder nothing can fill is refused when the tool is built**: a
  `Path()` field withheld from the model, with no default and no `FromContext()`.
  Every call to such a tool failed.

- **A route's placeholders are checked for a tool with one route too.** A
  placeholder no `Path()` field fills failed only when called (`Missing required
  path parameter`), and a `Path()` field the route never takes had its value thrown
  away, with nothing raised. Both are refused when the tool is built, as they
  already were for a tool with several routes. `openapi_to_pack.py` declares a placeholder
  the spec never declares as a required string, and lists it for review.

- **Two inputs an API names the same, in two places, can both be offered.** GitHub's
  variable update takes the variable's `name` in the path and its new `name` in the
  body. A JSON schema holds one property per name, so the second was silently
  unreachable and the tool built without a word. `WireName("name", wire_only=True)`
  sends a field under the API's name and shows it to the model under its own field
  name, and two fields the model would see under one name without it are refused
  when the schema is built. `openapi_to_pack.py` writes it: the path keeps the name,
  then the query, then a header; a body field becomes `body_<name>`, with a `Gloss`
  on each saying which is which.

- **`openapi_to_pack.py`, run on every shipped pack's own spec.** Five crashes or
  unimportable drafts, and six drafts that would have offered the model the wrong
  thing, all fixed: the same scope listed twice by two OAuth schemes (every Google
  spec), an example named `properties` read as a schema (GitHub), a union member
  that took its union's name (Notion), two tools given one name (Granola), and
  YAML read as 1.1, which made Graph's `on` property `True` and response `200` an
  integer. A credential declared as a parameter (Slack's `token`, Google's
  `access_token`) is dropped; a parameter with one value on every operation
  (`Notion-Version`) is sent by the factory; a field described as "Output only."
  is withheld; a body that is shared fields beside a `oneOf` is a union rather
  than `Any`; an object schema under an upload media type is read as JSON. New:
  `--drop-param`, and a report of what every operation declares.
- **Packs that had drifted from their vendors.** Firecrawl gained the `image`
  parser and the `gov` search category; Luma two themes.
- **`openapi_to_pack.py` drafted packs that could not be imported** when a model's
  field named a recursive union through an alias, and when two aliases named each
  other (a value that may be a list of values). The first is now resolved like any
  forward reference. The second is broken one level down as `Any` and reported for
  the review.
- `openapi_to_pack.py` no longer offers an empty request body as an argument, no
  longer glosses an empty-string default as ``Defaults to `` when omitted``, and
  fetches a spec with its own User-Agent, which ElevenLabs' docs host requires.
- **`openapi_to_pack.py` spells a list the way the spec says.** A Stripe draft
  sent `expand=a&expand=b`, which Stripe answers with 400 "Invalid array": its
  spec declares every list `deepObject`, and the draft took the default repeated
  key. The draft's `array_format` is now the one the spec's `style` declares:
  `deepObject` is `"bracket"`, an exploded `form` `"repeat"`, and an unexploded
  `form`, `spaceDelimited` or `pipeDelimited` `"comma"`, `"space"` or `"pipe"`
  (`--array-format` overrides it). A spec that uses several is drafted by the
  majority and reported. A Swagger 2.0 `collectionFormat` is read as the style
  that replaced it, so an array that names none is comma-joined, as Swagger
  defines. What Charter cannot send (an object spelled `form`, a `label` path) is
  reported once per parameter rather than once per operation.
- **A list or a `bool` in a path went out as Python's text**: `['a', 'b']`, and
  `True` where Graph's `usedRange(valuesOnly={valuesOnly})` reads `true`. A list
  is comma-joined, OpenAPI's only spelling of one in a path, and a `bool` is
  `true` or `false` as in the query, the body and a header. A mapping in a path
  is refused, and an empty list is an empty value, refused as one.
- **A set went out as Python's text**, `{'b', 'a'}`, in the path, the query, a
  form body and a multipart one, and raised a bare `TypeError` from a JSON body,
  which no adapter catches. It is a list wherever it is sent, a `frozenset` too,
  with its items sorted: a set iterates in hash order, and a string's hash
  changes from one process to the next, so the same call sent different bytes
  each run. That holds inside a nested model too, where pydantic's dump had
  already made the set a list in hash order. A `frozenset` header is refused, as
  a `set` one was. No shipped pack has either; a Graph draft has 62 `bool` path
  parameters.
- **`openapi_to_pack.py` typed Graph's nullable references as a second type.**
  Graph spells "X or null" as `anyOf` of X and `{type: object, nullable: true}`,
  since OpenAPI 3.0 cannot mark a `$ref` nullable, and the draft read the second
  as an object: 10,659 fields were `Union[X, Dict[str, Any]]`, and any mapping
  passed for X. Beside a concrete member it is now the null. No other spec of the
  twenty-three drafted uses the idiom.

## [0.6.0] — 2026-10-29

### Added

- **`AnyOf` and `missing_scopes`, in `charter.auth`.** A tool's `scopes` can now
  say where a provider accepts several scopes for one call:
  `AnyOf("…/gmail.send", "…/gmail.compose", "…/gmail.modify", "https://mail.google.com/")`,
  narrowest first. `missing_scopes(tools, granted)` says what a grant still
  lacks, comparing by requirement, so a grant holding `gmail.modify` runs a tool
  whose narrowest option is `gmail.readonly`. Plain scopes keep their meaning:
  each one is required, and every existing declaration works unchanged.
- **`Tool.derived(scopes=...)`**, for an agent that only touches part of what a
  tool can reach. `github.issues_create` asks for `repo`; one that only works on
  public repositories derives it with `scopes=["public_repo"]`. It changes what
  a consent asks for, never what a call may do.
- **`InsufficientScope`, one error for a grant that does not cover the call,
  from every provider.** A `CredentialError`, so existing handlers keep catching
  it, with `needed` (the scopes to add, narrowest first), `accepted` (every scope
  the provider said would do) and `kind`. The token is kept. Raised on the
  standard `WWW-Authenticate: Bearer error="insufficient_scope"` challenge with no
  declaration, which is how Google answers, and on whatever a factory's new
  `scope_refusals=[ScopeRefusal(...)]` declares: Slack's `missing_scope` inside a
  200, Linear's "Invalid scope: … required", GitHub's 404 beside
  `X-Accepted-OAuth-Scopes`, Shopify's `ACCESS_DENIED`, Stripe's restricted-key
  sentence, Notion's `restricted_resource`, Graph's `ErrorAccessDenied` and
  Firecrawl's endpoint restriction. Every pack declares its provider's.
- **Kinds of credential: `Kind` and `Unavailable`, in `charter.auth`, and
  `scopes_for(tools, kind=...)`.** Where a provider issues credentials with
  different permission names, a pack declares each kind as a constant and every
  tool says what it needs under each: `github.APP` and `github.FINE_GRAINED`
  (permissions, as GitHub's `X-Accepted-GitHub-Permissions` header names them for
  every tool), `slack.USER`, `stripe.RESTRICTED_KEY` (from Stripe's permissions
  reference), `granola.WORKSPACE_KEY` and `granola.AUDIT_KEY`, and
  `firecrawl.RESTRICTED_KEY` (endpoint groups). A tool that cannot run under a
  kind declares `Unavailable(reason)`, and `scopes_for` refuses it by name with
  the kinds that would run it: GitHub's notifications for an App, Slack's search
  for a bot token, every Granola tool but the audit log for an audit key. A
  `scopes` mapping of kinds to lists is accepted wherever a list is, on a tool,
  a factory and `derived()`; a list still means the default kind. A conformance
  check makes every tool in a pack answer for every kind its pack declares.
- **The Permissions page**, which puts the two layers in order: the tools you
  hand the model decide what it can do, and the grant is the provider's check on
  that.
- **`FromContext()` and `ainvoke(args, context=...)`, for rules that depend on
  whom the agent acts for.** "Only this customer's orders", "nothing before the
  customer is verified" and "no change without their confirmation" need a fact
  the model's arguments cannot supply. Mark a field `FromContext()` and the host
  fills it in per call from `context`: it is absent from the schema the model
  fills in, a rule reads it as `self.customer_id`, typed, and a required one the
  host leaves out is refused with the new `ContextError` before any rule runs, so
  no rule can be written to let a missing value through. With `Query()`,
  `Body()`, `Path()` or `Header()` beside it the value is sent too, which is a pin
  whose value arrives per call; without one it is only for the rules.
  `egress_map` lists it as withheld with the reason `context`. The whole mapping
  also reaches every validator as `info.context`, for a rule on a nested model.
  Every adapter carries `context`: the OpenAI `run(..., context=...)` loop;
  LangChain's `CharterMiddleware`, which reads the agent's own context
  (`agent.ainvoke(..., context=...)`, a dataclass, `TypedDict` or pydantic model)
  on every call, and `to_langchain(..., context=...)` outside an agent; and
  `build_server(..., context=...)` for MCP, which takes a mapping or a function
  of the MCP request context.
- **A Luma pack, `charter.packs.luma`: 74 tools**, drafted from Luma's OpenAPI
  document and then reviewed by hand. Charter now ships 687 tools across
  seventeen APIs.
- **`scripts/openapi_to_pack.py`, which drafts a pack from an OpenAPI document.**
  It copies every parameter, body field, enum member, constraint and description
  word for word, marks `readOnly` as `Mode("response_only")` and `deprecated` as
  `Mode("disabled")`, and prints what a spec cannot say for the reviewer to
  decide. It refuses to write over an existing pack, so when a vendor's spec
  moves, draft it into `--out` and diff. It lives in the repository, not the
  installed package.

### Changed

- **Requires pydantic 2.12.3 or later, up from 2.9.** The old floor was never
  tested: CI resolved to the newest pydantic on every run. Measured against each
  release, on pydantic 2.12.2 and earlier building a tool's view rewrote the
  author's own fields, so a field marked `WireName` refused its own wire name:
  `gcalendar` refused `iCalUID` and `outlook` refused a message's `from`. 2.11
  fails 18 tests, 2.10 fails 91. A new CI job installs exactly the floors
  `pyproject.toml` declares, pydantic's and httpx's, on Python 3.10, and a test
  keeps the two in step. If something else pins pydantic below 2.12.3, upgrade
  it: those versions were already sending the wrong calls.

- **`scopes_for` returns the fewest, narrowest scopes that cover the tools,
  rather than every scope they list.** For tools declared with plain scopes the
  answer is the same union as before. Where tools offer alternatives, it drops a
  scope a broader one in the set already covers, so an agent that reads and
  relabels mail asks for `gmail.modify` alone, not `gmail.readonly` beside it.
  Which scope covers which is read off the tools' own `AnyOf` lists rather than
  declared, and the answer does not depend on the order the tools are passed in.
  Two tools listing the same two scopes in opposite orders raise
  `DeclarationError`.
- **Each Google tool lists the scopes Google accepts for its method, instead of
  one scope per pack.** Every Gmail tool but `threads_delete` used to declare
  `gmail.modify` and every Drive tool `drive`, so an agent that only sent mail,
  or only created a file, needed a restricted scope and with it Google's yearly
  security assessment. Now `messages_send` asks for `gmail.send` (sensitive), the
  label tools for `gmail.labels`, the creates in Drive, Docs, Sheets and Forms
  for `drive.file` (non-sensitive), and the readers for their `.readonly`
  scopes. Every option is one Google's discovery documents list for the method,
  and `scripts/live_google_scopes_check.py` calls each tool against a real
  account with exactly each scope it offers, and with none. The `SCOPES`
  constant of each Google pack is now `scopes_for(TOOLS)`: `gmail.SCOPES` is the
  full mailbox, since `threads_delete` needs it and it covers every other tool.
  A grant you already hold keeps working.
- **GitHub, Linear and Shopify tools declare their scopes per tool.** GitHub's
  repository tools ask for `repo`, the security-alert tools for
  `security_events` or `repo`, the notification tools for `notifications` or
  `repo`, and `search_users` for nothing; `github.SCOPES` is unchanged. Linear's
  tools declared none: readers now ask for `read`, `issue_create` and
  `attachment_create` for `issues:create` or `write`, `comment_create` for
  `comments:create` or `write`, the other mutations for `write`, and
  `webhooks_list` and `webhook_get` for `admin`, which Linear requires to read
  webhooks. Shopify's
  declared none either: each asks for the access scopes of every object its
  document reads, so `orders_list` needs `read_customers` as well as
  `read_orders`. Each vendor's statement is recorded in
  `tests/test_scope_declarations.py`, apart from the declarations, so the two can
  be compared.
- **Slack tools declare their own scopes, for a bot token and a user token.**
  Every tool used to inherit the eleven scopes the readers, posters and reactors
  share between them, so a poster asked to read every channel's history.
  `chat_post_message` now asks for `chat:write`. `search_messages`, which a bot
  token cannot call, used to ask a bot for those eleven and never for
  `search:read`: it is now `Unavailable` for `slack.BOT` and needs `search:read`
  for `slack.USER`. `slack.SCOPES` is every tool a bot token can call, and
  `scopes_for(slack.TOOLS)` raises, naming `search_messages`; leave it out, or
  ask with `kind=slack.USER`. `missing_scope` and `not_allowed_token_type` moved
  from `SLACK_ENVELOPE.permission_errors` to `SLACK_REFUSALS`, and still raise a
  `CredentialError` that keeps the token.
- **Outlook tools accept the higher Graph permissions Microsoft lists, so
  overlapping consent lines drop out.** A reader now accepts `Mail.Read` or
  `Mail.ReadWrite`, so an agent that reads and writes asks for `Mail.ReadWrite`
  alone, and `outlook.SCOPES` is four permissions instead of eight.
  `translate_exchange_ids` asks for `User.Read`, which Microsoft accepts beside
  `User.ReadBasic.All`. `outlook.SCOPES` is now `scopes_for(TOOLS)`.
- **Granola note tools ask a personal key for `personal` and `public`**, the
  access reaching every note takes; they declared nothing. `granola.SCOPES` is
  new.

### Fixed

- **A rule on the whole call no longer crashes a tool that does not show the
  model every field.** A `model_validator(mode="after")` was carried onto the
  model's view as written, and read fields by name, so a field the view lacked
  raised `AttributeError`: `gcalendar.events_list` with `order_by` pinned could
  not be called at all, and with `time_max` cut it failed whenever `time_min` was
  set. The rule now reads the call as it is sent: a field cut by a projection or
  withheld by `Mode` reads as its default, at any depth, and on a tool that pins a
  value or takes one from the host the rule runs once, on the view the runtime
  executes, where the pin is set. That includes LangChain's own validation of the
  view, which runs before Charter's.

- **A Meet link Google failed to make was trimmed out of the event.** A
  conference asked for with `conferenceData.createRequest` is made after the
  event is saved, and Google reports `pending` or `failure` inside the 200 that
  saved it. The Calendar handlers dropped that status, so the agent saw an
  event with no join link, the same as one that never asked for a link. It now
  comes back as `conferenceStatus` whenever it is not `success`.
- **Every pack docstring's example failed on its first line.** Ten packs opened
  their example with `from charter import StaticTokenProvider`, which has been
  `charter.auth` since before 0.1.0. They import it from there now, and a
  conformance check reads each pack's example the way `ainvoke` would: its
  imports exist, its tools exist, and its arguments pass the tool's validation.
- **Docs examples that could not run as written.** The paging examples on the
  GitHub and Linear pages raised `UnboundLocalError` before their first request;
  Outlook's `send_mail` and `messages_create`, Slack's `conversations_open` and
  Stripe's `refunds_create` showed `ainvoke({})`, which each refuses; and the
  API-key factory's page listed 7 of its 17 parameters. Every example on a pack
  page and every written-out factory signature is now checked against the code.

## [0.5.2] — 2026-10-15

### Added

- **An Outlook pack: `charter.packs.outlook`, 56 tools over the mail API in
  Microsoft Graph v1.0**, one per Graph operation and named after it —
  `messages_update` is `PATCH /me/messages/{id}`, and marking read, flagging and
  editing a draft are all that one operation, as they are in Graph. Messages,
  drafts, replies and forwards, MIME, attachments, folders and search folders,
  categories, Inbox rules, mailbox settings, Focused Inbox overrides, open
  extensions and extended properties, MailTips and ID translation. Graph's
  `@odata.nextLink` comes back as `next_link` and goes back in under the same
  name. Its query replaces the arguments', and the folder it is a page of is
  taken from its path, matched against the tool's own routes: a link passed on
  its own stays in its folder, and one of another collection is refused, so a
  rewritten link cannot move the call to another endpoint. `messages_delta`
  pages with `max_page_size` (`Prefer: odata.maxpagesize`) and offers no `$top`,
  which on a delta round ends it and drops the messages after it. Query options
  Graph accepts and ignores — `$select` on mailbox settings, `$filter` on
  categories, `$top` and `$filter` on attachments — are not offered.
  `$MICROSOFT_ACCESS_TOKEN` is the environment fallback, and
  `charter-mcp --pack outlook` serves it.

- **Routes: one operation served at several paths is one tool.**
  `url_template` takes a sequence of templates, most specific first, and a call
  goes to the first one whose placeholders it filled:
  `("me/mailFolders/{folder_id}/messages", "me/messages")` is one
  `messages_list` with an optional `folder_id`. The model sees an optional
  argument and no URL; no adapter reads one. A sequence is checked when the tool
  is built — every placeholder a `Path()` field, no route shadowed by an earlier
  one, a last route every call can fill. `Tool.url_templates` holds them all,
  and a `ToolCall` records the route a call took.

- **`Body(media_type=...)`: one operation, two body formats.** A field so marked
  is the whole request body when it is set, sent as-is in that media type, and
  excludes every other body field — a rule derived from the marker, enforced in
  the view the model fills in and listed by `conflict_map`. It is not counted
  when the other body fields decide whether to unwrap. Graph's `sendMail` takes
  `message` or `mime` this way.

- **`NetworkError`, a sixth `CharterError`.** A connection that fails, drops
  or times out raises it, wherever Charter sends a request: a tool's call and
  each redirect hop, the token request in front of it, a code exchange, a
  revocation. Its message tells a model the arguments were not the problem, and
  whether the request can have taken effect — `may_have_taken_effect` is False
  only when the connection never opened, so a host knows when a retry is safe.
  The `httpx` exception is `__cause__`.

- **`Header()`: an argument the API takes as a request header.**
  `Header("Prefer", template="odata.maxpagesize={}")` sends a field's value in
  that header; the model sees an argument like any other. For what the model
  decides — a value the host decides per call is still
  `ainvoke(headers=...)`. A header value holding a line break is refused before
  the request, and a `Header()` field cannot name `Authorization`, `Cookie`, a
  header httpx derives, the tool's credential header, or one of its
  `static_headers`. Generated pack pages list these arguments under Headers.

- **`Format("mime_base64")`.** The RFC 822 message `rfc822_base64` builds, in
  standard base64 with padding — what Microsoft Graph's MIME endpoints decode.
  They answer the base64url form with `400 Invalid base64 string for MIME
  content`.

### Changed

- **`Tool.invoke()` raises Charter's own errors without asyncio's frames.** A
  missing credential, a refused argument or an API that said no used to arrive
  under twenty lines of event-loop and executor frames, with the fix at the
  bottom. The traceback now ends at your call. Any other exception keeps all of it.

- **A `None` in a `build_request` query or path override removes that key.** A
  query key used to go out as an empty parameter, and a path key as `None` in
  the URL. An override can now consume a field it rewrote into another
  parameter, and clear a placeholder to choose the wider route.

- **A tool failing ends the call, never the agent.** The OpenAI loop, the
  LangChain adapter and the MCP server used to let an exception that was not a
  `CharterError` propagate, which ended the run. It is now logged with its
  traceback on the `charter` logger, and the model is told the tool failed on
  its side, that its arguments were not the cause, and to tell the user rather
  than retry. The exception's own text is not passed on.
  `charter.types.errors.unexpected_failure_text` is that message, for a host
  running its own loop.

- **An observed call that raised something other than a Charter error is
  `outcome="error"`**, not `transport_error`. A connection failure is a
  `NetworkError` now, still `transport_error`, with `error_type` the `httpx`
  class it wraps.

### Fixed

- **A dropped connection escaped every adapter.** `httpx`'s exceptions are not
  `CharterError`s, so a connect or read timeout — from the API, or from the
  token refresh in front of it — passed the adapters' handlers and ended the
  agent. They are `NetworkError`s now.

- **A `ConflictsWith` on a `Format` field was never enforced.** The `Format`
  pass moves a field's markers onto its retyped annotation, and the conflict
  check read them off the view, where they were gone. Rules are now read off the
  author's schema for the fields the view keeps.

- **A query parameter with a `WireName` was listed under "Body" in the
  generated tool reference.** The generator keyed placements by the camelCased
  field name, which a wire name like `iCalUID` or `$select` never matches.
  Google Calendar's `events_list` (`iCalUID`) and Firecrawl's
  `developer_search` (`min_stars`, `max_stars`) and `research_papers_search`
  (`from`) pages had it wrong; each is a query parameter in the vendor's
  reference, and the packs always sent it as one. The same keying dropped the
  pills of a field with a wire name: Calendar's `iCalUID` lost the `import`
  pill that says when it may be set. Every lookup now goes through the name the
  schema publishes, and a test holds the generator to it.

- **A `Format` field lost its own description.** A transform registered without
  an `llm_description` carried a placeholder, `"str data"` for a `str`, and the
  placeholder replaced the field's `Field(description=...)` in what the model
  read. Such a field now keeps its own description; an `llm_description`, when
  set, still replaces it, which is right for an encoding whose field was
  described for the wire ("a base64url encoded string"). `TransformSpec.
  llm_description` is `None` when none was given. The built-in `field_mask` no
  longer sets one, so 21 Sheets and Forms mask fields read Google's description
  again ("The root `cell` is implied and should not be specified") instead of
  "Field mask paths". `gsheets.spreadsheets_batch_update` grows from 44,934 to
  45,765 tokens of schema.

## [0.5.1] — 2026-10-07

### Fixed

- **A refresh whose caller was cancelled lost the rotated refresh token.** A
  timeout, a client hanging up or an MCP cancel cancelled the refresh with the
  call. By then the server had spent the old refresh token and put the new one
  in an answer nobody read, so `on_refresh` never stored it and the next call
  presented the spent one. Against a server that refuses a spent token even
  before its successor is used, as GitHub does, measured live, the user had to
  connect again. (Notion keeps the spent one valid until the newer grant
  serves a call, which hides this case.) A refresh now runs as a task
  of its own, shared by every call waiting on it, and finishes whatever
  happens to them: its answer is always adopted and stored. Measured with
  eight processes on two machines sharing one store, serving sixteen users
  for ninety seconds with three calls in ten given a timeout: before, 638
  cancelled calls lost seven rotations and four users' grants, with 1,140
  calls told to reconnect. After, 586 cancelled calls lost nothing, and
  every one of 128 refreshes was stored.

- **One failed `on_refresh` write disconnected the user in the process that
  refreshed.** The docs said the token stayed good for that process. But a
  client given a `GrantLoader` reads the store before every refresh, and it
  read back the spent refresh token the failed write had left there, over the
  new one it held. A client now remembers the refresh tokens it has rotated
  away from and never adopts one from the store. It runs `on_refresh` again
  in the background, as soon as the refresh is done and then every five
  seconds of calls while the store still holds the spent token, so the other
  processes stop presenting it, and no call waits on it. It writes nothing
  over a store that has moved on to another grant, or to none.

- **The documented refresh lock deadlocked under many users.** The example
  took the lock's connection from the pool the loader and `on_refresh` use.
  Each refresh then held one connection and waited for a second, so as many
  users refreshing at once as the pool had connections stopped every refresh
  in the process, and every query sharing the pool. Measured with a pool of
  four, four users refreshing at once made no progress in twenty seconds. The
  docs no longer show a database-specific lock: they give the lock's contract,
  and the rule that it must not hold what the loader and `on_refresh` need.

- **Calls waiting on a refresh that failed each tried it again, in turn.**
  Twelve calls against a token endpoint answering a slow `503` made twelve
  requests, one after another, the last call waiting twelve times as long,
  all of it holding the refresh lock. They now share the failure, each with an
  error of its own.

- **Two threads refreshed one grant twice.** The client's lock was an
  `asyncio.Lock`, one per event loop, and `Tool.invoke()` runs a loop per
  call. Against a server that rotates, the second thread presented the refresh
  token the first had just spent and was told the user had to connect again.
  The lock now holds across threads and loops.

- **A cancelled first call for a user cancelled the calls waiting on it.**
  `SubjectProvider` shares one read of the store among concurrent first
  calls, and handed the reader's `CancelledError` to the rest, which ended as
  though they had been cancelled too. One of them now reads the store instead.

- **`revoke()` reported "already gone" from the cool-down alone.** On a server
  revoked by access token (GitHub, Slack, Shopify, Notion), a client in the
  60-second dead-grant cool-down returned `False` without a request, even while
  holding a valid token. The cool-down can follow an answer about one spent
  refresh token rather than the grant (GitHub's `bad_refresh_token`), so the
  host deleted its row and the app stayed authorized. `revoke()` now sends the
  revocation with any token still valid for the request, and only the server's
  answer decides.

### Changed

- **`SubjectProvider.revoke()` keeps a client that reads your store.** It used
  to forget the revoked client. A call in the moment before the host deleted
  the row then built a new one from the row and sent its access token, which
  Stripe accepts for seconds after an uninstall. An `OAuth2Client` given a
  `GrantLoader` is now kept: it refuses the revoked grant while the store holds
  it, and takes up a new one when the user connects again. Other providers are
  forgotten as before. Revoking a client a second time asks nothing and returns
  `False`.

- **A `GrantLoader` that returns `None` means no grant is stored.** The error
  is a `CredentialError` whose `reauthorize` is true, so a user who
  disconnected in another worker is shown a reconnect button, not a storage
  error. A loader that returns something with no refresh token in it still
  raises as a bug.

- **`TokenGrant.scopes` splits on commas as well as spaces.** GitHub, Slack and
  Shopify send `repo,read:user`, which came back as one scope. The GitHub page
  told readers to split it themselves, which still works.

## [0.5.0] — 2026-10-07

### Added

- **Disconnecting a user revokes the grant.** Charter could connect a user and
  keep their token fresh, but had no way to disconnect one, so a "Disconnect"
  button either deleted the stored refresh token, which leaves the grant live
  at the provider with every scope it was given and the app still listed on
  the user's account, or called the provider's revocation endpoint by hand
  beside Charter. `OAuth2Server(revocation=Revocation(...))` declares how a
  server ends a grant: RFC 7009 by default, one POST of the refresh token, and
  each vendor's departure a field rather than code. `await client.revoke()`
  sends it, `await subject_provider.revoke(user_id)` does it for one user of
  many and forgets their client, and `revoke_token(server, ...)` revokes a
  token held as a string, such as a Slack bot token. A grant already gone
  returns `False` rather than raising, and a revoked client refuses to refresh
  until the user connects again. An access token sent where the refresh token
  belongs raises instead when the server calls it dead: Google answers a
  lapsed access token exactly as it answers a revoked grant, and the grant
  behind it stays live. A client revoking with an access token sends the one
  its store holds, and renews it once if the server calls it dead: GitHub and
  Notion retire a worker's token when another worker refreshes, and a
  disconnect from that worker used to fail on GitHub and, on Notion, report
  `True` with the grant still live. `discover()` reads `revocation_endpoint`.
  Every documented server declares one: Google (the refresh token alone),
  Linear (the refresh token, with `token_type_hint`, which it requires),
  Notion (the access token, JSON and Basic auth), GitHub
  (`DELETE /applications/{client_id}/grant`), Slack (`apps.uninstall`) and
  Shopify (`DELETE api_permissions/current.json`, which uninstalls the app).
  Stripe Apps has no endpoint that revokes a token: a grant is an install, so
  disconnecting uninstalls the app, two requests through Stripe's App
  Installs API. A `revocation` may now be a `Revoker`, a provider's own
  procedure kept in its pack, which sends its steps through
  `GrantToRevoke.send` so authentication and error handling stay Charter's,
  and `charter.packs.stripe.StripeAppUninstall` is Stripe's; the client keeps the `stripe_user_id` it needs from the
  exchange or any refresh. Measured, the install was gone within seconds and
  the tokens with it, and the next install was a fresh one. `revoke()`
  returns once Stripe accepts; `wait_seconds` waits for the install to be
  gone, for scripts and tests, and the page shows confirming by
  `apps.install.deleted` instead. Not Connect's
  `oauth/deauthorize`, which left the app installed and its reinstall broken.
  The Google packs' shared `GOOGLE` declaration carries its revocation too.

- **Several processes can serve one user against a server that rotates.**
  Each worker's client held its own copy of the grant. Once one worker
  refreshed, the others' refresh tokens were spent, so their next refresh
  answered `invalid_grant` and Charter told the user to authorize again, for a
  grant that was fine. Against Stripe it is worse: a refresh revokes the
  previous access token within seconds, so two workers that each refreshed
  failed each other's calls in turn. Both reproduced against Stripe.
  `OAuth2Client`'s `refresh_token` now also takes a `GrantLoader`: a function
  reading the grant `on_refresh` stored. It is read whenever the worker's token
  is due or refused, and once more on `invalid_grant`. When it returns a
  `TokenGrant` whose access token is still good, that token is used and no
  refresh is made, so one refresh serves every worker. Passing a string works
  as before.
- **`OAuth2Client(refresh_lock=...)`**, a lock across processes held while
  the client reads the stored grant, refreshes, and stores the result. Against
  a server with reuse detection (RFC 9700 §4.14), two processes presenting one
  refresh token revoke the grant, and quietly: the loser takes the winner's
  stored access token, so nothing fails until the next renewal finds no
  refresh token left. Rereading the store cannot recover that, so there the
  lock is mandatory. Charter holds no connection to your store, so the lock is
  yours; it requires a `GrantLoader`.
- **`OAuth2Server(exchange_params=...)`**, vendor fields for the code
  exchange. Shopify issues its expiring offline token, with a refresh token,
  only when the exchange carries `expiring=1`, and public apps must use that
  token for the GraphQL Admin API by January 1, 2027. The Shopify guides
  told you to exchange for the non-expiring token, which the pack's own API
  stops accepting from public apps on that date. They now declare
  `exchange_params={"expiring": "1"}` and renew per store through
  `OAuth2Client`.
- **`OAuth2Server(default_expires_in=...)`**, the token lifetime for a server
  that documents one but leaves `expires_in` out of its response. Stripe's
  tokens last an hour and its response never says so. Without a lifetime the
  client kept a token until the API refused it, and that call failed; with
  one, it renews the token shortly before the hour. A response's `expires_in`
  still wins. The documented `STRIPE_APPS` declares `3600`.
- **`scripts/live_oauth_check.py`**, one live check for every provider
  Charter documents: Google, Slack, GitHub, Linear, Notion, Shopify and Stripe.
  `connect` installs through Charter's own consent link, or on the endpoint of
  a link the provider gave you (Stripe's External test link). `check` calls
  read-only tools, has two workers share one grant through a hand-over, and
  sets each provider's documented refresh behaviour against what it does: a
  row of the provider table that disagrees fails. `expiry` holds a token until
  it lapses, and measures the lifetime of one with no stated expiry.
  `--listen` catches a tunnelled `https` redirect on a local port, and
  `--landed-file` takes the address a browser landed on from a file, for a
  redirect no local listener can reach. Against a real store, a merchant's
  first install through Charter's link, on a plain `http://localhost`
  callback, returns Shopify's expiring offline token for the exchange as
  sent, and the grant refreshes, rotates, and serves two workers from one
  refresh.
- **`CredentialError.reauthorize`**, true when the grant itself is gone and
  only the user authorizing again brings it back. Until now your app could tell
  that from a failure worth retrying only by reading the message, so it could
  not reliably show a reconnect button.
- **`scripts/live_oauth_stress.py`**, several real processes on one Stripe
  grant, built the way the docs say, every one finding the token due at the
  same moment. Run with four processes on one machine, through a SQLite store
  and a file lock: 6,969 calls in ten minutes, none failed, and one refresh
  per renewal. Run with nine processes on Fly machines in Paris, Virginia and
  Singapore, through Postgres and the documented `pg_advisory_xact_lock`:
  8,803 calls, none failed, and one refresh per renewal. Its `no-lock` mode is
  the control: 104 of 1,976 calls failed, so the harness sees a broken setup.
- **`GrantLoader` and `RefreshLock` are exported from `charter.auth`**, beside
  `OnRefresh`, so a host can name them. `OAuth2Client.from_grant` takes a
  loader and a lock too.

### Fixed

- **Slack's, GitHub's, Linear's and Shopify's dead grants are recognised as
  dead.** Charter knew a dead grant only by RFC 6749's `invalid_grant`. Slack
  answers a bad refresh token with `invalid_refresh_token` and an uninstalled
  app with `token_revoked`, inside an HTTP 200; GitHub answers
  `bad_refresh_token`; Linear `invalid_request`; and Shopify `invalid_request`
  in a 401, for the refresh token an uninstalled app leaves behind. All four
  were measured against the live services.
  So against any of them, every tool call for a disconnected user asked the
  token endpoint again instead of once a minute. The error did not say the user had
  to authorize again, and a worker holding a refresh token another had spent
  failed instead of reading the store for the successor. `OAuth2Server` takes
  `dead_grant_errors`, the server's own codes for a dead grant, and the
  documented Slack, GitHub, Linear and Shopify declarations list theirs.
- **A token endpoint's error no longer carries the credential it refused.**
  Servers quote what they reject: Stripe answers a used refresh token with
  "Refresh token does not exist: rt_...", and that text became the
  `CredentialError` message, and from there a log line. The refresh token,
  code, PKCE verifier and client secret a request sent are now replaced by
  `***` wherever the server's error repeats them, in `OAuth2Client` and
  `OAuth2Flow.exchange` alike.

### Documentation

- **What each provider does**, in Getting the grant: for Google, Slack, GitHub,
  Linear, Notion, Shopify and Stripe, the access token's lifetime and whether
  `expires_in` is sent, whether the refresh token rotates, whether a refresh
  retires the previous access token, and what a spent refresh token gets. Read
  from each provider's own documentation, linked, and marked where it was
  measured instead. The provider pages for GitHub and Slack, and the Linear and
  Notion sections, now say what their refreshes do to the tokens other
  processes hold.
- **A lock around the refresh**: when it is mandatory, with a Postgres
  example, and why an `on_refresh` that fails matters more with several
  processes.

- **Register a Stripe App**, beside the other providers' app guides: the CLI,
  the manifest's OAuth fields and the permission each tool needs, the upload,
  and the External test link. Written from a live run against Stripe. Until an
  app is published, Stripe honours only the test link, whose path names a
  channel, and the documented `/oauth/v2/authorize` endpoint is not active. A
  token for the account that owns the app is refused on every call, so the
  test needs a second account.
- The Stripe section of Every pack says both, and that the access token is a
  restricted key limited to the manifest's permissions. The guide also covers
  publishing, and what the public link answers until Stripe approves the app.
- **More than one process**, in Getting the grant: why a copied grant goes
  stale across workers, why Stripe's workers have to share the access token
  too, and the loader that does both, with Stripe's measured behaviour.
- **The `OnRefresh` reference showed the wrong signature.** It described a
  callback taking a `TokenGrant`. Charter calls it with the new credentials and
  the refresh token, so the example raised, and because an `on_refresh` that
  raises is only logged, the rotated token was silently never stored.
- **Notion, Slack, GitHub, Linear and Google, run live.** Through
  `scripts/live_oauth_check.py`, each one completed:
  - connect through Charter's own consent link;
  - read-only tools;
  - two workers sharing one grant;
  - the handover at renewal;
  - a refresh, and a spent refresh token presented again.

  What their docs leave out is now in the provider table, measured. Notion
  rotates its refresh token, retires the previous access token about three
  seconds after a refresh, and refuses a spent refresh token. Slack and Linear
  answer a spent refresh token within their grace periods with the current
  one, and Slack's grace ended between 4 and 8 minutes. GitHub refuses a spent
  token with `bad_refresh_token`. Slack accepts Charter's PKCE challenge from an
  app that has not opted in to PKCE, and scopes joined by spaces.
- **The Notion guide gave each worker a copy of the refresh token.** Notion
  retires the previous access token within seconds of a refresh, so a second
  worker following it failed the other's calls, and presented refresh tokens
  already spent. It now reads the whole grant from the store, as the Linear and
  Stripe sections do.
- **The lock was called optional for Stripe.** Measured with four processes
  due together and no lock, 104 of 1,976 calls failed, and a refresh that
  lost the race read as `invalid_grant`, which tells the user to authorize
  again for a grant that was fine. The lock section now says to take the lock
  wherever a refresh retires the previous access token (Stripe, GitHub,
  Notion), and the Stripe and Notion sections point to it.
- **Every pack's "Many end users" snippet reads the stored grant** through a
  loader, instead of handing the client a copy of the refresh token that goes
  stale when another worker refreshes.

## [0.4.0] — 2026-10-05

### Added

- **Stripe search: seven `*_search` tools**, one per resource Stripe can
  search — customers, charges, invoices, payment intents, prices, products and
  subscriptions. Each takes a `query` in Stripe's search language
  (`email~'amy' AND metadata['plan']:'pro'`), and each schema names the fields
  that resource accepts, so the model is not left guessing which ones exist.
  Search pages with a token Stripe hands back, not the last object's id, so it
  declares its own `STRIPE_SEARCH_PAGINATION` (`next_page` → `page`). The
  response handlers now recognise the `search_result` envelope; before, a
  search answer was read as a single object and trimmed down to nothing.
- **`expand` on the Stripe search tools**, as Stripe documents it: up to
  four properties deep, with `data.` reaching into the results
  (`data.customer`) and `total_count` returning the number of matches, to
  10,000, without fetching them. A fifth level is refused before the request.
  The response handlers keep what was expanded, where they used to trim it
  away: an ID that came back as an object, and the fields Stripe sends only
  when asked (`currency_options` on a price, `refunds` on a charge), with
  their empty fields dropped at every depth.
- **Every pack can serve each of your users their own account.** Stripe,
  Linear, Granola, Firecrawl and Tavily took one API key per process, so an
  application whose users connect their own Stripe or Linear could not use
  them. Their `configure()` now also takes `credential_provider=`, read on
  every call, so a `SubjectProvider` puts each user's key or OAuth token on
  that user's calls. `configure(api_key=...)` works as before. Linear sends a
  personal key (`lin_api_...`) bare and an OAuth access token as `Bearer`,
  choosing per call, since one application holds both kinds.
- **Shopify's `shop` can be a function**, called on every request, for an
  application whose merchants each connect a store. Combined with a single
  `access_token` it raises, since that token belongs to one store.
- **`OAuth2Server` declares four more departures from the RFC**, so Stripe,
  Notion, Linear and Shopify consent flows go through `OAuth2Flow` and
  `OAuth2Client`: `token_endpoint_auth_method="secret_key_basic"` (Stripe's
  token endpoint takes your secret key as the Basic username),
  `uses_scopes=False` (Notion and Stripe Apps set permissions at registration,
  so `authorize()` sends no `scope`), `scope_separator=","` (Linear, Shopify),
  and `token_request_format="json"` (Notion). `authorize()`'s `scopes` now
  defaults to empty; a server that uses scopes still refuses an empty list.
- **[Connect your users' accounts](https://docs.r28.ai/charter/auth/your-users)**:
  for every pack, how a user connects, what to store, and the server constants
  for Linear, Stripe Apps, Notion and Shopify.

### Changed

- **`gdocs.documents_get` asks for `documents.readonly`**, not the full
  `documents` scope. `scopes_for()` reads it off the tool, so an agent that only
  reads documents gets a consent screen that says "see your Google Docs" instead
  of "see, edit, create and delete all your Google Docs" — the easier one for a
  user to accept and for Google to verify. The two write tools still need
  `documents`. A grant made for the full scope covers the read-only one, so
  existing users are not asked again.
- The five API-key packs are built on `oauth_tool_factory` with a
  `DeferredCredentialProvider`, so their tools carry `credential_provider` and
  no `api_key_headers`. Code that read a pack's private `_headers` should use
  `charter.packs.is_configured()`.

## [0.3.1] — 2026-10-04

### Added

- **`charter.packs.is_configured(pack)`: whether a pack has a credential to
  call with**, from its `configure()` or from the environment it reads by
  itself. It is the test the pack makes before its first call, so a host can
  tell "connected" from "not yet" without making one. `charter-families` had
  been reading each pack's private `_credentials` and `_headers` to answer
  that; a rename on Charter's side would have reported every app as not
  connected, and nothing would have failed.

## [0.3.0] — 2026-10-03

### Added

- **`token_header` on `oauth_tool_factory`, for an API that reads its OAuth
  token from a header of its own.** `None` keeps `Authorization: Bearer
  <token>`; a name sends the token bare in that header. The token still comes
  from the credential provider on every call, so a renewing provider keeps
  renewing, which a key in `api_key_headers` could not.
- **Shopify renews its own token.** A Dev Dashboard app's token lasts 24 hours,
  and the pack held whatever it was given until it stopped working. It now
  takes the app's client ID and secret — `configure(shop=...,
  client_id=..., client_secret=...)`, or `$SHOPIFY_CLIENT_ID` and
  `$SHOPIFY_CLIENT_SECRET` beside `$SHOPIFY_SHOP` — and trades them for a
  token through Shopify's client credentials grant, again shortly before each
  one expires. That is what keeps the MCP server working past its first day.
  The pair wins over `$SHOPIFY_ACCESS_TOKEN` when both are set. A store's
  older `shpat_` token, which does not expire, works as before.
- **The MCP adapter serves prompts, instructions and tools of its own.**
  `build_server(..., prompts=..., instructions=..., local_tools=...)`, and the
  same on `serve` and `serve_async`. A prompt is an MCP prompt with one
  optional `details` argument, which Claude Code lists as a slash command.
  `instructions` go out in the `initialize` result, ahead of the first
  message. A local tool is listed after the Charter tools and answered
  in-process, for what belongs to the server rather than to an API. All three
  default to nothing, so an existing server is unchanged.

### Changed

- **A pack's models are built the first time they are used, not when the pack
  is imported.** Every model a pack declares is now a `PackModel`
  (`charter.types.model`), which defers pydantic's build. Importing the packs the
  engineering family serves, and building its 59 tools' schemas, went from 5.1s
  to 3.1s (best of four each, alternating). Recursive modules end with
  `resolve_forward_refs(...)`, which rebuilds only the models whose fields did
  not resolve, dependencies first so each rebuild reuses the last: Sheets' went
  from 0.94s to 0.22s. `partial_of` of a pack model is deferred too. The resolvability check at tool construction now reads resolved
  fields rather than whether a model is built. On pydantic older than 2.11,
  which cannot say a model's fields resolved without building it, models build
  eagerly as before. Validation, serialization and schemas are unchanged.

- **Breaking: `notion.pages_create` takes content as `markdown`, not blocks.**
  Notion accepts the same block tree under `children` and under its alias
  `content`, and the two were most of the tool: 15,787 tokens of schema, now
  4,888. Pass the page as a `markdown` string, which Notion parses into blocks
  at any depth. `notion.pages_create_full` keeps both block fields and is left
  out of `TOOLS`, the way Linear's `*_full` tools are; `blocks_children_append`
  still builds a tree block by block on a page that exists.
- **Breaking: `gsheets.spreadsheets_create` creates the shell.** The request is
  the whole Spreadsheet resource, so it offered every chart, pivot table and
  filter view at creation: 31,961 tokens, 27,450 of them under `sheets`. It now
  takes the spreadsheet's properties and each sheet's properties, 2,532
  tokens; values go in with the values tools afterwards.
  `gsheets.spreadsheets_create_full` keeps the whole resource. Together the two
  take the fifteen packs from 458,296 tokens of schema to 417,968.
  `spreadsheets_batch_update` is unchanged: the pack-writing skill keeps a
  oneof complete and leaves narrowing it to the deployment.

- **The Shopify pack is built on `oauth_tool_factory`.** Its tools carry a
  `credential_provider` and `token_header="X-Shopify-Access-Token"` where they
  carried `api_key_headers`, and the request on the wire is unchanged.
  `configure(shop, access_token)` still works; `configure()` also takes
  `client_id` and `client_secret`, or `credential_provider`, and `shop` may be
  left to `$SHOPIFY_SHOP`. It checks everything before changing anything, and
  refuses to move a fixed access token to another store: pass that store's
  token, or the client ID and secret, which mint per store.

### Fixed

- **A GraphQL query is read-only over MCP.** Every Linear and Shopify tool is a
  `POST` to one URL, so the method alone marked `issues_list` and
  `products_list` as writes: Claude Code asked before each read, and `codex
  exec` refused them outright. The adapter now reads the tool's fixed
  document, and one whose every operation is a `query` is marked read-only.
  Mutations are unchanged.
- **`$SHOPIFY_SHOP` is read when it is needed, not once at import.** A host
  that set it at runtime — `load_dotenv` after the import, or a server
  connecting the store from its keychain — was never seen, and every call said
  the pack had no store, even beside a valid client ID and secret.
- **`$SHOPIFY_SHOP` set to the store's full domain pointed the pack at
  `my-store.myshopify.com.myshopify.com`.** `configure(shop=...)` accepted the
  subdomain, the domain or the URL, and the environment variable was used raw.
  Both now read all three.
- **A token refused before its expiry was sent until that expiry.** Nothing
  dropped a cached token when the API rejected it, so a token revoked early —
  an app reinstalled, a secret rotated — failed every call until the expiry it
  was issued with: a day, for Shopify, or until a restart. A `401`, or an
  envelope's credential error, now tells the provider that issued the token;
  `OAuth2Client` forgets it, and the next call fetches a new one. The refused
  call still raises. A provider of your own can take part by defining
  `invalidate(credentials)`; `SubjectProvider` and the packs' providers pass
  it on.
- **A missing scope dropped a working token.** Slack listed `missing_scope`
  among its credential errors, so once a refusal began dropping the token, a
  renewing provider spent a refresh on every call that lacked a scope, and no
  refresh widens a grant. `Envelope` now takes `permission_errors` beside
  `credential_errors`: codes that still raise `CredentialError`, with
  `status_code=403` and the new `token_refused=False`, but keep the token. The
  runtime drops a token only when `token_refused` is true. Slack's
  `missing_scope`, `no_permission`, `not_allowed_token_type`,
  `ekm_access_denied` and `org_login_required` moved there.
- **A credential sent under a header name of the API's choosing reached the
  debug log whole.** The request log masked a fixed list of names —
  `Authorization`, `X-Api-Key` and a few others — so Shopify's
  `X-Shopify-Access-Token` was written out in full at `DEBUG`, while the
  redirect walk beside it already treated the same header as a secret. Both
  now read one list: every header the request's credential travels in. The
  mask itself showed the first ten characters of a value — three of a bearer
  token, but ten of a bare one — and now shows the scheme and four.

### Removed

- **The four Gmail examples moved to
  [r28ai/charter-recipes](https://github.com/r28ai/charter-recipes).** They are
  runnable demos, CLI flags and a hand-decoded dry run included, and in
  `examples/` they read as the way to use Charter. `examples/` keeps the
  documentation-grade ones.

## [0.2.7] — 2026-10-02

### Added

- **A `charter-mcp` command.** A client config can now launch the server with
  `uvx --from 'charter-ai[mcp]' charter-mcp --pack gmail`, which needs nothing
  installed beforehand. The configs on the MCP page named `python -m
  charter.mcp`, which works only when the `python` the client finds on its
  `PATH` is the one Charter was installed into. Every client config there now
  uses the `uvx` form. `python -m charter.mcp` is the same entry point and
  still works.
- **`gmail.messages_attachments_get`, the call the attachment ids were kept
  for.** Every Gmail read listed an attachment's id and nothing could fetch it.
  Gmail answers with the file as unpadded base64url, which a standard base64
  decoder rejects. The tool hands a model a text
  attachment as text and says plainly that a binary one is binary, rather than
  decoding a PDF into replacement characters. Code that wants the file derives
  the tool with `response_handler=attachment_bytes` and gets the bytes. Gmail
  now has 24 tools, and Charter 550.
- **Four Gmail examples, one per job an email agent does.** `examples/gmail/`
  holds `reply_all.py`, `send.py`, `read.py` and `save_attachments.py`. Each
  runs with `uv run` on any authorized-user JSON, and the two that send print
  the message instead unless given `--send`.

### Fixed

- **Gmail headers come back under one spelling.** Gmail returns each header as
  the sending server spelled it, and Exchange writes `CC`, so `headers["Cc"]`
  found nothing on an Outlook sender's message and a reply-all built from it
  dropped every Cc recipient, with no error. Every kept header is now keyed by
  its standard spelling (`Cc`, `Message-ID`), on both the `payload` and the
  `raw` read.
- **Gmail's `bodyText` no longer returns a placeholder in place of the
  message.** It took text/plain whenever a message had one, and many senders
  put "View this email in your browser" there beside the real message in HTML.
  The HTML's text now wins when the plain part has fewer than half as many
  words. On a real airline newsletter that is 82 words against 3,289.

## [0.2.6] — 2026-10-02

### Changed

- **Breaking: a tool is published as `<pack>_<tool>`, not `<pack>__<tool>`.**
  `gmail__messages_list` is now `gmail_messages_list`, on every adapter — MCP,
  OpenAI and LangChain alike — and `qualified_name`, `qualified_names` and
  `report_key` return the new form. Hosts join server and tool with `__`
  (`mcp__<server>__<tool>`), and a host that parses its names back cannot tell
  where one containing it splits: Grok Build 1.0 dropped all 23 of Gmail's tools
  at session start, "invalid or ambiguous qualified name", and its model saw
  none of them. One underscore is the shape MCP servers already publish
  (Playwright's `browser_click`, GitHub's `actions_list`), and the name still
  splits back, because a pack label may no longer contain an underscore: the
  first one is the boundary. A pack label with one, or a tool name containing
  `__`, is a `DeclarationError` naming why. **Migration:** replace `__` with `_`
  after the pack in allow-lists, saved prompts, `select:` queries and anything
  that matches a published name; host prefixes such as `mcp__charter__` are
  unchanged. Composed under `mcp__charter__`, the longest shipped name is 60
  characters, one shorter than before.
- **`python -m charter.mcp` sends every schema at startup.** Loading on demand
  was the default, and it depends on a client re-listing on
  `notifications/tools/list_changed` and handing the new tools to the model at
  once. Run against real clients, each reading a live Gmail inbox: Codex 0.160
  logs the notification and keeps the list it started with, so a loaded tool
  never arrives; headless Claude Code 2.1 reported the tools loaded and then
  answered every call with *No such tool available*, for 28 turns; Google ADK
  2.10 reads the list once per turn, so a loaded tool waits for the user's next
  message — within one turn its model called `ToolSearch` about 130 times and
  never reached the tool. Only Hermes Agent followed the loads. With every schema listed, all of them, and Grok Build, OpenClaw and
  Hermes Agent, completed the task. On-demand loading is `--progressive` now,
  and `--no-progressive` is still accepted. `serve()` follows `build_server()`:
  a plain list is every schema, and a progressive `ToolSession` is on demand.
  The cost is the schemas, so the [MCP page](https://docs.r28.ai/charter/using/mcp)
  lists them per pack — Gmail's 23 tools are 8,447 tokens; all fifteen packs are
  458,189.

### Added

- **The Google packs renew a grant from the environment.** `$GOOGLE_ACCESS_TOKEN`
  expires in about an hour and nothing renewed it, so a Google tool served by
  `python -m charter.mcp` failed every call an hour in. The six packs now look
  first for `$GOOGLE_TOKEN_FILE`, the path of an authorized-user JSON file — the
  `token.json` google-auth writes, Hermes Agent's `google_token.json`, gcloud's
  `application_default_credentials.json` — and then for `$GOOGLE_REFRESH_TOKEN`
  with `$GOOGLE_CLIENT_ID` and `$GOOGLE_CLIENT_SECRET`, and renew it through one
  `OAuth2Client` shared by all six. Two servers held open side by side read the
  inbox at minute zero; at minute 62 the one started from an access token got a
  `401` and the one started from a token file read it again. A grant that is
  named but unusable — an unreadable file, an OAuth client file in place of a
  token, a service account key, a refresh token without its client — raises a
  `CredentialError` saying which, instead of falling through to the raw token.
  It is one account per process, which is what the MCP spec prescribes for a
  stdio server; a file other users can read gets one warning to `chmod 600` it,
  and is never refused or modified.
- **MCP tools say whether they write.** Each tool is annotated from its method:
  a `GET` is read-only, a `DELETE` destructive, anything else not read-only,
  and `ToolSearch` read-only. Codex runs a read-only tool without an approval
  prompt and asks before the rest; with no annotations every Charter tool was a
  write to it, and `codex exec`, which cannot ask, refused `gmail_messages_list`.

### Fixed

- **The configuration reference said a sidecar could refresh
  `$GOOGLE_ACCESS_TOKEN` without a restart.** Nothing outside a process can
  change its environment, so that never worked for the MCP entry point. The page
  now documents the grant variables above. Tavily's `TAVILY_API_KEY` was
  missing from both credential tables, and is listed.

## [0.2.5] — 2026-10-01

### Fixed

- **Gmail refused mail to anyone with a non-ASCII display name.** `rfc822_base64`
  built messages with `MIMEText`, whose compat32 policy RFC 2047-encodes a whole
  address header once its display name is non-ASCII, addr-spec included:
  `"Jörg Müller" <jorg@example.de>` went out as
  `To: =?utf-8?b?IkrDtnJnIE3DvGxsZXIiIDxqb3JnQGV4YW1wbGUuZGU+?=`, and the Gmail API
  answers that with `Invalid To header`. The encoder now builds an `EmailMessage`,
  whose header registry encodes the name only, in `To`, `Cc`, `Bcc`, `From` and
  `Reply-To`. Bodies stay 7bit on the wire, base64 or quoted-printable, as before.
  Found while fixing the same bug in Hermes Agent's Gmail skill.
- **Non-ASCII email addresses go out in ASCII, or not at all.** An encoded-word
  inside an address is invalid, and that is what `rfc822_base64` wrote for one. A
  non-ASCII domain (`jorg@müller.de`) now goes out as its punycode,
  `jorg@xn--mller-kva.de`. A non-ASCII mailbox name has no ASCII form without
  SMTPUTF8, so it is refused with a message naming the header, before the
  request, instead of reaching Gmail as an invalid header.
- **`EmailContent` refuses line breaks in its header fields.** A line break in a
  header value is how a second header, a `Bcc`, gets smuggled into a message. The
  encoder already refused one, but with a parse error a model cannot act on; the
  field now fails validation with a message that names it. A folded header, a line
  break followed by whitespace, is one logical line and is unfolded, not refused.

## [0.2.4] — 2026-09-28

### Notes

- **No code changes, for the same reason as 0.2.3, under conditions where it can
  work.** 0.2.3 was cut to force PyPI to republish its cached project page, which
  had been serving a render from 0.1.0. That attempt could not have succeeded: an
  upload fires a cache purge, but the purge needs PyPI's web backend alive to
  regenerate the page, and the backend was down — unannounced — from before 0.2.2
  went out until roughly 12:50Z. Both purges were lost. Downloads were never
  affected, since `files.pythonhosted.org` stayed healthy throughout. The backend
  has since recovered, so this upload's purge is the first one able to land. The
  package is identical to 0.2.2 apart from `__version__`.

## [0.2.3] — 2026-09-28

### Notes

- **No code changes: this release exists to make 0.2.2 visible.** The 0.2.2
  artifacts uploaded and served correctly — both files answer 200 from
  `files.pythonhosted.org` — but PyPI's cached read surfaces disagreed with each
  other and with the upload: the project page served a render from 0.1.0, three
  days old, while `/pypi/charter-ai/json` answered 0.2.1 and the JSON `/simple/`
  index answered 0.2.2. Peer packages were consistent over the same window, so the
  stale object was this project's, not a PyPI-wide lag. An upload re-emits the
  project's purge keys, which is the only lever a publisher has. The package is
  identical to 0.2.2 apart from `__version__`.

## [0.2.2] — 2026-09-28

### Fixed

- **A progressive MCP server comes up in a third of the time on every pack.**
  Building a `ToolSession` sized every tool's schema to decide what to defer, and
  sizing one builds it: about 1.5s for Linear's 128 tools and 8s for the fifteen
  packs together. At
  the default threshold of zero that work has one possible outcome. Nothing can be
  resident — `schema_tokens` cannot reach zero, since pydantic writes `type` and
  `properties` for every model and the smallest parameter schema a tool can carry
  is `{"properties": {}, "type": "object"}`, 9 tokens before a field is declared
  and 16 across the shipped packs — so every schema was derived to answer a
  question that was already answered.

  `python -m charter.mcp` paid it between the client's `initialize` and the reply,
  which made the progressive server — the one that sends no schemas at all — the
  slower of the two to come up, behind `--no-progressive`, which sends every one.
  Over the same handshake, median of seven: `--pack linear` answered `initialize`
  in 4.8s and now answers in 3.3s; all fifteen packs took 14.7s and now take 6.8s.
  What is left is the pack import itself, which is pydantic building the
  declarations — 2.7s of Linear's is its recursive filter graph. A positive
  `threshold` still has to weigh every schema to place it, and still costs what it
  did.

  The partition was also, incidentally, `prepare()` for every tool it walked — and
  for the wrong tools, since a progressive server publishes `ToolSearch` and
  nothing else. `ToolSearch` now prepares each tool as it loads it, which is the
  same work in the same amount at the one point in the exchange where a schema was
  always going to be built. Preparing is the optimisation and loading is the
  contract, so it happens after the load and a tool whose view cannot be built no
  longer takes the rest of the query down with it.

  This finishes what 0.2.0 started under **Performance**. Deriving a view at
  construction was dropped there because it "holds for one tool and not for 128
  that a session will never all expose" — and then the partition touched all 128
  anyway, one layer up, on the first session built over them.

- **`tools/list` no longer rebuilds every loaded tool's schema.** The MCP adapter
  called `llm_json_schema(tool.llm_schema())` per entry, which is the same value as
  `to_json_schema()["parameters"]` without the cache behind it. A client re-lists
  after every `ToolSearch`, so the 40ms-per-tool generation was paid again on each
  load for every tool already loaded. Serving Linear with `--no-progressive`, a
  repeated `tools/list` drops from 707ms to 29ms.

## [0.2.1] — 2026-09-28

### Fixed

- **`pip install 'charter-ai[mcp]'` now installs from wheels on every supported
  platform.** The extra reaches `cryptography` three levels down — `mcp` →
  `pyjwt[crypto]` → `cryptography` — and upstream has retired that wheel platform
  by platform: macOS Intel after 48.0.1 (49.0.0 is arm64-only), Windows ARM64 after
  46.0.3, Windows 32-bit after 48.0.1. With no wheel, pip and uv fall through to a
  source build and the install ends in `cargo metadata`, naming maturin and
  `Cargo.lock` — an error that does not read as anything to do with an MCP server.

  The extra now caps `cryptography` on exactly those three platforms, at the newest
  release each can still install, and leaves Apple Silicon, Linux and Windows x64
  on the current version. Nothing on the served path imports `cryptography` — it
  reaches `mcp` only for OAuth verification on HTTP transports, and Charter serves
  stdio — so the cap costs those platforms no behaviour.

## [0.2.0] — 2026-09-27

### Added

- `format_path_costs` renders `paths(by_cost=True)` as a column, so the branch that
  dominates a schema is visible without reading every label.
- `pass_through`, and `response_handler` on `Tool.derived`. A pack's handler was
  previously take-it-or-leave-it: the only way to change what a tool handed back was
  to rebuild it, restating the URL, credentials, casing and envelope the pack carries.

### Fixed

- Reference pages for `format_path_costs` and `pass_through`, and the `derived`
  signature, which omitted the new argument.
- Live provider tests no longer assert a third party's page content, and a provider
  that will not serve us — expired key, exhausted quota, rate limit — skips instead
  of failing. CI excludes them outright.

## [0.1.0] — 2026-09-25

First release.

### Changed

- **`--pack` takes a list, so one MCP server can hold every pack you want.**
  Repeat the flag or comma-separate the names — `--pack gmail --pack slack` and
  `--pack gmail,slack` are the same thing, order is the order given, and a pack
  named twice is loaded once. `main` and `resolve_packs` do the validation, and a
  bad name is still a usage error: exit 2, with the usage line, which is what
  `choices=PACKS` used to give.

  This is a fix and not only a convenience. An MCP host composes
  `mcp__<server>__<tool>` from the key the server was **configured under**, not
  from the name the server reports, and OpenAI caps a function name at 64
  characters. `docs/using/mcp.mdx` used to say to configure one server per pack as
  `charter-gmail`, so the real prefix on a gsheets server was
  `mcp__charter-gsheets__gsheets__` — the pack spelled twice, 31 characters before
  the tool name starts — and three shipped names went over 64:
  `spreadsheets_developer_metadata_search` landed at 69. Nobody found out because
  `tests/test_naming.py` asserted against `mcp__charter__`, a prefix that setup
  never produced, over 12 of the 15 shipped packs.

  Serving every pack from one server named `charter` takes the pack out of the
  prefix: `mcp__charter__gsheets__values_get` spells it once where
  `mcp__charter-gsheets__gsheets__values_get` spells it twice. The widest shipped
  name now composes to 61 of the 64 available, and the test measures that shape
  across all 15 packs. Nothing is given up — `ToolSession` already spanned packs,
  so three packs still cost exactly one `ToolSearch` up front, and a pack you hold
  no credential for is listed but inert, raising `CredentialError` when called.

  The server keeps the product's own name rather than an abbreviation; the pack
  de-duplication is what pays for it. Two tests in `tests/test_doc_figures.py`
  keep the setup page from drifting back, since no code can see the key a client
  was configured under.

  **Migration:** none required, but collapse your client config to one entry to
  get the shorter names — replace the per-pack servers with a single `charter`
  entry whose `--pack` lists them. Tool names change when you do
  (`mcp__charter-gmail__gmail__messages_send` becomes
  `mcp__charter__gmail__messages_send`), so update any allow-list or saved prompt
  that spells them out.

- **BREAKING: `pack` is now a required argument on both factories.** It was
  optional and defaulted to `None`, and nothing noticed until an adapter tried
  to publish the tool — `DeclarationError: Tool 'list_messages' declares no
  pack` — several steps and one import away from the line that has to change.
  The quickstart hit exactly that on its last step.

  A factory is, in this library's own words, "everything shared across the tools
  of one API". If there is a factory there is an API, and it has a name; there is
  no coherent factory whose tools share a base URL, a credential and a wire
  contract but not a namespace. Requiring it there puts the error on the line
  where the fix goes, at the moment the API is already being named, and a type
  checker catches it before the program runs.

  The label is also validated where it is written rather than where it is
  published: empty, spaces, dots, or a `__` that would stop a qualified name
  splitting back into halves are all refused by the factory with a
  `DeclarationError` naming the call.

  **`Tool(...)` is unchanged and still takes no pack.** That is the one-off a
  caller only ever `ainvoke`s — a test fixture, a private helper — and it is the
  same carve-out `report_key` already makes, for the same reason: nothing filters
  or dispatches on it. Calling such a tool works; only publishing it is refused,
  because a surface where `stripe__products_list` sits beside a bare
  `balance_retrieve` makes any `+stripe` filter or log grep silently miss half of
  it.

  **Migration:** add `pack="..."` to every `oauth_tool_factory` and
  `api_key_tool_factory` call. Every shipped pack already passed one, so nothing
  in `charter.packs` changes, and no published tool name moves.


- **Pydantic's auto-generated `title` keys are no longer sent to the model.**
  Every field and every model got one whether or not anyone asked: `max_results`
  arrived as `"title": "Max Results"`, and a generated view class as
  `"title": "ListMessages_LLM"`. Nothing reads them. OpenAI, Anthropic and MCP all
  ignore `title` in a parameter schema, and a model reading `"Max Results"` has
  the key `maxResults` on the line above it. Across the shipped packs they were
  8,476 strings and 52,061 tokens — 510,250 down to 458,189, 10.2% of the whole
  tool surface spent restating property names.

  A title is dropped only where Pydantic is demonstrably its author: it is
  compared against what Pydantic would have generated for the key it hangs on —
  the field's name under `properties`, the class's name under `$defs` — and kept
  when it differs. A pack that writes `Field(title="RFC 3339 timestamp")` keeps
  it; the 8,476 that restated a field name do not. That test is what makes the
  pruning safe to run over a pack this library has never seen, rather than advice
  in a style guide.

  Applied wherever a schema is generated, so `to_json_schema()`, the OpenAI
  adapter, the MCP server, `schema_tokens()` and `paths(by_cost=True)` all agree.
  The new `charter.execution.schema.llm_json_schema()` is the single place it
  happens.

  **This changes every schema size Charter reports.** If you have figures written
  down — a budget, a dashboard, a doc — they move by about 10%. Nothing about
  which fields are visible changes, and `tests/test_doc_figures.py` now holds this
  project's own quoted numbers against the package so they cannot drift again.

- **The MCP server reports its version.** `serverInfo.version` was the empty
  string on every `python -m charter.mcp` server; it is now Charter's version, so
  a client reporting a misbehaving server can name a release.

### Fixed

- **Two pages drew opposite conclusions from the same two campaigns.**
  [Latency](https://docs.r28.ai/charter/optimization/latency) reported breadth
  as "71.2s vs 64.6s, Charter 10% slower" and built its argument on the
  reversal — "the same two arms went in opposite directions". Those are the
  pre-`stage2-final` cuts. Against the campaigns the evidence page reports,
  Charter is 2.1x faster in breadth and 2.0x in depth, and that page says so:
  "Both campaigns put Charter at roughly half." The supporting figures were
  stale too — "6.79 against 6.32" tool calls, "three times the tool errors",
  "the turn limit six times against once" — against 7.22 vs 7.43, 0.29 vs 0.47,
  and 2 vs 4.

  The section keeps its point and loses the false premise. Wall time is still
  not the number to chase, but the reason is that it is the context ratio
  measured downstream through a provider whose inference time is not yours: the
  raw arm hands the model four to five times the tool output, and the seconds
  follow the tokens. `tests/test_measured_results.py` now checks any page
  quoting a campaign figure, not only the page that owns them.

- **The evidence page cited two files, one of which does not exist.**
  [Measured results](https://docs.r28.ai/charter/guarantees/measured-results)
  named `harness/results/FINAL-breadth/summary.json` and
  `FINAL-depth/summary.json` as its sources. Those are assembly paths in
  `harness/scripts/overnight.sh` for a rerun that never produced a reported
  campaign, and the first directory was never created. The figures were always
  right — `stage2-final` and `stage3-final-all`, 220 + 314 = 534 counted runs,
  chosen deliberately — but the provenance beside them pointed somewhere else,
  and `harness/results/` was gitignored, so nothing on the page could be
  checked and reconstructing which cut was canonical cost more than the page is
  worth. Those two summaries are now tracked (380 KB, the four files; the
  206 MB of `.eval` transcripts stay ignored), and
  `tests/test_measured_results.py` recomputes every figure on the page from
  them — the success table, the combined row, the run total, the z-test, the
  payload, context and token tables, tool errors, guard rejections,
  truncations, wall time, and the per-template scenarios including the
  `github_to_linear` result that goes against Charter. The campaign names are
  asserted too, so replacing the reported cut is an edit to the suite rather
  than a directory somebody picks out of an `ls`.


- **The quickstart's last step could not be followed.** Its factory declared no
  `pack`, so the tool it builds was refused by every adapter — `DeclarationError:
  Tool 'list_messages' declares no pack` — at the final step, after four that
  worked. The factory now sets `pack`, and [framework
  adapters](https://docs.r28.ai/charter/using/adapters) says up front that
  publishing needs one where calling does not.

- **Stale counts and sizes across the documentation.** Five pages still said
  eleven or twelve packs against fifteen shipped; the tool-discovery page priced
  the whole surface at 209,000 tokens against a real 458,189; the quickstart
  printed an egress map with four visible fields where the runtime prints
  fifteen. Every figure is now recomputed from the package by
  `tests/test_doc_figures.py` and the count checks in `tests/test_landing_docs.py`,
  which covered `index.mdx` alone and is why `index.mdx` was the one page that was
  right.

- **Monorepo leftovers in the shipped sdist.** `test_pack_tavily_live.py` and
  `test_pack_firecrawl_live.py` told the reader to `cd oss` and read `oss/.env`,
  a path that has not existed since Charter moved to its own repository. The code
  always resolved the repository root; only the prose lied.

### Documentation

- **`body_case` defaults to `"camel"`,** which is right for Google and wrong for
  Stripe, Slack, OpenAI and most other APIs. Leaving it unset against one of those
  produces the vendor's own `400 Extra inputs are not permitted, field:
  'maxTokens'` on the first call. The [casing
  cascade](https://docs.r28.ai/charter/tools/key-case-cascade), the API-key
  factory page and the pack-writing skill now all say to set it explicitly.

### Added

- **`ToolSession(tools, mode=...)` and `Tool.with_mode(mode)`.** `Mode` takes an
  arbitrary string, so one resource model already served a version, an experiment
  arm, a plan tier, a region or a read/write scope. Only the pack author could
  reach it. A deployer holding a pack that already ships had no mode parameter
  anywhere: not on `ToolSession`, not on `configure()`, not on `derived()`. The
  way to key a surface to a Clerk plan was to hand-build one tool set per tier
  and choose between them:

  ```python
  TOOLSETS = {"free": [t.derived(...) for t in gmail.TOOLS], "pro": gmail.TOOLS}
  ```

  That is glue code, in a library whose pitch is that you do not write glue, and
  it was asymmetric: credentials already resolved per end user and the schema did
  not. Now `ToolSession(reports.TOOLS, mode=plan_of(user))` resolves every tool it
  holds at that label, and everything downstream sees the resolved copies: the
  partition that decides what is deferred, the `ToolSearch` catalogue, what a load
  hands back, what `dispatch` validates against, and the `egress_map()` a reviewer
  runs over the session.

  Four decisions, each one pinned by a test.

  - **The published name does not change.** A `pro` variant of `messages_list` is
    still `messages_list`. `charter.naming` argues that a tool's published name is
    a function of that tool alone, and a mode suffix on half a surface breaks
    every allow-list and log grep over it in silence.
  - **The session mode joins the tool's own; it does not replace it.** The two
    ends of `Mode` answer different questions. The author's `mode=` says which
    *operation* a tool is — `create` replaces and `update` merges — and no
    deployment changes that; the session's label says which *surface* the
    conversation is. Both are in force at once (`Tool.modes` is the pair), so a
    session label only ever **adds** the fields carrying it. That is the property
    that makes the parameter usable against a pack you have not read.
  - **It resolves once, when the session is built**, not per call and not through
    a ContextVar. Credentials resolve per call because the subject can change
    between two calls of one conversation. A schema cannot: it was serialised into
    a prompt the model is still reading. A surface that has to change means a new
    session.
  - **A separate method, not `derived(mode=...)`.** `derived` promises that a
    projection can only ever remove, which is the whole reason one is safe to hand
    to a deployment without reading the pack. A mode rebuilds the view from the
    declarations and can widen against the tool it came from, so folding it in
    would have cost that sentence for one signature. Both go through one copy
    path, so neither can quietly drop a constructor argument the way projections
    once dropped the factory's schema store.

  No label widens past the declaration. `response_only` and `disabled` are refused
  without consulting the mode at all, so there is no string a deployment can pass
  that reaches a field the author withheld unconditionally. What moves is which of
  the author's *optional* surfaces this conversation gets.

  A projection and a mode compose in either order and keep both restrictions. A
  mode that would hide a field the tool pins raises `DeclarationError` where it is
  asked for, rather than failing every call: the pinned value is merged into the
  executed view and revalidated there, and that view forbids extras.

  `egress_map` reports both ends of the marker per row — `mode` (the operation the
  pack declared), `session_mode` (the surface this deployment resolved it at) and
  `modes` (what actually filtered the view) — because they are different claims and
  a reviewer needs each.

  `mode=None` is unchanged in every respect, and by identity rather than by
  equality. A session given no mode holds the very tool objects it was handed, so
  the views a pack built at import are reused and nothing is copied. Variants
  share the store their factory owns, so a surface's worth of tools at one mode
  build their shared types once between them rather than once each.

### Changed

- **`egress_map` and `conflict_map` are keyed by `<pack>__<tool>`, not the bare
  tool name.** Both are audit artifacts and both silently lost rows. Sixteen tool
  names collide across the fifteen shipped packs (`comments_list` alone is
  declared by gdrive, linear and notion), so the egress map of one assembled
  surface held **529 rows for 549 tools** and named none of the twenty it
  dropped. A report that loses rows is worse than no report: the reviewer cannot
  tell by reading it, which is the one failure mode an artifact whose whole job
  is to be read must not have. `conflict_map` had the same defect, latent only
  because three shipped tools declare a conflict and none of them collided yet.

  The new key is [`report_key`](https://docs.r28.ai/charter/reference/naming#report_key),
  now public: `qualified_name` where the tool declares a pack, the bare name
  where it does not. `qualified_name` refuses that fallback and is right to,
  because a half-qualified *tool surface* makes the pack a substring of some
  names and not others and any filter over it misses the rest in silence. A
  report is not a tool surface: nothing dispatches on these keys, each row now
  carries `name` and `pack` of its own, and refusing would have put the artifact
  out of reach of the hand-built tool the quickstart teaches. Both rules keep the
  part that matters, which is that the key is a function of the tool alone.

  Two tools that would still share a row now raise `DeclarationError` instead of
  one overwriting the other.

  **Migration.** `report["messages_send"]` becomes `report["gmail__messages_send"]`.
  Where you have the tool, `report[report_key(tool)]`; where you are iterating,
  `entry["name"]` and `entry["pack"]` are new fields on every row. The rendered
  `format_egress_map` and `format_conflicts` headings change the same way.

- **`egress_map` and `conflict_map` take a map of name to tool as well as an
  iterable.** `ToolSession.tools` is a dict, and the mode documentation sends a
  reviewer to audit exactly that — but iterating a dict yields its *keys*, so the
  documented call died on `'str' object has no attribute 'pack'`, which names
  neither the mistake nor the fix. `egress_map(session.tools)` now maps the
  surface one conversation resolved. The mapping's own keys are discarded, since
  a row is keyed by `report_key` either way.

### Fixed

- **A projection could change the shape of the request body.** The decision to
  unwrap a single `Body()` field was made twice from two different schemas:
  `_extract_http_params` counted the body fields of the view being *executed*,
  and `_create_auto_transformer` counted them on the *declared* schema. Those
  agree until something removes a field from the view, and two supported things
  do — `Tool.derived(drop=...)` and `Mode("response_only")` on a sibling. Then
  one said "one body field, so unwrap it" and the other said "two, so keep the
  names", and the request went out as neither. `github.pulls_request_reviewers`
  narrowed with `drop={"team_reviewers"}` sent a bare `["alice"]` where GitHub
  documents `{"reviewers": ["alice"]}`, rejecting every call; `stripe.disputes_update`
  narrowed the same way sent `uncategorized_text=x` instead of
  `evidence[uncategorized_text]=x`, which Stripe accepts with a 200 and ignores,
  so the evidence was never submitted. 55 shipped tools were exposed to this the
  moment anyone narrowed them, and a `Format` field additionally leaked its
  untransformed value into the body root. The count now comes from one function,
  `charter.types.markers.declared_body_fields`, read once off `args_schema` and
  carried to the wire — so the body shape is a property of the declaration, which
  is the rule the count already followed one level down.

- **An api-key credential followed a redirect off-origin.** `follow_redirects=True`
  relied on httpx dropping `Authorization` when a redirect leaves the origin,
  which it does — and that is the whole of its rule. An api-key tool's credential
  is `x-api-key`, `X-Shopify-Access-Token`, whatever the API named it, and httpx
  cannot know which of the headers it was handed is the secret, so the key was
  sent to whatever host the `Location` named. `api_key_tool_factory`'s own
  docstring promised the opposite, having inherited the sentence from the bearer
  factory where it is true. The runtime now walks the redirects itself — each hop
  built by httpx's own `Response.next_request`, so the 303 method downgrade, the
  body, relative `Location` resolution and its `Authorization` stripping are
  unchanged — and drops the headers it knows to be credentials whenever the next
  hop leaves the current origin. Running out of the budget raises `APIError`
  rather than `httpx.TooManyRedirects`, for the same reason as the `ToolSearch`
  entry below: an httpx exception escaping here would pass every adapter. The
  budget is 20 followed redirects, matching httpx. No shipped pack combined
  api-key auth with `follow_redirects`; the three GitHub tools that set it are
  bearer.

- **The key-case cascade stopped at the root.** Once a model is dumped to a dict
  every marker on it is gone, and the conversion walked dicts. So a nested
  model's `__case__` and a nested field's `Case()` were silently inert below the
  top level — including the "Schema-level override (nested model)" example in
  `docs/tools/key-case-cascade.md`, which documented a conversion that did not
  happen, and the reverse case, where a nested model pinned to `snake` under a
  camel factory was camel-cased anyway. `WireName` had been given a special case
  for the one shape that hurt most, the unwrapped body, which fixed a third of
  the problem and left the `Case()` on the field beside it still ignored. The
  cascade is now resolved from the model *graph* before anything is serialised
  (`charter.execution.casing.key_plan`) and applied at every depth. Path
  parameters are deliberately excluded: a path key names a hole in `url_template`
  rather than a key on the wire, so only `WireName` and `path_case` reach it. No
  shipped pack declares `__case__` or a nested `Case()`, and all 549 shipped
  tools send byte-identical requests across this change. A plan is derived from
  class declarations, so it is built once per model and endpoint case and kept
  behind a weak map rather than rebuilt per request — the walk is 1.4ms on a
  schema the size of `linear.issues_list`, which the wire layer would otherwise
  pay twice on every call.

- **Header precedence was case-sensitive, and HTTP is not.** The request's
  headers were assembled in a plain dict, so `{"Idempotency-Key": ...}` from
  `static_headers` and `{"idempotency-key": ...}` from the per-call `headers=`
  channel were two keys in the dict and one header on the wire: httpx joined them
  with a comma and the caller's value — documented here as the final word —
  neither won nor lost. The same shape sent an api-key credential twice when
  `static_headers` spelled it differently from `api_key_headers`, which is a
  malformed credential rather than a cosmetic duplicate. Assembled in an
  `httpx.Headers` now, which replaces by lowercased name, so the cascade means
  what it says whatever anyone spelled.

- **`ToolSearch`'s own arguments were never validated.** It is answered by the
  session rather than by a `Tool`, so it never passed through `validate_input`,
  and a bare `int()` was the only thing reading `max_results`. A model answering
  an integer parameter with a word — which they do — raised `ValueError`, and
  every adapter catches `CharterError` and nothing else, so it went straight past
  the OpenAI loop and the MCP server instead of coming back to the model as a
  correctable mistake. Now a `ToolValidationError` written for the model to read.
  A whole-number float is accepted, since JSON has one number type; a boolean is
  not, because `bool` is an `int` in Python and `max_results: true` would
  otherwise quietly mean one.

- **A model nested in a container never reached the wire.** `_extract_http_params`
  dumped a `BaseModel` field and the models one level inside a `list`, and
  stopped there. A `Dict[str, SomeModel]` field had no branch at all, and a
  `List[List[SomeModel]]` had one level too few, so both reached `json.dumps`
  still holding model instances and raised a bare `TypeError` out of the
  encoder — past every adapter, none of which catch it. The unwrapping is
  recursive now, so it covers the annotations nobody happened to try as well as
  the ones they did. Found while auditing the body-shape fix above, not by it.

- **Measuring a redirected call could fail it.** A request built for a redirect
  hop carries a stream that was never read, and `Request.content` raises
  `RequestNotRead` on one. `call_api` read it to size the request, so a call
  that followed a redirect died *after* a perfectly good response had
  arrived — and only when something was watching, since the sizing is skipped
  when no sink, collector or INFO handler is listening. Guarded now, under the
  rule `Tool._report` already follows: measurement must never be able to fail
  the thing it measures.

- **A `.` path segment deleted its own segment.** `..` was refused and `.` was
  not, but both are normalisation tokens rather than names: httpx resolves them
  before the request leaves, so `resource/{seg}/sub` with `seg="."` was sent as
  `resource/sub`. A weaker version of what `..` does and the same kind of thing —
  a value editing the endpoint instead of filling a hole in it. Refused now, with
  the same error.

- **An empty `mode` widened the surface instead of narrowing it.**
  `should_include_field` guards on `if mode`, so *any* falsy mode read as "no
  mode at all" — which is the **widest** view, where every custom label is inert
  and every tiered field is offered. `None` means that on purpose and
  `ToolSession` checks for it by identity before it copies anything. An empty
  string does not: it arrives from a runtime value, and
  `ToolSession(tools, mode=plan_of(user))` where `plan_of` returns `""` for the
  smallest tier served that user every tier's fields. It overrode the *pack's*
  label too — a tool built `mode="free"` resolved at `""` went from one field to
  every field its schema declares. That is the one direction a deployer's label
  must never move egress, and the only direction a wrong one can: a misspelt
  label fails closed, matching nothing and withholding everything optional.
  Refused now with `DeclarationError`, in `Tool.__init__` where `derived()`,
  `with_mode()` and a hand-built tool converge, and once more on `ToolSession`
  itself for the surface that holds no tools to reach it through.

- **A mode could delete a field the API requires, leaving a tool that could not
  be called.** `Mode` moves visibility and requiredness is a separate axis, so a
  label could take a *required* field out of the view and nothing put it back:
  the tool constructed, validated a call that never mentioned the field, and sent
  a body without it — a 400 on every call, naming a field the deployer never saw
  offered. `derived(drop=...)` already refused precisely that removal by path.
  Reaching the same end through a label went unchecked, which mattered little
  while only the pack author could write `mode=` and matters now that
  `with_mode` and `ToolSession` hand that lever to a deployer, who has no way to
  know which label makes which tool uncallable. Refused at declaration, naming
  the label and the field. Only the deployer's half: a required field marked
  `Mode("response_only")` or `Mode("disabled")` is withheld at every label, so no
  mode did that and none can fix it — the test is "present with no mode, absent
  at this one". No shipped pack is affected; across the fifteen of them no
  required field carries a custom `Mode`.

- **A pin on a field `Mode` withholds was accepted and then failed every call.**
  `derived(pin={...})` checks that the value satisfies the field it is pinned to,
  against the *executed* view, and it skipped a field it could not find there. A
  field marked `Mode("response_only")` or `Mode("disabled")` is not in that view,
  so pinning one built a tool that constructed without complaint and rejected
  every call with `Extra inputs are not permitted` naming a field the caller
  never set: the pin is merged into the executed view and revalidated, and that
  view forbids extras. Refused at declaration now, with the two cases told apart.
  A field withheld at every mode says so and says no label fixes it; a field
  carrying a custom mode names the mode that hid it, because the pin and the mode
  are each defensible alone and it is the pair that is not. Found while building
  `with_mode`, which reaches the same defect from the other side.

### Changed

- **The documentation URL is `docs.r28.ai/charter`.** `DOCS_BASE` is, by its own
  docstring, the one place a URL is spelled, and it named `charter.r28.ai`, a
  host that does not resolve. Every one of the 56 `docs=` slugs in the library
  rendered a link there, and so did the agent-setup prompt, the `llms.txt` and
  `.md` instructions in *Coding agents*, and `reference/errors`. All fourteen
  references now point at the site that is actually served, as does
  `pyproject.toml`'s `Documentation` URL. An error you have seen before prints a
  different link.

### Fixed

- **The pyright gate was never running Charter's own configuration.** Pyright
  searches *upward* from the working directory for a config file, and the
  monorepo this tree was developed in has one at its root, written for a
  different package, which turns `reportArgumentType` off. Every run made from
  `oss/` read that file instead of this project's `pyproject.toml`, so the gate
  reported zero errors on a tree that had fifty-five. Copying the tree to a
  different parent directory is what surfaced them, which is not a way to find
  out. Every invocation — both workflows and the one in `AGENTS.md` — now passes
  `--project .`, which pins the config to this repository and makes the result
  independent of where the checkout sits.

  What was hiding under it, none of it caught by a test because all four are
  matters of what the code *says* rather than what it does:

  - `ToolExecutor` and `Tool` each assigned six `Literal`-typed parameters
    (`method`, the three `KeyCase`s, `body_format`, `query_format`) to bare
    attributes. Inference widens a literal to `str` on the way into an
    attribute, so the values handed straight back to `call_api` no longer
    matched the `Literal`s it declares. Written out now.
  - `Pagination.has_more` and `next_page_args` read `per_page_param`,
    `page_param` and `cursor_param` — `Optional` on the dataclass, guaranteed
    present by `__post_init__` for whichever style is in use — without saying
    so. They take the local-plus-assert the `page` branch already used.
  - `Envelope.credential_errors` was annotated `FrozenSet[str]` while the
    class's own docstring, three docs pages and the Slack pack all pass a set
    literal that `__post_init__` freezes. It is `AbstractSet[str]` now, which is
    what the constructor has always accepted; the stored value is unchanged.
  - Eighty-eight fields across the thirty request models that are used as a
    `default_factory` spelled their default positionally, `Field(None, ...)`.
    Pyright does not read that as a default, so those models appeared to have
    required arguments and passing one as a factory was an error. They are
    `Field(default=None, ...)` now. The same spelling is still used by fields
    elsewhere in the packs, where nothing depends on the checker seeing the
    default; a user who constructs one of those models with no arguments in
    checked code will see it reported as missing arguments until that is
    changed too.

- **Two threads sharing a schema store no longer splice two type graphs into one
  tool.** Holding a model back until it can validate closed one hazard in a
  shared store and left the other open: the store is read and written without
  coordination, so two walks of the same graph interleave. Each builds its own
  copy of a subtree, then adopts, for a branch it has not reached yet, a model
  the other published — which references *that* walk's copies of children this
  one already built. What comes out is one view holding two generations of the
  same types. Where the two generations are identical pydantic folds them back
  together and nothing shows; where they are not it emits both. On
  `linear.custom_view_create` it emitted both: 80 definitions became 136 and a
  193KB schema became 382KB. It is intermittent: eight threads onto a cold pack
  produced it on some runs and not others, never on a serial one. That is the
  whole problem, because Fireworks refuses a Linear tool past a depth of 50 and
  the refusal takes every other tool in the request with it. A schema that
  doubles on a process which happened to start busy is not a slow path, it is an
  outage that does not reproduce.

  The lock belongs on the store, not on the tool: one store is read by every tool
  in a pack, so two threads building two *different* tools still meet inside the
  same graph. `SchemaStore` is that store and carries it, held across a whole
  root walk rather than around each access — the hazard is a stale generation,
  not a torn entry. A plain dict is still accepted, as the documented
  caller-owned argument it has always been, and falls back to one process-wide
  lock rather than to no guard. Serialising is also *faster*, because the second
  thread stops rebuilding what the first is already building: 145 Linear tools
  first-touched by eight threads go from 21.1–22.4s to 7.8–9.2s, with the
  duplication gone in 3 of 3 runs. No shape of use regresses — where every thread
  wants every tool and waiting gains nothing, it is 3.7s either way.

- **The first call against a tool no longer blocks the event loop, and no longer
  reports its build as validation.** Deriving on first use moved seconds of pure
  CPU out of import and into whichever call arrives first. `ainvoke` is a
  coroutine and the build ran inline, so on a cold `linear.issues_list` the loop
  went 1,634ms without a tick — every other call in that process stalled behind
  one tool being built for the first time. It also ran inside the validation
  timer, so that call reported 1,630ms of *input validation*, in the field a host
  watches to find out whether the model is sending malformed arguments.

  The build now runs on a worker thread — the worst stall measured on the same
  tool is 68–102ms, the GIL rather than the work — and is reported as
  `schema_ms`, zero on every call but the first. `validate_ms` on that call is
  0.1–0.3ms and means what it says again. `Tool.prepare()` below is how it stops
  happening inside a request at all.

- **A schema whose annotations do not resolve fails at declaration again.**
  Deriving on first use was argued safe because everything that can fail stayed
  eager, and two things were kept for it: `derived()` resolves its selectors
  before a `Tool` exists, and a pinned tool builds its exec view at construction.
  Neither covers the walk itself. A model pydantic left incomplete — a forward
  reference naming a class that was renamed, a `model_rebuild()` a pack forgot —
  declared a tool without complaint and then raised a bare
  `PydanticUndefinedAnnotation` out of the first agent run to touch it. That is
  the shape which once left 17 Linear tools unable to emit a schema at all, and
  the shipped packs are only covered against it because the conformance suite
  touches every tool; a pack someone else writes is not. Construction now walks
  the source models and raises a `DeclarationError` naming the class and the fix.
  The walk is on the graph, where each model appears once, and a factory
  remembers what it has already cleared — 6.5ms for Linear's 145 tools, 25ms
  across all 566 the packs declare, against 208ms for Linear without the memo,
  since its tools share one filter graph. Nothing is recorded by a walk that
  raised, so a failure cannot certify the models it had reached. Import is
  unchanged: 2.19s to 2.28s for Linear, 5.62s to 5.52s for ten packs, measured
  interleaved in matched worktrees with warm bytecode.

- **Drilling in with `Tool.paths(under=...)` no longer reopens a cycle the root
  walk closed.** Starting the walk at `under` started it with an empty cycle
  guard, so a field whose type is already its own ancestor was listed again and
  one tool gave two answers about the same prefix: `paths("body.filter.and_")` on
  `notion.data_sources_query` offered 27 children of a filter that *is* that
  filter, while `paths("", depth=4)` said the prefix has none. Eight schemas
  across gmail, gsheets and notion disagreed with their own root walk this way,
  at the third level rather than the eighth the docstring claimed. The models
  passed through to reach `under` are now handed to the guard, and a differential
  run against a naive full walk — 529 terminating schemas, every model-valued
  prefix, depths 1 to 3 — agrees on all of them. Such a path stays addressable if
  written out; dropping one is the negative-cost case, since it splits a shared
  `$def` rather than removing anything.

  Only the *listing* changed. `keep` resolves a selector and prunes its
  siblings, and it was asking for those siblings through this same function —
  so the first version of this fix silently turned `keep` into a no-op below any
  cycle: `keep={"body.filter.and_.checkbox"}` returned the whole 21,849-byte tool
  where it had returned a 3,383-byte projection. A projection that quietly grants
  everything is the failure this module exists to prevent, so the two questions
  are answered separately: `paths()` lists, and the sibling lookup reads the
  parent model's fields directly, which is one level and has nothing to guard
  against. Checked against the previous implementation on all 12,394 paths of
  every tool in the 15 packs: identical.

  **Migration:** `paths(under=...)` returns `[]` for a prefix whose type is
  already its own ancestor, where it used to list that type's fields again. Ask
  one level up: `paths("body.filter")` names the same fields, because
  `body.filter.and_` is that same filter. Projections are unaffected, and so is
  `paths()` anywhere a type does not repeat on its own path.

- **A schema store no longer hands out a view that cannot validate.** Deriving a
  tool's view on first use moved the build off the import thread, where it was
  serialised by the import lock, onto whichever caller reached the tool first —
  and a `Tool` is a process-wide object that several threads reach at once
  (`Tool.invoke` is synchronous, so a WSGI worker pool, a sync LangChain agent on
  an executor, and `to_openai_tools` inside the turn loop all put it there). A
  generated model is unusable until the walk resolves its forward references at
  the very end: mid-walk, 49 of the 78 models Linear's filter graph produces are
  still incomplete, and every one of them was published into the factory's store
  as it was built. A second thread reading the store in that window took one for
  finished, and **memoised it permanently** — the tool then advertised a schema
  to the model and raised `... is not fully defined` on every call made against
  it, for the life of the process. Reproduced on `charter.packs.linear`: six
  threads first-touching ten list tools left three of them broken for good. The
  same trail of half-built models was left behind, with no second thread
  involved, by any walk that raised before the rebuild.

  The store is now written once, at the end of the root call, and only with
  models that are complete; a walk that raises leaves it exactly as it found it.
  A tool's own memo is guarded, so callers that arrive together get one view
  rather than two, and the second no longer overwrites the one the first handed
  out.

- **A projection rebuilds nothing the tool it narrows already built.** `derived()`
  rebuilt a `Tool` by listing its arguments and did not pass the factory's schema
  store, so every projection derived the whole type graph alone. Only subtrees no
  prune path reaches are ever shared, which is exactly the set an added prune
  cannot change — the condition `path_costs` already relies on to price a level
  against one store. Eight projections of `linear.issues_list` cost 11.3s of
  first use and now cost 1.6s, measured in matched worktrees with warm bytecode
  on both sides; importing a pack is unchanged. This is the deployer's path, and
  it was also the packs' own: Linear ships 17 projections, and its curated list
  tools — the ones a session exposes — are all of them. A test now reads
  `Tool.__init__`'s signature and fails if `derived()` drops another argument.

### Performance

- **Importing a pack no longer builds every tool's view.** `charter.packs.linear`
  took 29.5 seconds to import. Two causes, both in how the model-facing view is
  derived. Tools in a pack reach the same types constantly — Linear's 128 tools
  share one filter graph — and each tool rebuilt the whole graph for itself, so
  constructing the pack called `create_llm_schema` 16,149 times; a factory now
  owns one of the caller-owned caches that function already documents, and a type
  no prune reaches is built once for the pack. And the view was derived at
  construction on the reasoning that building it is cheap, which holds for one
  tool and not for 128 that a session will never all expose; it is now derived on
  first use and memoised.

  Linear imports in 2.2s, and ten packs together in 4.9s against 37.5s. Nor is
  the cost merely moved — first use of a six-tool session adds 0.25s, and
  touching all 128 tools adds 1.4s, which is still less than the 2.9s the eager
  build cost at import.

  What stays a declaration-time error: `derived()` still resolves its keep/drop
  paths before a `Tool` exists, a pinned tool still builds its exec view at
  construction, and — added after this entry first claimed more than it had
  earned — construction checks that every model the schema reaches can resolve
  its own annotations, which is the one error the walk itself actually raises.
  See the entry under **Fixed**.

### Changed

- **Linear's filters are curated for the model, and the whole filter is still
  there.** Every list tool mirrored Linear's complete filter input, which made
  one tool 187KB across 77 definitions — the recursion through `and_`, `or_`,
  `parent` and `children` is most of that. Measured on the `linear_triage` task,
  thirty generations per cell at temperature 0: given a tool with the filter
  removed, three of three models never filtered and paged the whole team 250
  issues at a time; given the full 187KB mirror, `glm-5p3-flash` filtered 22/30
  and `deepseek-v4p1-flash` and `nemotron-lightning-3.5` **rejected the request
  outright**, 30 times out of 30; given a curated filter, 28/30, 30/30 and 4/30.
  What is rejected is the recursion, not the size: the same models accept
  `gsheets.spreadsheets_batch_update` at 195KB, which is larger and has no cycle.
  A rejection takes every other tool in the request with it. Each filter now
  offers the entity's own comparators plus one level into its single-valued
  relations, by one mechanical policy in `charter.packs.linear.curation` rather
  than sixteen judgements. No tool a model is offered exceeds 50KB. Nothing is
  lost: every narrowed tool keeps an undiminished twin — `issues_list_full`,
  `teams_list_full`, and so on — carrying the complete filter and deliberately
  absent from `TOOLS`, so a caller who needs boolean composition reaches for it
  by name. **Migration:** `and_`/`or_`, collection conditions and sub-issue
  filters on a narrowed tool now fail validation before a request is built; move
  those calls to the `*_full` twin.

- **`issues_list` stops fetching what only one issue needs.** The list path and
  the single-issue path shared one field selection, so every node in a page of
  250 carried its full `description` — a paragraph, or a pasted stack trace.
  The list now asks for what identifies an issue and `issue_get` keeps the whole
  selection. This is the GraphQL form of the cap `gcalendar.events_list` puts on
  `description`: Calendar returns the whole event whether or not the caller wants
  it, so the weight has to come off in the response handler, while here it can
  simply not be requested.

### Added

- **`Tool.prepare()` — derive a tool's view at startup rather than in a request.**
  Importing a pack no longer builds its tools' views, which is right: a session
  exposes a handful of a pack's tools and deriving all 128 of Linear's would be
  most of the import. But the cost did not disappear, it moved onto whichever
  call arrives first, and on a recursive schema that is about 1.8s. `prepare()`
  builds both views and the JSON schema, returns the tool, and is idempotent and
  thread-safe:

  ```python
  from charter.packs.linear import TOOLS

  for tool in TOOLS:
      tool.prepare()
  ```

  `ainvoke` derives what it needs on a worker thread if this was never called, so
  skipping it costs latency on one call rather than the event loop. Nothing can
  do that for a synchronous caller — `to_openai_tools` is documented to run
  inside the turn loop and calls `to_json_schema`, which blocks the thread it is
  on. Constructing a `ToolSession` is already `prepare()` for the tools it holds,
  because partitioning sizes every schema and sizing one builds it: about 2.5s
  for Linear's 128, on whichever thread builds the session. That is now written
  down where it can be read, along with `progressive=False` as the way out of it.

- **`ToolCall.schema_ms` — what deriving a tool's view cost, on the call that
  paid.** Zero on every other call, and reported separately because it was being
  reported as `validate_ms`. It also appears in `to_dict()` as
  `charter.duration.schema_ms` and on the INFO log line, which otherwise reports
  a one-off build as a slow call and leaves the API holding the blame. After a
  startup pass with `prepare()`, a non-zero `schema_ms` in production means a
  tool nobody prepared.

- **`ToolSession.dispatch` takes a `client`.** `Tool.ainvoke` has always
  accepted an `httpx.AsyncClient` to reuse, so a loop you drive yourself can hold
  one connection pool open instead of paying a TLS handshake — about 114ms
  against the APIs these packs cover — on every tool call. A session sat in the
  middle of that and dropped the argument, so anyone routing through `dispatch`
  could not reach it. It is now passed through unchanged. `ToolSearch` makes no
  request, so a client passed alongside one is inert. A call that names no client
  behaves exactly as before.

- **Google Forms, six tools over two collections.** `forms_create`,
  `forms_get`, `forms_batch_update` and `forms_set_publish_settings` on the
  forms collection; `forms_responses_get` and `forms_responses_list` on the
  responses one. The whole `Item` graph is modelled: every question kind, its
  options, its media and its quiz grading, with each documented `oneof`
  enforced as a validator against the model's own input rather than by a 400.

  Two things this pack is the first case of. `Info` is one resource that two
  operations disagree about: `documentTitle` can be set on create and cannot be
  modified by a `batchUpdate`, and the form description is the other way round.
  Rather than two near-identical models that drift, `Info` carries
  `Mode("create")` and `Mode("update")` and each tool declares which it is, so
  neither endpoint is offered a field Google would refuse. And the two halves of
  the API take different scopes: `forms.body` does not reach the responses, so
  the two response readers carry `forms.responses.readonly` instead of the pack
  default.

  `forms_get` has no response handler on purpose. Google's documented way to
  change a question is to read the form, edit your copy of the item and write it
  back with the IDs unchanged, so a reshaped item is one that cannot be written
  back. The responses collection is trimmed, where nothing is written back: an
  answer arrives as 64 bytes of nesting around 3 bytes of value, and
  `forms.responses.list` returns up to 5000 of them.

  Two entries were added to `_SERVER_OWNED_EXCEPTIONS` with Google's own
  contradicting sentence beside each: `documentTitle` is "Output only" and "can
  be set on create", and `questionId` is "Read only" and is what
  `UpdateItemRequest` reads to identify the question being changed.

- **`Gloss`, for what a model needs to know and the API does not say.** A field's
  `description` is the provider's own text, which is what makes it checkable: it
  can be diffed against the reference page, and anything that does not match is
  either an API change or a mistake. That left nowhere to put a sentence the
  docs do not contain, so the sentence went into the description and the two
  became indistinguishable.

  A gloss is a note written beside a text its writer may not alter, which is
  the position a pack is in. `Gloss("Cents, not dollars: $15.00 is 1500.")` is
  declared beside the description and appended to it in `llm_schema()` only.
  Every adapter reads that view, so a pack declares the gloss and nothing else;
  the wire schema keeps the documented text exactly.

  Stripe's `POST /v1/refunds` is the case it came from. "A positive integer in
  the smallest currency unit" is Stripe's phrase and it is correct. A 3B model
  reading `15.00` off a spreadsheet sent `amount=15` and refunded fifteen cents,
  which nothing rejects: units are the caller's to get right, the request is
  valid, and the API answers `200`. `refunds_create` now declares the gloss, and
  its reference page prints it.

  Prefer a constraint where one fits. `ge`/`le`/`pattern` and `ConflictsWith`
  are checked before the request leaves and a gloss is only read.

- **Two fields checked against the vendor's own reference, and one of them was
  wrong.** Google Calendar documents
  `conferenceData.createRequest.status.statusCode` as Read-only. `createRequest`
  is a field a caller does send, so the status rode along into the LLM view of
  every write that can attach a conference: a field the model could only get
  wrong, on three tools. It is `Mode("response_only")` now.

  `test_no_field_the_vendor_calls_server_owned_reaches_the_model` asks the
  published schema rather than the declarations, because the `Mode` cascade
  means a withheld parent covers its children and the declarations alone cannot
  answer it. Four fields are enumerated as exceptions with the vendor's sentence
  beside each: two are conditionally read-only (Sheets' `gridProperties` only
  for a DATA_SOURCE sheet, `importFunctionsExternalUrlAccessAllowed` only while
  true), and two are sentences about something else (Drive's content
  restriction, whose *meaning* is read-only, and Calendar's `syncToken`, where
  "read-only fields" describes other fields in the same sentence).

- **Slack: a description from the wrong method, and a default the docs state.**
  `conversations.history`'s `limit` said "even if the end of the users list has
  not been reached", which is Slack's wording for `conversations.replies` and
  `users.list`; for this method Slack writes "the end of the conversation
  history". `latest` dropped Slack's "Default is the current time", and the
  `replies` pair stated neither documented default. All four `oldest`/`latest`
  parameters are strings, so a millisecond value is accepted and selects an
  empty window rather than failing, and they now say so.

  `chat.scheduleMessage`'s `post_at` is the shape the marker was written for.
  Slack's sentence is "Unix timestamp representing the future time the message
  should post to Slack"; the pack had paraphrased it, added "in seconds", and
  folded in the 120-day limit and the thirty-per-five-minutes rate limit from
  elsewhere on the page. Slack's sentence is restored and all three additions
  are in the gloss, where they are the pack's own words and diffing the
  description still means something.

- **`google.type.TimeOfDay`'s bounds are not carried after all.** They were
  added in this entry's first pass and taken back out: the model is reachable
  only under `dataSourceSchedules`, which Google documents Output only and the
  pack marks `Mode("response_only")`. A constraint exists to turn a 400 into a
  local error, and there is no request here to reject. `outlier_percentile`
  keeps its bound, which is on `spreadsheets_create` and
  `spreadsheets_batch_update`.

- **Every money and timestamp field in the packs now tells the model its unit.**
  `refunds_create` was the field a 3B model got wrong in the harness. Grepping
  for the phrase that made it wrong found the rest: nine money fields across
  Stripe carrying "smallest currency unit", and twelve epoch-seconds fields.
  `payment_intents_create.amount` is the one that matters most, since it is
  required and it charges a customer.

  Also glossed: Shopify's `price` and `compare_at_price`, which are decimal
  strings and so the exact inverse of Stripe's integer cents, and the two
  Firecrawl timeouts that carry no documented bound. The other seven timeouts
  across Firecrawl and Tavily needed nothing: they already carry the bound the
  vendor documents, so a wrong unit is a local validation error naming the
  bound, which beats a sentence.

  Two checks hold the class rather than the instances. Every Stripe field whose
  description says "currency unit" must carry a gloss, and so must every one
  that says "Unix timestamp" or "Epoch time". The second found
  `invoices.due_date`, which the source sweep had missed because its
  description is an f-string.

- **Stripe's `unit_amount_decimal` said "as a string" and not what the string
  means.** Stripe writes "a decimal value in the smallest currency unit with at
  most 12 decimal places"; three copies of the field had paraphrased that down
  to "The amount with decimal places, as a string", which drops the unit. A
  model reading it writes `"15.00"` for fifteen dollars and prices the item at
  fifteen cents, silently, on a recurring price. The vendor's sentence is
  restored on all three, and the gloss covers what it still cannot say: the
  decimal places are fractions of a cent.

- **Five documented bounds that were prose only.** `google.type.TimeOfDay`'s
  `hours`, `minutes`, `seconds` and `nanos` state their ranges in the
  description and enforced none of them, and so did a histogram's
  `outlier_percentile`. Where Google hedges ("typically must be", "an API may
  allow"), the permissive bound is the one carried: `le=60` for the leap second
  and `le=24` for a closing time, because a constraint that refuses a value the
  API accepts turns a valid call into a local error the model cannot tell from
  anything recoverable.

- **Three transport facts the wire contract could not previously state.**
  Each was added for an endpoint GitHub actually serves and each is off by
  default, so nothing already shipped changes behaviour.

  `follow_redirects`, on both factories and per tool, for the endpoints whose
  *answer* is a redirect — GitHub hands out Actions logs and artifacts as a 302
  to a signed URL that lives one minute, and a caller that does not follow it
  receives an empty body and no second chance. `False` by default because on a
  JSON API a 3xx is usually a wrong URL and following it silently hides that.
  httpx drops `Authorization` when a redirect leaves the origin, so the bearer
  token does not travel to the storage host.

  `body_format="raw"`, for the endpoints that take a *file* rather than a
  document: the body's bytes are sent with no encoding, and the `Content-Type`
  is the declaration's to set, because nothing can be inferred from an arbitrary
  byte string. `static_body` is refused against a raw body rather than silently
  dropped — there is no object to add a key to.

  **A response that is not text keeps its bytes.** `resp.text` decodes against
  the declared charset and *replaces* whatever does not fit, so a ZIP or a PNG
  came back as replacement characters that read as content — the "decode that
  degrades instead of failing" failure, one layer below where a response handler
  could catch it. A non-textual body is now returned as
  `{"raw_base64", "content_type", "size_bytes"}` instead. A declared `charset`
  is what marks a body as text, which is the one signal that covers the vendor
  media types no list can enumerate.

- **GitHub — 110 more tools, taking the pack from 29 to 139.** CI debugging,
  code review down to a line of a diff, the Git object store, issue metadata,
  releases, notifications and security alerts.

  The two blocks that change what an agent can *do* rather than what it can see:

  `actions_download_job_logs` and its siblings answer the question the pack
  could not — *why* did the build fail. GitHub serves a job log as a 302 to a
  signed URL that lives one minute, so those tools set `follow_redirects`, and
  what comes back is not the file: a job log is routinely megabytes, and the
  handler keeps the last 200 lines plus every line that looks like the failure,
  with the real length stated beside it. `checks_list_annotations` is the cheap
  path to the same answer where the check reported one — a file, a line and a
  message GitHub has already extracted.

  `pulls_create_review_comment` is the primitive reviewing is made of.
  `pulls_create_review` leaves a verdict on a whole change; this leaves a remark
  on the line that earned it. Its three placement rules are validators rather
  than round trips, and `in_reply_to` is refused alongside them: GitHub *ignores*
  the placement fields on a reply, so a model that sets both gets a 201 and a
  comment somewhere it did not choose.

  `git_trees_create` + `git_commits_create` + `git_refs_update` is the atomic
  multi-file commit. `repos_create_or_update_file` is one file per commit, so a
  refactor across six files was six commits and six CI runs; this is one. The
  two ways it goes wrong are declared: omitting `base_tree` writes a tree
  containing only the listed entries, which commits as a deletion of everything
  else, and an omitted `parents` is a root commit whose failure surfaces a step
  later as a non-fast-forward. Both are refused locally with the reason.

  Three places GitHub leaves the shape the pack assumed, each declared rather
  than worked around: `pulls_get_diff` is `pulls_get` asked for a different
  representation through `Accept`, so it is a second factory with the header
  pinned rather than a schema field the model could set; `releases_upload_asset`
  posts raw bytes to `uploads.github.com`, so it is a third factory with its own
  base URL and `body_format="raw"`; and a run's logs arrive as a ZIP where a
  job's arrive as text, so that handler opens the archive.

  Not modelled, and said so in the pack docstring: Projects v2 and resolving a
  review thread are GraphQL-only, and the Actions secrets *write* endpoints take
  a libsodium-sealed box, which is a dependency this library does not have.
  `actions_list_repo_secrets` reads the names, which is the part an agent
  debugging a workflow needs and the one endpoint that cannot return a value.

- **Notion — 35 tools over the REST API.** Users, pages, blocks, databases, data
  sources, search, comments, file uploads, custom emojis and async tasks.

  Written for the `2025-09-03` split, where a database is a container and a
  **data source** is the table inside it: columns belong to the data source,
  rows are queried from it, and a page created in a database takes a
  `data_source_id` as its parent. `databases_retrieve` keeps the `data_sources`
  list so the ID for the next call is in the response.

  `Notion-Version` is pinned to `2026-03-11` in `static_headers`. Notion requires
  the header on every request — omitting it is `400 missing_version` — so there is
  no unpinned mode, and this is the version that renamed `archived` to `in_trash`
  and replaced block append's `after` with `position`.

  Blocks nest in three declared tiers rather than recursively, because Notion
  accepts two levels per request and publishes a schema per tier: `Block` (31
  kinds), `NestedBlock` (29 — no `column` or `column_list`) and `LeafBlock` (28,
  holding nothing — a `table` is its rows). A tree too deep is refused locally
  instead of by a 400.

  Enums come from Notion's own OpenAPI document rather than its prose: the code
  languages are the full 90, and `apiColor` carries 20 values including
  `default_background`. `number.format` is declared an open string there, so it is
  modelled as `str` rather than as a closed `Literal` that would start refusing
  valid values.

  Not modelled: sending file bytes, which is `multipart/form-data` and outside the
  wire contract — `mode="external_url"` completes an upload without it. Notion's
  agent and session platform, the Views API and meeting notes are not covered.

- **`Mode` now applies inside a `Dict[str, Model]`.** `create_llm_schema` walked
  nested models and lists of them and copied a dict of them across whole, so every
  `response_only` field under one was offered to the model. That is an egress hole
  rather than an ergonomic lapse: a withheld field is how a pack keeps something
  out of a model's context window. Notion's page `properties` is the shape that
  found it — a map of column name to value, a third of whose types the server
  computes and rejects on write. `egress_map` walks dicts for the same reason, so
  the printed map and the schema agree.

- **A model serializer survives onto the LLM view.** `create_model` drops
  validators and serializers alike, and `_carry_validators` put only the first
  back. The LLM view is the instance the runtime dumps, so a dropped serializer
  changes the bytes on the wire and nothing raises. It is what lets a field Python
  will not let you name reach the API under its own spelling: Notion's compound
  filter is `{"and": [...]}`, and `WireName` cannot reach it, since key conversion
  carries per-field markers at the top level of a body only.

- **Every OAuth pack's page says where the first grant comes from.** The signpost
  was rendered only for a server with a provider page of its own, so a pack
  without one showed a snippet reading a refresh token out of the environment and
  never said how it got there.

- **`Tool.derived()` — a projection of a tool, narrowed by whoever deploys it.**
  `keep`, `drop` and `pin` narrow a tool you did not declare and cannot edit, and
  they need nothing from the pack to do it: they work on fields and values rather
  than on labels somebody thought to write.

  `keep` selects within the sibling group it names, so keeping three members of
  the Docs `Request` union drops the other 30 and leaves `document_id` alone.
  `drop` removes a path. `pin` removes a path from the view the model fills in and
  keeps it in the one the runtime executes, so the field is neither visible to the
  model nor reachable by it, and a pinned value is indistinguishable on the wire
  from one passed by hand.
  Selectors are dotted paths, unambiguous field names, or the model class a field
  is annotated with; `Tool.paths()` lists them.

  The tool underneath is unchanged — same URL, credentials, validators and
  `extra="forbid"` — so a projection can only ever remove, and an argument outside
  it raises `ToolValidationError` before a request is built. Naming nothing,
  naming several things, or dropping a field the API requires raises
  `DeclarationError` at declaration rather than at the first 400.

  Two things this is for, and the second is the reason it exists. Context:
  `documents_batch_update` is 8,874 tokens of schema before the model reads the
  task, and narrowing it to three edits is 1,942, or 78% smaller. Permission:
  Google's `documents` scope grants all 33 edits as one indivisible grant, with
  no scope for "may edit text, may not delete content". The union member is the
  capability, so pruning it is the only place that permission can be expressed.

  Both halves print in `egress_map()`, with a pinned field carrying its value,
  because a restriction a reviewer cannot read is not a control. See
  [docs/tools/projections.md](docs/tools/projections.md).

- **Google Sheets goes from 5 tools to 17 — every method the v4 reference
  documents.** The pack could read a range and append to one, but not update,
  clear, or address several at once. Added `spreadsheets_values_update`,
  `spreadsheets_values_clear`, `spreadsheets_values_batch_get`,
  `spreadsheets_values_batch_update` and `spreadsheets_values_batch_clear`;
  the three `values_batch_*_by_data_filter` tools; `spreadsheets_sheets_copy_to`
  and `spreadsheets_get_by_data_filter`; and both
  `spreadsheets.developerMetadata` methods, `spreadsheets_developer_metadata_get`
  and `spreadsheets_developer_metadata_search`.

  The `batchUpdate` `Request` union carries all 74 documented edits, each a
  oneof the schema enforces before the call, and the spreadsheet resource is
  modelled down to the Developer Preview comment types — `CommentThread`,
  `Post`, `CommentAnchor` — with every `Output only` field withheld from the
  model.

  `test_pack_ships_every_documented_endpoint` names the method list rather than
  counting it, so the next method Google adds fails the suite instead of
  passing it quietly.

- **Gmail goes from 9 tools to 23.** The pack could list message ids but not
  read one, save a draft but not find it again, create a label but not recolour
  it. Added `messages_get`; `drafts_get`, `drafts_list`, `drafts_update`,
  `drafts_delete` and `drafts_send`; `labels_get`, `labels_update`,
  `labels_patch` and `labels_delete`; `threads_modify`, `threads_trash`,
  `threads_untrash` and `threads_delete`.

  `messages_get` and `drafts_get` run trimming response handlers, as do the
  three thread writes, so a MIME tree reaches your model on none of them.
  `messages_get` accepts Gmail's full `format` enum: `raw` is parsed rather
  than handed back, and `minimal` returns no `bodyText` key rather than an
  empty one, because "the message is empty" and "you did not ask" are
  different facts.

  **`threads_delete` asks for a scope the rest of the pack does not.** Google
  covers every other Gmail endpoint here with `gmail.modify` and requires
  `https://mail.google.com/` for the delete that cannot be undone. It is
  declared on that tool, not on the pack, so `scopes_for` widens a consent
  screen only when you hand that tool out — drop `threads_delete` from your
  list and your users see `gmail.modify` and nothing more.

- **`partial_of(model, name=..., doc=...)`** derives a model with every
  top-level field optional: the body of a `PATCH`. One resource routinely
  serves create, update and patch and the operations disagree about what is
  mandatory, so the patch body is derived from the resource rather than copied
  out beside it. Descriptions, constraints and the `Path`/`Query`/`Body`/
  `Mode`/`Format` markers all come across, and so do validators, so partial
  does not mean unconstrained. Nested models are left alone. See
  `docs/reference/markers.md`.

### Changed

- **A lone `Body()` field carrying a scalar keeps its name.** Unwrapping promotes
  a nested structure's fields to the root of the request, which is right for a
  model — GitHub's `issues_create`, every Google pack — and meaningless for a
  scalar, which has no fields to promote. Taken literally it built a request no
  API accepts: a bare `"C0123"` as the whole JSON document, or, on a form-encoded
  API, a local `DeclarationError` before anything was sent. `unwraps_body` now
  decides this in one place, for both `call_api` and the transform routing.

  **Migration:** a tool of your own whose only body field is a scalar now sends
  `{"field": value}` where it sent `value`. A bare scalar is no longer an
  expressible body — the transform routing follows the same rule, so a `Format` on
  such a field no longer replaces the body either. Nothing in any pack ever sent
  the bare form successfully, so no pack changed behaviour except the five tools
  below, which began working. Lists still unwrap: a list, unlike a scalar, is a
  document.

- **Two Gmail quota costs were pre-2026-05 figures.** Google republished its
  per-method table on 2026-05-01: `threads_get` costs 40 and `messages_modify`
  costs 5, not 10 and 10. `quota_cost` is metadata and gates nothing at
  runtime, so this changes no behaviour.

### Fixed

- **Naming a path on a recursive schema no longer takes half a minute.**
  `Tool.paths()` built every addressable path in the schema and then filtered to
  the level asked for. On a pack whose types reach themselves that is not a
  detail: Linear's filters put 56 of one tool's 77 generated models in a cycle,
  so `search_issues` has 2,271,553 addressable paths, and the eight that
  `paths("variables")` returns cost ten seconds of building the other 2,271,545
  and discarding them. `derived()` was worse, because `resolve_path` built the
  same list to look one selector up in it.

  | | before | after |
  |---|---:|---:|
  | `search_issues.paths()` | 10.4s | 0.00s |
  | `derived(drop={"variables.filter"})` | 34.9s | 0.00s |
  | `derived(drop={"filter"})` | 9.6s | 0.01s |
  | `documents_batch_update.derived(keep={...})` | — | 0.02s |

  Three changes, none of which alters which paths come back. `schema_paths` now
  takes `under` and `depth` and starts the walk there rather than filtering a
  whole-schema walk afterwards. `resolve_path` confirms a full dotted path by
  walking it, one lookup per segment, instead of searching a list for it. And a
  short name or a model class is resolved by first working out, on the model
  *graph* where each model appears once, which models can reach a match, then
  walking only those — pruning a branch that holds no match cannot lose one.

  The cycle guard stays per branch, deliberately. A model reached from two fields
  is addressable under both, and a guard that visited each model once would make
  the second unselectable. The path count is a large answer, not redundant work,
  so the fix is to stop asking for all of it.

  **Two behaviour changes.** `depth` now counts from `under` rather than from the
  root, so drilling into a deep field reaches its children instead of finding the
  internal depth ceiling already spent; this shows only below the eighth level.
  And an ambiguous selector is counted exactly up to 200 candidates and reported
  as "more than 200" beyond that, because on a cyclic schema the exact number was
  never going to arrive. Every schema in the packs that terminates is still
  counted exactly; the worst is the 19 fields named `index` in the Docs batch
  update.

- **`search_users` reported no matches however many it found.** It was built on
  `trim_user`, the projection for the single object `GET /user` returns. Run over
  the search envelope it found none of the keys it looks for and returned `{}` —
  with no error anywhere. Split into `trim_user` and `trim_users`, one per shape.
  Found by running the pack against the real API; nothing offline had put the two
  shapes together.

- **GitHub's search endpoints sent `order=desc` on every call.** A documented
  server-side default copied onto the field, so it went out even with no `sort`
  to order — a parameter nobody asked for on the pack's most-called read. It now
  defaults to `None` and the description says what GitHub does without it.

- **`repos_delete_file` offered a commit `date` GitHub has never accepted.**
  `PUT /contents/{path}` takes `name`, `email` and `date`; `DELETE` takes the
  first two. One model across both put a field in front of the model that the
  delete endpoint ignores, so the timestamp was silently dropped on every call.
  The two now share `CommitIdentity` and the write extends it. Found by reading
  the pack's own egress map against GitHub's OpenAPI description, which is now a
  test.

- **A scheduled subscription cancellation could not be undone.** Stripe clears
  `cancel_at` with an empty string, which `subscriptions_update` did not accept,
  and `cancel_at_period_end=false` clears the flag rather than a timestamp — so
  an agent could schedule a cancellation and had no way to take it back. The
  update schema takes `""` now; create still refuses it, having nothing to
  clear. Stripe's reference documents the three sentinels and not this, so it is
  pinned by a test asserting the empty value reaches the wire.

- **`shopify.locations_list` offered a `reverse` argument it then dropped.**
  `LocationsVariables` inherits `ConnectionVariables`, so the model could ask for
  the reverse sort order, but the `Locations` document never declared
  `$reverse` — Shopify answered 200 with the list in its original order and
  nothing reported a problem. The same silent-success shape as a misspelled
  query parameter. The document declares it now, and a new test asserts, for
  every tool in the pack, that each variable the schema offers is one its
  document declares: the inheritance that caused this applies to every
  connection, so the instance was the wrong thing to pin.

  Found by validating the pack's GraphQL documents against the published
  schemas rather than by reading them.

- **Five tools could not send a request at all**, all for the same reason as the
  `Body()` change above: `slack.conversations_join` and
  `stripe.payment_methods_attach` take a *required* scalar, so every call failed;
  `stripe.payment_intents_cancel`, `stripe.invoices_finalize` and
  `github.actions_rerun_workflow` failed whenever their one optional scalar was
  given. Found by `harness/tests/live`, which calls every tool against the real
  API; a respx mock answers whatever it was told to and cannot see this.
- **`stripe.payment_intents_create` declared `confirm` and could not satisfy it.**
  Stripe offers an intent whatever payment methods the account has enabled, some
  of which redirect, so confirming needs a `return_url` or
  `automatic_payment_methods[allow_redirects]="never"` — and the schema had
  neither. Every confirmed payment was a 400, which left `payment_intents_capture`
  unreachable: nothing could put an intent into `requires_capture`. Both
  parameters are now declared.
- **`shopify.customer_update` could not name the customer.** It shared
  `CustomerInput` with create, which has no `id`, so the tool's own docstring
  asked for a field the schema forbade — and create's "email or phone required"
  validator applied to edits, so changing a note meant restating the contact
  details. `CustomerUpdateInput` now carries a required `id` and no such rule.
- **`shopify.inventory_adjust_quantities` was rejected at the GraphQL layer.**
  Shopify has required `changeFromQuantity` on every change since the version this
  pack pins, making the mutation a compare-and-set; without it the call never ran.
  Now declared and required, with `variant_inventory_level` named as where the
  expected quantity comes from.
- **`github.repos_create_or_update_file` returned `{}`.** It shared `trim_content`
  with the two read tools, but a PUT answers `{content, commit}` where none of the
  read's keys are at the top level, so the projection emptied it: a write
  indistinguishable from one that did nothing, and the new blob sha — which that
  tool's docstring tells the next write to send — was dropped with it.
- **A partly captured Stripe charge overstated what it took.** `amount` on a
  charge is the authorisation and does not move when less than all of it is
  captured, so a charge authorised at 5000 and captured at 4000 read 5000.
  `amount_captured` and `captured` now survive the trim.
- **Three descriptions said things the APIs do not do.** `final_capture` is
  *refused* on an intent without multi-capture rather than ignored, which an
  online card payment always is; Linear's workflow-state types omitted
  `duplicate` and `triage`; and Shopify's `@idempotent` key does not replay a
  first response — an identical retry is executed again and refused by the
  compare-and-set, which is what actually makes the retry safe.

- **A `PATCH` body that reuses its resource model can no longer ship
  unnoticed.** `test_a_patch_body_mandates_nothing` refuses a partial update
  whose body mandates a field, across every pack, with its mutation in
  `tests/test_conformance_is_not_vacuous.py`.
- **Gmail's raw representation returned undecoded headers.** A message read
  with `format=raw` came back with RFC 2047 encoded-words (`=?utf-8?b?...?=`)
  where the same message read as a payload came back decoded, so the two
  disagreed about one subject line. Filenames were affected too.
- **Gmail's `Color` now enforces the rule Google documents:** `textColor` and
  `backgroundColor` are both required to set a label's colour, or neither. A
  half-set colour was a 400 the model could not tell from a bad label id.
- **Six Sheets unions the reference calls `exactly one` accepted none.**
  `ChartSpec.chart`, `ChartData.type`, `ConditionValue.value`,
  `ConditionalFormatRule.rule`, `EmbeddedObjectPosition.location` and
  `PivotValue.value` were enforced as `at most one`, so the empty object Google
  answers 400 for passed validation — a ChartSpec carrying a title and no chart
  reached the API before anything objected.
- **Sheets' `ChartData` rejected the shape its own reference documents.** The
  `type` oneof holds `sourceRange` and `columnReference`; `groupRule` and
  `aggregateType` sit outside it and say how a data source chart buckets and
  aggregates whichever one it reads. All four were swept into one mutual
  exclusion, so a domain that grouped its source range failed validation
  locally — the failure a model cannot tell from the API refusing the call.
  The rule is now `exactly one of sourceRange, columnReference`, as documented.
- **Three Sheets response models raised on any use.**
  `charter.packs.gsheets.types.spreadsheets.responses` used `Annotated` and
  `Mode` without importing either, leaving `Response`,
  `BatchUpdateSpreadsheetResponse` and `AddTableResponse` with an unresolved
  forward reference: they imported, they exported, and they raised the moment
  anything asked for their schema. Nothing in the tool graph reaches them, so
  nothing failed. `test_every_schema_in_the_pack_builds` now asks every model
  in the pack for its JSON schema.
- **Four gaps in the Sheets spreadsheet resource, against the reference.**
  `Spreadsheet.comments` and `commentsViewMode`, `Sheet.commentAnchors` and the
  `CommentAnchor` model were absent; `Post` was missing five of its eleven
  fields and marked none of its eight `Output only` ones, so `postId`,
  `author` and `createTime` were offered to the model as writable.
  `DeveloperMetadataLocation` is a three-way union with no rule enforcing it.
- **A conformance check reported a marker doing its job.**
  `test_every_cross_field_rule_survives_into_the_llm_view` walked the wire
  schema through fields the LLM view withholds, so a rule reachable only
  through a `Mode("response_only")` field looked like a rule that had been
  dropped. It now skips those subtrees, with the exemption pinned from both
  sides in `tests/test_conformance_is_not_vacuous.py`.


- **Getting the grant, not just using one.** `OAuth2Flow` covers the two steps
  of the authorization-code grant that are protocol rather than product:
  `authorize()` builds the consent URL (RFC 6749 §4.1.1, PKCE on by default,
  S256 only) and `exchange()` trades the callback's code for a `TokenGrant`
  (§4.1.3). It is stateless between the two — `state` and the PKCE verifier are
  returned to you and taken back — so the callback route, the session and
  storage stay the host's. `OAuth2Client.from_grant()` seeds a client from a
  fresh grant, so the first tool call after connecting spends no refresh.
- **The silent Google failure, made loud.** `exchange()` defaults to
  `expect_refresh_token=True` and raises a `CredentialError` naming
  `access_type=offline` / `prompt=consent` when the response carries no refresh
  token — the failure that otherwise works for an hour and then dies.
  `OAuth2Server` grew `authorization_endpoint` (filled in by `discover()`) and
  `authorization_params`, which is the one field discovery can never know.
- **`scopes_for(tools)`** turns the `scopes` every tool is declared with into
  the consent request, deduped in first-seen order, so the consent screen stays
  in lockstep with the tool set. **`states_match()`** is the constant-time
  `state` compare for your callback. See `docs/auth/oauth-flow.md`.
- **Errors carry a link to the page that fixes them.** `CharterError` grew
  `docs`, a documentation slug, and `docs_url`, the rendered link that `str(exc)`
  appends. Twenty-five raise sites set one: the pack credential errors point at
  that pack's page, a rejected token points at that provider's setup page, and
  the OAuth failures point at the flow or the server declaration. A slug rather
  than a URL, so moving a page is one edit and `tests/test_error_docs.py` can
  resolve every link the library can print against the docs that ship with it.

  Not every error gets one. The rule is that a link is for a procedure a message
  could never contain, never for a fix it already states, so `"pass the header"`
  carries none. `ToolValidationError` and `APIError` take no `docs` argument at
  all: the first is written to go back to a model, which pays for the URL in
  context and cannot follow it, and the second is the upstream API's failure to
  explain rather than Charter's.
- **`DeclarationError`**, for a schema or pack declared in a shape the runtime
  cannot use: a field with no `Path()`/`Query()`/`Body()` marker, a `Pagination`
  naming half a style, an `Envelope` that could never detect a failure, a
  `Format` naming an unregistered transform. Fifteen sites that raised a bare
  `ValueError` now raise this, which is what lets them carry a `docs` link to
  the page explaining the mechanism. It subclasses both `CharterError` and
  `ValueError`, so `except ValueError` around a declaration keeps working and
  pydantic still converts the ones raised inside a validator.
- **A model never sees a link.** `ToolValidationError` strips any rendered
  documentation URL from its message and its per-field errors. pydantic quotes a
  validator's error text verbatim, so a link on a schema type the model fills in
  would otherwise reach the model inside a tool result. The guarantee is a
  property of the class rather than a rule each raise site has to remember, and
  it applies at `format_validation_error` too, which the LangChain adapter wires
  in directly without ever building a `ToolValidationError`.

- **`Pagination.max_items`**, for an API that serves fewer results than it
  counts. GitHub's search reports `total_count` in the tens of thousands and
  then refuses anything past the first 1,000 matches, so `has_more` stayed
  `True` right up to the wall and the documented walk ended by *raising* rather
  than finishing. `github.SEARCH_PAGINATION` declares the cap.
- **`Envelope.retry_after`**, a resolver that reads the wait out of a failing
  payload, for an API that reports a rate limit inside a `200`. Shopify's limit
  is a cost budget, not a request count: it prices each query, refuses one that
  will not fit with no header anywhere, and carries the cost, the balance and
  the refill rate in the same response. The pack computes the wait from those,
  so a throttled agent has something to back off on.
- **`trim_comments` and `trim_pull_files`** finish GitHub's response handlers.
  Measured on a hundred comments from a long cpython thread, the nested `user`
  object came to 119KB against 87KB for every word of every comment — the page
  drops from ~71,000 tokens to ~29,000 with nothing removed that anyone reads.
  `pulls_list_files` is the opposite case: 89% of it is `patch`, which is the
  diff and has to stay, so it saves 6% and the description now says to page
  through a large one.

- **Two search parameters GitHub documents and the pack omitted.**
  `search_issues` takes `advanced_search`, for `AND`/`OR` and nested queries, and
  `search_type` (`semantic` or `hybrid`), which went generally available in
  April 2026.

### Fixed

- **A truncated subscription reported itself as complete.** Stripe caps a
  subscription's nested `items` at 20 and says so in `items.has_more`, which the
  projection dropped — so an agent totalling a subscription read a short list as
  the whole one. Confirmed live with 25 items: 20 came back, flagged, and the
  flag was gone. `trim_subscriptions` now carries `items_has_more` when the list
  is short.
- **A declined payment said that it failed, never why.** `last_payment_error`
  was not projected onto a PaymentIntent, so an agent saw
  `status: "requires_payment_method"` and nothing else — unable to tell a
  retryable decline from a hard one, or to explain either. It is projected now:
  `code`, `decline_code`, `advice_code`, `message` and `doc_url`, without the
  nested payment method and charge that the intent already carries.
- **`ui_mode: "form"` escaped the Checkout validator.** `_IN_PAGE_UI_MODES`
  listed `embedded_page` and `elements` only, though `form` behaves identically
  — live Stripe answers 400 for `success_url` and `cancel_url` alike. The same
  mistake was caught locally for two modes and cost a round trip on the third,
  in front of a waiting customer.
- **Five deprecated fields, still resolving, on their way out.** Linear's
  `Team.private` (now `visibility`) and `Project.state` (now `status`); Shopify's
  `Customer.email`, `Customer.phone` and `ShopPlan.displayName`. Checked against
  Linear's live introspection and Shopify's published 2026-07 schema — a mocked
  suite cannot see a field that still works today going away tomorrow. Shopify's
  replacements wrap a scalar in an object, so the flattening that already existed
  for `MoneyBag` was generalised (`flatten_money` is now `flatten_wrappers`)
  rather than duplicated: `email` and `phone` come back exactly as before.
- **Two Shopify behaviours documented rather than fixed**, because they are the
  API's and not something the runtime can validate. An unrecognised search
  qualifier is *ignored* rather than rejected, so a typo like `vendorr:` returns
  the whole unfiltered set; and the search index is eventually consistent, so a
  record created moments ago is fetchable by id but invisible to a query for a
  few seconds — which is how an agent that confirms a write by searching for it
  creates duplicates. Both are on the `query` fields the model reads.

- **`DeclarationError` reaches you from a call, not only from a build.** A tool
  whose schema has an unmarked field builds without complaint and raises on the
  first `ainvoke`, because nothing inspects the markers until a request is
  assembled. The reference said the opposite, as advice about where to put a
  `try`. `except CharterError` around the call catches it; guarding only the
  declaration does not.
- **An unmarked field named a class you never wrote.** The message reported the
  generated `SendEmail_LLM` variant, so the fix was to go looking for a class
  that exists nowhere in your code. It names your own schema now.

- **Every error survives a pickle.** `Exception`'s default pickling replays
  `cls(*args)`, so `APIError` — whose `status_code` is a required keyword — could
  not cross a process boundary at all: a host running tools in a process pool or
  a task queue got a `TypeError` instead of its error. `CharterError.__reduce__`
  rebuilds from the instance dict, which also carries `provider`, `retry_after`
  and `docs` across intact. Present since 0.1.0.

- **Nine defects in the GitHub, Stripe and Shopify packs, found by reading the
  packs against the APIs' own current documentation.** Every one of them passed
  the test suite, because a test can check a pack against itself and not against
  the API it models.

  - **`repos_list_for_authenticated_user` was a guaranteed 422.** GitHub answers
    422 when `type` arrives beside `visibility` or `affiliation`, and the schema
    carried all three of GitHub's documented defaults — so the no-argument call,
    which is the one an agent makes first, sent all three. A documented default
    describes what the server applies to a request that *omits* the parameter; a
    default you send is not a default. All three now default to `None`, and the
    combination GitHub rejects is refused locally.
  - **`repos_get_content` handed the model mojibake for a binary file.** Base64
    was decoded with `errors="replace"`, so a PNG came back as replacement
    characters that read as content, and the "not decodable as text" branch was
    unreachable. It decodes strictly now, and the two cases where there is no
    text to hand over — a binary file, and a file over 1MB, which GitHub answers
    with `encoding: "none"` and an empty string — say which happened and keep the
    `download_url`.
  - **Search walks ran past GitHub's 1,000-result window.** `total_count` reports
    the true size of the match set while GitHub serves only the first 1,000, so a
    page-number walk kept asking and took a 422. `page × per_page` is checked
    against the window locally.
  - **`customers_update` offered Stripe a parameter Stripe rejects.** The update
    schema derived from create, which put create-only `payment_method` on it.
    Both now derive from a shared `CustomerFields`.
  - **A trimmed Stripe subscription had no billing period.** Stripe moved
    `current_period_start` and `current_period_end` off the Subscription object
    onto its items; the handler kept projecting them from the subscription, found
    nothing, and dropped both — an active subscription with no renewal date and
    nothing saying one was missing. `trim_subscriptions` reads them from the
    items, lifting the period when the items agree and reporting it per item when
    they do not.
  - **Three closed `Literal`s in the Shopify pack were subsets.** `OrderSortKeys`
    modelled 6 of Shopify's 14, and all three sort-key enums omitted `RELEVANCE`.
    A closed enum missing a value the API accepts rejects a valid call, and the
    model cannot tell that from the API refusing it.

### Changed

- **An argument the schema does not declare is now refused, not dropped.**
  *(Breaking.)* Generated LLM schemas set `extra="forbid"`, and
  `to_json_schema()` carries `additionalProperties: false` on the root and every
  nested object. Pydantic's default was to ignore unknown keys, which at a tool
  boundary produces the worst outcome available: not an error, a wrong answer
  that nothing marks as wrong. Verified against the live Stripe API —
  `customers_list(limit=2, created={"gt": ...})` sent `limit=2`, returned two
  arbitrary customers, and said nothing about the filter it had discarded; the
  agent then reasons over rows it believes were filtered. A plausible typo
  (`emails` for `email`) did the same, and is the likelier mistake.

  **Migration:** if you pass a key `ainvoke` does not declare and rely on it
  being ignored, that call now raises `ToolValidationError`. Remove the key, or
  declare it on the schema if it belonged on the wire. Per-call `headers` are
  unaffected — keyword-only, never part of the schema. For a model, the raise is
  the point: the message names the field and is written for the existing retry
  loop.

  Two consequences worth knowing. The three accepted spellings (camelCase,
  PascalCase, snake_case) are now *declared* aliases rather than ones
  `populate_by_name` tolerated, because with extras refused a merely-tolerated
  spelling would become an error; they are normalised through snake_case first,
  so a camelCase-authored schema keeps a working PascalCase form. And a pack's
  own filter types now reject what they never modelled — Linear's `IssueFilter`
  refuses `and`/`or` composition outright instead of dropping it and returning
  an unfiltered page.
- **A path parameter can no longer rewrite the request URL.** *(Breaking, for
  input that was already wrong.)* Path values are percent-encoded before
  interpolation; `..` raises `ToolValidationError`; `/` is encoded unless the
  field declares `Path(allow_slash=True)`. Reproduced against the live GitHub
  API: `repos_get_content` with `path="../../other/contents/README.md"` returned
  **200 and a different repository's file**, and `"../../../../user"` left the
  repository API altogether. Stripe escaped the same way, and `?` and `#` were
  live too, so a schema field could append query parameters of its own. These
  values come from a model that has usually just read untrusted text.

  **Migration:** GitHub's file path is the one field that legitimately spans
  segments and declares `allow_slash=True`. Characters legal inside a segment
  stay literal — a Calendar id is an email, a Sheets range is `Sheet1!A1:B2` —
  so no request that was already correct changes.
- **`APIError.retry_after` reads `X-RateLimit-Reset` when there is no
  `Retry-After`.** Only when `X-RateLimit-Remaining` is `0`, so an ordinary
  response carrying quota headers is not reported as a wait. GitHub needs it: it
  sends no `Retry-After` and answers **403**, not 429, so `retry_after` was
  always `None` and every backoff loop built on it spun. Confirmed by tripping
  the search limit — `retry_after` 23.

- **Stripe requests pin `Stripe-Version`.** An unpinned request does not use the
  latest version, it uses whichever version the *account* defaults to — set in a
  dashboard this library cannot see — so the same code answered differently for
  two callers and a schema written against one of them was right by luck. This is
  what let the subscription period defect above go unnoticed.
  `stripe.API_VERSION` is `2026-08-26.dahlia`; it is sent as `static_headers` and
  never appears in a tool's LLM schema.
- **Four rules Stripe documents are now enforced before the call.** A refund
  names exactly one of `charge` or `payment_intent`; a Checkout Session in
  `payment` or `subscription` mode needs `line_items`; one in `setup` mode needs
  `currency`; and `success_url`/`cancel_url` are refused when `ui_mode` is
  `embedded_page` or `elements`. Each was a documented 400, and a Checkout
  Session is usually created with a customer waiting on it. Rules that depend on
  parameters these schemas do not model are left to Stripe and named in the field
  descriptions instead.
- **`orders_list` names Shopify's 60-day window.** Shopify serves an app holding
  `read_orders` only the last 60 days of a store's orders, and truncates the rest
  silently — no error, no marker on the page. It is now in the tool description
  the model reads, on the `query` field, and in the pack's known limits.

- **Breaking: credentials and OAuth moved to `charter.auth`.** Eighteen names
  left the root namespace, which they were the largest cluster of, and now have
  one import path each: `Credentials`, `CredentialProvider`,
  `StaticTokenProvider`, `EnvTokenProvider`, `CallbackProvider`,
  `SubjectProvider`, `current_subject`, `use_subject`, `OAuth2Server`,
  `OAuth2Client`, `OAuth2Flow`, `AuthorizationRequest`, `TokenGrant`, `Grant`,
  `TokenEndpointAuthMethod`, `OnRefresh`, `states_match`, `scopes_for`.

  Migration is one line per import site:

  ```python
  from charter import OAuth2Client, EnvTokenProvider     # before
  from charter.auth import OAuth2Client, EnvTokenProvider  # after
  ```

  Nothing is re-exported from `charter` and there is no deprecation alias: a
  second import path for the same object is a thing to keep in sync forever, and
  packs generated from the skill file would split between the two. The five
  errors stay in `charter`, `CredentialError` among them, so
  `except (APIError, CredentialError)` still comes from one namespace.

  The `charter.oauth` module is gone as an import path. Its contents live in
  `charter.auth.oauth` and `charter.auth.flow`, which are where the code lives
  rather than what you import: import from `charter.auth`.

### Added

- **The contract layer.** `Tool` binds a Pydantic schema to an HTTP endpoint and
  executes it locally. `Path`/`Query`/`Body` say where a field goes, `Format`
  says how it is encoded, `Mode` says who may see it, `Case` says how its key is
  spelled on the wire — and the runtime resolves all of it deterministically, so
  a model supplies meaning and never assembles a request.
- **Egress control.** A field marked `Mode("response_only")` is absent from the
  type the model is handed, so it cannot reach a context window at all.
  `egress_map()` prints the boundary from the same declarations the runtime
  executes, as JSON you can snapshot in CI.
- **Envelopes.** APIs that report failure inside an HTTP 200 — Slack's
  `{"ok": false}`, every GraphQL `errors` array, a mutation's `userErrors` —
  declared once per API and enforced on every call, including calls by tools
  added later.
- **Fifteen packs, 549 tools.** Gmail, Google Calendar, Google Sheets, Google Docs,
  Google Drive, Google Forms, Slack, GitHub, Notion, Linear, Stripe, Shopify,
  Granola, Firecrawl, and Tavily.
- **OAuth 2.0 without a vendor SDK.** `OAuth2Server` declares a token endpoint in
  RFC 8414's vocabulary; `OAuth2Server.discover()` reads it from any server that
  publishes metadata. `OAuth2Client` refreshes the `refresh_token` and
  `client_credentials` grants over a plain form POST, caching the access token
  with single-flight refresh. `SubjectProvider` and `use_subject` resolve
  credentials per end user, below every framework adapter.
- **Measurement.** Every call produces a `ToolCall` — outcome, sizes on both
  sides of the boundary, and timings split by owner, so `overhead_ms` answers
  "is this layer in my way?". `CallCollector` and `format_call_summary` for a run
  summary; `to_dict()` uses OpenTelemetry attribute names. Local only: no default
  sink, no history.
- **Adapters** for LangChain, the OpenAI tools interface, and MCP —
  `python -m charter.mcp --pack gmail` serves any pack to any MCP client.
- **A conformance suite** that runs over every pack at once and knows nothing
  about any particular API, plus `tests/test_conformance_is_not_vacuous.py`,
  which breaks each property on purpose and asserts the check fires.

### Notes

- The core depends on `pydantic` and `httpx`, and nothing else. Adapters live
  behind extras.
- The library makes no network calls except the API calls you define, and
  `OAuth2Server.discover()` when you call it by name.
- Named limits, deliberately: no multipart bodies, no request signing, no
  pagination loops, no multi-call orchestration, no streaming. See *What this
  can't express* in the README.

[Unreleased]: https://github.com/r28ai/charter/compare/v0.8.0...HEAD
[0.8.0]: https://github.com/r28ai/charter/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/r28ai/charter/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/r28ai/charter/compare/v0.5.2...v0.6.0
[0.5.2]: https://github.com/r28ai/charter/compare/v0.5.1...v0.5.2
[0.5.1]: https://github.com/r28ai/charter/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/r28ai/charter/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/r28ai/charter/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/r28ai/charter/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/r28ai/charter/compare/v0.2.7...v0.3.0
[0.2.7]: https://github.com/r28ai/charter/compare/v0.2.6...v0.2.7
[0.2.6]: https://github.com/r28ai/charter/compare/v0.2.5...v0.2.6
[0.2.5]: https://github.com/r28ai/charter/compare/v0.2.4...v0.2.5
[0.2.4]: https://github.com/r28ai/charter/compare/v0.2.3...v0.2.4
[0.2.3]: https://github.com/r28ai/charter/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/r28ai/charter/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/r28ai/charter/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/r28ai/charter/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/r28ai/charter/releases/tag/v0.1.0
