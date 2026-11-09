# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Slack — ten tools over the Slack Web API.

    from charter.auth import StaticTokenProvider
    from charter.packs import slack

    slack.configure(StaticTokenProvider(bot_token))   # xoxb-...
    await slack.chat_post_message.ainvoke(channel="C123ABC456", text="Deploy finished")

``configure()`` is optional if ``$SLACK_BOT_TOKEN`` is set.

Three things about Slack that this pack absorbs so you do not have to:

**Failure arrives as HTTP 200.** Slack answers a rejected call with ``200 OK`` and
``{"ok": false, "error": "channel_not_found"}``. That is declared once, as
:data:`SLACK_ENVELOPE` on the factory, and the runtime enforces it on every call —
so a Slack failure raises the same ``CredentialError`` / ``APIError`` as any other
API, and there is no per-tool step anyone can forget.

**Rate limits are tiered, not metered.** Slack does not charge quota units per
call the way Google does; each method sits in a tier with a requests-per-minute
allowance. ``quota_cost`` is therefore left unset — a fabricated number would be
worse than none — and each tool records its tier in a comment below.

**Everything is snake_case**, so both body and query casing are ``"snake"``.

Not modelled: response objects. Slack's request schemas are flat argument lists
rather than the resource-shaped bodies Gmail uses, so there is no request type
that needs a ``Message`` or ``Channel`` model. Response shaping is handled by the
trimming handlers in :mod:`~charter.packs.slack.response_handlers`.
"""

from __future__ import annotations

from charter.auth import CredentialProvider, Kind, ScopeRefusal, Unavailable, scopes_for
from charter.factories import oauth_tool_factory
from charter.packs._config import DeferredCredentialProvider
from charter.packs.slack.response_handlers import (
    extract_channel,
    extract_channels,
    extract_message_reactions,
    extract_messages,
    extract_post_result,
    extract_scheduled_message,
    extract_search_results,
    extract_user,
    extract_users,
)
from charter.packs.slack.types import (
    ChatDeleteRequest,
    ChatPostEphemeralRequest,
    ChatPostMessageRequest,
    ChatScheduleMessageRequest,
    ChatUpdateRequest,
    ConversationsCreateRequest,
    ConversationsHistoryRequest,
    ConversationsInviteRequest,
    ConversationsJoinRequest,
    ConversationsListRequest,
    ConversationsOpenRequest,
    ConversationsRepliesRequest,
    ReactionsAddRequest,
    ReactionsGetRequest,
    ReactionsRemoveRequest,
    SearchMessagesRequest,
    UsersInfoRequest,
    UsersListRequest,
)
from charter.tool import Tool
from charter.types.envelope import Envelope
from charter.types.pagination import Pagination

BASE_URL = "https://slack.com/api/"
QUOTA_DOC_URL = "https://docs.slack.dev/apis/web-api/rate-limits"

# Slack does not version its Web API, and publishes no machine-readable spec of
# it: slackapi/slack-api-specs was archived in 2021 and describes the API as it
# was in October 2020. This pack is built from the reference at
# https://docs.slack.dev/reference/methods, and checking it means reading that.
API_VERSION = None
SPEC_URL = None

# Slack issues two kinds of token, and an app asks for each one's scopes in its
# own list: bot scopes in the authorize URL's `scope`, user scopes in
# `user_scope`. A user token acts as the person who installed the app.
BOT = Kind(
    "bot",
    provider="slack",
    default=True,
    description="A bot token (xoxb-), whose scopes go in the authorize URL's `scope`.",
)
USER = Kind(
    "user",
    provider="slack",
    description=(
        "A user token (xoxp-), which acts as the person who installed the app; its "
        "scopes go in `user_scope`."
    ),
)

# Each method page lists the scopes for each kind of token, one per kind of
# conversation, any of which lets the call through for that kind; so a tool
# that reaches public and private channels alike declares one of each. Where
# several would do, it is the narrowest: channels:manage would also let
# conversations.invite through, but it can archive and rename as well. Read
# from docs.slack.dev/reference/methods, 2026-10-24.
CHAT = ["chat:write"]
READ_CHANNELS = ["channels:read", "groups:read", "im:read", "mpim:read"]
READ_HISTORY = ["channels:history", "groups:history", "im:history", "mpim:history"]
READ_USERS = ["users:read"]
WRITE_REACTIONS = ["reactions:write"]
READ_REACTIONS = ["reactions:read"]
OPEN_DMS = ["im:write", "mpim:write"]
CREATE_CHANNELS = ["channels:manage", "groups:write"]
INVITE_TO_CHANNELS = ["channels:write.invites", "groups:write.invites"]
JOIN_CHANNELS = ["channels:join"]
SEARCH = ["search:read"]

# What the reading, posting and reacting tools need between them.
CORE = CHAT + READ_CHANNELS + READ_HISTORY + READ_USERS + WRITE_REACTIONS


def _scopes(bot, user=None):
    """A tool's scopes under each kind of token: the same for both on most of
    Slack's methods, so ``user`` is given only where its page lists others."""
    return {BOT: bot, USER: bot if user is None else user}


# Slack reports failure as 200 OK with {"ok": false, "error": "..."}. Declared
# once here; the runtime enforces it on every tool built from the factory below,
# so there is no per-tool step to forget.
# https://docs.slack.dev/reference/methods/chat.postmessage#errors
SLACK_ENVELOPE = Envelope(
    ok_field="ok",
    error_field="error",
    # The token itself is refused: drop it, so a renewing provider fetches another.
    credential_errors={
        "invalid_auth",
        "not_authed",
        "token_revoked",
        "token_expired",
        "account_inactive",
    },
    # The token works and may not do this. A refresh returns the same grant, so
    # the token is kept; the fix is a scope, a different token, or an admin.
    # missing_scope and not_allowed_token_type are SLACK_REFUSALS', below.
    permission_errors={
        "no_permission",
        "ekm_access_denied",
        "org_login_required",
    },
    detail_fields=("needed", "warning"),
)

# A grant without the scope, and a token of the wrong kind, both come back as
# 200 with ok:false. Slack names the missing scope in `needed`; for the wrong
# kind it names nothing, and the tool's own declaration for the other kind says
# what to ask for. https://docs.slack.dev/reference/methods/search.messages#errors
SLACK_REFUSALS = (
    ScopeRefusal(
        status=200,
        signal=r'"error"\s*:\s*"missing_scope"',
        needed_field="needed",
        alternatives=False,
    ),
    ScopeRefusal(status=200, signal=r'"error"\s*:\s*"not_allowed_token_type"', kind=USER),
)

# Slack pages with an opaque cursor in response_metadata, and sends "" on the
# last page -- which is why an empty cursor must not count as another page.
# https://docs.slack.dev/apis/web-api/pagination
SLACK_PAGINATION = Pagination(
    cursor_field="response_metadata.next_cursor",
    cursor_param="cursor",
    more_field="has_more",
)

_credentials = DeferredCredentialProvider("slack", env_var="SLACK_BOT_TOKEN")


def configure(credential_provider: CredentialProvider) -> None:
    """Point this pack's tools at a credential provider."""
    _credentials.configure(credential_provider)


_slack = oauth_tool_factory(
    pack="slack",
    base_url=BASE_URL,
    provider="slack",
    credential_provider=_credentials,
    # Slack is snake_case on the wire, in both directions.
    body_case="snake",
    query_case="snake",
    quota_doc_url=QUOTA_DOC_URL,
    envelope=SLACK_ENVELOPE,
    scope_refusals=SLACK_REFUSALS,
    # Pagination is a property of a list endpoint, not of the API: declaring it
    # on the factory labels every retrieve and write with a cursor parameter
    # they do not accept. It is declared per tool below.
)

# ---------- chat ----------

chat_post_message = _slack(  # rate limit: special tier, ~1 message/sec/channel
    name="chat_post_message",
    scopes_override=_scopes(CHAT),
    args_schema=ChatPostMessageRequest,
    method="POST",
    url_template="chat.postMessage",
    description=(
        "Send a message to a Slack channel, private group, or DM. Provide `text` "
        "for a plain message; set `thread_ts` to reply inside an existing thread."
    ),
    action_label="Sends a Slack message.",
    response_handler=extract_post_result,
)

chat_update = _slack(  # rate limit: Tier 3
    name="chat_update",
    scopes_override=_scopes(CHAT),
    args_schema=ChatUpdateRequest,
    method="POST",
    url_template="chat.update",
    description=(
        "Update an existing Slack message. Only messages posted by the "
        "authenticated bot or user can be updated."
    ),
    action_label="Edits a Slack message.",
    response_handler=extract_post_result,
)

chat_delete = _slack(  # rate limit: Tier 3
    name="chat_delete",
    scopes_override=_scopes(CHAT),
    args_schema=ChatDeleteRequest,
    method="POST",
    url_template="chat.delete",
    description=("Delete a Slack message. A bot token may only delete messages that bot posted."),
    action_label="Deletes a Slack message.",
)

# ---------- conversations ----------

conversations_list = _slack(  # rate limit: Tier 2
    name="conversations_list",
    scopes_override=_scopes(READ_CHANNELS),
    args_schema=ConversationsListRequest,
    method="GET",
    url_template="conversations.list",
    description=(
        "List channels in the workspace. Use this to resolve a channel name to the "
        "channel ID that every other Slack tool expects."
    ),
    action_label="Lists Slack channels.",
    response_handler=extract_channels,
    pagination_override=SLACK_PAGINATION,
)

conversations_history = _slack(  # rate limit: Tier 3
    name="conversations_history",
    scopes_override=_scopes(READ_HISTORY),
    args_schema=ConversationsHistoryRequest,
    method="GET",
    url_template="conversations.history",
    description="Fetch recent messages from a Slack channel.",
    action_label="Reads a Slack channel.",
    response_handler=extract_messages,
    pagination_override=SLACK_PAGINATION,
)

conversations_replies = _slack(  # rate limit: Tier 3
    name="conversations_replies",
    scopes_override=_scopes(READ_HISTORY),
    args_schema=ConversationsRepliesRequest,
    method="GET",
    url_template="conversations.replies",
    description=(
        "Fetch a thread of messages. Pass the parent message's `ts` as the thread identifier."
    ),
    action_label="Reads a Slack thread.",
    response_handler=extract_messages,
    pagination_override=SLACK_PAGINATION,
)

# ---------- users ----------

users_list = _slack(  # rate limit: Tier 2
    name="users_list",
    scopes_override=_scopes(READ_USERS),
    args_schema=UsersListRequest,
    method="GET",
    url_template="users.list",
    description=(
        "List members of the workspace. Use this to resolve a person's name to the "
        "user ID that Slack mentions and filters expect."
    ),
    action_label="Lists Slack members.",
    response_handler=extract_users,
    pagination_override=SLACK_PAGINATION,
)

users_info = _slack(  # rate limit: Tier 4
    name="users_info",
    scopes_override=_scopes(READ_USERS),
    args_schema=UsersInfoRequest,
    method="GET",
    url_template="users.info",
    description="Get profile information about a single Slack user.",
    action_label="Looks up a Slack user.",
    response_handler=extract_user,
)

# ---------- reactions ----------

reactions_add = _slack(  # rate limit: Tier 3
    name="reactions_add",
    scopes_override=_scopes(WRITE_REACTIONS),
    args_schema=ReactionsAddRequest,
    method="POST",
    url_template="reactions.add",
    description="Add an emoji reaction to a Slack message.",
    action_label="Reacts to a Slack message.",
)

# ---------- search ----------

# search.messages is user-token only (search:read). A bot token gets
# not_allowed_token_type, which SLACK_REFUSALS raises as InsufficientScope for
# slack.USER, and scopes_for() refuses to build a bot grant for it.
search_messages = _slack(  # rate limit: Tier 2
    name="search_messages",
    scopes_override=_scopes([Unavailable("search.messages takes a user token only")], user=SEARCH),
    args_schema=SearchMessagesRequest,
    method="GET",
    url_template="search.messages",
    description=(
        "Search messages across the workspace. Supports Slack search modifiers such "
        "as 'in:#channel', 'from:@user' and 'after:YYYY-MM-DD'. Requires a user "
        "token with the search:read scope — a bot token cannot call this."
    ),
    action_label="Searches Slack messages.",
    pagination_override=SLACK_PAGINATION,
    response_handler=extract_search_results,
)


# ---------- reaching a person ----------

conversations_open = _slack(  # rate limit: Tier 4
    name="conversations_open",
    scopes_override=_scopes(OPEN_DMS),
    args_schema=ConversationsOpenRequest,
    method="POST",
    url_template="conversations.open",
    description=(
        "Open a direct message with one person, or a group message with up to "
        "eight. The channel id for a following `chat_post_message` comes back at "
        "`channel.id`. Opening the same conversation twice returns the existing "
        "one rather than making another."
    ),
    action_label="Opens a Slack direct message.",
    response_handler=extract_channel,
)

conversations_create = _slack(  # rate limit: Tier 2
    name="conversations_create",
    scopes_override=_scopes(CREATE_CHANNELS, user=["channels:write", "groups:write"]),
    args_schema=ConversationsCreateRequest,
    method="POST",
    url_template="conversations.create",
    description="Create a channel. Slack refuses a name that is already taken.",
    action_label="Creates a Slack channel.",
    response_handler=extract_channel,
)

conversations_invite = _slack(  # rate limit: Tier 3
    name="conversations_invite",
    scopes_override=_scopes(INVITE_TO_CHANNELS),
    args_schema=ConversationsInviteRequest,
    method="POST",
    url_template="conversations.invite",
    description=(
        "Add people to a channel. With `force` set, Slack adds everyone it can and "
        "reports the rest alongside a success, so read the result."
    ),
    action_label="Invites people to a Slack channel.",
    response_handler=extract_channel,
)

conversations_join = _slack(  # rate limit: Tier 3
    name="conversations_join",
    scopes_override=_scopes(JOIN_CHANNELS, user=["channels:write"]),
    args_schema=ConversationsJoinRequest,
    method="POST",
    url_template="conversations.join",
    description=(
        "Join a public channel. Joining one the bot is already in succeeds with a warning."
    ),
    action_label="Joins a Slack channel.",
    response_handler=extract_channel,
)

# ---------- messages nobody else sees, and messages sent later ----------

chat_post_ephemeral = _slack(  # rate limit: Tier 4
    name="chat_post_ephemeral",
    scopes_override=_scopes(CHAT),
    args_schema=ChatPostEphemeralRequest,
    method="POST",
    url_template="chat.postEphemeral",
    description=(
        "Post a message only one person in a channel can see, and which vanishes "
        "when they reload. The response carries `message_ts` and nothing else."
    ),
    action_label="Posts a Slack message only one person sees.",
)

chat_schedule_message = _slack(  # rate limit: Tier 3
    name="chat_schedule_message",
    scopes_override=_scopes(CHAT),
    args_schema=ChatScheduleMessageRequest,
    method="POST",
    url_template="chat.scheduleMessage",
    description=(
        "Schedule a message for later, up to 120 days ahead. The returned "
        "`scheduled_message_id` is what cancels it."
    ),
    action_label="Schedules a Slack message.",
    response_handler=extract_scheduled_message,
)

# ---------- taking a reaction back ----------

reactions_remove = _slack(  # rate limit: Tier 3
    name="reactions_remove",
    scopes_override=_scopes(WRITE_REACTIONS),
    args_schema=ReactionsRemoveRequest,
    method="POST",
    url_template="reactions.remove",
    description="Take an emoji reaction off a Slack message.",
    action_label="Removes a reaction from a Slack message.",
)

reactions_get = _slack(  # rate limit: Tier 3
    name="reactions_get",
    scopes_override=_scopes(READ_REACTIONS),
    args_schema=ReactionsGetRequest,
    method="GET",
    url_template="reactions.get",
    description=(
        "Read the reactions on a message. They come back nested under "
        "`message.reactions`, each with the users who reacted."
    ),
    action_label="Reads reactions on a Slack message.",
    response_handler=extract_message_reactions,
)


TOOLS: list[Tool] = [
    chat_post_message,
    chat_update,
    chat_delete,
    conversations_list,
    conversations_history,
    conversations_replies,
    users_list,
    users_info,
    reactions_add,
    reactions_remove,
    reactions_get,
    conversations_open,
    conversations_create,
    conversations_invite,
    conversations_join,
    chat_post_ephemeral,
    chat_schedule_message,
    search_messages,
]

# Everything a bot token needs for the whole pack, which is every tool but the
# one a bot token cannot call; and everything a user token needs for all of it.
SCOPES = scopes_for([tool for tool in TOOLS if tool is not search_messages])
USER_SCOPES = scopes_for(TOOLS, kind=USER)

__all__ = [
    "TOOLS",
    "configure",
    "BASE_URL",
    "SCOPES",
    "USER_SCOPES",
    "BOT",
    "USER",
    "QUOTA_DOC_URL",
    "API_VERSION",
    "SPEC_URL",
    "SLACK_ENVELOPE",
    "SLACK_REFUSALS",
    "SLACK_PAGINATION",
    "extract_messages",
    "extract_channels",
    "extract_users",
    "extract_user",
    "extract_channel",
    "extract_post_result",
    "extract_scheduled_message",
    "extract_message_reactions",
    "extract_search_results",
    "chat_post_message",
    "chat_update",
    "chat_delete",
    "conversations_list",
    "conversations_history",
    "conversations_replies",
    "users_list",
    "users_info",
    "reactions_add",
    "search_messages",
]
