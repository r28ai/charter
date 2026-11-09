# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Stripe — sixty-six tools over the Stripe API.

    from charter.packs import stripe

    stripe.configure(api_key="sk_test_...")
    await stripe.customers_create.ainvoke(email="ada@example.com", name="Ada Lovelace")

``configure()`` is optional if ``$STRIPE_API_KEY`` is set. Prefer a
`restricted key <https://docs.stripe.com/keys/restricted-api-keys>`_ scoped to
what the agent actually needs.

For an application whose users each connect their own Stripe account, pass
``configure(credential_provider=...)`` instead — a
:class:`~charter.auth.SubjectProvider` returning each user's pasted restricted
key, or an :class:`~charter.auth.OAuth2Client` over the grant a Stripe App
install returned. Either is sent as ``Authorization: Bearer``.

Stripe is the pack that exercises the wire contract hardest:

**Form-encoded, not JSON.** Stripe speaks
``application/x-www-form-urlencoded`` with bracket notation, in both directions.
``body_format="form"`` and ``array_format="bracket"`` say so once, and a nested
schema serialises the way Stripe expects —
``line_items[0][price]=price_x&line_items[0][quantity]=2``.

**Its cursor is derived, not returned.** Where Slack and Google hand back an
opaque token, Stripe's ``starting_after`` takes the *last object's id*. The
pagination declaration reads ``data[-1].id`` for exactly that.

**Search pages differently from list.** Seven resources answer
``/v1/<resource>/search`` with a query in Stripe's own search language
(``email~'amy' AND metadata['plan']:'pro'``). Its cursor *is* a token Stripe
hands back, ``next_page``, sent as ``page`` — so search gets
:data:`STRIPE_SEARCH_PAGINATION` rather than the list declaration. Search is
also eventually consistent: Stripe indexes a write within about a minute, so
the list tools stay the right way to read back something just written.

**No envelope.** Unlike Slack, Stripe uses real HTTP status codes and puts the
detail in ``error.message``, which the runtime already understands. Nothing to
declare — worth saying out loud, because the right amount of configuration for a
well-behaved API is none.

**The API version is pinned.** Stripe otherwise serves each account its own
default version, set in a dashboard this library cannot see — so the same code
answers differently for two callers, and a schema written against one of them is
right by luck. :data:`API_VERSION` goes out as ``Stripe-Version`` on every
request, which makes this pack's behaviour a property of this file. The
alternative is not "the latest version"; it is "whichever version the account
was created under", and Stripe moves fields between major releases:
``current_period_start`` and ``current_period_end`` left the Subscription object
for its items, and the handler that reads them had to move with it.

**Idempotency and Connect go through the per-call header channel.** Both are
values the host application decides, never the model, so they are passed at the
call site rather than declared on the tool::

    key = f"refund-{order_id}"        # yours, and stable across your retries
    await stripe.refunds_create.ainvoke(
        {"charge": charge_id}, headers={"Idempotency-Key": key}
    )

    await stripe.balance_retrieve.ainvoke(
        headers={"Stripe-Account": "acct_1032D82eZvKYlo2C"}
    )

Charter never mints the idempotency key. A key generated per call would defeat the
purpose — the point is that your retry sends the same one — and Charter does not own
retries, so it does not own the key.

Known limit, named rather than hidden:

* **Coverage is the documented core, not the whole API.** Stripe's parameter
  surface is enormous — ``checkout.sessions.create`` alone has ~50 parameters with
  deep nesting. These schemas model the commonly-used subset, exactly, rather than
  claiming completeness badly.
"""

from __future__ import annotations

from typing import Optional

from charter.auth import AnyOf, CredentialProvider, Kind, ScopeRefusal, scopes_for
from charter.factories import oauth_tool_factory
from charter.packs._config import DeferredCredentialProvider, configure_key_or_provider
from charter.packs.stripe._apps import StripeAppUninstall
from charter.packs.stripe.response_handlers import (
    trim_accounts,
    trim_application_fees,
    trim_balance,
    trim_balance_transactions,
    trim_charges,
    trim_checkout_sessions,
    trim_customers,
    trim_disputes,
    trim_invoice_items,
    trim_invoices,
    trim_line_items,
    trim_payment_intents,
    trim_payment_methods,
    trim_payouts,
    trim_prices,
    trim_products,
    trim_refunds,
    trim_subscriptions,
    trim_transfers,
)
from charter.packs.stripe.types import (
    AccountsListRequest,
    AccountsRetrieveRequest,
    ApplicationFeesListRequest,
    BalanceRetrieveRequest,
    BalanceTransactionsListRequest,
    ChargesListRequest,
    ChargesRetrieveRequest,
    ChargesSearchRequest,
    CheckoutSessionsCreateRequest,
    CheckoutSessionsLineItemsRequest,
    CheckoutSessionsListRequest,
    CheckoutSessionsRetrieveRequest,
    CustomerPaymentMethodRetrieveRequest,
    CustomerPaymentMethodsListRequest,
    CustomersCreateRequest,
    CustomersListRequest,
    CustomersRetrieveRequest,
    CustomersSearchRequest,
    CustomersUpdateRequest,
    DisputesCloseRequest,
    DisputesListRequest,
    DisputesRetrieveRequest,
    DisputesUpdateRequest,
    InvoiceItemsCreateRequest,
    InvoiceItemsDeleteRequest,
    InvoiceItemsListRequest,
    InvoiceItemsUpdateRequest,
    InvoicesCreateRequest,
    InvoicesFinalizeRequest,
    InvoicesListRequest,
    InvoicesMarkUncollectibleRequest,
    InvoicesRetrieveRequest,
    InvoicesSearchRequest,
    InvoicesSendRequest,
    InvoicesUpdateRequest,
    InvoicesVoidRequest,
    PaymentIntentsCancelRequest,
    PaymentIntentsCaptureRequest,
    PaymentIntentsCreateRequest,
    PaymentIntentsListRequest,
    PaymentIntentsRetrieveRequest,
    PaymentIntentsSearchRequest,
    PaymentMethodsAttachRequest,
    PaymentMethodsDetachRequest,
    PaymentMethodsListRequest,
    PaymentMethodsRetrieveRequest,
    PayoutsListRequest,
    PayoutsRetrieveRequest,
    PricesCreateRequest,
    PricesListRequest,
    PricesSearchRequest,
    PricesUpdateRequest,
    ProductsCreateRequest,
    ProductsListRequest,
    ProductsSearchRequest,
    ProductsUpdateRequest,
    RefundsCreateRequest,
    RefundsListRequest,
    RefundsRetrieveRequest,
    SubscriptionsCancelRequest,
    SubscriptionsCreateRequest,
    SubscriptionsListRequest,
    SubscriptionsSearchRequest,
    SubscriptionsUpdateRequest,
    TransfersListRequest,
    TransfersRetrieveRequest,
)
from charter.tool import Tool
from charter.types.pagination import Pagination

BASE_URL = "https://api.stripe.com/"
QUOTA_DOC_URL = "https://docs.stripe.com/rate-limits"

# The Stripe release these schemas and handlers were written against. Stripe
# names major releases and dates every one; an unpinned request uses the
# account's own default instead, which is a property of the account rather than
# of this code. https://docs.stripe.com/api/versioning
API_VERSION = "2026-08-26.dahlia"

# Stripe commits its spec once per release; this is the commit for API_VERSION.
# The files on master describe the newest release, which is not this one.
SPEC_URL = "https://raw.githubusercontent.com/stripe/openapi/9ac29c7795ab21c7711b4bc25bb2dd739552a5fa/latest/openapi.spec3.json"

# Sent verbatim on every request, alongside the key the caller configures.
STRIPE_HEADERS = {"Stripe-Version": API_VERSION}

# Stripe's cursor is the id of the last object in the page, not a token it hands
# back. https://docs.stripe.com/api/pagination
STRIPE_PAGINATION = Pagination(
    cursor_field="data[-1].id",
    cursor_param="starting_after",
    more_field="has_more",
)

# Search hands back its cursor, where list derives one from the last id. Both
# stop on `has_more`. https://docs.stripe.com/api/pagination/search
STRIPE_SEARCH_PAGINATION = Pagination(
    cursor_field="next_page",
    cursor_param="page",
    more_field="has_more",
)

_credentials = DeferredCredentialProvider("stripe", env_var="STRIPE_API_KEY")


def configure(
    api_key: Optional[str] = None,
    *,
    credential_provider: Optional[CredentialProvider] = None,
) -> None:
    """Supply a Stripe secret or restricted key, or a provider of one per call.

    ``api_key`` is one account for the whole process. ``credential_provider`` is
    read on every call, so a :class:`~charter.auth.SubjectProvider` serves each
    of your users their own.
    """
    configure_key_or_provider(_credentials, api_key, credential_provider)


# Stripe issues two kinds of key. A secret key can do anything in the account,
# so a tool needs nothing from it. A restricted key can do only what was ticked
# when it was made, resource by resource, Read or Write; "write permissions
# imply read permissions". Each tool's permission is the one Stripe's reference
# names for its endpoint, spelled as that page spells it, which is the name its
# refusal quotes without the `rak_` prefix.
# https://docs.stripe.com/keys/permissions-reference (read 2026-10-24)
SECRET_KEY = Kind(
    "secret_key",
    provider="stripe",
    default=True,
    granted="configured",
    description="A secret key (sk_), which can do anything in the account.",
)
RESTRICTED_KEY = Kind(
    "restricted_key",
    provider="stripe",
    granted="configured",
    description="A restricted key (rk_), which can do only what was ticked when it was made.",
)


def _read(resource: str) -> AnyOf:
    return AnyOf(f"{resource}_read", f"{resource}_write")


# Seven endpoints are missing from Stripe's table: creating and cancelling a
# payment intent and reading one, updating a customer, creating a refund, and
# reading transfers. Each is given its resource's permission, as every
# neighbouring endpoint of that resource is. Stripe's own refusals confirmed six
# on 2026-10-24 (scripts/live_stripe_permissions_check.py, a key with no
# permission the pack uses). The refund cannot be asked that way: Stripe looks
# the charge up first, and a key that cannot read charges is told it does not
# exist.
_PERMISSIONS: dict[str, list] = {
    **dict.fromkeys(
        ["customers_list", "customers_retrieve", "customers_search"], [_read("customer")]
    ),
    **dict.fromkeys(["customers_create", "customers_update"], ["customer_write"]),
    **dict.fromkeys(
        ["payment_intents_list", "payment_intents_retrieve", "payment_intents_search"],
        [_read("payment_intent")],
    ),
    **dict.fromkeys(
        ["payment_intents_create", "payment_intents_capture", "payment_intents_cancel"],
        ["payment_intent_write"],
    ),
    # Refunds are the charge's resource.
    **dict.fromkeys(
        ["charges_list", "charges_retrieve", "charges_search", "refunds_list", "refunds_retrieve"],
        [_read("charge")],
    ),
    "refunds_create": ["charge_write"],
    **dict.fromkeys(["products_list", "products_search"], [_read("product")]),
    **dict.fromkeys(["products_create", "products_update"], ["product_write"]),
    # Prices are still `plan` to a restricted key.
    **dict.fromkeys(["prices_list", "prices_search"], [_read("plan")]),
    **dict.fromkeys(["prices_create", "prices_update"], ["plan_write"]),
    **dict.fromkeys(["subscriptions_list", "subscriptions_search"], [_read("subscription")]),
    **dict.fromkeys(
        ["subscriptions_create", "subscriptions_update", "subscriptions_cancel"],
        ["subscription_write"],
    ),
    # Invoice items are the invoice's resource.
    **dict.fromkeys(
        ["invoices_list", "invoices_retrieve", "invoices_search", "invoice_items_list"],
        [_read("invoice")],
    ),
    **dict.fromkeys(
        [
            "invoices_create",
            "invoices_update",
            "invoices_finalize",
            "invoices_send",
            "invoices_void",
            "invoices_mark_uncollectible",
            "invoice_items_create",
            "invoice_items_update",
            "invoice_items_delete",
        ],
        ["invoice_write"],
    ),
    **dict.fromkeys(
        ["checkout_sessions_retrieve", "checkout_sessions_list", "checkout_sessions_line_items"],
        [_read("checkout_session")],
    ),
    "checkout_sessions_create": ["checkout_session_write"],
    **dict.fromkeys(
        [
            "payment_methods_list",
            "payment_methods_retrieve",
            "customer_payment_methods_list",
            "customer_payment_method_retrieve",
        ],
        [_read("payment_method")],
    ),
    **dict.fromkeys(["payment_methods_attach", "payment_methods_detach"], ["payment_method_write"]),
    **dict.fromkeys(["disputes_list", "disputes_retrieve"], [_read("dispute")]),
    **dict.fromkeys(["disputes_update", "disputes_close"], ["dispute_write"]),
    # Marked "(Direct)" by Stripe: these authorize a call on your own account,
    # not one made on a connected account's behalf.
    **dict.fromkeys(["accounts_list", "accounts_retrieve"], [_read("connected_account")]),
    **dict.fromkeys(["transfers_list", "transfers_retrieve"], [_read("transfer")]),
    "application_fees_list": [_read("application_fee")],
    **dict.fromkeys(["payouts_list", "payouts_retrieve"], [_read("payout")]),
    **dict.fromkeys(["balance_transactions_list", "balance_retrieve"], [_read("balance")]),
}

# A restricted key without the permission gets 403, and Stripe names the one
# that would do: "Having the 'rak_charge_read' permission would allow this
# request to continue."
STRIPE_REFUSAL = ScopeRefusal(
    status=403,
    signal=r"does not have the required permissions",
    needed=r"Having the 'rak_([^']+)' permission",
    kind=RESTRICTED_KEY,
)


def _with_permissions(factory):
    """The factory, with each tool's restricted-key permission read from the
    table by its name, so a tool missing from it fails at import."""

    def build(*, name: str, **kwargs) -> Tool:
        kinds = {SECRET_KEY: [], RESTRICTED_KEY: _PERMISSIONS[name]}
        return factory(name=name, scopes_override=kinds, **kwargs)

    return build


_stripe = _with_permissions(
    oauth_tool_factory(
        pack="stripe",
        base_url=BASE_URL,
        provider="stripe",
        credential_provider=_credentials,
        # Stripe is snake_case natively, and form-encoded in both directions.
        body_case="snake",
        query_case="snake",
        body_format="form",
        array_format="bracket",
        # Pagination is a property of a list endpoint, not of the API: declaring it
        # on the factory labels every retrieve and write with a cursor parameter
        # they do not accept. It is declared per tool below.
        quota_doc_url=QUOTA_DOC_URL,
        static_headers=STRIPE_HEADERS,
        scope_refusals=[STRIPE_REFUSAL],
    )
)

# ---------- customers ----------

customers_list = _stripe(
    name="customers_list",
    args_schema=CustomersListRequest,
    method="GET",
    url_template="v1/customers",
    description="List customers, most recently created first. Filter by email to find one.",
    action_label="Lists Stripe customers.",
    response_handler=trim_customers,
    pagination_override=STRIPE_PAGINATION,
)

customers_retrieve = _stripe(
    name="customers_retrieve",
    args_schema=CustomersRetrieveRequest,
    method="GET",
    url_template="v1/customers/{customer}",
    description="Retrieve a single customer by ID.",
    action_label="Looks up a Stripe customer.",
    response_handler=trim_customers,
)

customers_create = _stripe(
    name="customers_create",
    args_schema=CustomersCreateRequest,
    method="POST",
    url_template="v1/customers",
    description="Create a customer.",
    action_label="Creates a Stripe customer.",
    response_handler=trim_customers,
)

customers_update = _stripe(
    name="customers_update",
    args_schema=CustomersUpdateRequest,
    method="POST",
    url_template="v1/customers/{customer}",
    description="Update a customer. Parameters not provided are left unchanged.",
    action_label="Updates a Stripe customer.",
    response_handler=trim_customers,
)

# ---------- payments ----------

payment_intents_list = _stripe(
    name="payment_intents_list",
    args_schema=PaymentIntentsListRequest,
    method="GET",
    url_template="v1/payment_intents",
    description="List PaymentIntents, most recently created first.",
    action_label="Lists Stripe payments.",
    response_handler=trim_payment_intents,
    pagination_override=STRIPE_PAGINATION,
)

payment_intents_retrieve = _stripe(
    name="payment_intents_retrieve",
    args_schema=PaymentIntentsRetrieveRequest,
    method="GET",
    url_template="v1/payment_intents/{payment_intent}",
    description="Retrieve a single PaymentIntent by ID.",
    action_label="Looks up a Stripe payment.",
    response_handler=trim_payment_intents,
)

charges_list = _stripe(
    name="charges_list",
    args_schema=ChargesListRequest,
    method="GET",
    url_template="v1/charges",
    description="List charges, most recently created first.",
    action_label="Lists Stripe charges.",
    response_handler=trim_charges,
    pagination_override=STRIPE_PAGINATION,
)

refunds_create = _stripe(
    name="refunds_create",
    args_schema=RefundsCreateRequest,
    method="POST",
    url_template="v1/refunds",
    description=(
        "Refund a charge. Provide either `charge` or `payment_intent`. Omit `amount` "
        "to refund the full sum."
    ),
    action_label="Issues a Stripe refund.",
    response_handler=trim_refunds,
)

refunds_list = _stripe(
    name="refunds_list",
    args_schema=RefundsListRequest,
    method="GET",
    url_template="v1/refunds",
    description=(
        "List refunds, most recently created first. Filter by charge or payment "
        "intent. Stripe has no status filter here, so check `status` on the results."
    ),
    action_label="Lists Stripe refunds.",
    pagination_override=STRIPE_PAGINATION,
    response_handler=trim_refunds,
)

refunds_retrieve = _stripe(
    name="refunds_retrieve",
    args_schema=RefundsRetrieveRequest,
    method="GET",
    url_template="v1/refunds/{refund}",
    description="Retrieve a single refund by ID, including its current status.",
    action_label="Looks up a Stripe refund.",
    response_handler=trim_refunds,
)

# ---------- catalog and billing ----------

products_list = _stripe(
    name="products_list",
    args_schema=ProductsListRequest,
    method="GET",
    url_template="v1/products",
    description="List products in the catalog.",
    action_label="Lists Stripe products.",
    pagination_override=STRIPE_PAGINATION,
    response_handler=trim_products,
)

prices_list = _stripe(
    name="prices_list",
    args_schema=PricesListRequest,
    method="GET",
    url_template="v1/prices",
    description="List prices. Filter by product to find what a product costs.",
    action_label="Lists Stripe prices.",
    response_handler=trim_prices,
    pagination_override=STRIPE_PAGINATION,
)

subscriptions_list = _stripe(
    name="subscriptions_list",
    args_schema=SubscriptionsListRequest,
    method="GET",
    url_template="v1/subscriptions",
    description="List subscriptions. Filter by customer or status.",
    action_label="Lists Stripe subscriptions.",
    response_handler=trim_subscriptions,
    pagination_override=STRIPE_PAGINATION,
)

subscriptions_create = _stripe(
    name="subscriptions_create",
    args_schema=SubscriptionsCreateRequest,
    method="POST",
    url_template="v1/subscriptions",
    description=(
        "Subscribe a customer to one or more prices. `items` is required. If the "
        "first payment fails the subscription is still created, with status "
        "'incomplete'."
    ),
    action_label="Creates a Stripe subscription.",
    response_handler=trim_subscriptions,
)

subscriptions_update = _stripe(
    name="subscriptions_update",
    args_schema=SubscriptionsUpdateRequest,
    method="POST",
    url_template="v1/subscriptions/{subscription}",
    description=(
        "Update a subscription. Parameters not provided are left unchanged. To "
        "change an item send its `id`; omitting the `id` adds a new item instead."
    ),
    action_label="Updates a Stripe subscription.",
    response_handler=trim_subscriptions,
)

subscriptions_cancel = _stripe(
    name="subscriptions_cancel",
    args_schema=SubscriptionsCancelRequest,
    method="DELETE",
    url_template="v1/subscriptions/{subscription}",
    description=(
        "Cancel a subscription immediately. To stop it at the end of the period "
        "instead, update it with `cancel_at_period_end` rather than cancelling here."
    ),
    action_label="Cancels a Stripe subscription.",
    response_handler=trim_subscriptions,
)

# ---------- invoices ----------

invoices_list = _stripe(
    name="invoices_list",
    args_schema=InvoicesListRequest,
    method="GET",
    url_template="v1/invoices",
    description="List invoices, most recently created first. Filter by customer, subscription, status or collection method.",
    action_label="Lists Stripe invoices.",
    response_handler=trim_invoices,
    pagination_override=STRIPE_PAGINATION,
)

invoices_retrieve = _stripe(
    name="invoices_retrieve",
    args_schema=InvoicesRetrieveRequest,
    method="GET",
    url_template="v1/invoices/{invoice}",
    description="Retrieve a single invoice by ID.",
    action_label="Looks up a Stripe invoice.",
    response_handler=trim_invoices,
)

invoices_create = _stripe(
    name="invoices_create",
    args_schema=InvoicesCreateRequest,
    method="POST",
    url_template="v1/invoices",
    description=(
        "Create a draft invoice for a customer. It bills nothing until finalised, so "
        "this is the safe half of invoicing."
    ),
    action_label="Creates a draft Stripe invoice.",
    response_handler=trim_invoices,
)

invoices_update = _stripe(
    name="invoices_update",
    args_schema=InvoicesUpdateRequest,
    method="POST",
    url_template="v1/invoices/{invoice}",
    description=(
        "Update an invoice. Parameters not provided are left unchanged. Monetary "
        "values and the collection method stop being editable once it is finalised."
    ),
    action_label="Updates a Stripe invoice.",
    response_handler=trim_invoices,
)

invoices_finalize = _stripe(
    name="invoices_finalize",
    args_schema=InvoicesFinalizeRequest,
    method="POST",
    url_template="v1/invoices/{invoice}/finalize",
    description=(
        "Finalise a draft invoice, making it open and payable. The amounts stop being "
        "editable at this point."
    ),
    action_label="Finalises a Stripe invoice.",
    response_handler=trim_invoices,
)

invoices_send = _stripe(
    name="invoices_send",
    args_schema=InvoicesSendRequest,
    method="POST",
    url_template="v1/invoices/{invoice}/send",
    description=(
        "Email an invoice to the customer outside the normal schedule. Test mode "
        "sends nothing but still emits the event."
    ),
    action_label="Emails a Stripe invoice to the customer.",
    response_handler=trim_invoices,
)

invoices_void = _stripe(
    name="invoices_void",
    args_schema=InvoicesVoidRequest,
    method="POST",
    url_template="v1/invoices/{invoice}/void",
    description=(
        "Void a finalised invoice. This cannot be undone: correcting it afterwards "
        "means issuing another invoice or a credit note."
    ),
    action_label="Voids a Stripe invoice. This cannot be undone.",
    response_handler=trim_invoices,
)

invoices_mark_uncollectible = _stripe(
    name="invoices_mark_uncollectible",
    args_schema=InvoicesMarkUncollectibleRequest,
    method="POST",
    url_template="v1/invoices/{invoice}/mark_uncollectible",
    description=(
        "Record an invoice as bad debt. It refunds nothing and cancels nothing; it "
        "marks the invoice for accounting."
    ),
    action_label="Marks a Stripe invoice uncollectible.",
    response_handler=trim_invoices,
)

# ---------- payment methods ----------

payment_methods_list = _stripe(
    name="payment_methods_list",
    args_schema=PaymentMethodsListRequest,
    method="GET",
    url_template="v1/payment_methods",
    description="List payment methods. Without a type, every type except 'custom' is returned.",
    action_label="Lists Stripe payment methods.",
    response_handler=trim_payment_methods,
    pagination_override=STRIPE_PAGINATION,
)

payment_methods_retrieve = _stripe(
    name="payment_methods_retrieve",
    args_schema=PaymentMethodsRetrieveRequest,
    method="GET",
    url_template="v1/payment_methods/{payment_method}",
    description="Retrieve a payment method by ID.",
    action_label="Looks up a Stripe payment method.",
    response_handler=trim_payment_methods,
)

payment_methods_attach = _stripe(
    name="payment_methods_attach",
    args_schema=PaymentMethodsAttachRequest,
    method="POST",
    url_template="v1/payment_methods/{payment_method}/attach",
    description="Attach a payment method to a customer so it can be charged later.",
    action_label="Attaches a payment method to a Stripe customer.",
    response_handler=trim_payment_methods,
)

payment_methods_detach = _stripe(
    name="payment_methods_detach",
    args_schema=PaymentMethodsDetachRequest,
    method="POST",
    url_template="v1/payment_methods/{payment_method}/detach",
    description=(
        "Detach a payment method from its customer. This is permanent: it can no "
        "longer be charged and cannot be reattached."
    ),
    action_label="Detaches a payment method. This cannot be undone.",
    response_handler=trim_payment_methods,
)

customer_payment_methods_list = _stripe(
    name="customer_payment_methods_list",
    args_schema=CustomerPaymentMethodsListRequest,
    method="GET",
    url_template="v1/customers/{customer}/payment_methods",
    description="List the payment methods attached to one customer.",
    action_label="Lists a Stripe customer's payment methods.",
    response_handler=trim_payment_methods,
    pagination_override=STRIPE_PAGINATION,
)

customer_payment_method_retrieve = _stripe(
    name="customer_payment_method_retrieve",
    args_schema=CustomerPaymentMethodRetrieveRequest,
    method="GET",
    url_template="v1/customers/{customer}/payment_methods/{payment_method}",
    description="Retrieve one payment method belonging to a customer.",
    action_label="Looks up a Stripe customer's payment method.",
    response_handler=trim_payment_methods,
)

# ---------- disputes ----------

disputes_list = _stripe(
    name="disputes_list",
    args_schema=DisputesListRequest,
    method="GET",
    url_template="v1/disputes",
    description=(
        "List disputes, most recently created first. Stripe has no status filter "
        "here, so check `status` on the results."
    ),
    action_label="Lists Stripe disputes.",
    response_handler=trim_disputes,
    pagination_override=STRIPE_PAGINATION,
)

disputes_retrieve = _stripe(
    name="disputes_retrieve",
    args_schema=DisputesRetrieveRequest,
    method="GET",
    url_template="v1/disputes/{dispute}",
    description=(
        "Retrieve a dispute by ID. `evidence_details.due_by` is the deadline; "
        "evidence submitted after it is wasted."
    ),
    action_label="Looks up a Stripe dispute.",
    response_handler=trim_disputes,
)

disputes_update = _stripe(
    name="disputes_update",
    args_schema=DisputesUpdateRequest,
    method="POST",
    url_template="v1/disputes/{dispute}",
    description=(
        "Add evidence to a dispute. Writing any evidence field submits every evidence "
        "field to the bank unless `submit` is false, and submission cannot be undone. "
        "Set `submit` to false to stage it for review first."
    ),
    action_label="Submits dispute evidence to the bank.",
    response_handler=trim_disputes,
)

disputes_close = _stripe(
    name="disputes_close",
    args_schema=DisputesCloseRequest,
    method="POST",
    url_template="v1/disputes/{dispute}/close",
    description=(
        "Concede a dispute. The status becomes 'lost', the customer keeps the money, "
        "and it cannot be reopened. Use this only when giving up deliberately."
    ),
    action_label="Concedes a Stripe dispute and forfeits the money. This cannot be undone.",
    response_handler=trim_disputes,
)

# ---------- connect and money movement ----------

accounts_list = _stripe(
    name="accounts_list",
    args_schema=AccountsListRequest,
    method="GET",
    url_template="v1/accounts",
    description="List the connected accounts on this platform. Empty if you are not a platform.",
    action_label="Lists Stripe connected accounts.",
    response_handler=trim_accounts,
    pagination_override=STRIPE_PAGINATION,
)

accounts_retrieve = _stripe(
    name="accounts_retrieve",
    args_schema=AccountsRetrieveRequest,
    method="GET",
    url_template="v1/accounts/{account}",
    description="Retrieve a connected account by ID.",
    action_label="Looks up a Stripe connected account.",
    response_handler=trim_accounts,
)

transfers_list = _stripe(
    name="transfers_list",
    args_schema=TransfersListRequest,
    method="GET",
    url_template="v1/transfers",
    description="List transfers to connected accounts, most recently created first.",
    action_label="Lists Stripe transfers.",
    response_handler=trim_transfers,
    pagination_override=STRIPE_PAGINATION,
)

transfers_retrieve = _stripe(
    name="transfers_retrieve",
    args_schema=TransfersRetrieveRequest,
    method="GET",
    url_template="v1/transfers/{transfer}",
    description="Retrieve a transfer by ID.",
    action_label="Looks up a Stripe transfer.",
    response_handler=trim_transfers,
)

payouts_list = _stripe(
    name="payouts_list",
    args_schema=PayoutsListRequest,
    method="GET",
    url_template="v1/payouts",
    description="List payouts to your own bank account or card, most recently created first.",
    action_label="Lists Stripe payouts.",
    response_handler=trim_payouts,
    pagination_override=STRIPE_PAGINATION,
)

payouts_retrieve = _stripe(
    name="payouts_retrieve",
    args_schema=PayoutsRetrieveRequest,
    method="GET",
    url_template="v1/payouts/{payout}",
    description="Retrieve a payout by ID.",
    action_label="Looks up a Stripe payout.",
    response_handler=trim_payouts,
)

application_fees_list = _stripe(
    name="application_fees_list",
    args_schema=ApplicationFeesListRequest,
    method="GET",
    url_template="v1/application_fees",
    description="List the platform fees collected from connected accounts.",
    action_label="Lists Stripe application fees.",
    response_handler=trim_application_fees,
    pagination_override=STRIPE_PAGINATION,
)

balance_transactions_list = _stripe(
    name="balance_transactions_list",
    args_schema=BalanceTransactionsListRequest,
    method="GET",
    url_template="v1/balance_transactions",
    description=(
        "List every movement across the Stripe balance: charges, refunds, fees and "
        "payouts. For accounting, `reporting_category` on each result groups them "
        "better than `type` does."
    ),
    action_label="Lists Stripe balance transactions.",
    response_handler=trim_balance_transactions,
    pagination_override=STRIPE_PAGINATION,
)


# ---------- checkout ----------

checkout_sessions_create = _stripe(
    name="checkout_sessions_create",
    args_schema=CheckoutSessionsCreateRequest,
    method="POST",
    url_template="v1/checkout/sessions",
    description=(
        "Create a Checkout Session and get a hosted payment URL. Pass `line_items` "
        "with price IDs and quantities, `mode='payment'` for one-time or "
        "`mode='subscription'` for recurring."
    ),
    action_label="Creates a Stripe checkout link.",
    response_handler=trim_checkout_sessions,
)

# ---------- invoice items ----------

invoice_items_create = _stripe(
    name="invoice_items_create",
    args_schema=InvoiceItemsCreateRequest,
    method="POST",
    url_template="v1/invoiceitems",
    description=(
        "Add a line to an invoice. Name an existing price as `pricing.price`, or give "
        "an `amount` directly. Without `invoice` the line waits for the customer's "
        "next subscription invoice."
    ),
    action_label="Adds a line to a Stripe invoice.",
    response_handler=trim_invoice_items,
)

invoice_items_list = _stripe(
    name="invoice_items_list",
    args_schema=InvoiceItemsListRequest,
    method="GET",
    url_template="v1/invoiceitems",
    description="List invoice lines. `pending` finds lines not yet on any invoice.",
    action_label="Lists Stripe invoice lines.",
    response_handler=trim_invoice_items,
    pagination_override=STRIPE_PAGINATION,
)

invoice_items_update = _stripe(
    name="invoice_items_update",
    args_schema=InvoiceItemsUpdateRequest,
    method="POST",
    url_template="v1/invoiceitems/{invoiceitem}",
    description=(
        "Update an invoice line. A line cannot be moved to another customer or "
        "another invoice; its `frozen_fields` lists what has stopped being editable."
    ),
    action_label="Updates a Stripe invoice line.",
    response_handler=trim_invoice_items,
)

invoice_items_delete = _stripe(
    name="invoice_items_delete",
    args_schema=InvoiceItemsDeleteRequest,
    method="DELETE",
    url_template="v1/invoiceitems/{invoiceitem}",
    description="Remove an invoice line, while it is unattached or its invoice is a draft.",
    action_label="Deletes a Stripe invoice line.",
)

# ---------- reading a checkout back ----------

checkout_sessions_retrieve = _stripe(
    name="checkout_sessions_retrieve",
    args_schema=CheckoutSessionsRetrieveRequest,
    method="GET",
    url_template="v1/checkout/sessions/{session}",
    description=(
        "Retrieve a checkout session. Check `payment_status` as well as `status`: a "
        "complete session has finished, which is not the same as having been paid."
    ),
    action_label="Looks up a Stripe checkout session.",
    response_handler=trim_checkout_sessions,
)

checkout_sessions_list = _stripe(
    name="checkout_sessions_list",
    args_schema=CheckoutSessionsListRequest,
    method="GET",
    url_template="v1/checkout/sessions",
    description=(
        "List checkout sessions. Stripe has no payment_status filter, so find paid "
        "ones by reading the results."
    ),
    action_label="Lists Stripe checkout sessions.",
    response_handler=trim_checkout_sessions,
    pagination_override=STRIPE_PAGINATION,
)

checkout_sessions_line_items = _stripe(
    name="checkout_sessions_line_items",
    args_schema=CheckoutSessionsLineItemsRequest,
    method="GET",
    url_template="v1/checkout/sessions/{session}/line_items",
    description="List what a checkout session sold, with amounts and quantities.",
    action_label="Lists what a Stripe checkout sold.",
    response_handler=trim_line_items,
    pagination_override=STRIPE_PAGINATION,
)

# ---------- catalog writes ----------

products_create = _stripe(
    name="products_create",
    args_schema=ProductsCreateRequest,
    method="POST",
    url_template="v1/products",
    description="Create a product. Prices attach to it separately.",
    action_label="Creates a Stripe product.",
    response_handler=trim_products,
)

products_update = _stripe(
    name="products_update",
    args_schema=ProductsUpdateRequest,
    method="POST",
    url_template="v1/products/{id}",
    description=(
        "Update a product. `default_price` names an existing price; a price cannot be created here."
    ),
    action_label="Updates a Stripe product.",
    response_handler=trim_products,
)

prices_create = _stripe(
    name="prices_create",
    args_schema=PricesCreateRequest,
    method="POST",
    url_template="v1/prices",
    description=(
        "Create a price for a product. Include `recurring` for a subscription price, "
        "omit it for a one-off."
    ),
    action_label="Creates a Stripe price.",
    response_handler=trim_prices,
)

prices_update = _stripe(
    name="prices_update",
    args_schema=PricesUpdateRequest,
    method="POST",
    url_template="v1/prices/{price}",
    description=(
        "Update a price's label, metadata or active flag. What it costs cannot be "
        "changed: to reprice, create a new price and set `active` false on this one."
    ),
    action_label="Updates a Stripe price.",
    response_handler=trim_prices,
)

# ---------- authorising and capturing ----------

payment_intents_create = _stripe(
    name="payment_intents_create",
    args_schema=PaymentIntentsCreateRequest,
    method="POST",
    url_template="v1/payment_intents",
    description=(
        "Start a payment. With `capture_method` set to 'manual' this authorises the "
        "card and holds the funds without taking them, to capture once the order "
        "ships."
    ),
    action_label="Creates a Stripe payment.",
    response_handler=trim_payment_intents,
)

payment_intents_capture = _stripe(
    name="payment_intents_capture",
    args_schema=PaymentIntentsCaptureRequest,
    method="POST",
    url_template="v1/payment_intents/{intent}/capture",
    description=(
        "Take funds previously authorised by a manual-capture payment. Capturing "
        "less than the full amount releases the rest."
    ),
    action_label="Captures an authorised Stripe payment.",
    response_handler=trim_payment_intents,
)

payment_intents_cancel = _stripe(
    name="payment_intents_cancel",
    args_schema=PaymentIntentsCancelRequest,
    method="POST",
    url_template="v1/payment_intents/{intent}/cancel",
    description="Cancel a payment, releasing any authorised funds back to the customer.",
    action_label="Cancels a Stripe payment.",
    response_handler=trim_payment_intents,
)

charges_retrieve = _stripe(
    name="charges_retrieve",
    args_schema=ChargesRetrieveRequest,
    method="GET",
    url_template="v1/charges/{charge}",
    description="Retrieve a single charge by ID.",
    action_label="Looks up a Stripe charge.",
    response_handler=trim_charges,
)


# ---------- search ----------
#
# One tool per searchable resource, rather than one tool with a `resource`
# argument: each resource accepts its own query fields, and a single schema
# would have to describe all seven to the model on every call.

# Stripe: "data is searchable in less than a minute", and up to an hour behind
# during outages. https://docs.stripe.com/search#data-freshness
_SEARCH_LAG = (
    " Results usually lag a write by under a minute, and longer during Stripe "
    "outages, so read back something just written with the list or retrieve tool."
)

customers_search = _stripe(
    name="customers_search",
    args_schema=CustomersSearchRequest,
    method="GET",
    url_template="v1/customers/search",
    description=(
        "Search customers by email, name, phone, metadata or creation date, with "
        "substring matching: email~'amy' finds amy@example.com." + _SEARCH_LAG
    ),
    action_label="Searches Stripe customers.",
    response_handler=trim_customers,
    pagination_override=STRIPE_SEARCH_PAGINATION,
)

charges_search = _stripe(
    name="charges_search",
    args_schema=ChargesSearchRequest,
    method="GET",
    url_template="v1/charges/search",
    description=(
        "Search charges by amount, status, customer, metadata, card last4 or brand, "
        "refund or dispute state." + _SEARCH_LAG
    ),
    action_label="Searches Stripe charges.",
    response_handler=trim_charges,
    pagination_override=STRIPE_SEARCH_PAGINATION,
)

invoices_search = _stripe(
    name="invoices_search",
    args_schema=InvoicesSearchRequest,
    method="GET",
    url_template="v1/invoices/search",
    description=(
        "Search invoices by number, status, customer, subscription, total, metadata "
        "or creation date." + _SEARCH_LAG
    ),
    action_label="Searches Stripe invoices.",
    response_handler=trim_invoices,
    pagination_override=STRIPE_SEARCH_PAGINATION,
)

payment_intents_search = _stripe(
    name="payment_intents_search",
    args_schema=PaymentIntentsSearchRequest,
    method="GET",
    url_template="v1/payment_intents/search",
    description=(
        "Search PaymentIntents by amount, currency, customer, status, metadata or "
        "creation date." + _SEARCH_LAG
    ),
    action_label="Searches Stripe payments.",
    response_handler=trim_payment_intents,
    pagination_override=STRIPE_SEARCH_PAGINATION,
)

prices_search = _stripe(
    name="prices_search",
    args_schema=PricesSearchRequest,
    method="GET",
    url_template="v1/prices/search",
    description=(
        "Search prices by product, lookup_key, type, currency, active flag or "
        "metadata." + _SEARCH_LAG
    ),
    action_label="Searches Stripe prices.",
    response_handler=trim_prices,
    pagination_override=STRIPE_SEARCH_PAGINATION,
)

products_search = _stripe(
    name="products_search",
    args_schema=ProductsSearchRequest,
    method="GET",
    url_template="v1/products/search",
    description=(
        "Search products by name, description, URL, active or shippable flag, or "
        "metadata, with substring matching: name~'shirt'." + _SEARCH_LAG
    ),
    action_label="Searches Stripe products.",
    response_handler=trim_products,
    pagination_override=STRIPE_SEARCH_PAGINATION,
)

subscriptions_search = _stripe(
    name="subscriptions_search",
    args_schema=SubscriptionsSearchRequest,
    method="GET",
    url_template="v1/subscriptions/search",
    description=(
        "Search subscriptions by status, metadata, creation or cancellation date." + _SEARCH_LAG
    ),
    action_label="Searches Stripe subscriptions.",
    response_handler=trim_subscriptions,
    pagination_override=STRIPE_SEARCH_PAGINATION,
)

# ---------- account ----------

balance_retrieve = _stripe(
    name="balance_retrieve",
    args_schema=BalanceRetrieveRequest,
    method="GET",
    url_template="v1/balance",
    description="Retrieve the current account balance.",
    action_label="Checks the Stripe balance.",
    response_handler=trim_balance,
)

TOOLS: list[Tool] = [
    customers_list,
    customers_retrieve,
    customers_create,
    customers_update,
    payment_intents_list,
    payment_intents_retrieve,
    charges_list,
    refunds_create,
    refunds_list,
    refunds_retrieve,
    products_list,
    prices_list,
    subscriptions_list,
    subscriptions_create,
    subscriptions_update,
    subscriptions_cancel,
    invoices_list,
    invoices_retrieve,
    invoices_create,
    invoices_update,
    invoices_finalize,
    invoices_send,
    invoices_void,
    invoices_mark_uncollectible,
    invoice_items_create,
    invoice_items_list,
    invoice_items_update,
    invoice_items_delete,
    checkout_sessions_retrieve,
    checkout_sessions_list,
    checkout_sessions_line_items,
    products_create,
    products_update,
    prices_create,
    prices_update,
    payment_intents_create,
    payment_intents_capture,
    payment_intents_cancel,
    charges_retrieve,
    payment_methods_list,
    payment_methods_retrieve,
    payment_methods_attach,
    payment_methods_detach,
    customer_payment_methods_list,
    customer_payment_method_retrieve,
    disputes_list,
    disputes_retrieve,
    disputes_update,
    disputes_close,
    accounts_list,
    accounts_retrieve,
    transfers_list,
    transfers_retrieve,
    payouts_list,
    payouts_retrieve,
    application_fees_list,
    balance_transactions_list,
    checkout_sessions_create,
    balance_retrieve,
    customers_search,
    charges_search,
    invoices_search,
    payment_intents_search,
    prices_search,
    products_search,
    subscriptions_search,
]

# The narrowest restricted key that runs the whole pack. A secret key needs nothing.
RESTRICTED_KEY_PERMISSIONS = scopes_for(TOOLS, kind=RESTRICTED_KEY)

__all__ = [
    "TOOLS",
    "configure",
    "SECRET_KEY",
    "RESTRICTED_KEY",
    "RESTRICTED_KEY_PERMISSIONS",
    "STRIPE_REFUSAL",
    "StripeAppUninstall",
    "BASE_URL",
    "QUOTA_DOC_URL",
    "SPEC_URL",
    "API_VERSION",
    "STRIPE_HEADERS",
    "STRIPE_PAGINATION",
    "STRIPE_SEARCH_PAGINATION",
    "customers_list",
    "customers_retrieve",
    "customers_create",
    "customers_update",
    "payment_intents_list",
    "payment_intents_retrieve",
    "charges_list",
    "refunds_create",
    "products_list",
    "prices_list",
    "subscriptions_list",
    "checkout_sessions_create",
    "balance_retrieve",
    "customers_search",
    "charges_search",
    "invoices_search",
    "payment_intents_search",
    "prices_search",
    "products_search",
    "subscriptions_search",
]
