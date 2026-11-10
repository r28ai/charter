# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs documents operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import KnowledgeBaseDependentType
from charter.types import Body, FromContext, Gloss, Path, Query, Upload
from charter.types.model import PackModel

__all__ = [
    "DocumentsCreateFromFileRequest",
    "DocumentsDeleteRequest",
    "DocumentsGetRequest",
    "DocumentsUpdateRequest",
    "DocumentsBulkDeleteRequest",
    "DocumentsCreateFromUrlRequest",
    "DocumentsCreateFromTextRequest",
    "DocumentsGetContentRequest",
    "DocumentsGetSourceFileUrlRequest",
    "DocumentsCreateFolderRequest",
    "DocumentsMoveRequest",
    "DocumentsBulkMoveRequest",
    "DocumentsGetAgentsRequest",
    "DocumentsGetBulkAgentsRequest",
]


class DocumentsDeleteRequest(PackModel):
    """Delete Knowledge Base Document Or Folder

    Delete a document or folder from the knowledge base.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    documentation_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The id of a document from the knowledge base. This is returned on "
                "document addition."
            ),
        ),
        Path(),
    ]
    force: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set to true, the document or folder will be deleted regardless of "
                "whether it is used by any agents and it will be removed from the "
                "dependent agents. For non-empty folders, this will also delete all "
                "child documents and folders."
            ),
        ),
        Query(),
        Gloss("Defaults to `false` when omitted."),
    ]


class DocumentsGetRequest(PackModel):
    """Get Documentation From Knowledge Base

    Get details about a specific documentation making up the agent's knowledge base

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    documentation_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The id of a document from the knowledge base. This is returned on "
                "document addition."
            ),
        ),
        Path(),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(None),
        Query(),
        Gloss("The id of an agent. This is returned on agent creation."),
    ]


class DocumentsUpdateRequest(PackModel):
    """Update Document

    Update the name and/or content of a document.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    documentation_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The id of a document from the knowledge base. This is returned on "
                "document addition."
            ),
        ),
        Path(),
    ]
    name: Annotated[
        Optional[str],
        Field(None, min_length=1, description="A custom, human-readable name for the document."),
        Body(),
    ]
    content: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Updated content for the document. Only supported for text documents, "
                "URL documents with auto-sync disabled, and file documents that are not"
                " synced from an external source."
            ),
        ),
        Body(),
    ]

    enable_auto_sync: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether the document or folder is refreshed automatically. Only "
                "applicable to URL documents, folders, and externally-synced files. "
                "Leave unset to keep the current value."
            ),
        ),
        Body(),
    ]
    auto_remove: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to automatically remove the document once its source is no "
                "longer available. Only applicable when auto-sync is enabled. Leave "
                "unset to keep the current value."
            ),
        ),
        Body(),
    ]
    minimum_frequency_days: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=180,
            description=(
                "Minimum frequency (in days) at which the document is refreshed. The "
                "actual interval may be shorter, never longer. Only applicable when "
                "auto-sync is enabled. Leave unset to keep the current value."
            ),
        ),
        Body(),
    ]
    tighten_only: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Folders only. When true, items already in the folder are only "
                "tightened to stay at least as strict as the folder, and keep any "
                "setting that is stricter than the folder's. When false, they are set "
                "to exactly the folder's auto-sync settings. Ignored for externally "
                "synced folders, whose contents always follow the folder's schedule."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]


class DocumentsBulkDeleteRequest(PackModel):
    """Bulk Delete Knowledge Base Documents

    Delete multiple documents or folders from the knowledge base. Each id succeeds or fails
    independently.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    document_ids: Annotated[
        List[str],
        Field(..., description="The ids of documents or folders from the knowledge base."),
        Body(),
    ]
    force: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set to true, documents or folders will be deleted regardless of "
                "whether they are used by any agents and will be removed from the "
                "dependent agents. For non-empty folders, this will also delete all "
                "child documents and folders."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]


class DocumentsCreateFromUrlRequest(PackModel):
    """Create Url Document

    Create a knowledge base document generated by scraping the given webpage.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    url: Annotated[
        str,
        Field(
            ...,
            description=(
                "URL to a page of documentation that the agent will have access to in "
                "order to interact with users."
            ),
        ),
        Body(),
    ]
    name: Annotated[
        Optional[str],
        Field(None, min_length=1, description="A custom, human-readable name for the document."),
        Body(),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If set, the created document or folder will be placed inside the given folder."
            ),
        ),
        Body(),
    ]
    enable_auto_sync: Annotated[
        Optional[bool],
        Field(None, description="Whether to enable auto-sync for this URL document."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    auto_remove: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to automatically remove the document if the URL becomes "
                "unavailable. Only applicable when auto-sync is enabled."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    minimum_frequency_days: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=180,
            description=(
                "Minimum frequency (in days) at which the document is refreshed. The "
                "actual interval may be shorter, never longer. Defaults to 7, tightened"
                " to the parent folder's frequency if that is stricter. Only applicable"
                " when auto-sync is enabled."
            ),
        ),
        Body(),
    ]


class DocumentsCreateFromTextRequest(PackModel):
    """Create Text Document

    Create a knowledge base document containing the provided text.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    text: Annotated[
        str,
        Field(..., description="Text content to be added to the knowledge base."),
        Body(),
    ]
    name: Annotated[
        Optional[str],
        Field(None, min_length=1, description="A custom, human-readable name for the document."),
        Body(),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If set, the created document or folder will be placed inside the given folder."
            ),
        ),
        Body(),
    ]


class DocumentsGetContentRequest(PackModel):
    """Get Document Content

    Get the entire content of a document from the knowledge base

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    documentation_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The id of a document from the knowledge base. This is returned on "
                "document addition."
            ),
        ),
        Path(),
    ]


class DocumentsGetSourceFileUrlRequest(PackModel):
    """Get Document Source File Url

    Get a signed URL to download the original source file of a file-type document from the
    knowledge base

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    documentation_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The id of a document from the knowledge base. This is returned on "
                "document addition."
            ),
        ),
        Path(),
    ]


class DocumentsCreateFolderRequest(PackModel):
    """Create Folder

    Create a folder used for grouping documents together.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    name: Annotated[
        str,
        Field(..., min_length=1, description="A custom, human-readable name for the document."),
        Body(),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If set, the created document or folder will be placed inside the given folder."
            ),
        ),
        Body(),
    ]
    enable_auto_sync: Annotated[
        Optional[bool],
        Field(None, description="Whether to enable auto-sync for this URL document."),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    auto_remove: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to automatically remove the document if the URL becomes "
                "unavailable. Only applicable when auto-sync is enabled."
            ),
        ),
        Body(),
        Gloss("Defaults to `false` when omitted."),
    ]
    minimum_frequency_days: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=180,
            description=(
                "Minimum frequency (in days) at which the underlying eligible documents"
                " are refreshed. The actual interval may be shorter, never longer. "
                "Defaults to 7, tightened to the parent folder's frequency if that is "
                "stricter. Only applicable when auto-sync is enabled."
            ),
        ),
        Body(),
    ]


class DocumentsMoveRequest(PackModel):
    """Move Entity To Folder

    Moves the entity from one folder to another.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    document_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The id of a document from the knowledge base. This is returned on "
                "document addition."
            ),
        ),
        Path(),
    ]
    move_to: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The folder to move the entities to. If not set, the entities will be "
                "moved to the root folder."
            ),
        ),
        Body(envelop=True),
    ]


class DocumentsBulkMoveRequest(PackModel):
    """Bulk Move Entities To Folder

    Moves multiple entities from one folder to another.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    document_ids: Annotated[
        List[str],
        Field(..., description="The ids of documents or folders from the knowledge base."),
        Body(),
    ]
    move_to: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The folder to move the entities to. If not set, the entities will be "
                "moved to the root folder."
            ),
        ),
        Body(),
    ]


class DocumentsGetAgentsRequest(PackModel):
    """Get Dependent Agents List

    Get a list of agents depending on this knowledge base document

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    documentation_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The id of a document from the knowledge base. This is returned on "
                "document addition."
            ),
        ),
        Path(),
    ]
    dependent_type: Annotated[
        Optional[KnowledgeBaseDependentType],
        Field(None, description="Type of dependent agents to return."),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many documents to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]


class DocumentsGetBulkAgentsRequest(PackModel):
    """Get Dependent Agents For Multiple Documents

    Get a list of agents depending on any of the given knowledge base documents.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    dependent_type: Annotated[
        Optional[KnowledgeBaseDependentType],
        Field(None, description="Type of dependent agents to return."),
        Query(),
    ]
    page_size: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=100,
            description=(
                "How many documents to return at maximum. Can not exceed 100, defaults to 30."
            ),
        ),
        Query(),
    ]
    cursor: Annotated[
        Optional[str],
        Field(None, description="Used for fetching next page. Cursor is returned in the response."),
        Query(),
    ]
    document_ids: Annotated[
        List[str],
        Field(..., description="The ids of documents or folders from the knowledge base."),
        Body(envelop=True),
    ]


class DocumentsCreateFromFileRequest(PackModel):
    """Create File Document

    Create a knowledge base document generated form the uploaded file.

    API Reference:
    /private/tmp/claude-501/-Users-nathanqueme-Desktop-charter/61b0fca3-a577-4b83-8611-f536f991f57c/scratchpad/api-reference-2.json
    """

    file: Annotated[
        Upload,
        Field(
            ...,
            description=(
                "Documentation that the agent will have access to in order to interact with users."
            ),
        ),
        Body(),
        FromContext(),
    ]
    name: Annotated[
        Optional[str],
        Field(None, min_length=1, description="A custom, human-readable name for the document."),
        Body(),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If set, the created document or folder will be placed inside the given folder."
            ),
        ),
        Body(),
    ]
