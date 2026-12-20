# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Shopify — ten tools over the Admin GraphQL API.

    from charter.packs import shopify

    shopify.configure(shop="my-store", client_id="...", client_secret="...")
    await shopify.orders_list.ainvoke(
        variables={"query": "financial_status:paid fulfillment_status:unshipped"}
    )

``configure()`` is optional if ``$SHOPIFY_SHOP`` is set beside either
``$SHOPIFY_CLIENT_ID`` and ``$SHOPIFY_CLIENT_SECRET``, which renew, or
``$SHOPIFY_ACCESS_TOKEN``, which does not.

Shopify is the second GraphQL pack, and it breaks one assumption Linear did not.

**The host is a property of the installation, not of the API.** Every other pack
here has a fixed base URL. A Shopify store lives at
``https://{shop}.myshopify.com/``, so the host is only known once someone
installs the app. It cannot be a schema field — that would let the model choose
which server to talk to, which is the one thing a boundary must not permit — so
it is resolved at request time from what ``configure()`` was given. Zendesk,
Atlassian and self-hosted GitLab have the same shape.

**The token is renewed, and it is not sent in ``Authorization``.** A Dev
Dashboard app trades its client ID and secret for an Admin API token that lasts
24 hours (:mod:`~charter.packs.shopify._grant`), and Shopify reads it from
``X-Shopify-Access-Token``, bare. So the pack is built on
:func:`~charter.factories.oauth_tool_factory` with ``token_header`` naming that
header: the token is fetched and renewed like any OAuth token and only lands
somewhere else. A store's older ``shpat_`` token does not expire and is held as
it is.

**The API version is in the path, and pinning it is not optional.** Shopify
ships a new version quarterly and supports each for twelve months; an unpinned
integration is one that changes under you. :data:`API_VERSION` is the version
these documents were written against.

**Failure hides in ``userErrors``.** As with Linear, GraphQL's ``errors`` array
only carries problems with the *document*. A mutation Shopify ran and then
refused — a duplicate handle, a customer with no contact details — returns HTTP
200, no ``errors``, and a populated ``userErrors``. Both are caught by the
envelope on the factory — ``errors_field=("errors", "data.*.userErrors")``,
where ``*`` stands for whichever operation the tool called — rather than by
logic inside each mutation's response handler, where the first tool added
without one would report a refused write as a success.

**Rate limiting is a cost budget, not a request count.** Shopify prices each
query by the fields it selects, so the selection sets in
:mod:`~charter.packs.shopify.queries` are deliberately narrow, and ``first`` is
worth keeping small. ``quota_cost`` is left unset rather than fabricated: the
cost of a call depends on the page size it is invoked with, so no constant is
truthful.

Known limits, named rather than hidden:

* **Filtering is an untyped search string.** Shopify's ``query`` argument takes
  its own syntax rather than a filter object, so it cannot be typed the way
  Linear's ``IssueFilter`` can. The supported qualifiers are documented on each
  field instead.
* **Orders older than 60 days need a scope you must apply for.** Shopify serves
  only the last 60 days of orders to an app holding ``read_orders``; everything
  before that requires ``read_all_orders``, which is granted by review rather
  than by asking. The truncation is silent — no error, no marker in the page,
  just a shorter history than the store has — so ``orders_list`` says so in its
  description, where the model reading it will see it.
* **Search is eventually consistent; fetching by id is not.** A record created
  a moment ago is returned by ``customer_get``/``product_get`` immediately, but
  does not appear under ``query:`` for a few seconds — measured at 2-5s on a
  development store. An agent that creates a customer, searches for it to
  confirm, finds nothing and creates it again ends up with duplicates in a real
  store. Confirm a write with the id the mutation returned, not with a search.
* **Coverage is the read-and-triage core.** Products, orders, customers and the
  shop itself. Fulfillment, inventory adjustment, discounts and the Storefront
  API are not modelled.
* **Bulk operations are not modelled.** Shopify's answer to large exports is an
  asynchronous bulk query that you poll and then download; that is orchestration,
  and orchestration stays in your agent.
"""

from __future__ import annotations

import math
import os
from typing import Any, Callable, Optional, Union

from charter.auth import AnyOf, CredentialProvider, ScopeRefusal, StaticTokenProvider, scopes_for
from charter.factories import oauth_tool_factory
from charter.packs import _config
from charter.packs._config import DeferredCredentialProvider
from charter.packs.shopify import queries
from charter.packs.shopify._grant import ShopifyClientCredentials, ShopifyEnvGrant
from charter.packs.shopify.response_handlers import unwrap, unwrap_mutation
from charter.packs.shopify.types import (
    CustomerCreateRequest,
    CustomerGetRequest,
    CustomersListRequest,
    CustomerUpdateRequest,
    DraftOrderCompleteRequest,
    DraftOrderCreateRequest,
    FulfillmentCreateRequest,
    InventoryAdjustRequest,
    LocationsRequest,
    OrderCancelRequest,
    OrderCloseRequest,
    OrderFulfillmentOrdersRequest,
    OrderGetRequest,
    OrderOpenRequest,
    OrdersListRequest,
    ProductCreateRequest,
    ProductGetRequest,
    ProductsListRequest,
    ProductUpdateRequest,
    ProductVariantsBulkCreateRequest,
    ShopGetRequest,
    VariantInventoryLevelRequest,
)
from charter.tool import Tool
from charter.types.envelope import Envelope
from charter.types.errors import CredentialError
from charter.types.pagination import Pagination


# Shopify fails in two places, and one declaration covers both.
#
# `errors` is GraphQL's own array. `data.*.userErrors` is the other one: a
# mutation Shopify ran and then refused — a duplicate handle, a customer with no
# contact details — returns HTTP 200, no `errors`, and a populated `userErrors`.
# The `*` stands for whichever operation the tool called, so every mutation is
# covered without a per-tool step anyone can forget. A query has no `userErrors`,
# and a successful mutation has an empty one, so neither matches.
def _throttled_retry_after(payload: Any) -> Optional[int]:
    """Seconds until the query that was just refused would fit in the budget.

    Shopify does not rate limit by request count; it prices each query by the
    fields it selects and draws from a bucket that refills at a fixed rate. A
    throttled call answers **HTTP 200** with `THROTTLED` in `errors`, and no
    `Retry-After` anywhere — but the same response carries the bucket state and
    the cost that did not fit, which is the whole of the arithmetic:

        (requested cost - currently available) / restore rate

    Without this an agent that hits the limit has no idea how long to wait, on
    the one API here whose limit is a budget rather than a count.
    https://shopify.dev/docs/api/usage/rate-limits
    """
    if not isinstance(payload, dict):
        return None
    cost = (payload.get("extensions") or {}).get("cost") or {}
    throttle = cost.get("throttleStatus") or {}
    requested = cost.get("requestedQueryCost")
    available = throttle.get("currentlyAvailable")
    restore = throttle.get("restoreRate")
    if not (
        isinstance(requested, (int, float))
        and isinstance(available, (int, float))
        and isinstance(restore, (int, float))
    ):
        return None
    if restore <= 0:
        return None
    deficit = float(requested) - float(available)
    if deficit <= 0:
        return None
    return max(1, math.ceil(deficit / float(restore)))


SHOPIFY_ENVELOPE = Envelope(
    # `orderCancel` is the one mutation in this pack that does not report through
    # `userErrors`. Its own `userErrors` field still exists and is deprecated, and
    # the live one is `orderCancelUserErrors`, so both paths are declared — a
    # mutation whose refusal is not read is a write reported as a success.
    errors_field=("errors", "data.*.userErrors", "data.*.orderCancelUserErrors"),
    retry_after=_throttled_retry_after,
)

# The Admin API version these documents were written against. Shopify releases
# quarterly and supports each version for twelve months.
API_VERSION = "2026-07"

# The endpoint shopify.dev's own GraphiQL explorer queries: it answers an
# introspection query for this version without a store or a token.
SPEC_URL = f"https://shopify.dev/admin-graphql-direct-proxy/{API_VERSION}"

GRAPHQL_PATH = f"admin/api/{API_VERSION}/graphql.json"
QUOTA_DOC_URL = "https://shopify.dev/docs/api/usage/rate-limits"

# Relay-style, like Linear: the cursor comes back nested under the connection and
# goes back out inside `variables`.
# https://shopify.dev/docs/api/usage/pagination-graphql
SHOPIFY_PAGINATION = Pagination(
    cursor_field="pageInfo.endCursor",
    cursor_param="variables.after",
    more_field="pageInfo.hasNextPage",
)


class _DeferredShopUrl:
    """The store's base URL, resolved at request time.

    Shopify's host is a property of the installation, so it is not known when
    the tools are built. This holds the place until ``configure()`` supplies it,
    and fails locally — before anything reaches the network — if it never does.
    """

    # The host, and the variable it reads, as documentation: the wire block on
    # the pack page renders these rather than restating the format by hand.
    template = "https://{shop}.myshopify.com/"
    env_var = "SHOPIFY_SHOP"

    def __init__(self) -> None:
        # What configure() set. Until then the store is $SHOPIFY_SHOP, read when
        # it is needed, as the client ID and secret are: read once at import, a
        # variable set afterwards — by load_dotenv, or a host that connects the
        # store at runtime — was never seen, and every call said "no store".
        self._shop: Optional[str] = None
        # Or a function of the host's that names the store per call, for an
        # application whose users each connect their own. Called on every
        # request, so it can read whatever identifies the user — the same
        # `current_subject` a SubjectProvider reads for the token.
        self._resolve: Optional[Callable[[], str]] = None

    @property
    def per_call(self) -> bool:
        """Whether the store is named per call rather than fixed."""
        return self._resolve is not None

    @property
    def shop(self) -> Optional[str]:
        """The store's subdomain: what configure() set, else ``$SHOPIFY_SHOP`` now,
        else, under the ``charter`` commands, what ``charter login shopify`` stored."""
        if self._resolve is not None:
            return self.normalize(self._resolve())
        if self._shop is not None:
            return self._shop
        # Through the same normalisation as configure(): the full domain is what
        # Shopify's admin shows and what most .env files hold, and taken raw it
        # became https://my-store.myshopify.com.myshopify.com/.
        from_env = os.environ.get(self.env_var, "").strip()
        if from_env:
            return self.normalize(from_env)
        stored = _config.stored_setting("shopify", "shop")
        return self.normalize(stored) if stored else None

    @staticmethod
    def normalize(shop: str) -> str:
        """``"my-store"`` from any spelling Shopify's own UI and docs show.

        The subdomain, ``my-store.myshopify.com``, or the full URL.
        """
        shop = (shop or "").strip().removeprefix("https://").removeprefix("http://")
        shop = shop.rstrip("/").removesuffix(".myshopify.com")
        if not shop:
            raise CredentialError("charter.packs.shopify was given an empty shop name")
        return shop

    def configure(self, shop: Union[str, Callable[[], str]]) -> None:
        if callable(shop):
            self._resolve = shop
            self._shop = None
        else:
            self._shop = self.normalize(shop)
            self._resolve = None

    @property
    def is_configured(self) -> bool:
        # A per-call store is configured; which store it names depends on the
        # call, and asking here, outside one, could only raise.
        return self._resolve is not None or self.shop is not None

    def __call__(self) -> str:
        shop = self.shop
        if shop is None:
            if _config._stored is not None:
                # Read by whoever runs the command, who has no configure() to call.
                raise CredentialError(
                    "shopify has no store. Run `charter login shopify --shop <store>`, "
                    "or set $SHOPIFY_SHOP.",
                    provider="shopify",
                )
            raise CredentialError(
                "charter.packs.shopify has no store. Call "
                "charter.packs.shopify.configure(shop=...) or set $SHOPIFY_SHOP.",
                provider="shopify",
            )
        return f"https://{shop}.myshopify.com/"

    def __repr__(self) -> str:
        if self._resolve is not None:
            return "_DeferredShopUrl(per call)"
        return f"_DeferredShopUrl({self.shop or 'unconfigured'!r})"


_base_url = _DeferredShopUrl()

# Shopify does not use Authorization; the token has its own header.
# https://shopify.dev/docs/api/admin-graphql#authentication
TOKEN_HEADER = "X-Shopify-Access-Token"

ENV_GRANT = ShopifyEnvGrant(_base_url)

_credentials = DeferredCredentialProvider(
    "shopify", env_var="SHOPIFY_ACCESS_TOKEN", env_grant=ENV_GRANT
)


def configure(
    shop: Union[str, Callable[[], str], None] = None,
    access_token: Optional[str] = None,
    *,
    client_id: Optional[str] = None,
    client_secret: Optional[str] = None,
    credential_provider: Optional[CredentialProvider] = None,
) -> None:
    """Point this pack's tools at one store, and say how to authenticate to it.

    ``shop`` is the store's subdomain — ``"my-store"`` for
    ``my-store.myshopify.com``. The full domain or URL is accepted too. Left
    out, the store comes from ``$SHOPIFY_SHOP``.

    ``shop`` may instead be a function returning one, called on every request,
    for an application whose users each connect their own store. Pair it with a
    ``credential_provider`` that answers per user as well — a
    :class:`~charter.auth.SubjectProvider` over each store's token — since a
    token belongs to the store that issued it::

        shopify.configure(
            shop=lambda: stores[current_subject.get()],
            credential_provider=SubjectProvider(token_for_user),
        )

    At most one credential, in one of three shapes:

    - ``client_id`` and ``client_secret``, a Dev Dashboard app's pair. The pack
      trades them for a 24-hour token and renews it before it runs out.
    - ``access_token``, held as given: a store's older ``shpat_`` token, which
      does not expire, or a token minted elsewhere, which does.
    - ``credential_provider``, anything that supplies the token. It is sent in
      ``X-Shopify-Access-Token``, not ``Authorization``.

    Passing none leaves the credential as it was: what an earlier call set, or
    the environment variables.
    """
    given = [
        name
        for name, present in (
            ("access_token", access_token is not None),
            ("client_id/client_secret", client_id is not None or client_secret is not None),
            ("credential_provider", credential_provider is not None),
        )
        if present
    ]
    if len(given) > 1:
        raise TypeError(f"configure() takes one credential, got {' and '.join(given)}.")

    if callable(shop) and access_token is not None:
        # One token, many stores: every store but the one that issued it would
        # answer 401, and the rest of the time it would be the wrong store's data.
        raise TypeError(
            "configure(shop=<function>) names a store per call, and an access_token "
            "belongs to one store. Pass credential_provider= with a provider that "
            "answers per user too, such as a SubjectProvider."
        )

    # Everything is checked before anything changes, so a refused credential
    # leaves the pack pointing where it was rather than at a new store with the
    # old store's token.
    store: Union[str, Callable[[], str], None] = (
        shop if shop is None or callable(shop) else _DeferredShopUrl.normalize(shop)
    )
    provider: Optional[CredentialProvider] = None
    if access_token is not None:
        provider = StaticTokenProvider(access_token)
    elif client_id is not None or client_secret is not None:
        provider = ShopifyClientCredentials(_base_url, client_id or "", client_secret or "")
    elif credential_provider is not None:
        provider = credential_provider
    elif (
        store is not None
        and isinstance(_credentials._provider, StaticTokenProvider)
        and (callable(store) or _base_url.per_call or store != _base_url.shop)
    ):
        # A minted or shpat_ token is for the store it was issued by. Moving the
        # store without it sent that token to the new store. The client ID and
        # secret mint per store, so they move freely.
        raise TypeError(
            "configure(shop=...) moves the pack to another store, and the access "
            "token it holds was given for the previous one. Pass that store's "
            "access_token as well, or configure the app's client_id and client_secret."
        )

    if store is not None:
        _base_url.configure(store)
    if provider is not None:
        _credentials.configure(provider)


def base_url() -> str:
    """The configured store's base URL. Raises if the pack is unconfigured."""
    return _base_url()


# What each tool needs from the access scopes the app was installed with, from
# each object's and mutation's "Requires ... access scope" in the Admin GraphQL
# reference, for every object the tool's document reads. "Any scope that writes a
# resource also grants read access to it" (shopify.dev/docs/api/usage/access-scopes),
# so every reader also accepts the write scope.
#
# Two classes of resource sit behind their own scopes, and no tool asks for them:
# orders older than 60 days (`read_all_orders`, which Shopify approves per app),
# and fulfillment orders at fulfillment-service, third-party or marketplace
# locations. A store's own app works with merchant-managed locations; one that
# needs the others adds the scope with `tool.derived(scopes=[...])`.
READ_PRODUCTS = AnyOf("read_products", "write_products")
READ_ORDERS = AnyOf("read_orders", "write_orders")
READ_CUSTOMERS = AnyOf("read_customers", "write_customers")
READ_INVENTORY = AnyOf("read_inventory", "write_inventory")
READ_LOCATIONS = AnyOf("read_locations", "write_locations", "read_inventory", "write_inventory")
READ_FULFILLMENT_ORDERS = AnyOf(
    "read_merchant_managed_fulfillment_orders", "write_merchant_managed_fulfillment_orders"
)
_SCOPES = {
    "shop_get": [],
    "products_list": [READ_PRODUCTS],
    "product_get": [READ_PRODUCTS],
    "product_create": ["write_products"],
    "product_update": ["write_products"],
    "product_variants_bulk_create": ["write_products"],
    # The documents read each order's customer, which is the customers scope.
    "orders_list": [READ_ORDERS, READ_CUSTOMERS],
    "order_get": [READ_ORDERS, READ_CUSTOMERS],
    "customers_list": [READ_CUSTOMERS],
    "customer_get": [READ_CUSTOMERS],
    "customer_create": ["write_customers"],
    "customer_update": ["write_customers"],
    "order_fulfillment_orders": [READ_ORDERS, READ_FULFILLMENT_ORDERS, READ_LOCATIONS],
    "fulfillment_create": ["write_merchant_managed_fulfillment_orders"],
    "inventory_adjust_quantities": ["write_inventory"],
    "variant_inventory_level": [READ_PRODUCTS, READ_INVENTORY, READ_LOCATIONS],
    "locations_list": [READ_LOCATIONS],
    "order_close": ["write_orders"],
    "order_open": ["write_orders"],
    "order_cancel": ["write_orders"],
    "draft_order_create": ["write_draft_orders"],
    # Completing a draft returns the order it became.
    "draft_order_complete": ["write_draft_orders", READ_ORDERS],
}

# A field the token's scopes do not reach comes back as 200 with an ACCESS_DENIED
# error naming them: "Access denied for orders field. Required access:
# `read_orders` access scope." Several are joined with "or".
# https://shopify.dev/docs/api/usage/access-scopes
SHOPIFY_REFUSAL = ScopeRefusal(
    status=200,
    signal=r"Required access:",
    needed=r'Required access:\s*([^"]+)',
)

_shopify = oauth_tool_factory(
    pack="shopify",
    base_url=_base_url,
    provider="shopify",
    credential_provider=_credentials,
    token_header=TOKEN_HEADER,
    # GraphQL variables are camelCase: `sort_key` arrives as `sortKey`.
    body_case="camel",
    quota_doc_url=QUOTA_DOC_URL,
    envelope=SHOPIFY_ENVELOPE,
    scope_refusals=[SHOPIFY_REFUSAL],
)


def _query(name, schema, document, operation, description, action_label, *, paginates=False):
    """Declare one GraphQL query as a tool."""
    return _shopify(
        name=name,
        args_schema=schema,
        method="POST",
        url_template=GRAPHQL_PATH,
        description=description,
        action_label=action_label,
        static_body={"query": document},
        response_handler=unwrap(operation),
        pagination_override=SHOPIFY_PAGINATION if paginates else None,
        scopes_override=_SCOPES[name],
    )


def _mutation(name, schema, document, operation, description, action_label):
    """Declare one GraphQL mutation, with the userErrors check its payload needs."""
    return _shopify(
        name=name,
        args_schema=schema,
        method="POST",
        url_template=GRAPHQL_PATH,
        description=description,
        action_label=action_label,
        static_body={"query": document},
        response_handler=unwrap_mutation(operation),
        scopes_override=_SCOPES[name],
    )


# ---------- shop ----------

shop_get = _query(
    "shop_get",
    ShopGetRequest,
    queries.SHOP,
    "shop",
    (
        "Get the store's own details — its name, domain, currency and timezone. "
        "Useful to confirm which store the credentials point at, and to learn the "
        "currency that order totals are quoted in."
    ),
    "Checks the Shopify store.",
)

# ---------- products ----------

products_list = _query(
    "products_list",
    ProductsListRequest,
    queries.PRODUCTS,
    "products",
    (
        "List products. Narrow with a Shopify search string in `query`, e.g. "
        "'status:active vendor:Acme' or 'inventory_total:<5'."
    ),
    "Lists Shopify products.",
    paginates=True,
)

product_get = _query(
    "product_get",
    ProductGetRequest,
    queries.PRODUCT,
    "product",
    (
        "Get one product with its description and its first 50 variants, "
        "including each variant's SKU, price and inventory. Takes a global ID "
        "(`gid://shopify/Product/...`), not a bare number."
    ),
    "Reads a Shopify product.",
)

product_create = _mutation(
    "product_create",
    ProductCreateRequest,
    queries.PRODUCT_CREATE,
    "productCreate",
    (
        "Create a product. Only `title` is required. Note that Shopify creates "
        "products unpublished — a new product is not on the storefront until it "
        "is published to a sales channel, which is a separate operation."
    ),
    "Creates a Shopify product.",
)

product_update = _mutation(
    "product_update",
    ProductUpdateRequest,
    queries.PRODUCT_UPDATE,
    "productUpdate",
    (
        "Update a product. `id` is required; only the other fields provided are "
        "changed. Note that `tags` replaces the product's tags rather than adding "
        "to them."
    ),
    "Updates a Shopify product.",
)

# ---------- orders ----------

orders_list = _query(
    "orders_list",
    OrdersListRequest,
    queries.ORDERS,
    "orders",
    (
        "List orders. Narrow with a Shopify search string in `query`, e.g. "
        "'financial_status:paid fulfillment_status:unshipped' to find orders "
        "waiting to ship. Only the last 60 days of orders are visible unless this "
        "app holds Shopify's `read_all_orders` scope, and older orders are absent "
        "rather than reported — do not read an empty result as an empty history."
    ),
    "Lists Shopify orders.",
    paginates=True,
)

order_get = _query(
    "order_get",
    OrderGetRequest,
    queries.ORDER,
    "order",
    (
        "Get one order with its line items, shipping address and totals. Takes a "
        "global ID (`gid://shopify/Order/...`), which `orders_list` returns."
    ),
    "Reads a Shopify order.",
)

# ---------- customers ----------

customers_list = _query(
    "customers_list",
    CustomersListRequest,
    queries.CUSTOMERS,
    "customers",
    (
        "List customers. Narrow with a Shopify search string in `query`, e.g. "
        "'email:ada@example.com' or 'orders_count:>5'."
    ),
    "Lists Shopify customers.",
    paginates=True,
)

customer_get = _query(
    "customer_get",
    CustomerGetRequest,
    queries.CUSTOMER,
    "customer",
    (
        "Get one customer, with lifetime spend and default address. Takes a "
        "global ID (`gid://shopify/Customer/...`)."
    ),
    "Reads a Shopify customer.",
)

customer_create = _mutation(
    "customer_create",
    CustomerCreateRequest,
    queries.CUSTOMER_CREATE,
    "customerCreate",
    (
        "Create a customer. Shopify needs at least an email address or a phone "
        "number; a customer with neither is rejected."
    ),
    "Creates a Shopify customer.",
)


# ---------- fulfilment ----------

customer_update = _mutation(
    "customer_update",
    CustomerUpdateRequest,
    queries.CUSTOMER_UPDATE,
    "customerUpdate",
    "Update a customer. Give the customer's `id` inside `input` along with the fields to change.",
    "Updates a Shopify customer.",
)

order_fulfillment_orders = _query(
    "order_fulfillment_orders",
    OrderFulfillmentOrdersRequest,
    queries.ORDER_FULFILLMENT_ORDERS,
    "order",
    (
        "List an order's fulfillment orders, which is the first half of fulfilling "
        "it. Shopify creates these itself, and `fulfillment_create` names them. The "
        "location is at `assignedLocation.location.id`."
    ),
    "Reads a Shopify order's fulfillment orders.",
)

fulfillment_create = _mutation(
    "fulfillment_create",
    FulfillmentCreateRequest,
    queries.FULFILLMENT_CREATE,
    "fulfillmentCreate",
    (
        "Fulfil one or more fulfillment orders, marking the goods as shipped. Get "
        "the ids from `order_fulfillment_orders` first. Omit the line items to "
        "fulfil a fulfillment order whole. Every one named must belong to the same "
        "order and the same location, so an order shipping from two places needs "
        "two calls."
    ),
    "Fulfils a Shopify order and can email the customer.",
)

# ---------- inventory ----------

inventory_adjust_quantities = _mutation(
    "inventory_adjust_quantities",
    InventoryAdjustRequest,
    queries.INVENTORY_ADJUST_QUANTITIES,
    "inventoryAdjustQuantities",
    (
        "Move stock by a relative amount: `delta` of 5 adds five, -5 removes five. "
        "This is not a way to set an absolute count. Every change must also carry "
        "`change_from_quantity`, the count you expect to be overwriting — read it "
        "with `variant_inventory_level` immediately before — so two adjustments "
        "racing each other cannot both win. `committed` is never writable, and "
        "`on_hand` cannot be named here although adjusting `available` moves it by "
        "the same delta. The result reports the deltas applied and leaves "
        "`quantity_after_change` null, so read the level back for the new count. "
        "Since 2026-04 adjusting an item that is not stocked at the location "
        "succeeds and creates an inactive level, so a success does not prove the "
        "stock is sellable."
    ),
    "Changes Shopify stock levels.",
)

variant_inventory_level = _query(
    "variant_inventory_level",
    VariantInventoryLevelRequest,
    queries.VARIANT_INVENTORY_LEVEL,
    "productVariant",
    (
        "Read a variant's stock at one location. Returns null where the variant is "
        "not stocked there, which is not an error."
    ),
    "Reads Shopify stock for a variant.",
)

locations_list = _query(
    "locations_list",
    LocationsRequest,
    queries.LOCATIONS,
    "locations",
    "List the store's locations. Inactive ones are excluded unless asked for.",
    "Lists Shopify locations.",
    paginates=True,
)

# ---------- order state ----------

order_close = _mutation(
    "order_close",
    OrderCloseRequest,
    queries.ORDER_CLOSE,
    "orderClose",
    "Close an order, marking it finished. Closing does not cancel or refund anything.",
    "Closes a Shopify order.",
)

order_open = _mutation(
    "order_open",
    OrderOpenRequest,
    queries.ORDER_OPEN,
    "orderOpen",
    "Reopen a closed order.",
    "Reopens a Shopify order.",
)

order_cancel = _mutation(
    "order_cancel",
    OrderCancelRequest,
    queries.ORDER_CANCEL,
    "orderCancel",
    (
        "Cancel an order. `restock` has to be stated: true returns the items to "
        "inventory, false leaves stock as it is. Shopify does this in the "
        "background and answers with a job, so no errors means accepted rather "
        "than finished. Cancelling cannot be undone."
    ),
    "Cancels a Shopify order. This cannot be undone.",
)

# ---------- draft orders ----------

draft_order_create = _mutation(
    "draft_order_create",
    DraftOrderCreateRequest,
    queries.DRAFT_ORDER_CREATE,
    "draftOrderCreate",
    (
        "Create a draft order, the way to build an order by hand before it is "
        "placed. A draft holds no inventory until it is completed."
    ),
    "Creates a Shopify draft order.",
)

draft_order_complete = _mutation(
    "draft_order_complete",
    DraftOrderCompleteRequest,
    queries.DRAFT_ORDER_COMPLETE,
    "draftOrderComplete",
    ("Turn a draft order into a real one. This reserves inventory, so check stock first."),
    "Completes a Shopify draft order into a real order.",
)

# ---------- variants ----------

product_variants_bulk_create = _mutation(
    "product_variants_bulk_create",
    ProductVariantsBulkCreateRequest,
    queries.PRODUCT_VARIANTS_BULK_CREATE,
    "productVariantsBulkCreate",
    (
        "Add variants to a product. The SKU goes inside `inventory_item`, not on "
        "the variant. When the product still carries its default placeholder "
        "variant, pass the strategy that removes it."
    ),
    "Adds variants to a Shopify product.",
)


TOOLS: list[Tool] = [
    shop_get,
    products_list,
    product_get,
    product_create,
    product_update,
    orders_list,
    order_get,
    customers_list,
    customer_get,
    customer_create,
    customer_update,
    order_fulfillment_orders,
    fulfillment_create,
    inventory_adjust_quantities,
    variant_inventory_level,
    locations_list,
    order_close,
    order_open,
    order_cancel,
    draft_order_create,
    draft_order_complete,
    product_variants_bulk_create,
]

# What a consent for the whole pack asks for: the scopes the app is installed with.
SCOPES = scopes_for(TOOLS)

__all__ = [
    "TOOLS",
    "SCOPES",
    "READ_PRODUCTS",
    "READ_ORDERS",
    "READ_CUSTOMERS",
    "READ_INVENTORY",
    "READ_LOCATIONS",
    "READ_FULFILLMENT_ORDERS",
    "configure",
    "base_url",
    "API_VERSION",
    "GRAPHQL_PATH",
    "QUOTA_DOC_URL",
    "SPEC_URL",
    "SHOPIFY_PAGINATION",
    "SHOPIFY_ENVELOPE",
    "SHOPIFY_REFUSAL",
    "queries",
    "shop_get",
    "products_list",
    "product_get",
    "product_create",
    "product_update",
    "orders_list",
    "order_get",
    "customers_list",
    "customer_get",
    "customer_create",
]
