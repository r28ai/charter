# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Reading a checkout back, and managing the catalog it sells from.

Three things here are asymmetric in ways that look like mistakes and are not.

**A price is almost immutable.** Update accepts eight fields and none of them is an
amount: no `unit_amount`, no `currency`, no `recurring`, not even `product`.
Changing what something costs means creating a new price and deactivating the old
one, which is deliberate on Stripe's part, since a price is referenced by every
subscription already using it.

**A completed checkout is not a paid one.** `status="complete"` means the session
finished; `payment_status` says whether money moved, and only `status` is a list
filter. Deciding to fulfil an order needs both.

**Products and prices disagree about their own path parameter.** Stripe spells one
`/v1/products/{id}` and the other `/v1/prices/{price}`. Both are copied from the
schema rather than guessed into consistency.

API Reference: https://docs.stripe.com/api/checkout/sessions
"""

from __future__ import annotations

from typing import Annotated, Dict, List, Literal, Optional

from pydantic import Field, model_validator

from charter.packs.stripe.types.common import StripeListRequest
from charter.packs.stripe.types.invoices import _InvoiceTaxBehavior
from charter.packs.stripe.types.payments import CreatedFilter
from charter.packs.stripe.types.subscriptions import RecurringInterval
from charter.types import Body, Gloss, Path, Query
from charter.types.model import PackModel

__all__ = [
    "CheckoutSessionStatus",
    "RecurringPrice",
    "CheckoutSessionsRetrieveRequest",
    "CheckoutSessionsListRequest",
    "CheckoutSessionsLineItemsRequest",
    "ProductsCreateRequest",
    "ProductsUpdateRequest",
    "PricesCreateRequest",
    "PricesUpdateRequest",
]

CheckoutSessionStatus = Literal["open", "complete", "expired"]

PriceUsageType = Literal["licensed", "metered"]


class _SessionId(PackModel):
    session: Annotated[
        str,
        Field(..., description="The ID of the checkout session."),
        Path(),
    ]


class CheckoutSessionsRetrieveRequest(_SessionId):
    """Input schema for Stripe `GET /v1/checkout/sessions/{session}`.

    Read `payment_status` alongside `status` before fulfilling: a complete session
    has finished, which is not the same as having been paid.

    API Reference: https://docs.stripe.com/api/checkout/sessions/retrieve
    """


class CheckoutSessionsListRequest(StripeListRequest):
    """Input schema for Stripe `GET /v1/checkout/sessions`.

    `payment_status` is not a filter, so finding the sessions that actually paid
    means reading it off the results.

    API Reference: https://docs.stripe.com/api/checkout/sessions/list
    """

    customer: Annotated[
        Optional[str],
        Field(None, description="Only return the Checkout Sessions for the Customer specified."),
        Query(),
    ]
    subscription: Annotated[
        Optional[str],
        Field(None, description="Only return the Checkout Session for the subscription specified."),
        Query(),
    ]
    payment_intent: Annotated[
        Optional[str],
        Field(
            None, description="Only return the Checkout Session for the PaymentIntent specified."
        ),
        Query(),
    ]
    payment_link: Annotated[
        Optional[str],
        Field(
            None, description="Only return the Checkout Sessions for the Payment Link specified."
        ),
        Query(),
    ]
    status: Annotated[
        Optional[CheckoutSessionStatus],
        Field(
            None,
            description="Only return the Checkout Sessions matching the given status.",
        ),
        Query(),
        Gloss("'complete' means finished, not necessarily paid."),
    ]
    created: Annotated[
        Optional[CreatedFilter],
        Field(
            None,
            description=(
                "Only return Checkout Sessions that were created during the given date interval."
            ),
        ),
        Query(),
    ]


class CheckoutSessionsLineItemsRequest(_SessionId, StripeListRequest):
    """Input schema for Stripe `GET /v1/checkout/sessions/{session}/line_items`.

    API Reference: https://docs.stripe.com/api/checkout/sessions/line_items
    """


class RecurringPrice(PackModel):
    """What makes a price a subscription price rather than a one-off."""

    interval: RecurringInterval = Field(
        ..., description="How often it bills: day, week, month or year."
    )
    interval_count: Optional[int] = Field(
        None,
        ge=1,
        description=(
            "Intervals between billings. At most three years, thirty-six months or "
            "a hundred and fifty-six weeks."
        ),
    )
    usage_type: Optional[PriceUsageType] = Field(
        None,
        description=(
            "'licensed' bills a fixed quantity, 'metered' bills what was reported. "
            "Absent, licensed."
        ),
    )


class _ProductFields(PackModel):
    description: Annotated[
        Optional[str],
        Field(None, description="Customer-facing description of the product."),
        Body(),
    ]
    active: Annotated[
        Optional[bool],
        Field(None, description="Whether the product can be bought. Absent, it can."),
        Body(),
    ]
    images: Annotated[
        Optional[List[str]],
        Field(None, max_length=8, description="Up to eight image URLs."),
        Body(),
    ]
    url: Annotated[
        Optional[str], Field(None, description="A public webpage for the product."), Body()
    ]
    metadata: Annotated[
        Optional[Dict[str, str]],
        Field(None, description="Set of key-value pairs attached to the product."),
        Body(),
    ]


class ProductsCreateRequest(_ProductFields):
    """Input schema for Stripe `POST /v1/products`.

    API Reference: https://docs.stripe.com/api/products/create
    """

    name: Annotated[
        str,
        Field(..., description="The product's name, meant to be displayable to the customer."),
        Body(),
    ]


class ProductsUpdateRequest(_ProductFields):
    """Input schema for Stripe `POST /v1/products/{id}`.

    A price cannot be created here. `default_price` names one that already exists.

    API Reference: https://docs.stripe.com/api/products/update
    """

    id: Annotated[str, Field(..., description="The ID of the product to update."), Path()]
    name: Annotated[Optional[str], Field(None, description="The product's name."), Body()]
    default_price: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the [Price](https://docs.stripe.com/api/prices) object that "
                "is the default price for this product."
            ),
        ),
        Body(),
    ]


class PricesCreateRequest(PackModel):
    """Input schema for Stripe `POST /v1/prices`.

    Omit `recurring` for a one-off price. Setting it makes the price subscribable.

    API Reference: https://docs.stripe.com/api/prices/create
    """

    currency: Annotated[
        str,
        Field(
            ...,
            description=(
                "Three-letter [ISO currency "
                "code](https://www.iso.org/iso-4217-currency-codes.html), in lowercase."
                " Must be a [supported currency](https://stripe.com/docs/currencies)."
            ),
        ),
        Body(),
    ]
    product: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the [Product](https://docs.stripe.com/api/products) that "
                "this [Price](https://docs.stripe.com/api/prices) will belong to."
            ),
        ),
        Body(),
    ]
    unit_amount: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "A positive integer in cents (or local equivalent) (or 0 for a free "
                "price) representing how much to charge."
            ),
        ),
        Body(),
        Gloss(
            "Cents, not dollars: $15.00 is 1500, and 15 prices this at fifteen "
            "cents. Multiply a decimal amount by 100."
        ),
    ]
    unit_amount_decimal: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Same as `unit_amount`, but accepts a decimal value in the smallest "
                "currency unit with at most 12 decimal places."
            ),
        ),
        Gloss(
            'Cents, not dollars: $15.00 is "1500". The decimal places are '
            'fractions of a cent, so "1500.5" is fifteen dollars and half a cent.'
        ),
        Body(),
    ]
    recurring: Annotated[
        Optional[RecurringPrice],
        Field(
            None,
            description=(
                "The recurring components of a price such as `interval` and "
                "`usage_type`. Billing interval."
            ),
        ),
        Body(),
        Gloss("Absent, this is a one-off price."),
    ]
    nickname: Annotated[
        Optional[str],
        Field(None, description="A brief description of the price, hidden from customers."),
        Body(),
    ]
    active: Annotated[
        Optional[bool],
        Field(
            None, description="Whether the price can be used for new purchases. Defaults to `true`."
        ),
        Body(),
    ]
    tax_behavior: Annotated[
        Optional[_InvoiceTaxBehavior],
        Field(
            None,
            description=(
                "Only required if a [default tax "
                "behavior](https://docs.stripe.com/tax/products-prices-tax-categories-"
                "tax-behavior#setting-a-default-tax-behavior-(recommended)) was not "
                "provided in the Stripe Tax settings."
            ),
        ),
        Body(),
        Gloss("Whether the amount includes tax."),
    ]
    metadata: Annotated[
        Optional[Dict[str, str]],
        Field(
            None,
            description=(
                "Set of [key-value pairs](https://docs.stripe.com/api/metadata) that "
                "you can attach to an object. This can be useful for storing additional"
                " information about the object in a structured format."
            ),
        ),
        Body(),
    ]

    @model_validator(mode="after")
    def _one_amount(self) -> PricesCreateRequest:
        """Stripe states the exclusion on the field itself."""
        if self.unit_amount is not None and self.unit_amount_decimal is not None:
            raise ValueError(
                "Set `unit_amount` or `unit_amount_decimal`, not both — Stripe "
                "accepts only one of them."
            )
        return self


class PricesUpdateRequest(PackModel):
    """Input schema for Stripe `POST /v1/prices/{price}`.

    Everything about what a price costs is fixed once it exists: no amount, no
    currency, no interval, not even the product. To change a price, create a new
    one and set `active` false on this.

    API Reference: https://docs.stripe.com/api/prices/update
    """

    price: Annotated[str, Field(..., description="The ID of the price to update."), Path()]
    active: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether the price can be used for new purchases. Defaults to `true`.",
        ),
        Body(),
        Gloss("Setting this false is how a price is retired."),
    ]
    nickname: Annotated[
        Optional[str],
        Field(None, description="A brief description of the price, hidden from customers."),
        Body(),
    ]
    lookup_key: Annotated[
        Optional[str],
        Field(
            None,
            max_length=200,
            description=(
                "A lookup key used to retrieve prices dynamically from a static string."
                " This may be up to 200 characters."
            ),
        ),
        Body(),
    ]
    tax_behavior: Annotated[
        Optional[_InvoiceTaxBehavior],
        Field(
            None,
            description=(
                "Only required if a [default tax "
                "behavior](https://docs.stripe.com/tax/products-prices-tax-categories-"
                "tax-behavior#setting-a-default-tax-behavior-(recommended)) was not "
                "provided in the Stripe Tax settings."
            ),
        ),
        Body(),
        Gloss("Whether the amount includes tax. Settable only while it is still 'unspecified'."),
    ]
    metadata: Annotated[
        Optional[Dict[str, str]],
        Field(
            None,
            description=(
                "Set of [key-value pairs](https://docs.stripe.com/api/metadata) that "
                "you can attach to an object. This can be useful for storing additional"
                " information about the object in a structured format."
            ),
        ),
        Body(),
    ]
