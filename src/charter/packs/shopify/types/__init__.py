# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for the Shopify pack.

Every schema here has a single ``variables`` field marked ``Body(envelop=True)``,
for the reason set out in :mod:`charter.packs.linear.types`: a GraphQL request is a
document plus its variables, and only the variables are the model's business.

Two Shopify-specific notes:

**IDs are GIDs.** Shopify identifies everything by a global ID of the form
``gid://shopify/Product/1234567890``, not a bare number. Every ``id`` field here
says so, because a model that passes ``1234567890`` gets an error that does not
explain itself.

**Filtering is a query string, not a filter object.** Where Linear takes a typed
``IssueFilter``, Shopify takes a search string in its own syntax —
``"status:active vendor:Acme"``. It cannot be typed, so it is documented
instead, with the supported qualifiers listed per resource.

API Reference: https://shopify.dev/docs/api/admin-graphql
"""

from __future__ import annotations

from typing import Annotated, Any, Dict, List, Literal, Optional
from uuid import uuid4

from pydantic import Field, model_validator

from charter.types import Body, Gloss, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "ShopGetRequest",
    "ProductsListRequest",
    "ProductGetRequest",
    "ProductCreateRequest",
    "ProductUpdateRequest",
    "OrdersListRequest",
    "OrderGetRequest",
    "CustomersListRequest",
    "CustomerGetRequest",
    "CustomerCreateRequest",
    "CustomerUpdateRequest",
    "OrderFulfillmentOrdersRequest",
    "FulfillmentCreateRequest",
    "InventoryAdjustRequest",
    "VariantInventoryLevelRequest",
    "LocationsRequest",
    "OrderCloseRequest",
    "OrderOpenRequest",
    "OrderCancelRequest",
    "DraftOrderCreateRequest",
    "DraftOrderCompleteRequest",
    "ProductVariantsBulkCreateRequest",
    "FulfillmentInput",
    "InventoryAdjustInput",
    "InventoryChange",
    "InventoryStateName",
    "InventoryAdjustReason",
    "OrderCancelReason",
    "ProductVariantBulkInput",
]


ProductStatus = Literal["ACTIVE", "ARCHIVED", "DRAFT", "UNLISTED"]

# The full enums, not a convenient subset: a closed Literal that omits a value
# the API accepts rejects a valid call, and the model has no way to know the
# difference between "Shopify will not sort by this" and "this pack left it out".
# `RELEVANCE` is only meaningful alongside a `query`.
ProductSortKeys = Literal[
    "CREATED_AT",
    "ID",
    "INVENTORY_TOTAL",
    "PRODUCT_TYPE",
    "PUBLISHED_AT",
    "RELEVANCE",
    "TITLE",
    "UPDATED_AT",
    "VENDOR",
]
OrderSortKeys = Literal[
    "CREATED_AT",
    "CURRENT_TOTAL_PRICE",
    "CUSTOMER_NAME",
    "DESTINATION",
    "FINANCIAL_STATUS",
    "FULFILLMENT_STATUS",
    "ID",
    "ORDER_NUMBER",
    "PO_NUMBER",
    "PROCESSED_AT",
    "RELEVANCE",
    "TOTAL_ITEMS_QUANTITY",
    "TOTAL_PRICE",
    "UPDATED_AT",
]
CustomerSortKeys = Literal["CREATED_AT", "ID", "LOCATION", "NAME", "RELEVANCE", "UPDATED_AT"]


class ConnectionVariables(PackModel):
    """The arguments every Shopify connection accepts.

    API Reference: https://shopify.dev/docs/api/usage/pagination-graphql
    """

    first: Optional[int] = Field(
        default=50,
        ge=1,
        le=250,
        description=(
            "How many results to return, at most 250. Larger pages cost more "
            "against the store's query-cost budget."
        ),
    )
    after: Optional[str] = Field(
        default=None, description="The `endCursor` from the previous page's `pageInfo`."
    )
    reverse: Optional[bool] = Field(default=None, description="Defaults to false.")


# -----------------------------------------------------
# shop
# -----------------------------------------------------


class ShopGetVariables(PackModel):
    """``shop`` takes no arguments."""


class ShopGetRequest(PackModel):
    """Get the store's own details."""

    variables: Annotated[
        Optional[ShopGetVariables],
        Field(None, description="This query takes no variables."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# products
# -----------------------------------------------------


class ProductsListVariables(ConnectionVariables):
    """Variables for the ``products`` connection."""

    query: Annotated[
        Optional[str],
        Field(
            default=None,
            description="A filter made up of terms, connectives, modifiers, and comparators.",
        ),
        Gloss(
            "A record created moments ago may not appear here yet; search is "
            "eventually consistent, so confirm a write with the id it returned. Use"
            " only the qualifiers listed: Shopify ignores one it does not recognise"
            " instead of rejecting it, so a typo like `vendorr:` returns the whole "
            "unfiltered set rather than an error."
        ),
    ] = None
    sort_key: Annotated[
        Optional[ProductSortKeys],
        Field(
            default=None,
            description="Sort the underlying list using a key.",
        ),
        ServerDefault("ID"),
    ] = None


class ProductsListRequest(PackModel):
    """List products."""

    variables: Annotated[
        ProductsListVariables,
        Field(default_factory=ProductsListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class ProductGetVariables(PackModel):
    """Variables for the ``product`` query."""

    id: Annotated[
        str,
        Field(..., description="The ID of the `Product` to return."),
        Gloss("A Shopify global ID, of the form `gid://shopify/Product/1234567890`."),
    ]


class ProductGetRequest(PackModel):
    """Get one product, with its variants."""

    variables: Annotated[
        ProductGetVariables, Field(..., description="Which product to fetch."), Body(envelop=True)
    ]


class ProductCreateInput(PackModel):
    """The input to ``productCreate``.

    Note that Shopify creates products unpublished: a new product is not visible
    on the storefront until it is published to a sales channel, which is a
    separate mutation this pack does not model.

    API Reference: https://shopify.dev/docs/api/admin-graphql/latest/mutations/productCreate
    """

    title: str = Field(..., description="The product's title. Required.")
    description_html: Optional[str] = Field(
        None,
        description=(
            "The description of the product, with HTML tags. For example, the "
            "description might include bold `<strong></strong>` and italic "
            "`<i></i>` text."
        ),
    )
    vendor: Optional[str] = Field(None, description="The name of the product's vendor.")
    product_type: Optional[str] = Field(
        None,
        description=(
            "The [product "
            "type](https://help.shopify.com/manual/products/details/product-type)\n"
            "that merchants define."
        ),
    )
    tags: Optional[List[str]] = Field(
        None,
        description=(
            "A list of searchable keywords that are\nassociated with the product. "
            "For example, a merchant might apply the `sports`\nand `summer` tags to "
            "products that are associated with sportwear for summer."
        ),
    )
    status: Annotated[
        Optional[ProductStatus],
        Field(
            None,
            description=(
                "The [product "
                "status](https://help.shopify.com/manual/products/details/product-"
                "details-page#product-status), which controls visibility across all "
                "sales channels."
            ),
        ),
        Gloss(
            "Defaults to ACTIVE. DRAFT keeps it out of the storefront; UNLISTED is "
            "active but reachable only by a direct link."
        ),
    ] = None
    handle: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "A unique, human-readable string that's used to identify the product in"
                " URLs. A handle can contain letters, hyphens (`-`), and numbers, but "
                "no spaces."
            ),
        ),
        Gloss("The URL slug for the product. Derived from the title when omitted."),
    ] = None


class ProductCreateVariables(PackModel):
    """Variables for the ``productCreate`` mutation.

    The argument is named ``product``, not ``input`` — Shopify renamed it, and
    the ``input`` form is deprecated.
    """

    product: ProductCreateInput = Field(..., description="The product to create.")


class ProductCreateRequest(PackModel):
    """Create a product."""

    variables: Annotated[
        ProductCreateVariables,
        Field(..., description="The product to create."),
        Body(envelop=True),
    ]


class ProductUpdateInput(PackModel):
    """The input to ``productUpdate``. Only ``id`` is required.

    API Reference: https://shopify.dev/docs/api/admin-graphql/latest/mutations/productUpdate
    """

    id: Annotated[
        str,
        Field(..., description="The product's ID."),
        Gloss("A Shopify global ID, of the form `gid://shopify/Product/1234567890`."),
    ]
    title: Optional[str] = Field(
        None,
        description=(
            "The name for the product that displays to customers. If no handle is "
            "explicitly provided, then the title is used to construct the product's"
            " handle."
        ),
    )
    description_html: Optional[str] = Field(
        None,
        description=(
            "The description of the product, with HTML tags. For example, the "
            "description might include bold `<strong></strong>` and italic "
            "`<i></i>` text."
        ),
    )
    vendor: Optional[str] = Field(None, description="The name of the product's vendor.")
    product_type: Optional[str] = Field(
        None,
        description=(
            "The [product "
            "type](https://help.shopify.com/manual/products/details/product-type)\n"
            "that merchants define."
        ),
    )
    tags: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of searchable keywords that are\nassociated with the product. "
                "For example, a merchant might apply the `sports`\nand `summer` tags to "
                "products that are associated with sportwear for summer."
            ),
        ),
        Gloss("This *replaces* the product's tags rather than adding to them."),
    ] = None
    status: Optional[ProductStatus] = Field(
        None,
        description=(
            "The [product "
            "status](https://help.shopify.com/manual/products/details/product-"
            "details-page#product-status),\nwhich controls visibility across all "
            "sales channels."
        ),
    )
    handle: Optional[str] = Field(
        None,
        description=(
            "A unique, human-readable string that's used to identify the product in"
            " URLs. A handle can contain letters, hyphens (`-`), and numbers, but "
            "no spaces."
        ),
    )

    @model_validator(mode="after")
    def _at_least_one_change(self) -> ProductUpdateInput:
        changes = self.model_dump(exclude_none=True)
        changes.pop("id", None)
        if not changes:
            raise ValueError(
                "productUpdate needs at least one field to change besides `id`; an "
                "id on its own would send a mutation that does nothing."
            )
        return self


class ProductUpdateVariables(PackModel):
    """Variables for the ``productUpdate`` mutation."""

    product: ProductUpdateInput = Field(..., description="The product changes.")


class ProductUpdateRequest(PackModel):
    """Update a product."""

    variables: Annotated[
        ProductUpdateVariables,
        Field(..., description="The product changes."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# orders
# -----------------------------------------------------


class OrdersListVariables(ConnectionVariables):
    """Variables for the ``orders`` connection.

    Shopify serves only the last 60 days of orders unless the app holds the
    approval-gated ``read_all_orders`` scope. Older orders are not an error,
    they are simply absent.

    API Reference: https://shopify.dev/docs/api/admin-graphql/latest/queries/orders
    """

    query: Annotated[
        Optional[str],
        Field(
            default=None,
            description="A filter made up of terms, connectives, modifiers, and comparators.",
        ),
        Gloss(
            "Use only the qualifiers listed: Shopify ignores one it does not "
            "recognise instead of rejecting it, so a typo like `vendorr:` returns "
            "the whole unfiltered set rather than an error. Note that a "
            "`created_at:` window reaching further back than 60 days returns "
            "nothing unless the app holds the `read_all_orders` scope."
        ),
    ] = None
    sort_key: Annotated[
        Optional[OrderSortKeys],
        Field(
            default=None,
            description="Sort the underlying list using a key.",
        ),
        ServerDefault("PROCESSED_AT"),
    ] = None


class OrdersListRequest(PackModel):
    """List orders."""

    variables: Annotated[
        OrdersListVariables,
        Field(default_factory=OrdersListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class OrderGetVariables(PackModel):
    """Variables for the ``order`` query."""

    id: Annotated[
        str,
        Field(..., description="The ID of the `Order` to return."),
        Gloss("A Shopify global ID, of the form `gid://shopify/Order/1234567890`."),
    ]


class OrderGetRequest(PackModel):
    """Get one order, with its line items and shipping address."""

    variables: Annotated[
        OrderGetVariables, Field(..., description="Which order to fetch."), Body(envelop=True)
    ]


# -----------------------------------------------------
# customers
# -----------------------------------------------------


class CustomersListVariables(ConnectionVariables):
    """Variables for the ``customers`` connection."""

    query: Annotated[
        Optional[str],
        Field(
            default=None,
            description="A filter made up of terms, connectives, modifiers, and comparators.",
        ),
        Gloss(
            "A record created moments ago may not appear here yet; search is "
            "eventually consistent, so confirm a write with the id it returned. Use"
            " only the qualifiers listed: Shopify ignores one it does not recognise"
            " instead of rejecting it, so a typo like `vendorr:` returns the whole "
            "unfiltered set rather than an error."
        ),
    ] = None
    sort_key: Optional[CustomerSortKeys] = Field(
        default=None,
        description="Sort the underlying list using a key.",
    )


class CustomersListRequest(PackModel):
    """List customers."""

    variables: Annotated[
        CustomersListVariables,
        Field(default_factory=CustomersListVariables, description="Paging and filtering."),
        Body(envelop=True),
    ]


class CustomerGetVariables(PackModel):
    """Variables for the ``customer`` query."""

    id: Annotated[
        str,
        Field(..., description="The ID of the `Customer` to return."),
        Gloss("A Shopify global ID, of the form `gid://shopify/Customer/1234567890`."),
    ]


class CustomerGetRequest(PackModel):
    """Get one customer, with lifetime spend and default address."""

    variables: Annotated[
        CustomerGetVariables, Field(..., description="Which customer to fetch."), Body(envelop=True)
    ]


class CustomerInput(PackModel):
    """The input to ``customerCreate``.

    API Reference: https://shopify.dev/docs/api/admin-graphql/latest/mutations/customerCreate
    """

    email: Annotated[
        Optional[str],
        Field(
            None,
            description="The unique email address of the customer.",
        ),
        Gloss("Either this or `phone` is needed for Shopify to accept the customer."),
    ] = None
    phone: Optional[str] = Field(None, description="The unique phone number for the customer.")
    first_name: Optional[str] = Field(None, description="The customer's first name.")
    last_name: Optional[str] = Field(None, description="The customer's last name.")
    note: Optional[str] = Field(None, description="A note about the customer.")
    tags: Optional[List[str]] = Field(
        None,
        description=(
            "A list of tags to associate with the customer. Can be an array or a "
            "comma-separated list."
        ),
    )

    @model_validator(mode="after")
    def _needs_a_contact(self) -> CustomerInput:
        if self.email is None and self.phone is None:
            raise ValueError(
                "A customer needs at least an email address or a phone number; "
                "Shopify rejects one with neither."
            )
        return self


class CustomerCreateVariables(PackModel):
    """Variables for the ``customerCreate`` mutation."""

    input: CustomerInput = Field(..., description="The input fields to create a customer.")


class CustomerCreateRequest(PackModel):
    """Create a customer."""

    variables: Annotated[
        CustomerCreateVariables,
        Field(..., description="The customer to create."),
        Body(envelop=True),
    ]


# -----------------------------------------------------
# Round two: fulfilment, inventory, order state, drafts
# -----------------------------------------------------


class CustomerUpdateInput(PackModel):
    """The input to ``customerUpdate``.

    Not :class:`CustomerInput`, for two reasons that both made the update tool
    unusable. It has no ``id``, so the mutation could not say *which* customer to
    change and the schema rejected one as an extra field; and its validator
    insists on an email address or a phone number, which is right for a customer
    being created and wrong for one being edited — changing a note would have had
    to restate the contact details.

    API Reference: https://shopify.dev/docs/api/admin-graphql/latest/mutations/customerUpdate
    """

    id: Annotated[
        str,
        Field(..., description="The ID of the customer to update."),
        Gloss("The customer's global ID, `gid://shopify/Customer/...`."),
    ]
    email: Optional[str] = Field(None, description="The customer's email address.")
    phone: Optional[str] = Field(None, description="The unique phone number for the customer.")
    first_name: Optional[str] = Field(None, description="The customer's first name.")
    last_name: Optional[str] = Field(None, description="The customer's last name.")
    note: Optional[str] = Field(None, description="A note about the customer.")
    tags: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "A list of tags to associate with the customer. Can be an array or a "
                "comma-separated list."
            ),
        ),
        Gloss("This replaces the existing tags rather than adding to them."),
    ] = None


class CustomerUpdateVariables(PackModel):
    """Variables for the ``customerUpdate`` mutation."""

    input: Annotated[
        CustomerUpdateInput,
        Field(
            ...,
            description=(
                "Provides updated fields for the customer. To set marketing consent, "
                "use the `customerEmailMarketingConsentUpdate` or "
                "`customerSmsMarketingConsentUpdate` mutations instead."
            ),
        ),
        Gloss("The customer's `id` plus the fields to change."),
    ]


class CustomerUpdateRequest(PackModel):
    """Update a customer."""

    variables: Annotated[
        CustomerUpdateVariables,
        Field(..., description="The customer to update."),
        Body(envelop=True),
    ]


class OrderFulfillmentOrdersVariables(PackModel):
    """Variables for reading an order's fulfillment orders."""

    id: Annotated[
        str,
        Field(..., description="The ID of the `Order` to return."),
        Gloss("The order's global ID, `gid://shopify/Order/...`."),
    ]
    first: int = Field(10, ge=1, le=50, description="How many fulfillment orders to read.")


class OrderFulfillmentOrdersRequest(PackModel):
    """Resolve an order into the fulfillment orders a fulfillment can name."""

    variables: Annotated[
        OrderFulfillmentOrdersVariables,
        Field(..., description="The order to resolve."),
        Body(envelop=True),
    ]


class FulfillmentOrderLineItem(PackModel):
    """One line of a fulfillment order, when fulfilling it only in part."""

    id: str = Field(..., description="The ID of the fulfillment order line item.")
    quantity: int = Field(..., ge=1, description="The quantity of the fulfillment order line item.")


class FulfillmentOrderLineItems(PackModel):
    """One fulfillment order, whole or in part.

    Omit `fulfillment_order_line_items` and Shopify fulfils the whole fulfillment
    order, which is what most callers mean.
    """

    fulfillment_order_id: Annotated[
        str,
        Field(..., description="The ID of the fulfillment order."),
        Gloss("The fulfillment order's global ID, from the resolve step."),
    ]
    fulfillment_order_line_items: Annotated[
        Optional[List[FulfillmentOrderLineItem]],
        Field(
            None,
            description=(
                "The fulfillment order line items to be fulfilled. If left blank, all "
                "line items of the fulfillment order will be fulfilled. Accepts a "
                "maximum of 512 line items."
            ),
        ),
        Gloss("Absent, the whole fulfillment order."),
    ] = None


class FulfillmentTracking(PackModel):
    """Where the customer can follow the parcel."""

    company: Optional[str] = Field(
        None,
        description="The name of the tracking company.",
    )
    number: Optional[str] = Field(None, description="The tracking number.")
    url: Optional[str] = Field(None, description="A tracking URL.")


class FulfillmentInput(PackModel):
    """What to fulfil, and whether to tell the customer.

    Every fulfillment order named here must belong to the same order and be
    assigned to the same location. An order split across locations needs one call
    per location.
    """

    line_items_by_fulfillment_order: List[FulfillmentOrderLineItems] = Field(
        ...,
        min_length=1,
        description=(
            "Pairs of `fulfillment_order_id` and `fulfillment_order_line_items` "
            "that represent the fulfillment\norder line items that have to be "
            "fulfilled for each fulfillment order."
        ),
    )
    notify_customer: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether the customer is notified. If `true`, then a notification is "
                "sent when the fulfillment is created. The default value is `false`."
            ),
        ),
        ServerDefault(False),
    ] = None
    tracking_info: Optional[FulfillmentTracking] = Field(
        None,
        description=(
            "The fulfillment's tracking information, including a tracking URL, a "
            "tracking number,\nand the company associated with the fulfillment."
        ),
    )


class FulfillmentCreateVariables(PackModel):
    """Variables for the ``fulfillmentCreate`` mutation."""

    fulfillment: FulfillmentInput = Field(
        ...,
        description="The input fields used to create a fulfillment from fulfillment orders.",
    )
    message: Optional[str] = Field(
        None, description="An optional message for the fulfillment request."
    )


class FulfillmentCreateRequest(PackModel):
    """Fulfil one or more fulfillment orders."""

    variables: Annotated[
        FulfillmentCreateVariables,
        Field(..., description="The fulfilment to create."),
        Body(envelop=True),
    ]


InventoryStateName = Literal["available", "damaged", "quality_control", "reserved", "safety_stock"]

InventoryAdjustReason = Literal[
    "correction",
    "cycle_count_available",
    "damaged",
    "movement_created",
    "movement_updated",
    "movement_received",
    "movement_canceled",
    "other",
    "promotion",
    "quality_control",
    "received",
    "reservation_created",
    "reservation_deleted",
    "reservation_updated",
    "restock",
    "safety_stock",
    "shrinkage",
]


class InventoryChange(PackModel):
    """One stock movement, relative to what is there now.

    ``change_from_quantity`` makes this a compare-and-set rather than a blind
    increment: Shopify applies the delta only if the count is still what the
    caller last saw. It has been required since the 2026-07 version — a change
    without it is rejected at the GraphQL layer, not at the business layer, so
    the mutation never ran at all — and it is what makes concurrent adjustments
    safe rather than last-writer-wins.

    API Reference:
    https://shopify.dev/docs/api/admin-graphql/latest/mutations/inventoryAdjustQuantities
    """

    delta: Annotated[
        int,
        Field(..., description="The amount by which the inventory quantity will be changed."),
        Gloss("How much to add or remove. Negative reduces the count."),
    ]
    inventory_item_id: Annotated[
        str,
        Field(..., description="Specifies the inventory item to which the change will be applied."),
        Gloss("The item's global ID, `gid://shopify/InventoryItem/...`."),
    ]
    location_id: Annotated[
        str,
        Field(..., description="Specifies the location at which the change will be applied."),
        Gloss("The location's global ID, `gid://shopify/Location/...`."),
    ]
    change_from_quantity: Annotated[
        int,
        Field(
            ...,
            description=(
                "The quantity currently expected at this location, before the delta is "
                "applied. This field enables a compare-and-swap (CAS) safety check."
            ),
        ),
        Gloss(
            "The quantity you expect to be there now, from "
            "`variant_inventory_level`. Shopify refuses the change if the count has"
            " moved since, so read it immediately before adjusting."
        ),
    ]
    ledger_document_uri: Optional[str] = Field(
        None,
        description=(
            "A non-Shopify URI that identifies what specific inventory transaction "
            "or ledger entry was changed."
        ),
    )


class InventoryAdjustInput(PackModel):
    """A relative stock adjustment.

    This moves stock by a delta. Setting an absolute count is a different Shopify
    mutation, which this pack does not carry.

    `on_hand` cannot be adjusted here, and `committed` is never writable: Shopify
    derives it from orders.
    """

    name: InventoryStateName = Field(
        ...,
        description=(
            "The quantity "
            "[name](https://shopify.dev/docs/apps/fulfillment/inventory-management-"
            "apps#inventory-states)\nto be adjusted."
        ),
    )
    reason: Annotated[
        InventoryAdjustReason,
        Field(
            ...,
            description="The reason for the quantity changes.",
        ),
        Gloss("Why the stock moved. `correction` is the general case."),
    ]
    changes: List[InventoryChange] = Field(
        ..., min_length=1, description="The quantity changes of items at locations to be made."
    )
    reference_document_uri: Optional[str] = Field(
        None,
        description=(
            "A URI that represents why the inventory change happened, identifying "
            "the source system and document that caused this adjustment."
        ),
    )


class InventoryAdjustVariables(PackModel):
    """Variables for ``inventoryAdjustQuantities``, including its idempotency key."""

    input: InventoryAdjustInput = Field(
        ..., description="The information required to adjust inventory quantities."
    )
    idempotency_key: str = Field(
        default_factory=lambda: str(uuid4()),
        description=(
            "Deduplicates this adjustment for 24 hours. A fresh one is generated "
            "per call; pass your own to make a retry safe to repeat."
        ),
    )


class InventoryAdjustRequest(PackModel):
    """Move stock by a delta."""

    variables: Annotated[
        InventoryAdjustVariables,
        Field(...),
        Body(envelop=True),
        Undocumented("The adjustment to apply."),
    ]


class VariantInventoryLevelVariables(PackModel):
    """Variables for reading one variant's stock at one location."""

    id: Annotated[
        str,
        Field(..., description="The ID of the `ProductVariant` to return."),
        Gloss("The variant's global ID, `gid://shopify/ProductVariant/...`."),
    ]
    location_id: str = Field(
        ..., description="The location's global ID, `gid://shopify/Location/...`."
    )
    names: List[str] = Field(
        default_factory=lambda: ["available", "on_hand"],
        min_length=1,
        description=(
            "Which stock states to read: available, committed, incoming, on_hand, "
            "reserved, damaged, safety_stock, quality_control."
        ),
    )


class VariantInventoryLevelRequest(PackModel):
    """Read a variant's stock at one location."""

    variables: Annotated[
        VariantInventoryLevelVariables,
        Field(..., description="The variant and location to read."),
        Body(envelop=True),
    ]


class LocationsVariables(ConnectionVariables):
    """Variables for the ``locations`` connection."""

    query: Optional[str] = Field(
        default=None,
        description="A filter made up of terms, connectives, modifiers, and comparators.",
    )
    include_inactive: Annotated[
        Optional[bool],
        Field(
            default=None,
            description="Whether to include the locations that are deactivated.",
        ),
        ServerDefault(False),
    ] = None


class LocationsRequest(PackModel):
    """List the store's locations."""

    variables: Annotated[
        LocationsVariables,
        Field(default_factory=LocationsVariables, description="Paging and filters."),
        Body(envelop=True),
    ]


class OrderIdInput(PackModel):
    """The single-field input `orderClose` and `orderOpen` share."""

    id: Annotated[
        str,
        Field(..., description="The ID of the order to close."),
        Gloss("The order's global ID, `gid://shopify/Order/...`."),
    ]


class OrderStateVariables(PackModel):
    """Variables for ``orderClose`` and ``orderOpen``."""

    input: OrderIdInput = Field(..., description="The input for the mutation.")


class OrderCloseRequest(PackModel):
    """Close an order, marking it done."""

    variables: Annotated[
        OrderStateVariables,
        Field(..., description="The order to close."),
        Body(envelop=True),
    ]


class OrderOpenRequest(PackModel):
    """Reopen a closed order."""

    variables: Annotated[
        OrderStateVariables, Field(..., description="The order to reopen."), Body(envelop=True)
    ]


OrderCancelReason = Literal["CUSTOMER", "DECLINED", "FRAUD", "INVENTORY", "OTHER", "STAFF"]


class OrderCancelVariables(PackModel):
    """Variables for ``orderCancel``.

    `restock` is not optional in Shopify's schema, so cancelling always states
    what happens to the stock rather than leaving it to a default.
    """

    order_id: str = Field(..., description="The ID of the order to be canceled.")
    reason: OrderCancelReason = Field(..., description="The reason for canceling the order.")
    restock: bool = Field(
        ...,
        description="Whether to restock the inventory committed to the order.",
    )
    notify_customer: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to send a notification to the customer about the order cancellation."
            ),
        ),
        ServerDefault(False),
    ] = None
    staff_note: Optional[str] = Field(
        None,
        max_length=255,
        description=(
            "A staff-facing note about the order cancellation. This is not visible "
            "to the customer. Maximum length of 255 characters."
        ),
    )


class OrderCancelRequest(PackModel):
    """Cancel an order."""

    variables: Annotated[
        OrderCancelVariables, Field(..., description="The order to cancel."), Body(envelop=True)
    ]


class DraftOrderCreateVariables(PackModel):
    """Variables for ``draftOrderCreate``."""

    input: Annotated[
        Dict[str, Any],
        Field(
            ...,
            description="The fields used to create the draft order.",
        ),
        Gloss(
            "Useful keys: `lineItems` (each with `variantId` and `quantity`, or "
            "`title` and `originalUnitPrice` for a custom line), `customerId`, "
            "`email`, `note`, `tags`, `shippingAddress`."
        ),
    ]


class DraftOrderCreateRequest(PackModel):
    """Create a draft order."""

    variables: Annotated[
        DraftOrderCreateVariables,
        Field(..., description="The draft order to create."),
        Body(envelop=True),
    ]


class DraftOrderCompleteVariables(PackModel):
    """Variables for ``draftOrderComplete``."""

    id: str = Field(..., description="The draft order to complete.")
    payment_gateway_id: Annotated[
        Optional[str],
        Field(None, description="The gateway for the completed draft order."),
        Gloss("The gateway to charge through, when taking payment now."),
    ] = None
    source_name: Optional[str] = Field(
        None, description="A channel definition handle used for sales channel attribution."
    )


class DraftOrderCompleteRequest(PackModel):
    """Turn a draft order into a real one."""

    variables: Annotated[
        DraftOrderCompleteVariables,
        Field(..., description="The draft order to complete."),
        Body(envelop=True),
    ]


class VariantOptionValue(PackModel):
    """One option value that distinguishes a variant, such as Size / Large."""

    name: Annotated[
        str,
        Field(..., description="Specifies the product option value by name."),
        Gloss("The value, such as 'Large'."),
    ]
    option_name: Annotated[
        str,
        Field(..., description="Specifies the product option by name."),
        Gloss("The option it belongs to, such as 'Size'."),
    ]


class VariantInventoryItem(PackModel):
    """The variant fields Shopify moved onto the inventory item.

    `sku` lives here rather than on the variant, which is the most common thing to
    get wrong when porting from older Shopify code.
    """

    sku: Optional[str] = Field(
        None, description="The SKU (stock keeping unit) of the inventory item."
    )
    tracked: Optional[bool] = Field(None, description="Whether the inventory item is tracked.")


class ProductVariantBulkInput(PackModel):
    """One variant to add to a product."""

    option_values: List[VariantOptionValue] = Field(
        ...,
        min_length=1,
        description=("The custom properties that a shop owner uses to define product variants."),
    )
    price: Annotated[
        Optional[str],
        Field(None, description="The price of the variant."),
        Gloss(
            'Dollars as written, not a count of cents: "15.00" is fifteen dollars '
            'and "1500" is fifteen hundred.'
        ),
        Gloss("The price, as a decimal string."),
    ] = None
    compare_at_price: Annotated[
        Optional[str],
        Field(None, description="The compare-at price of the variant."),
        Gloss(
            'Dollars as written, not a count of cents: "15.00" is fifteen dollars '
            'and "1500" is fifteen hundred.'
        ),
        Gloss("The struck-through price, as a decimal string."),
    ] = None
    barcode: Optional[str] = Field(
        None, description="The value of the barcode associated with the product variant."
    )
    taxable: Optional[bool] = Field(None, description="Whether the variant is taxable.")
    inventory_item: Optional[VariantInventoryItem] = Field(
        None, description="The inventory item associated with the variant, used for unit cost."
    )


ProductVariantsBulkCreateStrategy = Literal[
    "DEFAULT", "REMOVE_STANDALONE_VARIANT", "PRESERVE_STANDALONE_VARIANT"
]


class ProductVariantsBulkCreateVariables(PackModel):
    """Variables for ``productVariantsBulkCreate``."""

    product_id: Annotated[
        str,
        Field(..., description="The ID of the product on which to create the variants."),
        Gloss("The product's global ID, `gid://shopify/Product/...`."),
    ]
    variants: List[ProductVariantBulkInput] = Field(
        ..., min_length=1, description="The variants to add."
    )
    strategy: Annotated[
        Optional[ProductVariantsBulkCreateStrategy],
        Field(
            None,
            description=(
                "The strategy defines which behavior the mutation should observe, such "
                "as whether to keep or delete the standalone variant (when product has "
                "only a single or default variant) when creating new variants in bulk."
            ),
        ),
        Gloss(
            "What happens to a product's only existing variant. 'DEFAULT' deletes "
            "it if it is the 'Default Title' placeholder and keeps a custom one; "
            "'REMOVE_STANDALONE_VARIANT' deletes it either way, "
            "'PRESERVE_STANDALONE_VARIANT' keeps it either way."
        ),
    ] = None


class ProductVariantsBulkCreateRequest(PackModel):
    """Add variants to a product."""

    variables: Annotated[
        ProductVariantsBulkCreateVariables,
        Field(..., description="The variants to add."),
        Body(envelop=True),
    ]
