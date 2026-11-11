# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Request schemas for Tavily research endpoints.

API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/research
"""

from __future__ import annotations

from typing import Annotated, Dict, List, Literal, Optional

from pydantic import ConfigDict, Field, model_serializer, model_validator

from charter.packs.tavily.types.common import (
    CitationFormat,
    OutputLength,
    ResearchModel,
)
from charter.types import Body, Gloss, Path, Query, ServerDefault, WireName
from charter.types.model import PackModel, resolve_forward_refs

__all__ = [
    "ResearchCreateRequest",
    "ResearchGetRequest",
    "OutputSchemaProperty",
    "OutputSchema",
    "ResearchFile",
]

OutputSchemaPropertyType = Literal["object", "string", "integer", "number", "array"]


class OutputSchemaProperty(PackModel):
    """One property in a research ``output_schema``.

    API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/research
    """

    type: OutputSchemaPropertyType = Field(
        ...,
        description=(
            "The type of the property. Must be one of: object, string, integer, number, or array."
        ),
    )
    description: Annotated[
        Optional[str],
        Field(
            None,
            description="A description of the property.",
        ),
        Gloss("Required on top-level properties; optional on nested `items`."),
    ] = None
    properties: Optional[Dict[str, OutputSchemaProperty]] = Field(
        None,
        description=("Required when type is 'object'. Recursive definition of object properties."),
    )
    items: Optional[OutputSchemaProperty] = Field(
        None,
        description="Required when type is 'array'. Defines the schema for array items.",
    )

    @model_validator(mode="after")
    def _shape_matches_type(self) -> OutputSchemaProperty:
        if self.type == "object" and not self.properties:
            raise ValueError("output_schema properties with type `object` require `properties`.")
        if self.type == "array" and self.items is None:
            raise ValueError("output_schema properties with type `array` require `items`.")
        return self


class OutputSchema(PackModel):
    """JSON Schema defining structured research output.

    API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/research
    """

    properties: Dict[str, OutputSchemaProperty] = Field(
        ...,
        description=(
            "An object containing property definitions. Each key is a property "
            "name, and each value is a property schema."
        ),
    )
    required: Optional[List[str]] = Field(
        None,
        description=(
            "An array of property names that are required. At least one key from "
            "the properties object must be included."
        ),
    )

    @model_validator(mode="after")
    def _top_level_properties_are_described(self) -> OutputSchema:
        """Tavily requires a `description` on each top-level property, as its spec
        and the field's own text say; nested `items` may go without one."""
        missing = sorted(n for n, p in self.properties.items() if not p.description)
        if missing:
            raise ValueError(
                f"each top-level output_schema property needs a description: {', '.join(missing)}"
            )
        return self


class ResearchFile(PackModel):
    """A file attached as an additional research source.

    API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/research
    """

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(
        ..., description="The filename, including its extension (`.txt`, `.md`, or `.json`)."
    )
    data: str = Field(..., description="Base64-encoded file contents.")
    type_: Annotated[
        Optional[Literal["base64"]],
        Field(
            None,
            alias="type",
            description="The encoding of the `data` field.",
        ),
        WireName("type"),
        ServerDefault("base64"),
    ] = None

    @model_serializer(mode="wrap")
    def _type_on_the_wire(self, handler):
        data = handler(self)
        if "type_" in data:
            data["type"] = data.pop("type_")
        return data

    @model_validator(mode="after")
    def _allowed_extension(self) -> ResearchFile:
        lower = self.name.lower()
        if not lower.endswith((".txt", ".md", ".json")):
            raise ValueError("name must end with .txt, .md, or .json")
        return self


class ResearchCreateRequest(PackModel):
    """Create an async research task that searches, analyzes sources, and generates a cited report.

    Poll results with ``research_get``. SSE streaming via ``stream=true`` is not
    exposed as a tool because the response is not JSON.

    API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/research
    """

    input: Annotated[
        str,
        Field(..., description="Research task or question."),
        Body(),
    ]
    model: Annotated[
        Optional[ResearchModel],
        Field(
            None,
            description=(
                'The model used by the research agent. "mini" is optimized for '
                "targeted, efficient research and works best for narrow or well-scoped "
                "questions."
            ),
        ),
        Body(),
        ServerDefault("auto"),
    ]
    output_schema: Annotated[
        Optional[OutputSchema],
        Field(
            None,
            description=(
                "A JSON Schema object that defines the structure of the research "
                "output. When provided, the research response will be structured to "
                "match this schema, ensuring a predictable and validated output shape."
            ),
        ),
        Body(),
    ]
    citation_format: Annotated[
        Optional[CitationFormat],
        Field(
            None,
            description="The format for citations in the research report.",
        ),
        Body(),
        ServerDefault("numbered"),
    ]
    include_domains: Annotated[
        Optional[List[str]],
        Field(
            None,
            max_length=20,
            description=(
                "Soft preference for sources. The research agent prioritizes these "
                "domains, but URLs from other domains can still appear in the final "
                "report."
            ),
        ),
        Body(),
    ]
    exclude_domains: Annotated[
        Optional[List[str]],
        Field(
            None,
            max_length=20,
            description=(
                "Hard blocklist. No URL from a listed domain or any of its subdomains "
                "appears in the response."
            ),
        ),
        Body(),
    ]
    output_length: Annotated[
        Optional[OutputLength],
        Field(
            None,
            description=(
                "Typed control over response size. Ranges are targets, not hard caps — "
                "individual responses can fall outside when the question requires it."
            ),
        ),
        Body(),
        ServerDefault("standard"),
    ]
    files: Annotated[
        Optional[List[ResearchFile]],
        Field(
            None,
            max_length=5,
            description=(
                "Attach files to the research request and the agent uses their contents"
                " as a source alongside the web. Each entry carries a filename and its "
                "base64-encoded contents."
            ),
        ),
        Body(),
    ]


class ResearchGetRequest(PackModel):
    """Retrieve the status and results of a research task.

    API Reference: https://docs.tavily.com/documentation/api-reference/endpoint/research-get
    """

    request_id: Annotated[
        str,
        Field(..., description="The unique identifier of the research task."),
        Path(),
        Gloss("Research task UUID returned by `research_create`."),
    ]
    include_usage: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to include credit usage information in the response.",
        ),
        Query(),
    ]


resolve_forward_refs(OutputSchemaProperty)
