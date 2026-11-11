# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Request schemas for the elevenlabs api keys operations.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, List, Optional

from pydantic import Field

from charter.packs.elevenlabs.types.common import (
    BodyCreateServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysPostPermissions,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchAllowedIps,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchCharacterLimit,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchDubbingConcurrencyLimit,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchExpiresAtUnix,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchIsEnabled,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchMusicConcurrencyLimit,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchPermissions,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchThirdPartyDisableAllowed,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchTtsConcurrencyLimit,
)
from charter.types import Body, Path, Query, ServerDefault, Undocumented
from charter.types.model import PackModel

__all__ = [
    "ApiKeysListRequest",
    "ApiKeysCreateRequest",
    "ApiKeysDeleteRequest",
    "ApiKeysUpdateRequest",
    "ApiKeysDisableRequest",
    "WorkspaceApiKeysDisableRequest",
]


class ApiKeysListRequest(PackModel):
    """Get API keys

    Get all API keys for a service account

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    service_account_user_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The service account's user ID, as `service_accounts_list` or "
            "`service_accounts_create` returns it."
        ),
    ]


class ApiKeysCreateRequest(PackModel):
    """Create API key

    Create a new API key for a service account

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    service_account_user_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The service account's user ID, as `service_accounts_list` or "
            "`service_accounts_create` returns it."
        ),
    ]
    name: Annotated[
        str,
        Field(...),
        Body(),
        Undocumented("The name of the XI API key to use (used for identification purposes only)."),
    ]
    permissions: Annotated[
        BodyCreateServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysPostPermissions,
        Field(..., description="The permissions of the XI API."),
        Body(),
    ]
    character_limit: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "The character limit of the XI API key. If provided this will limit the"
                " usage of this api key to n characters per month where n is the chosen"
                " value. Requests that incur charges will fail after reaching this "
                "monthly limit."
            ),
        ),
        Body(),
    ]
    allowed_ips: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "List of IP addresses or CIDR ranges allowed to use this API key. Each "
                "entry may be a CIDR range (e.g. '10.0.0.0/24') or a bare IP address "
                "(normalized to /32 or /128). On create, omit or pass null to allow all"
                " IPs. On update, omit to leave the allowlist unchanged, or pass "
                '"clear" to remove it.'
            ),
        ),
        Body(),
    ]
    third_party_disable_allowed: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether the holder of this key may disable it via the self-disable "
                "endpoint. On create, omit or pass null to use the workspace's default "
                "(enabled for non-Enterprise plans, disabled for Enterprise plans). On "
                'update, omit to leave it unchanged, or pass "clear" to reset it to the'
                " workspace default. Only honored for workspaces with self-disable "
                "access enabled."
            ),
        ),
        Body(),
    ]
    tts_concurrency_limit: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Maximum concurrent text-to-speech/speech-to-speech requests for this "
                "API key. Only available for enterprise customers."
            ),
        ),
        Body(),
    ]
    dubbing_concurrency_limit: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Maximum concurrent dubbing requests for this API key. Only available "
                "for enterprise customers."
            ),
        ),
        Body(),
    ]
    music_concurrency_limit: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Maximum concurrent music generation requests for this API key. Only "
                "available for enterprise customers."
            ),
        ),
        Body(),
    ]
    expires_at_unix: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Unix timestamp (in seconds) after which this API key stops working. "
                "When set, it must be at least 15 minutes and at most 90 days in the "
                "future. On create, omit or pass null for a key that never expires. On "
                'update, omit to leave it unchanged, or pass "clear" to remove the '
                "expiry (never expires)."
            ),
        ),
        Body(),
    ]


class ApiKeysDeleteRequest(PackModel):
    """Delete API key

    Delete an existing API key for a service account

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    service_account_user_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The service account's user ID, as `service_accounts_list` or "
            "`service_accounts_create` returns it."
        ),
    ]
    api_key_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The API key's ID, as `api_keys_list` returns it."),
    ]


class ApiKeysUpdateRequest(PackModel):
    """Update API key

    Update an existing API key for a service account

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    service_account_user_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The service account's user ID, as `service_accounts_list` or "
            "`service_accounts_create` returns it."
        ),
    ]
    api_key_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The API key's ID, as `api_keys_list` returns it."),
    ]
    is_enabled: Annotated[
        Optional[
            BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchIsEnabled
        ],
        Field(None, description="Whether to enable or disable the API key."),
        Body(),
        ServerDefault("no_update"),
    ]
    name: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The name of the XI API key to use (used for identification purposes only)."
            ),
        ),
        Body(),
    ]
    permissions: Annotated[
        Optional[
            BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchPermissions
        ],
        Field(None, description="The permissions of the XI API."),
        Body(),
        ServerDefault("no_update"),
    ]
    character_limit: Annotated[
        Optional[
            BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchCharacterLimit
        ],
        Field(
            None,
            description=(
                "The character limit of the XI API key. If provided this will limit the"
                " usage of this api key to n characters per month where n is the chosen"
                " value. Requests that incur charges will fail after reaching this "
                "monthly limit."
            ),
        ),
        Body(),
        ServerDefault("no_update"),
    ]
    allowed_ips: Annotated[
        Optional[
            BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchAllowedIps
        ],
        Field(
            None,
            description=(
                "List of IP addresses or CIDR ranges allowed to use this API key. Each "
                "entry may be a CIDR range (e.g. '10.0.0.0/24') or a bare IP address "
                "(normalized to /32 or /128). On create, omit or pass null to allow all"
                " IPs. On update, omit to leave the allowlist unchanged, or pass "
                '"clear" to remove it.'
            ),
        ),
        Body(),
        ServerDefault("no_update"),
    ]
    third_party_disable_allowed: Annotated[
        Optional[
            BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchThirdPartyDisableAllowed
        ],
        Field(
            None,
            description=(
                "Whether the holder of this key may disable it via the self-disable "
                "endpoint. On create, omit or pass null to use the workspace's default "
                "(enabled for non-Enterprise plans, disabled for Enterprise plans). On "
                'update, omit to leave it unchanged, or pass "clear" to reset it to the'
                " workspace default. Only honored for workspaces with self-disable "
                "access enabled."
            ),
        ),
        Body(),
    ]
    tts_concurrency_limit: Annotated[
        Optional[
            BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchTtsConcurrencyLimit
        ],
        Field(
            None,
            description=(
                "Maximum concurrent text-to-speech/speech-to-speech requests for this "
                "API key. Only available for enterprise customers."
            ),
        ),
        Body(),
        ServerDefault("no_update"),
    ]
    dubbing_concurrency_limit: Annotated[
        Optional[
            BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchDubbingConcurrencyLimit
        ],
        Field(
            None,
            description=(
                "Maximum concurrent dubbing requests for this API key. Only available "
                "for enterprise customers."
            ),
        ),
        Body(),
        ServerDefault("no_update"),
    ]
    music_concurrency_limit: Annotated[
        Optional[
            BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchMusicConcurrencyLimit
        ],
        Field(
            None,
            description=(
                "Maximum concurrent music generation requests for this API key. Only "
                "available for enterprise customers."
            ),
        ),
        Body(),
        ServerDefault("no_update"),
    ]
    expires_at_unix: Annotated[
        Optional[
            BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchExpiresAtUnix
        ],
        Field(
            None,
            description=(
                "Unix timestamp (in seconds) after which this API key stops working. "
                "When set, it must be at least 15 minutes and at most 90 days in the "
                "future. On create, omit or pass null for a key that never expires. On "
                'update, omit to leave it unchanged, or pass "clear" to remove the '
                "expiry (never expires)."
            ),
        ),
        Body(),
        ServerDefault("no_update"),
    ]


class ApiKeysDisableRequest(PackModel):
    """Disable Service Account Api Key

    Disable an existing API key for a service account without changing its other settings.
    This stays available after a workspace downgrades off a plan that includes service
    accounts. Turning the key back on still requires that plan.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    service_account_user_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented(
            "The service account's user ID, as `service_accounts_list` or "
            "`service_accounts_create` returns it."
        ),
    ]
    api_key_id: Annotated[
        str,
        Field(...),
        Path(),
        Undocumented("The API key's ID, as `api_keys_list` returns it."),
    ]


class WorkspaceApiKeysDisableRequest(PackModel):
    """Disable API key

    Disable the API key used to authenticate this request. Requires the query parameter
    `api_key_name=self` as an explicit confirmation.

    API Reference: https://elevenlabs.io/docs/openapi/api-reference-2.json
    """

    api_key_name: Annotated[
        str,
        Field(
            ...,
            description=(
                "Must be set to `self` to disable the API key used to authenticate this"
                " request. Required as an explicit confirmation to avoid accidentally "
                "disabling the wrong key."
            ),
        ),
        Query(),
    ]
