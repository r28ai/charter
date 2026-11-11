# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.types import Body, Gloss, Path, Query, ServerDefault, Undocumented
from charter.types.model import PackModel

from .._common import PAGE_TOKEN_DESCRIPTION, USER_ID_DESCRIPTION
from .models import Message, MessageFormat


class MessagesListRequest(PackModel):
    """Input schema for Gmail `users.messages.list` endpoint.

    Lists the messages in the user's mailbox.

    API Reference: https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list
    """

    # Path parameter
    userId: Annotated[
        str,
        Field(
            "me",
            description=USER_ID_DESCRIPTION,
        ),
        Path(),
    ]

    # Query parameters
    maxResults: Annotated[
        Optional[int],
        Field(
            100,
            ge=1,
            le=500,
            description="Maximum number of messages to return. This field defaults to 100. The maximum allowed value for this field is 500.",
        ),
        Query(),
    ]
    pageToken: Annotated[
        Optional[str],
        Field(
            None,
            description=PAGE_TOKEN_DESCRIPTION,
        ),
        Query(),
    ]
    q: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Only return messages matching the specified query. Supports the same query format as the Gmail search box. "
                'For example, "from:someuser@example.com rfc822msgid:<somemsgid@example.com> is:unread". '
                "Parameter cannot be used when accessing the api using the gmail.metadata scope."
            ),
        ),
        Query(),
    ]
    labelIds: Annotated[
        Optional[List[str]],
        Field(
            None,
            description="Only return messages with labels that match all of the specified label IDs. Messages in a thread might have labels that other messages in the same thread don't have.",
        ),
        Query(),
    ]
    includeSpamTrash: Annotated[
        Optional[bool],
        Field(
            None,
            description="Include messages from SPAM and TRASH in the results.",
        ),
        Query(),
    ]


class MessagesGetRequest(PackModel):
    """Input schema for Gmail `users.messages.get` endpoint.

    Gets the specified message.

    API Reference: https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/get
    """

    # Path parameters
    userId: Annotated[
        str,
        Field(
            "me",
            description=USER_ID_DESCRIPTION,
        ),
        Path(),
    ]
    id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the message to retrieve. This ID is usually retrieved using messages.list. "
                "The ID is also contained in the result when a message is inserted (messages.insert) "
                "or imported (messages.import)."
            ),
        ),
        Path(),
    ]

    # Query parameters
    format: Annotated[
        Optional[MessageFormat],
        Field(
            None,
            description=(
                "The format to return the message in. `minimal`: Returns only email "
                "message ID and labels; does not return the email headers, body, or "
                "payload. `full`: Returns the full email message data with body content"
                " parsed in the `payload` field; the `raw` field is not used. Format "
                "cannot be used when accessing the api using the gmail.metadata scope. "
                "`raw`: Returns the full email message data with body content in the "
                "`raw` field as a base64url encoded string; the `payload` field is not "
                "used. Format cannot be used when accessing the api using the "
                "gmail.metadata scope. `metadata`: Returns only email message ID, "
                "labels, and email headers."
            ),
        ),
        Query(),
        ServerDefault("full"),
    ] = None
    metadataHeaders: Annotated[
        Optional[List[str]],
        Field(
            None,
            description="When given and format is `METADATA`, only include headers specified.",
        ),
        Query(),
        Gloss("Gmail ignores it under any other format."),
    ] = None


class MessagesAttachmentsGetRequest(PackModel):
    """Input schema for Gmail `users.messages.attachments.get` endpoint.

    Gets the specified message attachment.

    API Reference: https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments/get
    """

    # Path parameters
    userId: Annotated[
        str,
        Field(
            "me",
            description=USER_ID_DESCRIPTION,
        ),
        Path(),
    ]
    messageId: Annotated[
        str,
        Field(..., description="The ID of the message containing the attachment."),
        Path(),
    ]
    id: Annotated[
        str,
        Field(..., description="The ID of the attachment."),
        Path(),
    ]


class ClassificationLabelFieldValue(PackModel):
    """Field values for a classification label.

    API Reference: https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages#ClassificationLabelFieldValue
    """

    field_id: str = Field(
        ...,
        description=(
            "Required. The field ID for the Classification Label Value. Maps to the ID "
            "field of the Google Drive `Label.Field` object."
        ),
    )
    selection: Optional[str] = Field(
        None,
        description=(
            "Selection choice ID for the selection option. Should only be set if the field "
            "type is `SELECTION` in the Google Drive `Label.Field` object. Maps to the id "
            "field of the Google Drive `Label.Field.SelectionOptions` resource."
        ),
    )


class ClassificationLabelValue(PackModel):
    """Classification Labels applied to the email message.

    Classification Labels are different from Gmail inbox labels. Only used for
    Google Workspace accounts.

    API Reference: https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages#ClassificationLabelValue
    """

    label_id: str = Field(
        ...,
        description=(
            "Required. The canonical or raw alphanumeric classification label ID. Maps to "
            "the ID field of the Google Drive Label resource."
        ),
    )
    fields: Optional[List[ClassificationLabelFieldValue]] = Field(
        None, description="Field values for the given classification label ID."
    )


ADD_CLASSIFICATION_LABELS = (
    "A list of classification label values to add. If a Classification Label with the "
    "same label ID is already applied to the message, fields with existing field IDs will "
    "be updated and fields with new field IDs will be added. There's a limit of 20 "
    "Classification Label values per request. If the message is already classified and "
    "the final total number of Classification Label values exceeds the maximum allowed "
    "number of Classification Label values per message, the modification fails."
)


class ModifyMessageRequest(PackModel):
    """
    Request body for Gmail `users.messages.modify` endpoint.

    API Reference: https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/modify
    """

    add_label_ids: Optional[List[str]] = Field(
        None,
        max_length=100,
        description="A list of IDs of labels to add to this message. You can add up to 100 labels with each update.",
    )
    remove_label_ids: Optional[List[str]] = Field(
        None,
        max_length=100,
        description=(
            "A list IDs of labels to remove from this message. You can remove up to"
            " 100 labels with each update."
        ),
    )
    add_classification_labels: Optional[List[ClassificationLabelValue]] = Field(
        None, max_length=20, description=ADD_CLASSIFICATION_LABELS
    )
    remove_classification_label_ids: Optional[List[str]] = Field(
        None, description="A list of Classification Label values to remove from this message."
    )


class BatchModifyMessagesRequest(PackModel):
    """
    Request body for Gmail `users.messages.batchModify` endpoint.

    API Reference: https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/batchModify
    """

    ids: List[str] = Field(
        ...,
        max_length=1000,
        description="The IDs of the messages to modify. There is a limit of 1000 ids per request.",
    )
    add_label_ids: Optional[List[str]] = Field(
        None, description="A list of label IDs to add to messages."
    )
    remove_label_ids: Optional[List[str]] = Field(
        None, description="A list of label IDs to remove from messages."
    )
    add_classification_labels: Optional[List[ClassificationLabelValue]] = Field(
        None, max_length=20, description=ADD_CLASSIFICATION_LABELS
    )
    remove_classification_label_ids: Optional[List[str]] = Field(
        None, description="A list of Classification Label values to remove from messages."
    )


class MessagesModifyRequest(PackModel):
    """Input schema for Gmail `users.messages.modify` endpoint.

    Modifies the labels on the specified message.

    API Reference: https://developers.google.com/gmail/api/reference/rest/v1/users.messages/modify
    """

    # Path parameters
    userId: Annotated[
        str,
        Field(
            "me",
            description=USER_ID_DESCRIPTION,
        ),
        Path(),
    ]
    id: Annotated[
        str,
        Field(
            ...,
            description="The ID of the message to modify.",
        ),
        Path(),
    ]

    # Request body
    body: Annotated[
        ModifyMessageRequest,
        Field(...),
        Body(),
        Undocumented("The modify request body."),
    ]

    model_config = {
        "validate_assignment": True,
        "extra": "forbid",
    }


class MessagesBatchModifyRequest(PackModel):
    """Input schema for Gmail `users.messages.batchModify` endpoint.

    Modifies the labels on the specified messages.

    API Reference: https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/batchModify
    """

    # Path parameter
    userId: Annotated[
        str,
        Field(
            "me",
            description=USER_ID_DESCRIPTION,
        ),
        Path(),
    ]

    # Request body
    body: Annotated[
        BatchModifyMessagesRequest,
        Field(...),
        Body(),
        Undocumented("The batch modify request body."),
    ]

    model_config = {
        "validate_assignment": True,
        "extra": "forbid",
    }


class MessagesSendRequest(PackModel):
    """Input schema for Gmail `users.messages.send`.

    This mirrors the Message resource with minimal required fields. The API accepts
    a `raw` RFC-822 message string, but we expose both a `raw` field and a structured
    `message` for convenience. At least one of them must be provided.

    API Reference: https://developers.google.com/gmail/api/reference/rest/v1/users.messages/send
    """

    # Path parameter
    userId: Annotated[
        str,
        Field(
            "me",
            description=USER_ID_DESCRIPTION,
        ),
        Path(),
    ]

    # Request body (single Body field)
    body: Annotated[
        Message,
        Field(...),
        Body(),
        Undocumented("The email message data."),
    ]

    model_config = {
        "validate_assignment": True,
        "extra": "forbid",
    }
