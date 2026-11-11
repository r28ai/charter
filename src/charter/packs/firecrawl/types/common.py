# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Shared request types for Firecrawl scrape, crawl, batch, search, and monitor.

API Reference: https://docs.firecrawl.dev/api-reference/v2-openapi.json
"""

from __future__ import annotations

from typing import Annotated, Any, Dict, List, Literal, Optional, Union

from pydantic import Field, model_serializer

from charter.types import Body, Gloss, ServerDefault, Undocumented, WireName
from charter.types.model import PackModel

__all__ = [
    "Viewport",
    "Format",
    "PdfParser",
    "Action",
    "ScrapeLocation",
    "Webhook",
    "WebhookEvent",
    "AuditMetadata",
    "ThreatProtectionOverride",
    "RedactPIIOptions",
    "BrowserProfile",
    "ScrapeOptionsNested",
    "ScrapeOptionsMixin",
    "CrawlTargetOptions",
    "FormatType",
    "ParserItem",
    "RedactPII",
]


FormatType = Literal[
    "markdown",
    "summary",
    "html",
    "rawHtml",
    "rawBase64",
    "links",
    "images",
    "screenshot",
    "json",
    "changeTracking",
    "branding",
    "product",
    "menu",
    "audio",
    "video",
    "question",
    "highlights",
    "attributes",
]


class Viewport(PackModel):
    """Viewport dimensions for screenshot actions or formats."""

    width: int = Field(..., description="The width of the viewport in pixels")
    height: int = Field(..., description="The height of the viewport in pixels")


class Selector(PackModel):
    """An element and the attribute to read from it, for the 'attributes' format."""

    selector: str = Field(..., description="CSS selector to find elements.")
    attribute: str = Field(
        ..., description="Attribute name to extract (for example `data-vehicle-name` or `id`)."
    )


class Format(PackModel):
    """An output format. The API also accepts a bare type string in the formats list."""

    type_: FormatType = Field(..., alias="type", description="The format type.")
    full_page: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to capture a full-page screenshot (ignores viewport.height) or"
                " limit to the current viewport."
            ),
        ),
        Gloss("Only applicable to 'screenshot'."),
    ] = None
    quality: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "The quality of the screenshot, from 1 to 100. 100 is the highest quality."
            ),
        ),
        Gloss("Only applicable to 'screenshot'."),
    ] = None
    viewport: Optional[Viewport] = Field(
        None, description="Viewport settings for the screenshot. Only applicable to 'screenshot'."
    )
    schema_: Annotated[
        Optional[dict],
        Field(
            None,
            alias="schema",
            description="JSON schema for structured extraction.",
        ),
        Gloss("Only applicable to 'json' and 'changeTracking'."),
    ] = None
    prompt: Optional[str] = Field(
        None,
        description=(
            "Prompt for AI-based extraction. Only applicable to 'json', 'summary', "
            "and 'changeTracking'."
        ),
    )
    check_prompt_injection: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Deprecated: use the top-level `checkPromptInjection` scrape option, "
                "which this value is merged into. Defaults to false. Adds 4 credits "
                "when the check runs."
            ),
        ),
        Gloss(
            "Scan page content for prompt injection before JSON extraction. Fails "
            "with 403 / SCRAPE_PROMPT_INJECTION_DETECTED when an injection is "
            "detected."
        ),
    ] = None
    modes: Optional[List[Literal["git-diff", "json"]]] = Field(
        None,
        description=(
            "The mode to use for change tracking. 'git-diff' provides a detailed "
            "diff, and 'json' compares extracted JSON data."
        ),
    )
    tag: Optional[str] = Field(
        None,
        description=(
            "Tag to use for change tracking. Tags can separate change tracking "
            'history into separate "branches", where change tracking with a '
            "specific tagwill only compare to scrapes made in the same tag."
        ),
    )
    question: Annotated[
        Optional[str],
        Field(
            None,
            max_length=10000,
            description="The question to answer about the page. Maximum 10,000 characters.",
        ),
        Gloss("Required when type is 'question'."),
    ] = None
    query: Annotated[
        Optional[str],
        Field(
            None,
            max_length=10000,
            description=(
                "The text-selection query to run against the page. Maximum 10,000 characters."
            ),
        ),
        Gloss("Required when type is 'highlights'."),
    ] = None
    selectors: Annotated[
        Optional[List[Selector]],
        Field(
            None,
            description=("The elements and attributes to extract."),
        ),
        Gloss(
            "Required when type is 'attributes'; the values come back in the "
            "response's `attributes` field."
        ),
    ] = None


class PdfParser(PackModel):
    """PDF parser configuration. The parsers list also accepts the bare string 'pdf'."""

    type_: Annotated[
        Literal["pdf"],
        Field(..., alias="type"),
        Undocumented("The parser type."),
    ]
    mode: Annotated[
        Optional[Literal["fast", "auto", "ocr"]],
        Field(
            None,
            description=(
                'PDF parsing mode. "fast": text-based extraction only (embedded text, '
                'fastest). "auto" (default): attempts fast extraction first, falls back'
                ' to OCR if needed. "ocr": forces OCR parsing on every page.'
            ),
        ),
        ServerDefault("auto"),
    ] = None
    max_pages: Optional[int] = Field(
        None,
        ge=1,
        le=10000,
        description="Maximum number of pages to parse from the PDF.",
    )
    pages: Optional[bool] = Field(
        None,
        description="Include physical per-page markdown alongside the document markdown.",
    )
    blocks: Optional[bool] = Field(
        None,
        description="Include per-page typed layout blocks alongside the document markdown.",
    )
    page_markers: Optional[bool] = Field(
        None,
        description="Annotate page breaks in the document markdown.",
    )


class ImageParser(PackModel):
    """Image OCR parser. It has no options. The PDF options (`mode`, `maxPages`, `pages`,
    `blocks`, `pageMarkers`) do not apply to images.

    The parsers list also accepts the bare string 'image'.
    """

    type_: Annotated[
        Literal["image"],
        Field(..., alias="type"),
        Undocumented("The parser type."),
    ]


ParserItem = Union[Literal["pdf", "image"], PdfParser, ImageParser]


class Action(PackModel):
    """A browser action to perform on the page before grabbing the content."""

    type_: Literal[
        "wait",
        "screenshot",
        "click",
        "write",
        "press",
        "scroll",
        "scrape",
        "executeJavascript",
        "pdf",
    ] = Field(..., alias="type", description="The action type.")
    milliseconds: Annotated[
        Optional[int],
        Field(None, ge=1, description="Number of milliseconds to wait"),
        Gloss("Only applicable to 'wait'."),
    ] = None
    selector: Optional[str] = Field(None, description="CSS selector for the target element.")
    full_page: Optional[bool] = Field(
        None, description="Whether to capture a full-page screenshot."
    )
    quality: Optional[int] = Field(
        None, description="The quality of the screenshot, from 1 to 100."
    )
    viewport: Optional[Viewport] = Field(None, description="Viewport settings for the screenshot.")
    all: Optional[bool] = Field(None, description="Clicks all elements matched by the selector.")
    text: Optional[str] = Field(None, description="Text to type")
    key: Optional[str] = Field(None, description="Key to press 'Enter', 'Tab').")
    direction: Optional[Literal["up", "down"]] = Field(None, description="Direction to scroll.")
    script: Optional[str] = Field(None, description="JavaScript code to execute")
    format: Annotated[
        Optional[
            Literal[
                "A0", "A1", "A2", "A3", "A4", "A5", "A6", "Letter", "Legal", "Tabloid", "Ledger"
            ]
        ],
        Field(
            None,
            description="The page size of the resulting PDF",
        ),
        ServerDefault("Letter"),
    ] = None
    landscape: Optional[bool] = Field(
        None, description="Whether to generate the PDF in landscape orientation."
    )
    scale: Optional[float] = Field(None, description="The scale multiplier of the resulting PDF.")


class ScrapeLocation(PackModel):
    """Geographic location settings for the scrape request."""

    country: Annotated[
        Optional[str],
        Field(
            None,
            pattern=r"^[A-Z]{2}$",
            description="ISO 3166-1 alpha-2 country code (e.g., 'US', 'AU', 'DE', 'JP')",
        ),
        ServerDefault("US"),
    ] = None
    languages: Optional[List[str]] = Field(
        None,
        description="Preferred languages and locales for the request in order of priority.",
    )


class AuditMetadata(PackModel):
    """User attribution included with SIEM logging events when SIEM is enabled."""

    username: str = Field(
        ..., max_length=1024, description="The username associated with the request."
    )


class ThreatProtectionOverride(PackModel):
    """Per-request threat protection override. Enterprise feature."""

    mode: Annotated[
        Optional[Literal["off", "normal"]],
        Field(
            None,
            description=(
                "URL scanning mode for this request. `normal` checks URLs against "
                "Google Web Risk (+2 credits per URL scanned)."
            ),
        ),
        Gloss("If Threat Protection is enforced, mode may not be 'off'."),
    ] = None
    risk_score_threshold: Optional[int] = Field(
        None,
        ge=0,
        le=100,
        description="Normalized risk score (0-100) at or above which a classifier verdict blocks the URL.",
    )
    blacklist: Optional[List[str]] = Field(
        None,
        max_length=1000,
        description=(
            "Domains to always block, as plain domains (`example.com`) or wildcard "
            "globs (`*.example.com`). No protocol, path, or port."
        ),
    )
    whitelist: Optional[List[str]] = Field(
        None,
        max_length=1000,
        description="Domains to always allow. Wins over every other rule.",
    )
    blocked_tlds: Optional[List[str]] = Field(
        None,
        max_length=1000,
        description="Top-level domains to block outright, lowercase without the leading dot.",
    )
    failure_policy: Optional[Literal["open", "closed"]] = Field(
        None,
        description=(
            "What to do when the classifier can't be reached: `closed` blocks the "
            "request, `open` allows it."
        ),
    )


class RedactPIIOptions(PackModel):
    """Tuning options for PII redaction."""

    mode: Annotated[
        Optional[Literal["accurate", "aggressive", "fast"]],
        Field(
            None,
            description=(
                "Redaction strategy. `accurate` is model-only and optimized for "
                "precision, `aggressive` increases recall with additional heuristics, "
                "and `fast` uses heuristics without the model call."
            ),
        ),
        ServerDefault("accurate"),
    ] = None
    entities: Optional[
        List[Literal["PERSON", "EMAIL", "PHONE", "LOCATION", "FINANCIAL", "SECRET"]]
    ] = Field(
        None,
        description="Restrict redaction to these entity buckets. If omitted, all supported entities are redacted.",
    )
    replace_style: Annotated[
        Optional[Literal["tag", "mask", "remove"]],
        Field(
            None,
            description=(
                "`tag` replaces spans with placeholders like `<EMAIL>`, `mask` replaces"
                " characters with `*`, and `remove` deletes the span text. Replacement "
                "style."
            ),
        ),
        ServerDefault("tag"),
    ] = None


RedactPII = Union[bool, RedactPIIOptions]


class BrowserProfile(PackModel):
    """Persistent browser storage across scrape and interact sessions."""

    name: str = Field(
        ...,
        min_length=1,
        max_length=128,
        description="A name for the profile. Sessions with the same name share storage.",
    )
    save_changes: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, browser state is saved back to the profile when the "
                "interact session stops. Set to false to load existing data without "
                "writing. Only one saving session is allowed at a time."
            ),
        ),
        ServerDefault(True),
    ] = None


WebhookEvent = Literal["completed", "page", "failed", "started"]


class Webhook(PackModel):
    """Webhook specification for crawl or batch scrape jobs."""

    url: str = Field(..., description="The URL to send the webhook to.")
    headers: Optional[Dict[str, str]] = Field(
        None, description="Headers to send to the webhook URL."
    )
    metadata: Optional[Dict[str, Any]] = Field(
        None,
        description="Custom metadata that will be included in all webhook payloads.",
    )
    events: Annotated[
        Optional[List[WebhookEvent]],
        Field(
            None,
            description="Type of events that should be sent to the webhook URL. (default: all)",
        ),
        Gloss("The server sends all events when this is absent."),
    ] = None


class ScrapeOptionsNested(PackModel):
    """Nested scrape options used by search, crawl, and monitor targets."""

    formats: Annotated[
        Optional[List[Union[FormatType, Format]]],
        Field(
            None,
            description=(
                "Output formats to include in the response. You can specify one or more"
                " formats, either as strings (e.g., `'markdown'`) or as objects with "
                "additional options (e.g., `{ type: 'json', schema: {...} }`)."
            ),
        ),
        ServerDefault([{"type": "markdown"}]),
    ] = None
    only_main_content: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Only return the main content of the page excluding headers, navs, "
                "footers, etc. This is a deterministic HTML-level filter applied before"
                " markdown is generated; no LLM is involved."
            ),
        ),
        ServerDefault(True),
    ] = None
    only_clean_content: Optional[bool] = Field(
        None,
        description="Beta.",
    )
    include_tags: Optional[List[str]] = Field(None, description="Tags to include in the output.")
    exclude_tags: Optional[List[str]] = Field(None, description="Tags to exclude from the output.")
    max_age: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Returns a cached version of the page if it is younger than this age in"
                " milliseconds. If a cached version of the page is older than this "
                "value, the page will be scraped."
            ),
        ),
        ServerDefault(172800000),
    ] = None
    min_age: Optional[int] = Field(
        None,
        description="When set, the request only checks the cache and never triggers a fresh scrape.",
    )
    headers: Optional[Dict[str, str]] = Field(None, description="Headers to send with the request.")
    wait_for: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Specify a delay in milliseconds before fetching the content, allowing "
                "the page sufficient time to load. This waiting time is in addition to "
                "Firecrawl's smart wait feature."
            ),
        ),
        ServerDefault(0),
    ] = None
    mobile: Optional[bool] = Field(None, description="Emulate scraping from a mobile device.")
    skip_tls_verification: Optional[bool] = Field(
        None, description="Skip TLS certificate verification when making requests."
    )
    timeout: Annotated[
        Optional[int],
        Field(
            None,
            ge=1000,
            le=300000,
            description=(
                "Timeout in milliseconds for the request. Minimum is 1000 (1 second). "
                "Default is 60000 (60 seconds). Maximum is 300000 (300 seconds)."
            ),
        ),
        ServerDefault(60000),
    ] = None
    parsers: Optional[List[ParserItem]] = Field(
        None,
        description=(
            "Controls how files are processed during scraping. Each item is a parser name "
            '(`"pdf"` or `"image"`) or a parser object. Both parsers are on by default.'
        ),
    )
    actions: Optional[List[Action]] = Field(
        None, description="Actions to perform on the page before grabbing the content."
    )
    location: Optional[ScrapeLocation] = Field(
        None, description="Location settings for the request."
    )
    remove_base64_images: Optional[bool] = Field(
        None,
        description=(
            "Removes all base 64 images from the markdown output, which may be "
            "overwhelmingly long. This does not affect html or rawHtml formats."
        ),
    )
    block_ads: Optional[bool] = Field(
        None, description="Enables ad-blocking and cookie popup blocking."
    )
    check_prompt_injection: Optional[bool] = Field(
        None,
        description=(
            "When enabled, scans the page content for prompt injection attempts before "
            "any LLM-backed format (such as json, summary or question) runs. Works with any "
            "format except rawBase64. If an injection is detected, the request fails with a "
            "403 and error code SCRAPE_PROMPT_INJECTION_DETECTED. Adds 4 credits when the "
            "check runs. If the check cannot scan all of the content, the scrape continues "
            "with a warning and the check is not billed."
        ),
    )
    proxy: Optional[Literal["basic", "enhanced", "auto"]] = Field(
        None, description="Specifies the type of proxy to use."
    )
    store_in_cache: Optional[bool] = Field(
        None, description="If true, the page will be stored in the Firecrawl index and cache."
    )
    lockdown: Optional[bool] = Field(
        None,
        description=(
            "If true, serves the request from Firecrawl's cache only and never "
            "makes an outbound request to the target URL."
        ),
    )
    redact_pii: Annotated[
        Optional[RedactPII],
        Field(
            None,
            description=(
                "Redact personally identifiable information from returned markdown. "
                "Pass `true` to use defaults, or an object to tune mode, entities, and "
                "replacement style."
            ),
        ),
        WireName("redactPII"),
    ]
    profile: Optional[BrowserProfile] = Field(
        None,
        description="Persistent browser storage across scrape and interact sessions.",
    )
    threat_protection: Optional[ThreatProtectionOverride] = Field(
        None,
        description="Per-request threat protection override. Enterprise feature.",
    )
    audit_metadata: Optional[AuditMetadata] = Field(
        None,
        description=(
            "User attribution included with SIEM logging events when SIEM Logging "
            "is enabled for the organization."
        ),
    )

    @model_serializer(mode="wrap")
    def _redact_pii_on_the_wire(self, handler):
        """``redact_pii`` camelCases to ``redactPii``; the API documents ``redactPII``.

        Nested scrape options are converted with the factory camelCase only —
        ``WireName`` is applied at the top-level request schema — so the dump
        has to spell the key before conversion runs.
        """
        data = handler(self)
        if isinstance(data, dict) and "redact_pii" in data:
            data["redactPII"] = data.pop("redact_pii")
        return data


class ScrapeOptionsMixin(PackModel):
    """Scrape option fields merged at the top level of scrape and batch scrape bodies."""

    formats: Annotated[
        Optional[List[Union[FormatType, Format]]],
        Field(
            None,
            description="Output formats to include in the response.",
        ),
        Body(),
        Gloss("Strings or objects. The server applies markdown when this is absent."),
    ]
    only_main_content: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Only return the main content of the page excluding headers, navs, footers, etc."
            ),
        ),
        Body(),
        ServerDefault(True),
    ]
    only_clean_content: Annotated[
        Optional[bool],
        Field(
            None,
            description="Beta.",
        ),
        Body(),
        Gloss(
            "LLM pass over markdown to remove residual boilerplate that onlyMainContent can miss."
        ),
    ]
    include_tags: Annotated[
        Optional[List[str]], Field(None, description="Tags to include in the output."), Body()
    ]
    exclude_tags: Annotated[
        Optional[List[str]], Field(None, description="Tags to exclude from the output."), Body()
    ]
    max_age: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Returns a cached version of the page if it is younger than this age in"
                " milliseconds."
            ),
        ),
        Body(),
        ServerDefault(172800000),
    ]
    min_age: Annotated[
        Optional[int],
        Field(
            None,
            description="When set, the request only checks the cache and never triggers a fresh scrape.",
        ),
        Body(),
    ]
    headers: Annotated[
        Optional[Dict[str, str]],
        Field(None, description="Headers to send with the request."),
        Body(),
    ]
    wait_for: Annotated[
        Optional[int],
        Field(
            None,
            description="Specify a delay in milliseconds before fetching the content.",
        ),
        Body(),
        ServerDefault(0),
    ]
    mobile: Annotated[
        Optional[bool],
        Field(None, description="Emulate scraping from a mobile device."),
        Body(),
    ]
    skip_tls_verification: Annotated[
        Optional[bool],
        Field(None, description="Skip TLS certificate verification when making requests."),
        Body(),
    ]
    timeout: Annotated[
        Optional[int],
        Field(
            None,
            ge=1000,
            le=300000,
            description="Timeout in milliseconds.",
        ),
        Body(),
        ServerDefault(60000),
    ]
    parsers: Annotated[
        Optional[List[ParserItem]],
        Field(
            None,
            description=(
                "Controls how files are processed during scraping. Each item is a parser name "
                '(`"pdf"` or `"image"`) or a parser object. Both parsers are on by default.'
            ),
        ),
        Body(),
    ]
    actions: Annotated[
        Optional[List[Action]],
        Field(None, description="Actions to perform on the page before grabbing the content."),
        Body(),
    ]
    location: Annotated[
        Optional[ScrapeLocation],
        Field(None, description="Location settings for the request."),
        Body(),
    ]
    remove_base64_images: Annotated[
        Optional[bool],
        Field(None, description="Removes all base64 images from the markdown output."),
        Body(),
    ]
    block_ads: Annotated[
        Optional[bool],
        Field(None, description="Enables ad-blocking and cookie popup blocking."),
        Body(),
    ]
    check_prompt_injection: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, scans the page content for prompt injection attempts before "
                "any LLM-backed format (such as json, summary or question) runs. Works with any "
                "format except rawBase64. If an injection is detected, the request fails with a "
                "403 and error code SCRAPE_PROMPT_INJECTION_DETECTED. Adds 4 credits when the "
                "check runs. If the check cannot scan all of the content, the scrape continues "
                "with a warning and the check is not billed."
            ),
        ),
        Body(),
    ]
    proxy: Annotated[
        Optional[Literal["basic", "enhanced", "auto"]],
        Field(None, description="Specifies the type of proxy to use."),
        Body(),
    ]
    store_in_cache: Annotated[
        Optional[bool],
        Field(
            None, description="If true, the page will be stored in the Firecrawl index and cache."
        ),
        Body(),
    ]
    lockdown: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Serve from cache only and never make an outbound request. On miss, "
                "returns 404 SCRAPE_LOCKDOWN_CACHE_MISS."
            ),
        ),
        Body(),
    ]
    redact_pii: Annotated[
        Optional[RedactPII],
        Field(
            None,
            description="Redact personally identifiable information from returned markdown.",
        ),
        Body(),
        WireName("redactPII"),
        Gloss("Pass true for defaults, or an object to tune it."),
    ]
    profile: Annotated[
        Optional[BrowserProfile],
        Field(None, description="Persistent browser storage across scrape and interact sessions."),
        Body(),
    ]
    threat_protection: Annotated[
        Optional[ThreatProtectionOverride],
        Field(None, description="Per-request threat protection override. Enterprise feature."),
        Body(),
    ]
    audit_metadata: Annotated[
        Optional[AuditMetadata],
        Field(
            None,
            description=(
                "User attribution included with SIEM logging events when SIEM is enabled."
            ),
        ),
        Body(),
    ]


class CrawlTargetOptions(PackModel):
    """Crawl options attached to a monitor crawl target."""

    limit: Optional[int] = Field(None, description="Maximum number of pages to crawl.")
    max_depth: Optional[int] = Field(None, description="Maximum crawl depth.")
    include_paths: Optional[List[str]] = Field(
        None, description="URL pathname regex patterns to include."
    )
    exclude_paths: Optional[List[str]] = Field(
        None, description="URL pathname regex patterns to exclude."
    )
