# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0
"""
ElevenLabs — 373 tools over the ElevenLabs API: text to speech, speech to text,
voices, dubbing, music, sound effects, Studio, the ElevenAgents platform (agents,
conversations, knowledge bases, tools, phone numbers, batch calls, WhatsApp) and
the workspace itself.

    from charter.packs import elevenlabs

    elevenlabs.configure(api_key="...")
    voices = await elevenlabs.voices_search.ainvoke(search="narrator", page_size=10)
    transcript = await elevenlabs.speech_to_text_convert.ainvoke(
        {"model_id": "scribe_v2", "diarize": True},
        context={"file": Upload(recording, "call.mp3", "audio/mpeg")},
    )

``configure()`` is optional if ``$ELEVENLABS_API_KEY`` is set. The key travels in
ElevenLabs' ``xi-api-key`` header; ``Authorization: Bearer`` is refused.

What the review found that the spec does not say:

**Two documents, and the one used.** ElevenLabs publishes ``api-reference.json``,
the ElevenAgents platform alone (193 operations under ``/v1/convai``), and
``api-reference-2.json``, the whole API (395 operations, those 193 among them). The
second keeps constraints the first drops — ``limit``'s ``exclusiveMinimum`` — and
is the one this was drafted from. The API host's own ``/openapi.json`` lists 83
more that no reference page documents (``/v1/smb``, ``/v1/productions``); they
are not here.

**The key is a parameter in the spec.** ``xi-api-key`` is declared on every
operation rather than as a security scheme, so it was drafted with
``--token-header``: it is the credential, and never a tool argument. The same goes
for speech to text's ``token``, a single-use token for browser clients.

**Failure is a status code**, with the reason in ``detail``: ``type``, ``code``,
``message``. A key restricted away from an endpoint, or a member whose workspace
role does not reach it, gets ``403 insufficient_permissions``, which raises
``InsufficientScope``. Keys can be restricted endpoint by endpoint, but neither the
spec nor the error names the permission an operation needs, so no tool declares
scopes.

**A file is the host's to pass.** Twenty-six operations take a file — speech to
text, instant voice cloning and voice edits, the voice changer, audio isolation,
forced alignment, music upload and stem separation, dubbing and Studio projects,
professional voice samples, avatars, hold audio, knowledge base and conversation
files, assets and Audio Native among them — and they are multipart. A model cannot
hold a recording, so each file field is ``FromContext()``: absent from the schema
the model fills in, and passed by the host as an ``Upload`` in ``context=``. Where
the API takes a URL instead (speech to text, dubbing projects), the model can
still give one and the host passes nothing.

The server is FastAPI, which shapes the body: a list is a repeated part
(``keyterms=a``, ``keyterms=b``), and an object or a list of them is one part
holding JSON — ``additional_formats`` arrives as ``[{"format": "txt"}]``, and the
bracketed spelling is ignored without an error. Both were checked against
ElevenLabs on 2026-11-02.

**The deprecated operations are not here.** ElevenLabs marks thirteen deprecated,
each with a replacement here, and two tools for one job make the model choose:
the legacy dubbing API (the ``dubbing_project_*`` tools replace it),
``voices_get_all`` (``voices_search``), uploading a knowledge base document
(``documents_create_from_file``, ``_from_url`` and ``_from_text``), simulating a conversation
(``tests_create`` and ``agents_run_tests``), ``text_to_voice_create_previews``
(``text_to_voice_design``), an MCP server's approval policy
(``mcp_servers_update``) and character usage
(``usage_get_usage_by_product_over_time``). Deprecated fields are withheld for the
same reason, with ``Mode("disabled")``.

**Nor are the streamed twins.** The ``/stream`` routes of text to speech, text to
dialogue, music, the voice changer, audio isolation and conversation simulation
return what the tool beside them returns, and Charter reads a response whole
either way.

**Audio comes back as bytes.** Text to speech, dialogue, music, sound effects, and
history and sample audio answer with the file, which arrives as
``{"raw_base64", "content_type", "size_bytes"}``. That is the host's to save or
play: handed to a model as it is, a few seconds of speech is tens of thousands of
tokens of base64.

**Names.** ElevenLabs' operation IDs are flat: five are ``audio_get`` through
``audio_get_5``. Each that collided is named for what it acts on —
``pvc_samples_audio_get``, ``samples_audio_get``, ``chapter_snapshots_list`` —
dubbing projects carry ``dubbing_`` so they do not read as Studio's ``projects_*``,
and the Flows generations carry ``flows_`` so they do not read as text to speech.
Eight names were shortened to fit a 64-character MCP tool name under a server
called ``charter``: ``text_to_dialogue_with_timestamps``, for one.

**Pages are cursors.** ``cursor`` takes ``next_cursor``, and ``has_more`` says
whether to continue. ``voices_search``, ``history_list`` and ``batch_calls_list``
name theirs differently and declare their own.

Known limits, named rather than hidden:

* **``null`` cannot be sent.** Charter omits an unset field, so what ElevenLabs
  clears with ``null`` — an LLM's ``temperature``, a ticket's assignee, an API key's
  ``allowed_ips`` — can be set through these tools but not cleared.
* **One region.** ``BASE_URL`` is ``api.elevenlabs.io``. The US, EU, India and
  Singapore data-residency hosts are not selectable.
* **The agent tools are large.** ``agents_create`` and ``agents_update`` are about
  255KB of schema each, because an agent's whole configuration is one request.
  Narrow them with ``tool.derived(keep=...)`` to what an agent should set.
* **A template run input nests one level.** The spec defines it as a value or a
  list of values, recursively; a port takes one list of values, so that is what is
  declared.

Drafted by ``scripts/openapi_to_pack.py`` from
https://elevenlabs.io/docs/openapi/api-reference-2.json, with ``--token-header
xi-api-key --cursor-param cursor --cursor-field next_cursor --more-field
has_more``, then reviewed by hand.
"""

from __future__ import annotations

from typing import Optional

from charter.auth import CredentialProvider, ScopeRefusal
from charter.factories import oauth_tool_factory
from charter.packs._config import DeferredCredentialProvider, configure_key_or_provider
from charter.packs.elevenlabs.types import (
    AccentsGetRequest,
    AgentDraftsDeleteRequest,
    AgentsCreateRequest,
    AgentsDeleteRequest,
    AgentsDuplicateRequest,
    AgentsGetRequest,
    AgentsListRequest,
    AgentsRunTestsRequest,
    AgentSummariesGetRequest,
    AgentsUpdateRequest,
    AnalysisRunEvaluationRequest,
    AnalysisRunRequest,
    ApiKeysCreateRequest,
    ApiKeysDeleteRequest,
    ApiKeysDisableRequest,
    ApiKeysListRequest,
    ApiKeysUpdateRequest,
    AssetsCreateRequest,
    AssetsDeleteRequest,
    AssetsGetRequest,
    AssetsListRequest,
    AudioEffectsGetCatalogRequest,
    AudioIsolationConvertRequest,
    AudioIsolationDeleteRequest,
    AudioIsolationListRequest,
    AudioNativeCreateRequest,
    AudioNativeGetSettingsRequest,
    AudioNativeUpdateContentFromUrlRequest,
    AudioNativeUpdateRequest,
    AuditLogsListRequest,
    AuthConnectionsCreateRequest,
    AuthConnectionsDeleteRequest,
    AuthConnectionsListRequest,
    AuthConnectionsUpdateRequest,
    AvatarCreateRequest,
    BatchCallsCancelRequest,
    BatchCallsCreateRequest,
    BatchCallsDeleteRequest,
    BatchCallsExportRequest,
    BatchCallsGetRequest,
    BatchCallsListRequest,
    BatchCallsRetryRequest,
    BranchesCreateRequest,
    BranchesGetRequest,
    BranchesListRequest,
    BranchesMergeRequest,
    BranchesPreviewMergeRequest,
    BranchesPreviewRebaseRequest,
    BranchesRebaseRequest,
    BranchesUpdateRequest,
    CaptchaGetRequest,
    CaptchaVerifyRequest,
    ChaptersConvertRequest,
    ChaptersCreateRequest,
    ChaptersDeleteRequest,
    ChaptersGetRequest,
    ChaptersListRequest,
    ChapterSnapshotsGetRequest,
    ChapterSnapshotsListRequest,
    ChapterSnapshotsStreamRequest,
    ChaptersUpdateRequest,
    ChunkGetRequest,
    ChunksListRequest,
    CollectionsAddVoiceRequest,
    CollectionsCreateRequest,
    CollectionsDeleteRequest,
    CollectionsGetRequest,
    CollectionsListRequest,
    CollectionsRemoveVoiceRequest,
    CollectionsUpdateRequest,
    CompositionPlanCreateRequest,
    ContentUpdateRequest,
    ConversationalAiRagIndexOverviewRequest,
    ConversationsAudioGetRequest,
    ConversationsDeleteRequest,
    ConversationsGetRequest,
    ConversationsGetSignedUrlRequest,
    ConversationsGetSipMessagesRequest,
    ConversationsGetSummaryRequest,
    ConversationsGetWebrtcTokenRequest,
    ConversationsListRequest,
    ConversationsResolveRequest,
    CrawlJobsCancelRequest,
    CrawlJobsCreateRequest,
    CrawlJobsGetRequest,
    CrawlJobsListRequest,
    DashboardSettingsGetRequest,
    DashboardSettingsUpdateRequest,
    DeploymentsCreateRequest,
    DeploymentsListRequest,
    DocumentComputeRagIndexRequest,
    DocumentRagIndexDeleteRequest,
    DocumentRagIndexesListRequest,
    DocumentRefreshRequest,
    DocumentsBulkDeleteRequest,
    DocumentsBulkMoveRequest,
    DocumentsCreateFolderRequest,
    DocumentsCreateFromFileRequest,
    DocumentsCreateFromTextRequest,
    DocumentsCreateFromUrlRequest,
    DocumentsDeleteRequest,
    DocumentsGetAgentsRequest,
    DocumentsGetBulkAgentsRequest,
    DocumentsGetContentRequest,
    DocumentsGetRequest,
    DocumentsGetSourceFileUrlRequest,
    DocumentsMoveRequest,
    DocumentsUpdateRequest,
    DocumentUpdateFileRequest,
    DraftsCreateRequest,
    DraftsDeleteRequest,
    DraftsGetRequest,
    DraftsUpdateRequest,
    DubbingProjectCreateRequest,
    DubbingProjectDeleteRequest,
    DubbingProjectGetRequest,
    DubbingProjectListRequest,
    EnvironmentsCreateRequest,
    EnvironmentsDeleteRequest,
    EnvironmentsListRequest,
    EnvironmentVariablesCreateRequest,
    EnvironmentVariablesDeleteRequest,
    EnvironmentVariablesGetRequest,
    EnvironmentVariablesListRequest,
    EnvironmentVariablesUpdateRequest,
    ExecutionsGetRequest,
    ExotelOutboundCallRequest,
    FeedbackCreateRequest,
    FilesCreateRequest,
    FilesDeleteRequest,
    FinetunesCreateRequest,
    FinetunesDeleteRequest,
    FinetunesGetRequest,
    FinetunesListRequest,
    FinetunesUpdateRequest,
    FlowsImageCreateRequest,
    FlowsImageGetRequest,
    FlowsImageListRequest,
    FlowsTextToSpeechCreateRequest,
    FlowsTextToSpeechGetRequest,
    FlowsTextToSpeechListRequest,
    FlowsVideoCreateRequest,
    FlowsVideoGetRequest,
    FlowsVideoListRequest,
    FoldersCreateRequest,
    FoldersDeleteRequest,
    FoldersGetRequest,
    FoldersUpdateRequest,
    ForcedAlignmentCreateRequest,
    GroupsListRequest,
    GroupsSearchRequest,
    HistoryDeleteRequest,
    HistoryDownloadRequest,
    HistoryGetAudioRequest,
    HistoryGetRequest,
    HistoryListRequest,
    HoldAudioCreateRequest,
    HoldAudioDeleteRequest,
    InvitesCreateBatchRequest,
    InvitesCreateRequest,
    InvitesDeleteRequest,
    InvocationsCancelRequest,
    InvocationsGetRequest,
    InvocationsListRequest,
    InvocationsResubmitRequest,
    InvocationsUpdateRequest,
    IvcCreateRequest,
    KnowledgeBaseListRequest,
    KnowledgeBaseSearchRequest,
    KnowledgeBaseSizeRequest,
    KnowledgeBaseSummariesGetRequest,
    LanguageCreateRequest,
    LanguageDeleteRequest,
    LanguageGetRequest,
    LanguageListRequest,
    LinkGetRequest,
    LiveCountGetRequest,
    LlmListRequest,
    LlmUsageCalculateForConfigRequest,
    LlmUsageCalculateRequest,
    McpServersCreateRequest,
    McpServersDeleteRequest,
    McpServersGetRequest,
    McpServersListRequest,
    McpServersUpdateRequest,
    McpServerToolsListRequest,
    MembersAddRequest,
    MembersListRequest,
    MembersRemoveRequest,
    MembersUpdateRequest,
    MergeProposalsAddCommentRequest,
    MergeProposalsCreateRequest,
    MergeProposalsGetRequest,
    MergeProposalsListRequest,
    MergeProposalsMergeRequest,
    MergeProposalsSubmitReviewRequest,
    MergeProposalsUpdateRequest,
    MessagesSearchRequest,
    MessagesTextSearchRequest,
    ModelsListRequest,
    MusicComposeDetailedRequest,
    MusicComposeRequest,
    MusicSeparateStemsRequest,
    MusicUploadRequest,
    MusicVideoToMusicRequest,
    PhoneNumbersCreateRequest,
    PhoneNumbersDeleteRequest,
    PhoneNumbersGetRequest,
    PhoneNumbersGetSipMessagesRequest,
    PhoneNumbersListRequest,
    PhoneNumbersListV2Request,
    PhoneNumbersUpdateRequest,
    PreviewStreamRequest,
    ProceduresCompileRequest,
    ProceduresCreateRequest,
    ProceduresGetRequest,
    ProceduresListRequest,
    ProceduresRemoveRequest,
    ProjectsConvertRequest,
    ProjectsCreateRequest,
    ProjectsDeleteRequest,
    ProjectsGetMutedTracksRequest,
    ProjectsGetRequest,
    ProjectsListRequest,
    ProjectSnapshotsGetRequest,
    ProjectSnapshotsListRequest,
    ProjectSnapshotsStreamArchiveRequest,
    ProjectSnapshotsStreamRequest,
    ProjectsPronunciationDictionariesAddRequest,
    ProjectsUpdateRequest,
    PronunciationDictionariesCreateRequest,
    PronunciationDictionariesDownloadRequest,
    PronunciationDictionariesGetRequest,
    PronunciationDictionariesListRequest,
    PronunciationDictionariesUpdateRequest,
    PronunciationDictionariesUploadRequest,
    PvcCreateRequest,
    PvcSamplesAudioGetRequest,
    PvcSamplesSpeakersAudioGetRequest,
    PvcTrainRequest,
    PvcUpdateRequest,
    RagIndexesGetOrCreateRequest,
    RealtimeCreateClientSecretRequest,
    RequestsGetRequest,
    ResourcesGetRequest,
    ResourcesShareRequest,
    ResourcesUnshareRequest,
    RulesAddRequest,
    RulesRemoveRequest,
    RulesSetRequest,
    RunsCreateRequest,
    RunsGetRequest,
    RunsListRequest,
    SamplesAudioGetRequest,
    SamplesCreateRequest,
    SamplesDeleteRequest,
    SamplesUpdateRequest,
    SecretsCreateRequest,
    SecretsDeleteRequest,
    SecretsGetDependenciesRequest,
    SecretsGetRequest,
    SecretsListRequest,
    SecretsUpdateRequest,
    ServiceAccountsCreateRequest,
    ServiceAccountsListRequest,
    SettingsGetDefaultRequest,
    SettingsGetRequest,
    SettingsUpdateRequest,
    SingleUseCreateRequest,
    SipTrunkOutboundCallRequest,
    SpeakersGetRequest,
    SpeakersSeparateRequest,
    SpeechEngineCreateRequest,
    SpeechEngineDeleteRequest,
    SpeechEngineDuplicateRequest,
    SpeechEngineGetRequest,
    SpeechEngineListRequest,
    SpeechEngineUpdateRequest,
    SpeechToSpeechConvertRequest,
    SpeechToTextConvertRequest,
    StudioCreatePodcastRequest,
    SubscriptionGetRequest,
    TagsAssignRequest,
    TagsCreateRequest,
    TagsDeleteRequest,
    TagsGetRequest,
    TagsListRequest,
    TagsUnassignRequest,
    TagsUpdateRequest,
    TargetTranscriptGetRequest,
    TargetTranscriptUpdateSegmentRequest,
    TargetTranscriptUpdateSegmentsRequest,
    TemplatesGetRequest,
    TemplatesListRequest,
    TestsCreateRequest,
    TestsDeleteRequest,
    TestsGetRequest,
    TestsListRequest,
    TestsMoveRequest,
    TestsSummariesRequest,
    TestsUpdateRequest,
    TextToDialogueConvertRequest,
    TextToDialogueWithTimestampsRequest,
    TextToSoundEffectsConvertRequest,
    TextToSpeechConvertRequest,
    TextToSpeechWithTimestampsRequest,
    TextToVoiceCreateRequest,
    TextToVoiceDesignRequest,
    TextToVoiceRemixRequest,
    ToolApprovalsCreateRequest,
    ToolApprovalsDeleteRequest,
    ToolConfigsCreateRequest,
    ToolConfigsDeleteRequest,
    ToolConfigsGetRequest,
    ToolConfigsUpdateRequest,
    ToolsCreateRequest,
    ToolsDeleteRequest,
    ToolsGetDependentAgentsRequest,
    ToolsGetRequest,
    ToolsListRequest,
    ToolsUpdateRequest,
    TopicsGetRequest,
    TranscriptCreateSegmentRequest,
    TranscriptDeleteSegmentRequest,
    TranscriptGetRequest,
    TranscriptRegenerateRequest,
    TranscriptsDeleteRequest,
    TranscriptsGetRequest,
    TranscriptUpdateSegmentRequest,
    TranscriptUpdateSegmentsRequest,
    TriageTicketsAddCommentRequest,
    TriageTicketsAddTurnCommentRequest,
    TriageTicketsCreateManualRequest,
    TriageTicketsCreateRequest,
    TriageTicketsDeleteRequest,
    TriageTicketsGetRequest,
    TriageTicketsListAssignableUsersRequest,
    TriageTicketsListForWorkspaceRequest,
    TriageTicketsListRequest,
    TriageTicketsMergeRequest,
    TriageTicketsUpdateRequest,
    TwilioOutboundCallRequest,
    TwilioRegisterCallRequest,
    UsageGetUsageByProductOverTimeRequest,
    UserGetRequest,
    UsersListRequest,
    VerificationRequestRequest,
    VersionsGetRequest,
    VoiceSamplesDeleteRequest,
    VoicesDeleteRequest,
    VoiceSettingsGetRequest,
    VoiceSettingsUpdateRequest,
    VoicesFindSimilarVoicesRequest,
    VoicesGetRequest,
    VoicesGetSharedRequest,
    VoicesReplicateToIsolatedEnvRequest,
    VoicesSearchRequest,
    VoicesShareRequest,
    VoicesUpdateRequest,
    WaveformGetRequest,
    WebhooksCreateRequest,
    WebhooksDeleteRequest,
    WebhooksListRequest,
    WebhooksUpdateRequest,
    WhatsappAccountsDeleteRequest,
    WhatsappAccountsGetRequest,
    WhatsappAccountsListRequest,
    WhatsappAccountsUpdateRequest,
    WhatsappOutboundCallRequest,
    WhatsappOutboundMessageRequest,
    WidgetGetRequest,
    WorkspaceApiKeysDisableRequest,
    WorkspaceSetThirdPartyPolicyRequest,
)
from charter.tool import Tool
from charter.types.pagination import Pagination

BASE_URL = "https://api.elevenlabs.io/"

# ElevenLabs versions each endpoint in its own path (`v1/...`, `v2/...`), so there
# is no one version to pin. The spec is the whole API's, from the two its docs
# serve; see FINDING-THE-SOURCE.md for why this one.
API_VERSION = None
SPEC_URL = "https://elevenlabs.io/docs/openapi/api-reference-2.json"

ELEVENLABS_PAGINATION = Pagination(
    cursor_field="next_cursor",
    cursor_param="cursor",
    more_field="has_more",
)

# Three list endpoints that name their cursor their own way.
VOICES_PAGINATION = Pagination(
    cursor_field="next_page_token",
    cursor_param="next_page_token",
    more_field="has_more",
)
HISTORY_PAGINATION = Pagination(
    cursor_field="last_history_item_id",
    cursor_param="start_after_history_item_id",
    more_field="has_more",
)
BATCH_CALLS_PAGINATION = Pagination(
    cursor_field="next_doc",
    cursor_param="last_doc",
    more_field="has_more",
)

# "You do not have the required permissions for this action": a key restricted
# to some endpoints, or a member whose workspace role does not reach this one.
# The documented body names neither the permission nor the role, so the
# refusal carries no scopes to add.
ELEVENLABS_REFUSAL = ScopeRefusal(status=403, signal=r'"code"\s*:\s*"insufficient_permissions"')

_credentials = DeferredCredentialProvider("elevenlabs", env_var="ELEVENLABS_API_KEY")


def configure(
    api_key: Optional[str] = None,
    *,
    credential_provider: Optional[CredentialProvider] = None,
) -> None:
    """Supply the ElevenLabs API key for this pack's tools, or a provider of one per call."""
    configure_key_or_provider(_credentials, api_key, credential_provider)


_elevenlabs = oauth_tool_factory(
    pack="elevenlabs",
    base_url=BASE_URL,
    provider="elevenlabs",
    credential_provider=_credentials,
    body_case="snake",
    query_case="snake",
    path_case="snake",
    token_header="xi-api-key",
    scope_refusals=[ELEVENLABS_REFUSAL],
)

branches_list = _elevenlabs(
    name="branches_list",
    args_schema=BranchesListRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/branches",
    description="Returns a list of branches an agent has",
    action_label="List Agent Branches",
)

branches_create = _elevenlabs(
    name="branches_create",
    args_schema=BranchesCreateRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/branches",
    description="Create a new branch from a given version of any branch",
    action_label="Create A New Branch",
)

branches_get = _elevenlabs(
    name="branches_get",
    args_schema=BranchesGetRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}",
    description="Get information about a single agent branch",
    action_label="Get Agent Branch",
)

branches_update = _elevenlabs(
    name="branches_update",
    args_schema=BranchesUpdateRequest,
    method="PATCH",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}",
    description=(
        "Update agent branch properties such as name, description, archiving status, "
        "protection level, and auto-rebase onto main"
    ),
    action_label="Update Agent Branch",
)

branches_preview_merge = _elevenlabs(
    name="branches_preview_merge",
    args_schema=BranchesPreviewMergeRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/branches/{source_branch_id}/merge-preview",
    description=(
        "Returns the result of merging the source branch into the target branch without"
        " performing the merge. Useful for showing an accurate diff before confirming."
    ),
    action_label="Preview Merged Configuration",
)

branches_merge = _elevenlabs(
    name="branches_merge",
    args_schema=BranchesMergeRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/branches/{source_branch_id}/merge",
    description="Merge a branch into a target branch",
    action_label="Merge A Branch Into A Target Branch",
)

branches_preview_rebase = _elevenlabs(
    name="branches_preview_rebase",
    args_schema=BranchesPreviewRebaseRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}/rebase-preview",
    description=(
        "Returns the result of pulling changes from a source branch (defaults to main) "
        "into the given branch without performing it, preserving the given branch's own"
        " changes. Useful for showing an accurate diff before confirming."
    ),
    action_label="Preview Rebased Configuration",
)

branches_rebase = _elevenlabs(
    name="branches_rebase",
    args_schema=BranchesRebaseRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}/rebase",
    description=(
        "Pull changes from a source branch (defaults to main) into this branch as a new"
        " version, preserving this branch's own changes on conflicts."
    ),
    action_label="Rebase A Branch Onto Main",
)

procedures_list = _elevenlabs(
    name="procedures_list",
    args_schema=ProceduresListRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}/procedures",
    description=(
        "List the procedures attached to this agent branch. By default, unpublished "
        "drafts take precedence over the latest committed version. Pass "
        "agent_version_id to list a published snapshot instead. has_draft is true when "
        "a procedure has unpublished draft changes on this branch. Procedure content is"
        " not included; use Get Procedure to read a procedure's body."
    ),
    action_label="List Procedures",
)

procedures_create = _elevenlabs(
    name="procedures_create",
    args_schema=ProceduresCreateRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}/procedures",
    description="Create a new procedure for the agent on a branch.",
    action_label="Create Procedure",
)

procedures_compile = _elevenlabs(
    name="procedures_compile",
    args_schema=ProceduresCompileRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/compile",
    description=(
        "Legacy. Do not use. Saving an agent draft (`drafts_create`) and publishing "
        "an agent (`agents_update`) compile structured procedures into workflow nodes"
        " and edges, save the compiled workflow with the draft or version, and return"
        " validation errors, so a separate compile call is no longer needed. This "
        "endpoint remains available for the time being so existing callers do not "
        "break, as a dry-run that compiles the current procedure drafts into a "
        "workflow without persisting anything. It will eventually be deprecated."
    ),
    action_label="Legacy: Compile Procedures",
)

procedures_get = _elevenlabs(
    name="procedures_get",
    args_schema=ProceduresGetRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}",
    description="Retrieve a procedure at a specific version or the current branch HEAD.",
    action_label="Get Procedure",
)

procedures_remove = _elevenlabs(
    name="procedures_remove",
    args_schema=ProceduresRemoveRequest,
    method="DELETE",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}",
    description=(
        "Remove a procedure from the agent's draft working set. Removing a folder "
        "cascades to its entire subtree, rejected if any procedure outside the subtree "
        "hands off into it."
    ),
    action_label="Remove Procedure",
)

drafts_get = _elevenlabs(
    name="drafts_get",
    args_schema=DraftsGetRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}/draft",
    description="Get user's draft for a procedure",
    action_label="Get Procedure Draft",
)

drafts_delete = _elevenlabs(
    name="drafts_delete",
    args_schema=DraftsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}/draft",
    description="Delete user's draft for a procedure, resetting to the committed version",
    action_label="Delete Procedure Draft",
)

drafts_update = _elevenlabs(
    name="drafts_update",
    args_schema=DraftsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}/draft",
    description="Create or update user's draft for a procedure",
    action_label="Update Procedure Draft",
)

merge_proposals_list = _elevenlabs(
    name="merge_proposals_list",
    args_schema=MergeProposalsListRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/merge-proposals",
    description="List the proposals for an agent, newest first.",
    action_label="List Proposals",
    pagination_override=ELEVENLABS_PAGINATION,
)

merge_proposals_create = _elevenlabs(
    name="merge_proposals_create",
    args_schema=MergeProposalsCreateRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/merge-proposals",
    description=(
        "Record a request to merge a source branch into a target branch. Anyone with "
        "edit access can open one; merging it later is gated on write access to the "
        "target branch, so this is how a change reaches a protected branch the author "
        "cannot merge into themselves."
    ),
    action_label="Create A Merge Proposal",
)

merge_proposals_get = _elevenlabs(
    name="merge_proposals_get",
    args_schema=MergeProposalsGetRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/merge-proposals/{merge_proposal_id}",
    description="Get a single merge_proposal.",
    action_label="Get A Merge Proposal",
)

merge_proposals_update = _elevenlabs(
    name="merge_proposals_update",
    args_schema=MergeProposalsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/agents/{agent_id}/merge-proposals/{merge_proposal_id}",
    description=(
        "Edit an open merge_proposal's title or description, or close it. The author "
        "closing it is recorded as withdrawn; anyone else as rejected."
    ),
    action_label="Update A Merge Proposal",
)

merge_proposals_submit_review = _elevenlabs(
    name="merge_proposals_submit_review",
    args_schema=MergeProposalsSubmitReviewRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/merge-proposals/{merge_proposal_id}/reviews",
    description=(
        "Approve a merge_proposal or request changes on it. A user's latest review "
        "replaces their previous one. Non-admins need an approval from another user "
        "before the merge is allowed."
    ),
    action_label="Review A Merge Proposal",
)

merge_proposals_add_comment = _elevenlabs(
    name="merge_proposals_add_comment",
    args_schema=MergeProposalsAddCommentRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/merge-proposals/{merge_proposal_id}/comments",
    description=(
        "Leave a comment on a merge_proposal without recording a review verdict. Unlike"
        " reviews, comments accumulate and can still be added once the merge_proposal "
        "is merged or closed."
    ),
    action_label="Comment On A Merge Proposal",
)

merge_proposals_merge = _elevenlabs(
    name="merge_proposals_merge",
    args_schema=MergeProposalsMergeRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/merge-proposals/{merge_proposal_id}/merge",
    description=(
        "Execute the merge. The caller must have write access to the target branch "
        "(admins only, for a protected branch), so this is where a reviewer approves "
        "and merges a request opened by someone who could not."
    ),
    action_label="Merge A Merge Proposal",
)

deployments_create = _elevenlabs(
    name="deployments_create",
    args_schema=DeploymentsCreateRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/deployments",
    description="Create a new deployment for an agent",
    action_label="Create Or Update Deployments",
)

deployments_list = _elevenlabs(
    name="deployments_list",
    args_schema=DeploymentsListRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/deployments",
    description="List the traffic split history of an agent, newest first",
    action_label="List Agent Deployments",
)

drafts_create = _elevenlabs(
    name="drafts_create",
    args_schema=DraftsCreateRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/drafts",
    description="Create a new draft for an agent",
    action_label="Create Agent Draft",
)

agent_drafts_delete = _elevenlabs(
    name="agent_drafts_delete",
    args_schema=AgentDraftsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/agents/{agent_id}/drafts",
    description="Delete a draft for an agent",
    action_label="Delete Agent Draft",
)

versions_get = _elevenlabs(
    name="versions_get",
    args_schema=VersionsGetRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/versions/{version_id}",
    description="Get metadata for a specific agent version",
    action_label="Get Agent Version Metadata",
)

hold_audio_delete = _elevenlabs(
    name="hold_audio_delete",
    args_schema=HoldAudioDeleteRequest,
    method="DELETE",
    url_template="v1/convai/agents/{agent_id}/hold-audio",
    description=(
        "Removes the agent's custom hold audio; queued callers hear the default hold tone again."
    ),
    action_label="Delete Agent Hold Audio",
)

agents_create = _elevenlabs(
    name="agents_create",
    args_schema=AgentsCreateRequest,
    method="POST",
    url_template="v1/convai/agents/create",
    description="Create an agent from a config object",
    action_label="Create agent",
)

agents_get = _elevenlabs(
    name="agents_get",
    args_schema=AgentsGetRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}",
    description="Retrieve config for an agent",
    action_label="Get agent",
)

agents_update = _elevenlabs(
    name="agents_update",
    args_schema=AgentsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/agents/{agent_id}",
    description="Patches an Agent settings",
    action_label="Update agent",
)

agents_delete = _elevenlabs(
    name="agents_delete",
    args_schema=AgentsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/agents/{agent_id}",
    description="Delete an agent",
    action_label="Delete agent",
)

agents_list = _elevenlabs(
    name="agents_list",
    args_schema=AgentsListRequest,
    method="GET",
    url_template="v1/convai/agents",
    description="Returns a list of your agents and their metadata.",
    action_label="List Agents",
    pagination_override=ELEVENLABS_PAGINATION,
)

agents_duplicate = _elevenlabs(
    name="agents_duplicate",
    args_schema=AgentsDuplicateRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/duplicate",
    description=(
        "Create a new agent by duplicating an existing one. The new agent gets a copy "
        "of every unarchived branch of the source agent, each with the same name and "
        "description and starting from the latest version on that branch. The live "
        "traffic split is copied onto the new branches, with any share held by a branch"
        " that was not copied moved to main. Version history, drafts, archived "
        "branches, past traffic splits and experiments are not copied."
    ),
    action_label="Duplicate Agent",
)

link_get = _elevenlabs(
    name="link_get",
    args_schema=LinkGetRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/link",
    description="Get the current link used to share the agent with others",
    action_label="Get Shareable Agent Link",
)

llm_usage_calculate = _elevenlabs(
    name="llm_usage_calculate",
    args_schema=LlmUsageCalculateRequest,
    method="POST",
    url_template="v1/convai/agent/{agent_id}/llm-usage/calculate",
    description="Calculates expected number of LLM tokens needed for the specified agent.",
    action_label="Calculate Expected Llm Usage For An Agent",
)

agent_summaries_get = _elevenlabs(
    name="agent_summaries_get",
    args_schema=AgentSummariesGetRequest,
    method="GET",
    url_template="v1/convai/agents/summaries",
    description="Returns summaries for the specified agents.",
    action_label="Get Agent Summaries",
)

analysis_run = _elevenlabs(
    name="analysis_run",
    args_schema=AnalysisRunRequest,
    method="POST",
    url_template="v1/convai/conversations/{conversation_id}/analysis/run",
    description=(
        "Run the analysis for a conversation using the agent's current evaluation "
        "criteria and data collection settings."
    ),
    action_label="Run Conversation Analysis",
)

analysis_run_evaluation = _elevenlabs(
    name="analysis_run_evaluation",
    args_schema=AnalysisRunEvaluationRequest,
    method="POST",
    url_template="v1/convai/conversations/{conversation_id}/analysis/evaluations/run",
    description="Rerun a specific evaluation for a conversation.",
    action_label="Run Conversation Evaluation",
)

messages_text_search = _elevenlabs(
    name="messages_text_search",
    args_schema=MessagesTextSearchRequest,
    method="GET",
    url_template="v1/convai/conversations/messages/text-search",
    description="Search through conversation transcript messages by full-text and fuzzy search",
    action_label="Text Search Conversation Messages",
    pagination_override=ELEVENLABS_PAGINATION,
)

messages_search = _elevenlabs(
    name="messages_search",
    args_schema=MessagesSearchRequest,
    method="GET",
    url_template="v1/convai/conversations/messages/smart-search",
    description=(
        "Search conversation transcripts by semantic similarity to surface relevant "
        "messages based on meaning and intent, rather than exact keyword matches"
    ),
    action_label="Smart Search Conversation Messages",
    pagination_override=ELEVENLABS_PAGINATION,
)

topics_get = _elevenlabs(
    name="topics_get",
    args_schema=TopicsGetRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/topics",
    description="Returns the latest topic discovery run results for a given agent.",
    action_label="Get Agent Conversation Topics",
    pagination_override=ELEVENLABS_PAGINATION,
)

tags_list = _elevenlabs(
    name="tags_list",
    args_schema=TagsListRequest,
    method="GET",
    url_template="v1/convai/tags",
    description=(
        "List conversation tags for the workspace, ordered by most recently created first."
    ),
    action_label="List Conversation Tags",
    pagination_override=ELEVENLABS_PAGINATION,
)

tags_create = _elevenlabs(
    name="tags_create",
    args_schema=TagsCreateRequest,
    method="POST",
    url_template="v1/convai/tags",
    description="Create a new conversation tag for the workspace.",
    action_label="Create Conversation Tag",
)

tags_get = _elevenlabs(
    name="tags_get",
    args_schema=TagsGetRequest,
    method="GET",
    url_template="v1/convai/tags/{tag_id}",
    description="Get a conversation tag by ID.",
    action_label="Get Conversation Tag",
)

tags_update = _elevenlabs(
    name="tags_update",
    args_schema=TagsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/tags/{tag_id}",
    description=(
        "Update a conversation tag's title and/or description. Restricted to the tag "
        "owner or a workspace admin."
    ),
    action_label="Update Conversation Tag",
)

tags_delete = _elevenlabs(
    name="tags_delete",
    args_schema=TagsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/tags/{tag_id}",
    description="Delete a conversation tag. Restricted to the tag owner or a workspace admin.",
    action_label="Delete Conversation Tag",
)

tags_assign = _elevenlabs(
    name="tags_assign",
    args_schema=TagsAssignRequest,
    method="POST",
    url_template="v1/convai/conversations/{conversation_id}/tags",
    description=(
        "Assign one or more conversation tags to a conversation. Tags that are already "
        "assigned are ignored. Tags must belong to the same workspace."
    ),
    action_label="Assign Conversation Tags",
)

tags_unassign = _elevenlabs(
    name="tags_unassign",
    args_schema=TagsUnassignRequest,
    method="DELETE",
    url_template="v1/convai/conversations/{conversation_id}/tags/{tag_id}",
    description="Remove a single conversation tag from a conversation.",
    action_label="Unassign Conversation Tag",
)

conversations_list = _elevenlabs(
    name="conversations_list",
    args_schema=ConversationsListRequest,
    method="GET",
    url_template="v1/convai/conversations",
    description=(
        "Get all conversations of agents that user owns. With option to restrict to a "
        "specific agent."
    ),
    action_label="List conversations",
    pagination_override=ELEVENLABS_PAGINATION,
)

conversations_get = _elevenlabs(
    name="conversations_get",
    args_schema=ConversationsGetRequest,
    method="GET",
    url_template="v1/convai/conversations/{conversation_id}",
    description="Get the details of a particular conversation",
    action_label="Get Conversation Details",
)

conversations_delete = _elevenlabs(
    name="conversations_delete",
    args_schema=ConversationsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/conversations/{conversation_id}",
    description="Delete a particular conversation",
    action_label="Delete Conversation",
)

conversations_get_summary = _elevenlabs(
    name="conversations_get_summary",
    args_schema=ConversationsGetSummaryRequest,
    method="GET",
    url_template="v1/convai/conversations/{conversation_id}/summary",
    description=(
        "Get a lightweight summary of a conversation: its title, the generated "
        "transcript summary, whether the call was successful, and — only when the "
        "conversation is short — the plain chat messages. Tool calls, tool results, "
        "and contextual updates are omitted so the response stays small. Use this "
        "instead of the full conversation endpoint when you only need the gist (e.g. "
        "an agent reading many conversations); use `conversations_get` when you need "
        "the full transcript with tool calls and contextual updates."
    ),
    action_label="Get Conversation Summary",
)

conversations_audio_get = _elevenlabs(
    name="conversations_audio_get",
    args_schema=ConversationsAudioGetRequest,
    method="GET",
    url_template="v1/convai/conversations/{conversation_id}/audio",
    description="Get the audio recording of a particular conversation",
    action_label="Get Conversation Audio",
)

conversations_get_signed_url = _elevenlabs(
    name="conversations_get_signed_url",
    args_schema=ConversationsGetSignedUrlRequest,
    method="GET",
    url_template="v1/convai/conversation/get-signed-url",
    description=(
        "Get a signed url to start a conversation with an agent with an agent that "
        "requires authorization"
    ),
    action_label="Get Signed Url",
)

conversations_get_webrtc_token = _elevenlabs(
    name="conversations_get_webrtc_token",
    args_schema=ConversationsGetWebrtcTokenRequest,
    method="GET",
    url_template="v1/convai/conversation/token",
    description="Get a WebRTC session token for real-time communication.",
    action_label=(
        "Get a webrtc token to start a conversation with an agent that requires authorization"
    ),
)

realtime_create_client_secret = _elevenlabs(
    name="realtime_create_client_secret",
    args_schema=RealtimeCreateClientSecretRequest,
    method="POST",
    url_template="v1/convai/realtime/client_secrets",
    description=(
        "Create an ephemeral client secret for authenticating browser-based Realtime API sessions."
    ),
    action_label="Create Realtime Client Secret",
)

feedback_create = _elevenlabs(
    name="feedback_create",
    args_schema=FeedbackCreateRequest,
    method="POST",
    url_template="v1/convai/conversations/{conversation_id}/feedback",
    description="Send the feedback for the given conversation",
    action_label="Send Conversation Feedback",
)

files_delete = _elevenlabs(
    name="files_delete",
    args_schema=FilesDeleteRequest,
    method="DELETE",
    url_template="v1/convai/conversations/{conversation_id}/files/{file_id}",
    description=(
        "Remove a file upload from a conversation. Only possible if the file hasn't "
        "already been used in the conversation."
    ),
    action_label="Delete File Upload",
)

conversations_get_sip_messages = _elevenlabs(
    name="conversations_get_sip_messages",
    args_schema=ConversationsGetSipMessagesRequest,
    method="GET",
    url_template="v1/convai/conversations/{conversation_id}/sip-messages",
    description="Get SIP messages associated with a conversation's phone call",
    action_label="Get Sip Messages For A Conversation",
    pagination_override=ELEVENLABS_PAGINATION,
)

conversations_resolve = _elevenlabs(
    name="conversations_resolve",
    args_schema=ConversationsResolveRequest,
    method="GET",
    url_template="v1/convai/conversations/resolve",
    description=(
        "Resolve a conversation URL (a Slack message URL or a Zendesk ticket URL) to "
        "the deterministic conversation ID for the given agent, then confirm the "
        "conversation exists."
    ),
    action_label="Resolve Conversation Reference",
)

triage_tickets_list_for_workspace = _elevenlabs(
    name="triage_tickets_list_for_workspace",
    args_schema=TriageTicketsListForWorkspaceRequest,
    method="GET",
    url_template="v1/convai/triage-tickets",
    description=(
        "List conversation triage tickets across every agent in the workspace, ordered "
        "by most recently created first. Use this to build a workspace-wide view (for "
        "example, tickets assigned to the caller). Supports the same filters, sorting "
        "and search as the per-agent endpoint. Tickets for agents the caller cannot "
        "access are omitted."
    ),
    action_label="List Workspace Conversation Tickets",
    pagination_override=ELEVENLABS_PAGINATION,
)

triage_tickets_create = _elevenlabs(
    name="triage_tickets_create",
    args_schema=TriageTicketsCreateRequest,
    method="POST",
    url_template="v1/convai/triage-tickets",
    description=(
        "Raise a ticket about an agent's performance on a conversation, for triage with"
        " Architect. Provide an overall comment and/or turn-level comments describing "
        "what went wrong."
    ),
    action_label="Create Agent Conversation Ticket",
)

triage_tickets_list = _elevenlabs(
    name="triage_tickets_list",
    args_schema=TriageTicketsListRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/triage-tickets",
    description=(
        "List an agent's conversation triage tickets, ordered by most recently created "
        "first unless sorted by priority. These are tickets about the agent's own "
        "performance on a conversation (for triage with Architect), not tickets an "
        "agent opens for end users."
    ),
    action_label="List Agent Conversation Tickets",
    pagination_override=ELEVENLABS_PAGINATION,
)

triage_tickets_create_manual = _elevenlabs(
    name="triage_tickets_create_manual",
    args_schema=TriageTicketsCreateManualRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/triage-tickets",
    description=(
        "Manually raise a follow-up ticket against an agent, not tied to any "
        "conversation (for example a task like 'add the KB about X'). Without a title, "
        "one is derived from the comment. Requires viewer access to the agent."
    ),
    action_label="Create Manual Agent Ticket",
)

triage_tickets_list_assignable_users = _elevenlabs(
    name="triage_tickets_list_assignable_users",
    args_schema=TriageTicketsListAssignableUsersRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/triage-tickets/assignable-users",
    description=(
        "All non-service-account workspace members, each flagged with whether they "
        "currently have at least viewer access to the agent. Members without access are"
        " included (not filtered out) so the UI can offer them as an assignee and "
        "prompt to grant access first."
    ),
    action_label="Get Agent Conversation Ticket Assignable Users",
)

triage_tickets_get = _elevenlabs(
    name="triage_tickets_get",
    args_schema=TriageTicketsGetRequest,
    method="GET",
    url_template="v1/convai/triage-tickets/{agentqa_ticket_id}",
    description="Get an agent conversation ticket by ID.",
    action_label="Get Agent Conversation Ticket",
)

triage_tickets_update = _elevenlabs(
    name="triage_tickets_update",
    args_schema=TriageTicketsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/triage-tickets/{agentqa_ticket_id}",
    description=(
        "Update a ticket's title, comment, status, priority, and/or assignee. Requires "
        "viewer access to the ticket's agent."
    ),
    action_label="Update Agent Conversation Ticket",
)

triage_tickets_delete = _elevenlabs(
    name="triage_tickets_delete",
    args_schema=TriageTicketsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/triage-tickets/{agentqa_ticket_id}",
    description=(
        "Delete an agent conversation ticket. Restricted to the ticket creator or a "
        "workspace admin."
    ),
    action_label="Delete Agent Conversation Ticket",
)

triage_tickets_add_comment = _elevenlabs(
    name="triage_tickets_add_comment",
    args_schema=TriageTicketsAddCommentRequest,
    method="POST",
    url_template="v1/convai/triage-tickets/{agentqa_ticket_id}/comments",
    description=(
        "Append a comment discussing how to resolve the ticket. Requires viewer access "
        "to the ticket's agent."
    ),
    action_label="Add Comment To Agent Conversation Ticket",
)

triage_tickets_add_turn_comment = _elevenlabs(
    name="triage_tickets_add_turn_comment",
    args_schema=TriageTicketsAddTurnCommentRequest,
    method="POST",
    url_template="v1/convai/triage-tickets/{agentqa_ticket_id}/turn-comments",
    description=(
        "Append a turn-level comment to a ticket. Requires viewer access to the ticket's agent."
    ),
    action_label="Add Turn Comment To Agent Conversation Ticket",
)

triage_tickets_merge = _elevenlabs(
    name="triage_tickets_merge",
    args_schema=TriageTicketsMergeRequest,
    method="POST",
    url_template="v1/convai/triage-tickets/{agentqa_ticket_id}/merge",
    description=(
        "Merge other open tickets of the same agent into this pending, in-progress, or "
        "resolved one. Their conversations move onto this ticket, its priority is "
        "raised to the highest among them, and they are kept with status 'merged'. "
        "Requires viewer access to the ticket's agent."
    ),
    action_label="Merge Agent Conversation Tickets",
)

users_list = _elevenlabs(
    name="users_list",
    args_schema=UsersListRequest,
    method="GET",
    url_template="v1/convai/users",
    description="Get distinct users from conversations with pagination.",
    action_label="Get Conversation Users",
    pagination_override=ELEVENLABS_PAGINATION,
)

tools_list = _elevenlabs(
    name="tools_list",
    args_schema=ToolsListRequest,
    method="GET",
    url_template="v1/convai/tools",
    description="Get all available tools in the workspace.",
    action_label="Get Tools",
    pagination_override=ELEVENLABS_PAGINATION,
)

tools_create = _elevenlabs(
    name="tools_create",
    args_schema=ToolsCreateRequest,
    method="POST",
    url_template="v1/convai/tools",
    description="Add a new tool to the available tools in the workspace.",
    action_label="Add Tool",
)

tools_get = _elevenlabs(
    name="tools_get",
    args_schema=ToolsGetRequest,
    method="GET",
    url_template="v1/convai/tools/{tool_id}",
    description="Get tool that is available in the workspace.",
    action_label="Get Tool",
)

tools_update = _elevenlabs(
    name="tools_update",
    args_schema=ToolsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/tools/{tool_id}",
    description="Update tool that is available in the workspace.",
    action_label="Update Tool",
)

tools_delete = _elevenlabs(
    name="tools_delete",
    args_schema=ToolsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/tools/{tool_id}",
    description="Delete tool from the workspace.",
    action_label="Delete Tool",
)

tools_get_dependent_agents = _elevenlabs(
    name="tools_get_dependent_agents",
    args_schema=ToolsGetDependentAgentsRequest,
    method="GET",
    url_template="v1/convai/tools/{tool_id}/dependent-agents",
    description="Get a list of agents depending on this tool",
    action_label="Get Dependent Agents List",
    pagination_override=ELEVENLABS_PAGINATION,
)

executions_get = _elevenlabs(
    name="executions_get",
    args_schema=ExecutionsGetRequest,
    method="GET",
    url_template="v1/convai/tools/{tool_id}/executions",
    description="Get paginated list of tool executions for a specific tool.",
    action_label="Get Tool Executions",
    pagination_override=ELEVENLABS_PAGINATION,
)

knowledge_base_list = _elevenlabs(
    name="knowledge_base_list",
    args_schema=KnowledgeBaseListRequest,
    method="GET",
    url_template="v1/convai/knowledge-base",
    description="Get a list of available knowledge base documents",
    action_label="Get Knowledge Base List",
    pagination_override=ELEVENLABS_PAGINATION,
)

documents_delete = _elevenlabs(
    name="documents_delete",
    args_schema=DocumentsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/knowledge-base/{documentation_id}",
    description="Delete a document or folder from the knowledge base.",
    action_label="Delete Knowledge Base Document Or Folder",
)

documents_get = _elevenlabs(
    name="documents_get",
    args_schema=DocumentsGetRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/{documentation_id}",
    description="Get details about a specific documentation making up the agent's knowledge base",
    action_label="Get Documentation From Knowledge Base",
)

documents_update = _elevenlabs(
    name="documents_update",
    args_schema=DocumentsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/knowledge-base/{documentation_id}",
    description="Update the name and/or content of a document.",
    action_label="Update Document",
)

documents_bulk_delete = _elevenlabs(
    name="documents_bulk_delete",
    args_schema=DocumentsBulkDeleteRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/bulk-delete",
    description=(
        "Delete multiple documents or folders from the knowledge base. Each id succeeds"
        " or fails independently."
    ),
    action_label="Bulk Delete Knowledge Base Documents",
)

documents_create_from_url = _elevenlabs(
    name="documents_create_from_url",
    args_schema=DocumentsCreateFromUrlRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/url",
    description="Create a knowledge base document generated by scraping the given webpage.",
    action_label="Create Url Document",
)

documents_create_from_text = _elevenlabs(
    name="documents_create_from_text",
    args_schema=DocumentsCreateFromTextRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/text",
    description="Create a knowledge base document containing the provided text.",
    action_label="Create Text Document",
)

documents_get_content = _elevenlabs(
    name="documents_get_content",
    args_schema=DocumentsGetContentRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/{documentation_id}/content",
    description="Get the entire content of a document from the knowledge base",
    action_label="Get Document Content",
)

chunk_get = _elevenlabs(
    name="chunk_get",
    args_schema=ChunkGetRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/{documentation_id}/chunk/{chunk_id}",
    description="Get details about a specific documentation part used by RAG.",
    action_label="Get Documentation Chunk From Knowledge Base",
)

documents_get_source_file_url = _elevenlabs(
    name="documents_get_source_file_url",
    args_schema=DocumentsGetSourceFileUrlRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/{documentation_id}/source-file-url",
    description=(
        "Get a signed URL to download the original source file of a file-type document "
        "from the knowledge base"
    ),
    action_label="Get Document Source File Url",
)

document_refresh = _elevenlabs(
    name="document_refresh",
    args_schema=DocumentRefreshRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/{documentation_id}/refresh",
    description="Manually refresh a URL document by re-fetching its content from the source URL.",
    action_label="Refresh Url Document Content",
)

chunks_list = _elevenlabs(
    name="chunks_list",
    args_schema=ChunksListRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/{documentation_id}/chunks",
    description="Get all RAG chunks for a specific knowledge base document.",
    action_label="Get All Rag Chunks For A Document",
    pagination_override=ELEVENLABS_PAGINATION,
)

documents_create_folder = _elevenlabs(
    name="documents_create_folder",
    args_schema=DocumentsCreateFolderRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/folder",
    description="Create a folder used for grouping documents together.",
    action_label="Create Folder",
)

documents_move = _elevenlabs(
    name="documents_move",
    args_schema=DocumentsMoveRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/{document_id}/move",
    description="Moves the entity from one folder to another.",
    action_label="Move Entity To Folder",
)

documents_bulk_move = _elevenlabs(
    name="documents_bulk_move",
    args_schema=DocumentsBulkMoveRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/bulk-move",
    description="Moves multiple entities from one folder to another.",
    action_label="Bulk Move Entities To Folder",
)

document_compute_rag_index = _elevenlabs(
    name="document_compute_rag_index",
    args_schema=DocumentComputeRagIndexRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/{documentation_id}/rag-index",
    description=(
        "In case the document is not RAG indexed, it triggers rag indexing task, "
        "otherwise it just returns the current status."
    ),
    action_label="Compute Rag Index.",
)

document_rag_indexes_list = _elevenlabs(
    name="document_rag_indexes_list",
    args_schema=DocumentRagIndexesListRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/{documentation_id}/rag-index",
    description=(
        "Provides information about all RAG indexes of the specified knowledgebase document."
    ),
    action_label="Get Rag Indexes Of The Specified Knowledgebase Document.",
)

conversational_ai_rag_index_overview = _elevenlabs(
    name="conversational_ai_rag_index_overview",
    args_schema=ConversationalAiRagIndexOverviewRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/rag-index",
    description=(
        "Provides total size and other information of RAG indexes used by knowledgebase documents"
    ),
    action_label="Get Rag Index Overview.",
)

rag_indexes_get_or_create = _elevenlabs(
    name="rag_indexes_get_or_create",
    args_schema=RagIndexesGetOrCreateRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/rag-index",
    description=(
        "Retrieves and/or creates RAG indexes for multiple knowledge base documents in "
        "a single request. Maximum 100 items per request."
    ),
    action_label="Compute Rag Indexes In Batch",
)

document_rag_index_delete = _elevenlabs(
    name="document_rag_index_delete",
    args_schema=DocumentRagIndexDeleteRequest,
    method="DELETE",
    url_template="v1/convai/knowledge-base/{documentation_id}/rag-index/{rag_index_id}",
    description="Delete RAG index for the knowledgebase document.",
    action_label="Delete Rag Index.",
)

crawl_jobs_list = _elevenlabs(
    name="crawl_jobs_list",
    args_schema=CrawlJobsListRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/crawl",
    description="Get a list of ongoing and recent crawl jobs for the user.",
    action_label="List Ongoing And Recent Crawl Jobs Created By A User",
    pagination_override=ELEVENLABS_PAGINATION,
)

crawl_jobs_create = _elevenlabs(
    name="crawl_jobs_create",
    args_schema=CrawlJobsCreateRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/crawl",
    description="Create a crawl job to crawl the given URL with specified depth and page limits.",
    action_label="Create Crawl Job",
)

crawl_jobs_get = _elevenlabs(
    name="crawl_jobs_get",
    args_schema=CrawlJobsGetRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/crawl/{crawl_job_id}",
    description="Get details about a specific crawl job including status and progress.",
    action_label="Get Crawl Job Details",
)

crawl_jobs_cancel = _elevenlabs(
    name="crawl_jobs_cancel",
    args_schema=CrawlJobsCancelRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/crawl/{crawl_job_id}/cancel",
    description="Cancel a crawl job and delete all associated documents and folders.",
    action_label="Cancel Crawl Job",
)

knowledge_base_search = _elevenlabs(
    name="knowledge_base_search",
    args_schema=KnowledgeBaseSearchRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/search",
    description="Fuzzy text search over knowledge base document content",
    action_label="Search Knowledge Base Content",
    pagination_override=ELEVENLABS_PAGINATION,
)

documents_get_agents = _elevenlabs(
    name="documents_get_agents",
    args_schema=DocumentsGetAgentsRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/{documentation_id}/dependent-agents",
    description="Get a list of agents depending on this knowledge base document",
    action_label="Get Dependent Agents List",
    pagination_override=ELEVENLABS_PAGINATION,
)

documents_get_bulk_agents = _elevenlabs(
    name="documents_get_bulk_agents",
    args_schema=DocumentsGetBulkAgentsRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/dependent-agents",
    description="Get a list of agents depending on any of the given knowledge base documents.",
    action_label="Get Dependent Agents For Multiple Documents",
    pagination_override=ELEVENLABS_PAGINATION,
)

knowledge_base_size = _elevenlabs(
    name="knowledge_base_size",
    args_schema=KnowledgeBaseSizeRequest,
    method="GET",
    url_template="v1/convai/agent/{agent_id}/knowledge-base/size",
    description="Returns the number of pages in the agent's knowledge base.",
    action_label="Returns The Size Of The Agent'S Knowledge Base",
)

knowledge_base_summaries_get = _elevenlabs(
    name="knowledge_base_summaries_get",
    args_schema=KnowledgeBaseSummariesGetRequest,
    method="GET",
    url_template="v1/convai/knowledge-base/summaries",
    description="Gets multiple knowledge base document summaries by their IDs.",
    action_label="Get Knowledge Base Summaries By Ids",
)

tests_list = _elevenlabs(
    name="tests_list",
    args_schema=TestsListRequest,
    method="GET",
    url_template="v1/convai/agent-testing",
    description=(
        "Lists all agent response tests with pagination support and optional search filtering."
    ),
    action_label="List Agent Response Tests",
    pagination_override=ELEVENLABS_PAGINATION,
)

tests_get = _elevenlabs(
    name="tests_get",
    args_schema=TestsGetRequest,
    method="GET",
    url_template="v1/convai/agent-testing/{test_id}",
    description="Gets an agent response test by ID.",
    action_label="Get Agent Response Test By Id",
)

tests_update = _elevenlabs(
    name="tests_update",
    args_schema=TestsUpdateRequest,
    method="PUT",
    url_template="v1/convai/agent-testing/{test_id}",
    description="Updates an agent response test by ID.",
    action_label="Update Agent Response Test",
)

tests_delete = _elevenlabs(
    name="tests_delete",
    args_schema=TestsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/agent-testing/{test_id}",
    description="Deletes an agent response test by ID.",
    action_label="Delete Agent Response Test",
)

tests_create = _elevenlabs(
    name="tests_create",
    args_schema=TestsCreateRequest,
    method="POST",
    url_template="v1/convai/agent-testing/create",
    description="Creates a new agent response test.",
    action_label="Create Agent Response Test",
)

tests_summaries = _elevenlabs(
    name="tests_summaries",
    args_schema=TestsSummariesRequest,
    method="POST",
    url_template="v1/convai/agent-testing/summaries",
    description="Gets agent response test summaries for the requested test IDs.",
    action_label="Get Agent Response Test Summaries By Ids",
)

agents_run_tests = _elevenlabs(
    name="agents_run_tests",
    args_schema=AgentsRunTestsRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/run-tests",
    description=(
        "Run selected tests on the agent with provided configuration. If the agent "
        "configuration is provided, it will be used to override default agent "
        "configuration."
    ),
    action_label="Run Tests On The Agent",
)

folders_create = _elevenlabs(
    name="folders_create",
    args_schema=FoldersCreateRequest,
    method="POST",
    url_template="v1/convai/agent-testing/folders",
    description="Creates a folder for organizing agent tests.",
    action_label="Create Agent Test Folder",
)

folders_get = _elevenlabs(
    name="folders_get",
    args_schema=FoldersGetRequest,
    method="GET",
    url_template="v1/convai/agent-testing/folders/{folder_id}",
    description="Gets an agent test folder by ID, including its folder path.",
    action_label="Get Agent Test Folder By Id",
)

folders_update = _elevenlabs(
    name="folders_update",
    args_schema=FoldersUpdateRequest,
    method="PATCH",
    url_template="v1/convai/agent-testing/folders/{folder_id}",
    description="Updates an agent test folder. Currently only supports updating the folder name.",
    action_label="Update Agent Test Folder",
)

folders_delete = _elevenlabs(
    name="folders_delete",
    args_schema=FoldersDeleteRequest,
    method="DELETE",
    url_template="v1/convai/agent-testing/folders/{folder_id}",
    description=(
        "Deletes an agent test folder by ID. Use force=true to delete a non-empty "
        "folder and all its contents."
    ),
    action_label="Delete Agent Test Folder",
)

tests_move = _elevenlabs(
    name="tests_move",
    args_schema=TestsMoveRequest,
    method="POST",
    url_template="v1/convai/agent-testing/bulk-move",
    description="Moves multiple tests or folders from one folder to another.",
    action_label="Bulk Move Tests To Folder",
)

invocations_get = _elevenlabs(
    name="invocations_get",
    args_schema=InvocationsGetRequest,
    method="GET",
    url_template="v1/convai/test-invocations/{test_invocation_id}",
    description="Gets a test invocation by ID.",
    action_label="Get Test Invocation",
)

invocations_update = _elevenlabs(
    name="invocations_update",
    args_schema=InvocationsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/test-invocations/{test_invocation_id}",
    description="Updates the user-provided name of a test invocation.",
    action_label="Update Test Invocation",
)

invocations_resubmit = _elevenlabs(
    name="invocations_resubmit",
    args_schema=InvocationsResubmitRequest,
    method="POST",
    url_template="v1/convai/test-invocations/{test_invocation_id}/resubmit",
    description="Resubmits specific test runs from a test invocation.",
    action_label="Resubmit Tests",
)

invocations_cancel = _elevenlabs(
    name="invocations_cancel",
    args_schema=InvocationsCancelRequest,
    method="POST",
    url_template="v1/convai/test-invocations/{test_invocation_id}/cancel",
    description="Cancels all pending runs in a test invocation.",
    action_label="Cancel Test Invocation",
)

invocations_list = _elevenlabs(
    name="invocations_list",
    args_schema=InvocationsListRequest,
    method="GET",
    url_template="v1/convai/test-invocations",
    description=(
        "Lists all test invocations with pagination support and optional search filtering."
    ),
    action_label="List Test Invocations",
    pagination_override=ELEVENLABS_PAGINATION,
)

phone_numbers_create = _elevenlabs(
    name="phone_numbers_create",
    args_schema=PhoneNumbersCreateRequest,
    method="POST",
    url_template="v1/convai/phone-numbers",
    description="Import Phone Number from provider configuration (Twilio, Exotel, or SIP trunk)",
    action_label="Import Phone Number",
)

phone_numbers_list = _elevenlabs(
    name="phone_numbers_list",
    args_schema=PhoneNumbersListRequest,
    method="GET",
    url_template="v1/convai/phone-numbers",
    description="Retrieve all Phone Numbers",
    action_label="List Phone Numbers",
)

phone_numbers_get = _elevenlabs(
    name="phone_numbers_get",
    args_schema=PhoneNumbersGetRequest,
    method="GET",
    url_template="v1/convai/phone-numbers/{phone_number_id}",
    description="Retrieve Phone Number details by ID",
    action_label="Get Phone Number",
)

phone_numbers_update = _elevenlabs(
    name="phone_numbers_update",
    args_schema=PhoneNumbersUpdateRequest,
    method="PATCH",
    url_template="v1/convai/phone-numbers/{phone_number_id}",
    description="Update assigned agent of a phone number",
    action_label="Update Phone Number",
)

phone_numbers_delete = _elevenlabs(
    name="phone_numbers_delete",
    args_schema=PhoneNumbersDeleteRequest,
    method="DELETE",
    url_template="v1/convai/phone-numbers/{phone_number_id}",
    description="Delete Phone Number by ID",
    action_label="Delete Phone Number",
)

phone_numbers_get_sip_messages = _elevenlabs(
    name="phone_numbers_get_sip_messages",
    args_schema=PhoneNumbersGetSipMessagesRequest,
    method="GET",
    url_template="v1/convai/phone-numbers/{phone_number_id}/sip-messages",
    description="Get SIP messages for a phone number",
    action_label="Get Sip Messages For A Phone Number",
    pagination_override=ELEVENLABS_PAGINATION,
)

phone_numbers_list_v2 = _elevenlabs(
    name="phone_numbers_list_v2",
    args_schema=PhoneNumbersListV2Request,
    method="GET",
    url_template="v1/convai/v2/phone-numbers",
    description="Retrieve a page of Phone Numbers",
    action_label="List Phone Numbers Page",
    pagination_override=ELEVENLABS_PAGINATION,
)

widget_get = _elevenlabs(
    name="widget_get",
    args_schema=WidgetGetRequest,
    method="GET",
    url_template="v1/convai/agents/{agent_id}/widget",
    description="Retrieve the widget configuration for an agent",
    action_label="Get Agent Widget Config",
)

settings_get = _elevenlabs(
    name="settings_get",
    args_schema=SettingsGetRequest,
    method="GET",
    url_template="v1/convai/settings",
    description="Retrieve Convai settings for the workspace",
    action_label="Get Convai Settings",
)

settings_update = _elevenlabs(
    name="settings_update",
    args_schema=SettingsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/settings",
    description="Update Convai settings for the workspace",
    action_label="Update Convai Settings",
)

secrets_list = _elevenlabs(
    name="secrets_list",
    args_schema=SecretsListRequest,
    method="GET",
    url_template="v1/convai/secrets",
    description="Get all workspace secrets for the user",
    action_label="Get Convai Workspace Secrets",
    pagination_override=ELEVENLABS_PAGINATION,
)

secrets_create = _elevenlabs(
    name="secrets_create",
    args_schema=SecretsCreateRequest,
    method="POST",
    url_template="v1/convai/secrets",
    description="Create a new secret for the workspace",
    action_label="Create Convai Workspace Secret",
    static_body={"type": "new"},
)

secrets_get = _elevenlabs(
    name="secrets_get",
    args_schema=SecretsGetRequest,
    method="GET",
    url_template="v1/convai/secrets/{secret_id}",
    description="Get a workspace secret by ID",
    action_label="Get Convai Workspace Secret",
)

secrets_update = _elevenlabs(
    name="secrets_update",
    args_schema=SecretsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/secrets/{secret_id}",
    description="Update an existing secret for the workspace",
    action_label="Update Convai Workspace Secret",
    static_body={"type": "update"},
)

secrets_delete = _elevenlabs(
    name="secrets_delete",
    args_schema=SecretsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/secrets/{secret_id}",
    description="Delete a workspace secret if it's not in use",
    action_label="Delete Convai Workspace Secret",
)

secrets_get_dependencies = _elevenlabs(
    name="secrets_get_dependencies",
    args_schema=SecretsGetDependenciesRequest,
    method="GET",
    url_template="v1/convai/secrets/{secret_id}/dependencies/{resource_type}",
    description=(
        "Get paginated list of resources that depend on a specific secret, filtered by "
        "resource type."
    ),
    action_label="Get Secret Dependencies By Type",
    pagination_override=ELEVENLABS_PAGINATION,
)

dashboard_settings_get = _elevenlabs(
    name="dashboard_settings_get",
    args_schema=DashboardSettingsGetRequest,
    method="GET",
    url_template="v1/convai/settings/dashboard",
    description="Retrieve Convai dashboard settings for the workspace",
    action_label="Get Convai Dashboard Settings",
)

dashboard_settings_update = _elevenlabs(
    name="dashboard_settings_update",
    args_schema=DashboardSettingsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/settings/dashboard",
    description="Update Convai dashboard settings for the workspace",
    action_label="Update Convai Dashboard Settings",
)

sip_trunk_outbound_call = _elevenlabs(
    name="sip_trunk_outbound_call",
    args_schema=SipTrunkOutboundCallRequest,
    method="POST",
    url_template="v1/convai/sip-trunk/outbound-call",
    description="Handle an outbound call via SIP trunk",
    action_label="Handle An Outbound Call Via Sip Trunk",
)

twilio_outbound_call = _elevenlabs(
    name="twilio_outbound_call",
    args_schema=TwilioOutboundCallRequest,
    method="POST",
    url_template="v1/convai/twilio/outbound-call",
    description="Handle an outbound call via Twilio",
    action_label="Handle An Outbound Call Via Twilio",
)

twilio_register_call = _elevenlabs(
    name="twilio_register_call",
    args_schema=TwilioRegisterCallRequest,
    method="POST",
    url_template="v1/convai/twilio/register-call",
    description="Register a Twilio call and return TwiML to connect the call",
    action_label="Register A Twilio Call And Return Twiml",
)

exotel_outbound_call = _elevenlabs(
    name="exotel_outbound_call",
    args_schema=ExotelOutboundCallRequest,
    method="POST",
    url_template="v1/convai/exotel/outbound-call",
    description="Handle an outbound call via Exotel Connect API",
    action_label="Handle An Outbound Call Via Exotel",
)

whatsapp_accounts_list = _elevenlabs(
    name="whatsapp_accounts_list",
    args_schema=WhatsappAccountsListRequest,
    method="GET",
    url_template="v1/convai/whatsapp-accounts",
    description="List all WhatsApp accounts",
    action_label="List Whatsapp Accounts",
)

whatsapp_accounts_get = _elevenlabs(
    name="whatsapp_accounts_get",
    args_schema=WhatsappAccountsGetRequest,
    method="GET",
    url_template="v1/convai/whatsapp-accounts/{phone_number_id}",
    description="Get a WhatsApp account",
    action_label="Get Whatsapp Account",
)

whatsapp_accounts_update = _elevenlabs(
    name="whatsapp_accounts_update",
    args_schema=WhatsappAccountsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/whatsapp-accounts/{phone_number_id}",
    description="Update a WhatsApp account",
    action_label="Update Whatsapp Account",
)

whatsapp_accounts_delete = _elevenlabs(
    name="whatsapp_accounts_delete",
    args_schema=WhatsappAccountsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/whatsapp-accounts/{phone_number_id}",
    description="Delete a WhatsApp account",
    action_label="Delete Whatsapp Account",
)

whatsapp_outbound_call = _elevenlabs(
    name="whatsapp_outbound_call",
    args_schema=WhatsappOutboundCallRequest,
    method="POST",
    url_template="v1/convai/whatsapp/outbound-call",
    description="Make an outbound call via WhatsApp",
    action_label="Make An Outbound Call Via Whatsapp",
)

whatsapp_outbound_message = _elevenlabs(
    name="whatsapp_outbound_message",
    args_schema=WhatsappOutboundMessageRequest,
    method="POST",
    url_template="v1/convai/whatsapp/outbound-message",
    description="Send an outbound message via WhatsApp",
    action_label="Send An Outbound Message Via Whatsapp",
)

batch_calls_create = _elevenlabs(
    name="batch_calls_create",
    args_schema=BatchCallsCreateRequest,
    method="POST",
    url_template="v1/convai/batch-calling/submit",
    description="Submit a batch call request to schedule calls for multiple recipients.",
    action_label="Submit A Batch Call Request.",
)

batch_calls_list = _elevenlabs(
    name="batch_calls_list",
    args_schema=BatchCallsListRequest,
    method="GET",
    url_template="v1/convai/batch-calling/workspace",
    description="Get all batch calls for the current workspace.",
    action_label="Get All Batch Calls For A Workspace.",
    pagination_override=BATCH_CALLS_PAGINATION,
)

batch_calls_get = _elevenlabs(
    name="batch_calls_get",
    args_schema=BatchCallsGetRequest,
    method="GET",
    url_template="v1/convai/batch-calling/{batch_id}",
    description="Get detailed information about a batch call including all recipients.",
    action_label="Get A Batch Call By Id.",
)

batch_calls_delete = _elevenlabs(
    name="batch_calls_delete",
    args_schema=BatchCallsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/batch-calling/{batch_id}",
    description=(
        "Permanently delete a batch call and all recipient records. Conversations "
        "remain in history."
    ),
    action_label="Delete A Batch Call.",
)

batch_calls_export = _elevenlabs(
    name="batch_calls_export",
    args_schema=BatchCallsExportRequest,
    method="GET",
    url_template="v1/convai/batch-calling/{batch_id}/export",
    description=(
        "Download all recipients and conversation results for a terminal batch call as CSV."
    ),
    action_label="Export Batch Call Results",
)

batch_calls_cancel = _elevenlabs(
    name="batch_calls_cancel",
    args_schema=BatchCallsCancelRequest,
    method="POST",
    url_template="v1/convai/batch-calling/{batch_id}/cancel",
    description="Cancel a running batch call and set all recipients to cancelled status.",
    action_label="Cancel A Batch Call.",
)

batch_calls_retry = _elevenlabs(
    name="batch_calls_retry",
    args_schema=BatchCallsRetryRequest,
    method="POST",
    url_template="v1/convai/batch-calling/{batch_id}/retry",
    description="Retry a batch call, calling failed and no-response recipients again.",
    action_label="Retry A Batch Call.",
)

llm_list = _elevenlabs(
    name="llm_list",
    args_schema=LlmListRequest,
    method="GET",
    url_template="v1/convai/llm/list",
    description=(
        "Returns a list of available LLM models that can be used with agents, including"
        " their capabilities and any deprecation status. The response is filtered based"
        " on the data residency of the deployment and any compliance requirements (e.g."
        " HIPAA) of the workspace subscription."
    ),
    action_label="List Available Llms",
)

llm_usage_calculate_for_config = _elevenlabs(
    name="llm_usage_calculate_for_config",
    args_schema=LlmUsageCalculateForConfigRequest,
    method="POST",
    url_template="v1/convai/llm-usage/calculate",
    description=(
        "Returns a list of LLM models and the expected cost for using them based on the"
        " provided values."
    ),
    action_label="Calculate Expected Llm Usage",
)

mcp_servers_create = _elevenlabs(
    name="mcp_servers_create",
    args_schema=McpServersCreateRequest,
    method="POST",
    url_template="v1/convai/mcp-servers",
    description="Create a new MCP server configuration in the workspace.",
    action_label="Create Mcp Server",
)

mcp_servers_list = _elevenlabs(
    name="mcp_servers_list",
    args_schema=McpServersListRequest,
    method="GET",
    url_template="v1/convai/mcp-servers",
    description="Retrieve all MCP server configurations available in the workspace.",
    action_label="List Mcp Servers",
)

mcp_servers_delete = _elevenlabs(
    name="mcp_servers_delete",
    args_schema=McpServersDeleteRequest,
    method="DELETE",
    url_template="v1/convai/mcp-servers/{mcp_server_id}",
    description="Delete a specific MCP server configuration from the workspace.",
    action_label="Delete Mcp Server",
)

mcp_servers_get = _elevenlabs(
    name="mcp_servers_get",
    args_schema=McpServersGetRequest,
    method="GET",
    url_template="v1/convai/mcp-servers/{mcp_server_id}",
    description="Retrieve a specific MCP server configuration from the workspace.",
    action_label="Get Mcp Server",
)

mcp_servers_update = _elevenlabs(
    name="mcp_servers_update",
    args_schema=McpServersUpdateRequest,
    method="PATCH",
    url_template="v1/convai/mcp-servers/{mcp_server_id}",
    description="Update the configuration settings for an MCP server.",
    action_label="Update Mcp Server Configuration",
)

mcp_server_tools_list = _elevenlabs(
    name="mcp_server_tools_list",
    args_schema=McpServerToolsListRequest,
    method="GET",
    url_template="v1/convai/mcp-servers/{mcp_server_id}/tools",
    description="Retrieve all tools available for a specific MCP server configuration.",
    action_label="List Mcp Server Tools",
)

tool_approvals_create = _elevenlabs(
    name="tool_approvals_create",
    args_schema=ToolApprovalsCreateRequest,
    method="POST",
    url_template="v1/convai/mcp-servers/{mcp_server_id}/tool-approvals",
    description="Add approval for a specific MCP tool when using per-tool approval mode.",
    action_label="Create Mcp Server Tool Approval",
)

tool_approvals_delete = _elevenlabs(
    name="tool_approvals_delete",
    args_schema=ToolApprovalsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/mcp-servers/{mcp_server_id}/tool-approvals/{tool_name}",
    description="Remove approval for a specific MCP tool when using per-tool approval mode.",
    action_label="Delete Mcp Server Tool Approval",
)

tool_configs_create = _elevenlabs(
    name="tool_configs_create",
    args_schema=ToolConfigsCreateRequest,
    method="POST",
    url_template="v1/convai/mcp-servers/{mcp_server_id}/tool-configs",
    description="Create configuration overrides for a specific MCP tool.",
    action_label="Create Mcp Tool Configuration Override",
)

tool_configs_get = _elevenlabs(
    name="tool_configs_get",
    args_schema=ToolConfigsGetRequest,
    method="GET",
    url_template="v1/convai/mcp-servers/{mcp_server_id}/tool-configs/{tool_name}",
    description="Retrieve configuration overrides for a specific MCP tool.",
    action_label="Get Mcp Tool Configuration Override",
)

tool_configs_update = _elevenlabs(
    name="tool_configs_update",
    args_schema=ToolConfigsUpdateRequest,
    method="PATCH",
    url_template="v1/convai/mcp-servers/{mcp_server_id}/tool-configs/{tool_name}",
    description="Update configuration overrides for a specific MCP tool.",
    action_label="Update Mcp Tool Configuration Override",
)

tool_configs_delete = _elevenlabs(
    name="tool_configs_delete",
    args_schema=ToolConfigsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/mcp-servers/{mcp_server_id}/tool-configs/{tool_name}",
    description="Remove configuration overrides for a specific MCP tool.",
    action_label="Delete Mcp Tool Configuration Override",
)

live_count_get = _elevenlabs(
    name="live_count_get",
    args_schema=LiveCountGetRequest,
    method="GET",
    url_template="v1/convai/analytics/live-count",
    description="Get the live count of the ongoing conversations.",
    action_label="Get Live Count",
)

environment_variables_list = _elevenlabs(
    name="environment_variables_list",
    args_schema=EnvironmentVariablesListRequest,
    method="GET",
    url_template="v1/convai/environment-variables",
    description="List all environment variables for the workspace with optional filtering",
    action_label="List Environment Variables",
    pagination_override=ELEVENLABS_PAGINATION,
)

environment_variables_create = _elevenlabs(
    name="environment_variables_create",
    args_schema=EnvironmentVariablesCreateRequest,
    method="POST",
    url_template="v1/convai/environment-variables",
    description="Create a new environment variable for the workspace",
    action_label="Create Environment Variable",
)

environment_variables_get = _elevenlabs(
    name="environment_variables_get",
    args_schema=EnvironmentVariablesGetRequest,
    method="GET",
    url_template="v1/convai/environment-variables/{env_var_id}",
    description="Get a specific environment variable by ID",
    action_label="Get Environment Variable",
)

environment_variables_update = _elevenlabs(
    name="environment_variables_update",
    args_schema=EnvironmentVariablesUpdateRequest,
    method="PATCH",
    url_template="v1/convai/environment-variables/{env_var_id}",
    description=(
        "Replace an environment variable's values. Use null to remove its value for "
        "an environment (except production); delete an environment with "
        "`environments_delete`."
    ),
    action_label="Update Environment Variable",
)

environment_variables_delete = _elevenlabs(
    name="environment_variables_delete",
    args_schema=EnvironmentVariablesDeleteRequest,
    method="DELETE",
    url_template="v1/convai/environment-variables/{env_var_id}",
    description=(
        "Delete an environment variable and its values in all environments. WARNING: "
        "Agents are not checked. A variable that an agent still uses (custom LLM, "
        "webhooks or cloud storage export, on any branch or version) is deleted anyway,"
        " and that agent's conversations then fail. The delete is only rejected while "
        "tools, MCP servers or the workspace conversation initiation webhook use the "
        "variable."
    ),
    action_label="Delete Environment Variable",
)

environments_list = _elevenlabs(
    name="environments_list",
    args_schema=EnvironmentsListRequest,
    method="GET",
    url_template="v1/convai/environments",
    description="List the workspace environments, including 'production'.",
    action_label="List Environments",
)

environments_create = _elevenlabs(
    name="environments_create",
    args_schema=EnvironmentsCreateRequest,
    method="POST",
    url_template="v1/convai/environments",
    description=(
        "Create a workspace environment. Variables without a value for it fall back to "
        "their production value."
    ),
    action_label="Create Environment",
)

environments_delete = _elevenlabs(
    name="environments_delete",
    args_schema=EnvironmentsDeleteRequest,
    method="DELETE",
    url_template="v1/convai/environments/{environment}",
    description=(
        "Delete a workspace environment and remove its values from all environment "
        "variables. 'production' cannot be deleted."
    ),
    action_label="Delete Environment",
)

text_to_speech_convert = _elevenlabs(
    name="text_to_speech_convert",
    args_schema=TextToSpeechConvertRequest,
    method="POST",
    url_template="v1/text-to-speech/{voice_id}",
    description="Converts text into speech using a voice of your choice and returns audio.",
    action_label="Create speech",
)

text_to_speech_with_timestamps = _elevenlabs(
    name="text_to_speech_with_timestamps",
    args_schema=TextToSpeechWithTimestampsRequest,
    method="POST",
    url_template="v1/text-to-speech/{voice_id}/with-timestamps",
    description=(
        "Generate speech from text with precise character-level timing information for "
        "audio-text synchronization."
    ),
    action_label="Create speech with timing",
)

transcripts_get = _elevenlabs(
    name="transcripts_get",
    args_schema=TranscriptsGetRequest,
    method="GET",
    url_template="v1/speech-to-text/transcripts/{transcription_id}",
    description="Retrieve a previously generated transcript by its ID.",
    action_label="Get Transcript By Id",
)

transcripts_delete = _elevenlabs(
    name="transcripts_delete",
    args_schema=TranscriptsDeleteRequest,
    method="DELETE",
    url_template="v1/speech-to-text/transcripts/{transcription_id}",
    description="Delete a previously generated transcript by its ID.",
    action_label="Delete Transcript By Id",
)

speech_to_text_convert = _elevenlabs(
    name="speech_to_text_convert",
    args_schema=SpeechToTextConvertRequest,
    method="POST",
    url_template="v1/speech-to-text",
    description=(
        "Transcribe an audio or video file. If webhook is set to true, the request will"
        " be processed asynchronously and results sent to configured webhooks. When "
        "use_multi_channel is true and the provided audio has multiple channels, a "
        "'transcripts' object with separate transcripts for each channel is returned; "
        "set multichannel_output_style='combined' to instead receive a single "
        "transcript with all channels merged and sorted by time. Otherwise, returns a "
        "single transcript. The optional webhook_metadata parameter allows you to "
        "attach custom data that will be included in webhook responses for request "
        "correlation and tracking."
    ),
    action_label="Create transcript",
    body_format_override="multipart",
)

music_compose = _elevenlabs(
    name="music_compose",
    args_schema=MusicComposeRequest,
    method="POST",
    url_template="v1/music",
    description="Compose a song from a prompt or a composition plan.",
    action_label="Compose Music",
)

music_compose_detailed = _elevenlabs(
    name="music_compose_detailed",
    args_schema=MusicComposeDetailedRequest,
    method="POST",
    url_template="v1/music/detailed",
    description="Compose a song from a prompt or a composition plan.",
    action_label="Compose Music With A Detailed Response",
)

composition_plan_create = _elevenlabs(
    name="composition_plan_create",
    args_schema=CompositionPlanCreateRequest,
    method="POST",
    url_template="v1/music/plan",
    description=(
        "Create a composition plan for music generation. Usage of this endpoint does "
        "not cost any credits but is subject to rate limiting depending on your tier."
    ),
    action_label="Generate Composition Plan",
)

finetunes_list = _elevenlabs(
    name="finetunes_list",
    args_schema=FinetunesListRequest,
    method="GET",
    url_template="v1/music/finetunes",
    description=(
        "List music finetunes accessible to you (your own, workspace-shared, and "
        "ElevenLabs-curated), with optional filtering, sorting, and cursor pagination."
    ),
    action_label="Get Music Finetunes",
    pagination_override=ELEVENLABS_PAGINATION,
)

finetunes_get = _elevenlabs(
    name="finetunes_get",
    args_schema=FinetunesGetRequest,
    method="GET",
    url_template="v1/music/finetunes/{finetune_id}",
    description="Get a music finetune.",
    action_label="Get Music Finetune",
)

finetunes_delete = _elevenlabs(
    name="finetunes_delete",
    args_schema=FinetunesDeleteRequest,
    method="DELETE",
    url_template="v1/music/finetunes/{finetune_id}",
    description="Delete a music finetune",
    action_label="Delete Music Finetune",
)

finetunes_update = _elevenlabs(
    name="finetunes_update",
    args_schema=FinetunesUpdateRequest,
    method="PATCH",
    url_template="v1/music/finetunes/{finetune_id}",
    description="Update a music finetune.",
    action_label="Update Music Finetune",
)

speech_engine_create = _elevenlabs(
    name="speech_engine_create",
    args_schema=SpeechEngineCreateRequest,
    method="POST",
    url_template="v1/speech-engine",
    description="Create a new Speech Engine resource",
    action_label="Create Speech Engine",
)

speech_engine_list = _elevenlabs(
    name="speech_engine_list",
    args_schema=SpeechEngineListRequest,
    method="GET",
    url_template="v1/speech-engine",
    description="Returns a paginated list of Speech Engine resources.",
    action_label="List Speech Engines",
    pagination_override=ELEVENLABS_PAGINATION,
)

speech_engine_get = _elevenlabs(
    name="speech_engine_get",
    args_schema=SpeechEngineGetRequest,
    method="GET",
    url_template="v1/speech-engine/{speech_engine_id}",
    description="Retrieve a Speech Engine resource",
    action_label="Get Speech Engine",
)

speech_engine_update = _elevenlabs(
    name="speech_engine_update",
    args_schema=SpeechEngineUpdateRequest,
    method="PATCH",
    url_template="v1/speech-engine/{speech_engine_id}",
    description="Update a Speech Engine resource (partial update)",
    action_label="Update Speech Engine",
)

speech_engine_delete = _elevenlabs(
    name="speech_engine_delete",
    args_schema=SpeechEngineDeleteRequest,
    method="DELETE",
    url_template="v1/speech-engine/{speech_engine_id}",
    description="Delete a Speech Engine resource",
    action_label="Delete Speech Engine",
)

speech_engine_duplicate = _elevenlabs(
    name="speech_engine_duplicate",
    args_schema=SpeechEngineDuplicateRequest,
    method="POST",
    url_template="v1/speech-engine/{speech_engine_id}/duplicate",
    description="Create a new Speech Engine resource by duplicating an existing one",
    action_label="Duplicate Speech Engine",
)

voices_get_shared = _elevenlabs(
    name="voices_get_shared",
    args_schema=VoicesGetSharedRequest,
    method="GET",
    url_template="v1/shared-voices",
    description="Retrieves a list of shared voices.",
    action_label="Get shared voices",
)

voices_share = _elevenlabs(
    name="voices_share",
    args_schema=VoicesShareRequest,
    method="POST",
    url_template="v1/voices/add/{public_user_id}/{voice_id}",
    description="Add a shared voice to your collection of Voices",
    action_label="Add shared voice",
)

pvc_create = _elevenlabs(
    name="pvc_create",
    args_schema=PvcCreateRequest,
    method="POST",
    url_template="v1/voices/pvc",
    description="Creates a new PVC voice with metadata but no samples",
    action_label="Create PVC voice",
)

pvc_update = _elevenlabs(
    name="pvc_update",
    args_schema=PvcUpdateRequest,
    method="POST",
    url_template="v1/voices/pvc/{voice_id}",
    description="Edit PVC voice metadata",
    action_label="Edit Pvc Voice",
)

pvc_train = _elevenlabs(
    name="pvc_train",
    args_schema=PvcTrainRequest,
    method="POST",
    url_template="v1/voices/pvc/{voice_id}/train",
    description="Start PVC training process for a voice.",
    action_label="Run Pvc Training",
)

samples_update = _elevenlabs(
    name="samples_update",
    args_schema=SamplesUpdateRequest,
    method="POST",
    url_template="v1/voices/pvc/{voice_id}/samples/{sample_id}",
    description=(
        "Update a PVC voice sample - apply noise removal, select speaker, change trim "
        "times or file name."
    ),
    action_label="Update Pvc Voice Sample",
)

samples_delete = _elevenlabs(
    name="samples_delete",
    args_schema=SamplesDeleteRequest,
    method="DELETE",
    url_template="v1/voices/pvc/{voice_id}/samples/{sample_id}",
    description="Delete a sample from a PVC voice.",
    action_label="Delete Pvc Voice Sample",
)

pvc_samples_audio_get = _elevenlabs(
    name="pvc_samples_audio_get",
    args_schema=PvcSamplesAudioGetRequest,
    method="GET",
    url_template="v1/voices/pvc/{voice_id}/samples/{sample_id}/audio",
    description=(
        "Retrieve the first 30 seconds of voice sample audio with or without noise removal."
    ),
    action_label="Retrieve Voice Sample Audio",
)

waveform_get = _elevenlabs(
    name="waveform_get",
    args_schema=WaveformGetRequest,
    method="GET",
    url_template="v1/voices/pvc/{voice_id}/samples/{sample_id}/waveform",
    description="Retrieve the visual waveform of a voice sample.",
    action_label="Retrieve Voice Sample Visual Waveform",
)

speakers_get = _elevenlabs(
    name="speakers_get",
    args_schema=SpeakersGetRequest,
    method="GET",
    url_template="v1/voices/pvc/{voice_id}/samples/{sample_id}/speakers",
    description=(
        "Retrieve the status of the speaker separation process and the list of detected"
        " speakers if complete."
    ),
    action_label="Retrieve Speaker Separation Status",
)

speakers_separate = _elevenlabs(
    name="speakers_separate",
    args_schema=SpeakersSeparateRequest,
    method="POST",
    url_template="v1/voices/pvc/{voice_id}/samples/{sample_id}/separate-speakers",
    description="Start speaker separation process for a sample",
    action_label="Start Speaker Separation",
)

pvc_samples_speakers_audio_get = _elevenlabs(
    name="pvc_samples_speakers_audio_get",
    args_schema=PvcSamplesSpeakersAudioGetRequest,
    method="GET",
    url_template="v1/voices/pvc/{voice_id}/samples/{sample_id}/speakers/{speaker_id}/audio",
    description="Retrieve the separated audio for a specific speaker.",
    action_label="Retrieve Separated Speaker Audio",
)

captcha_get = _elevenlabs(
    name="captcha_get",
    args_schema=CaptchaGetRequest,
    method="GET",
    url_template="v1/voices/pvc/{voice_id}/captcha",
    description="Get captcha for PVC voice verification.",
    action_label="Get Pvc Voice Captcha",
)

samples_audio_get = _elevenlabs(
    name="samples_audio_get",
    args_schema=SamplesAudioGetRequest,
    method="GET",
    url_template="v1/voices/{voice_id}/samples/{sample_id}/audio",
    description="Returns the audio corresponding to a sample attached to a voice.",
    action_label="Get audio from sample",
)

voice_samples_delete = _elevenlabs(
    name="voice_samples_delete",
    args_schema=VoiceSamplesDeleteRequest,
    method="DELETE",
    url_template="v1/voices/{voice_id}/samples/{sample_id}",
    description="Removes a sample by its ID.",
    action_label="Delete voice sample",
)

settings_get_default = _elevenlabs(
    name="settings_get_default",
    args_schema=SettingsGetDefaultRequest,
    method="GET",
    url_template="v1/voices/settings/default",
    description=(
        'Gets the default settings for voices. "similarity_boost" corresponds '
        'to"Clarity + Similarity Enhancement" in the web app and "stability" '
        'corresponds to "Stability" slider in the web app.'
    ),
    action_label="Get default voice settings",
)

voice_settings_get = _elevenlabs(
    name="voice_settings_get",
    args_schema=VoiceSettingsGetRequest,
    method="GET",
    url_template="v1/voices/{voice_id}/settings",
    description=(
        'Returns the settings for a specific voice. "similarity_boost" corresponds '
        'to"Clarity + Similarity Enhancement" in the web app and "stability" '
        'corresponds to "Stability" slider in the web app.'
    ),
    action_label="Get voice settings",
)

voice_settings_update = _elevenlabs(
    name="voice_settings_update",
    args_schema=VoiceSettingsUpdateRequest,
    method="POST",
    url_template="v1/voices/{voice_id}/settings/edit",
    description=(
        'Edit your settings for a specific voice. "similarity_boost" corresponds to '
        '"Clarity + Similarity Enhancement" in the web app and "stability" corresponds '
        'to "Stability" slider in the web app.'
    ),
    action_label="Edit voice settings",
)

voices_get = _elevenlabs(
    name="voices_get",
    args_schema=VoicesGetRequest,
    method="GET",
    url_template="v1/voices/{voice_id}",
    description="Returns metadata about a specific voice.",
    action_label="Get voice",
)

voices_delete = _elevenlabs(
    name="voices_delete",
    args_schema=VoicesDeleteRequest,
    method="DELETE",
    url_template="v1/voices/{voice_id}",
    description="Deletes a voice by its ID.",
    action_label="Delete voice",
)

voices_update = _elevenlabs(
    name="voices_update",
    args_schema=VoicesUpdateRequest,
    method="POST",
    url_template="v1/voices/{voice_id}/edit",
    description="Edit a voice created by you.",
    action_label="Edit voice",
    body_format_override="multipart",
)

voices_search = _elevenlabs(
    name="voices_search",
    args_schema=VoicesSearchRequest,
    method="GET",
    url_template="v2/voices",
    description=(
        "Gets a list of all available voices for a user with search, filtering and pagination."
    ),
    action_label="List voices",
    pagination_override=VOICES_PAGINATION,
)

voices_replicate_to_isolated_env = _elevenlabs(
    name="voices_replicate_to_isolated_env",
    args_schema=VoicesReplicateToIsolatedEnvRequest,
    method="POST",
    url_template="v1/voices/{voice_id}/replicate-to-isolated-environment",
    description=(
        "Replicates an Instant Voice Clone or Voice Design voice to a workspace in a "
        "different data residency. The target workspace must belong to the same "
        "consolidated billing group. The user must have VOICES_WRITE in the source "
        "workspace, and be an admin on the source voice. Human users (i.e. not service "
        "accounts) must also have VOICES_WRITE in the target workspace. This endpoint "
        "is available on the central environment only."
    ),
    action_label="Replicate Voice To Isolated Environment",
)

collections_list = _elevenlabs(
    name="collections_list",
    args_schema=CollectionsListRequest,
    method="GET",
    url_template="v1/voices/collections",
    description="Returns all the voice collections the user has access to, sorted by title.",
    action_label="List Voice Collections",
)

collections_create = _elevenlabs(
    name="collections_create",
    args_schema=CollectionsCreateRequest,
    method="POST",
    url_template="v1/voices/collections",
    description="Creates a new voice collection. The caller becomes its admin.",
    action_label="Create Voice Collection",
)

collections_get = _elevenlabs(
    name="collections_get",
    args_schema=CollectionsGetRequest,
    method="GET",
    url_template="v1/voices/collections/{collection_id}",
    description="Returns a voice collection the user has access to.",
    action_label="Get Voice Collection",
)

collections_delete = _elevenlabs(
    name="collections_delete",
    args_schema=CollectionsDeleteRequest,
    method="DELETE",
    url_template="v1/voices/collections/{collection_id}",
    description=(
        "Deletes a voice collection. The voices in it are not deleted. Requires admin "
        "access to the collection."
    ),
    action_label="Delete Voice Collection",
)

collections_update = _elevenlabs(
    name="collections_update",
    args_schema=CollectionsUpdateRequest,
    method="PATCH",
    url_template="v1/voices/collections/{collection_id}",
    description=(
        "Updates the title and icon of a voice collection. Fields that are omitted are "
        "left unchanged. Requires editor access to the collection."
    ),
    action_label="Update Voice Collection",
)

collections_add_voice = _elevenlabs(
    name="collections_add_voice",
    args_schema=CollectionsAddVoiceRequest,
    method="POST",
    url_template="v1/voices/collections/{collection_id}/voice/{voice_id}",
    description=(
        "Adds a voice to a voice collection. Adding a voice that is already in the "
        "collection succeeds without changes. Requires editor access to the collection."
    ),
    action_label="Add Voice To Collection",
)

collections_remove_voice = _elevenlabs(
    name="collections_remove_voice",
    args_schema=CollectionsRemoveVoiceRequest,
    method="DELETE",
    url_template="v1/voices/collections/{collection_id}/voice/{voice_id}",
    description=(
        "Removes a voice from a voice collection. The voice itself is not deleted. "
        "Requires editor access to the collection."
    ),
    action_label="Remove Voice From Collection",
)

accents_get = _elevenlabs(
    name="accents_get",
    args_schema=AccentsGetRequest,
    method="GET",
    url_template="v1/voices/accents",
    description="Gets the list of available accents in the shared voice library.",
    action_label="Get Voice Accents",
)

text_to_dialogue_convert = _elevenlabs(
    name="text_to_dialogue_convert",
    args_schema=TextToDialogueConvertRequest,
    method="POST",
    url_template="v1/text-to-dialogue",
    description=(
        "Converts a list of text and voice ID pairs into speech (dialogue) and returns audio."
    ),
    action_label="Create dialogue",
)

text_to_dialogue_with_timestamps = _elevenlabs(
    name="text_to_dialogue_with_timestamps",
    args_schema=TextToDialogueWithTimestampsRequest,
    method="POST",
    url_template="v1/text-to-dialogue/with-timestamps",
    description=(
        "Generate dialogue from text with precise character-level timing information "
        "for audio-text synchronization."
    ),
    action_label="Text To Dialogue With Timestamps",
)

audio_effects_get_catalog = _elevenlabs(
    name="audio_effects_get_catalog",
    args_schema=AudioEffectsGetCatalogRequest,
    method="GET",
    url_template="v1/audio-effects/catalog",
    description=(
        "Lists the filter presets, reverb environments, and background noises that "
        "`audio_effects` can reference in Text to Speech, Text to Dialogue, and agent "
        "configurations."
    ),
    action_label="Get Audio Effects Catalog",
)

text_to_voice_design = _elevenlabs(
    name="text_to_voice_design",
    args_schema=TextToVoiceDesignRequest,
    method="POST",
    url_template="v1/text-to-voice/design",
    description=(
        "Design a voice via a prompt. This method returns a list of voice previews. "
        "Each preview has a generated_voice_id and a sample of the voice as base64 "
        "encoded mp3 audio. To create a voice use the generated_voice_id of the "
        "preferred preview with `text_to_voice_create`."
    ),
    action_label="Design A Voice.",
)

text_to_voice_create = _elevenlabs(
    name="text_to_voice_create",
    args_schema=TextToVoiceCreateRequest,
    method="POST",
    url_template="v1/text-to-voice",
    description=(
        "Create a voice from previously generated voice preview. This endpoint should"
        " be called after you fetched a generated_voice_id using "
        "`text_to_voice_design` or `text_to_voice_remix`."
    ),
    action_label="Create A New Voice From Voice Preview",
)

text_to_voice_remix = _elevenlabs(
    name="text_to_voice_remix",
    args_schema=TextToVoiceRemixRequest,
    method="POST",
    url_template="v1/text-to-voice/{voice_id}/remix",
    description=(
        "Remix an existing voice via a prompt. This method returns a list of voice "
        "previews. Each preview has a generated_voice_id and a sample of the voice as"
        " base64 encoded mp3 audio. To create a voice use the generated_voice_id of "
        "the preferred preview with `text_to_voice_create`."
    ),
    action_label="Remix A Voice.",
)

preview_stream = _elevenlabs(
    name="preview_stream",
    args_schema=PreviewStreamRequest,
    method="GET",
    url_template="v1/text-to-voice/{generated_voice_id}/stream",
    description=("Stream a voice preview that was created with `text_to_voice_design`."),
    action_label="Text To Voice Preview Streaming",
)

text_to_sound_effects_convert = _elevenlabs(
    name="text_to_sound_effects_convert",
    args_schema=TextToSoundEffectsConvertRequest,
    method="POST",
    url_template="v1/sound-generation",
    description=(
        "Turn text into sound effects for your videos, voice-overs or video games using"
        " the most advanced sound effects models in the world."
    ),
    action_label="Create sound effect",
)

audio_isolation_list = _elevenlabs(
    name="audio_isolation_list",
    args_schema=AudioIsolationListRequest,
    method="GET",
    url_template="v1/audio-isolation/history",
    description="Returns a list of all your audio isolation generations.",
    action_label="Get Audio Isolation History",
)

audio_isolation_delete = _elevenlabs(
    name="audio_isolation_delete",
    args_schema=AudioIsolationDeleteRequest,
    method="DELETE",
    url_template="v1/audio-isolation/history/{history_item_id}",
    description="Deletes a specific audio isolation history item and the associated media files.",
    action_label="Delete Audio Isolation History Item",
)

dubbing_project_create = _elevenlabs(
    name="dubbing_project_create",
    args_schema=DubbingProjectCreateRequest,
    method="POST",
    url_template="v1/dubbing/project",
    description=(
        "Create a dubbing project from an uploaded file (`file`) or a source URL "
        "(`source_url`).\n"
        "\n"
        "Returns as soon as the project record exists, before the source has been "
        "fetched: the project starts `queued` and reaches `ready` once its source has "
        "been transcribed. Add a language target to it for each language you want, or "
        "pass `target_language` to queue the first one here.\n"
        "\n"
        "Creating a project incurs a minimum charge of one language: you are charged "
        "for at least one language's dubbing when the project is created, before any "
        "output exists. This charge prepays the first language target — the first "
        "target you add, or the one queued via `target_language`, consumes it — and "
        "each additional language is charged separately.\n"
        "\n"
        "Preparation can take minutes on a long source, so we recommend passing "
        "`webhook_ids` to be notified when the project turns `ready` or `failed`, "
        "rather than polling for it."
    ),
    action_label="Create Dubbing Project",
    body_format_override="multipart",
)

dubbing_project_list = _elevenlabs(
    name="dubbing_project_list",
    args_schema=DubbingProjectListRequest,
    method="GET",
    url_template="v1/dubbing/project",
    description=(
        "List the dubbing projects in your workspace that you can access, newest first,"
        " cursor-paginated. Listed projects carry no `language_ids`; fetch a project, "
        "or list its language targets, to see them."
    ),
    action_label="List Dubbing Projects",
    pagination_override=ELEVENLABS_PAGINATION,
)

dubbing_project_get = _elevenlabs(
    name="dubbing_project_get",
    args_schema=DubbingProjectGetRequest,
    method="GET",
    url_template="v1/dubbing/project/{project_id}",
    description=(
        "Full project detail, including the IDs of every language target under it. To "
        "follow a project to `ready`, we recommend a `webhook_ids` subscription rather "
        "than polling this endpoint."
    ),
    action_label="Get Dubbing Project",
)

dubbing_project_delete = _elevenlabs(
    name="dubbing_project_delete",
    args_schema=DubbingProjectDeleteRequest,
    method="DELETE",
    url_template="v1/dubbing/project/{project_id}",
    description=(
        "Delete a project, every language target under it, and their stored media and "
        "outputs. This cannot be undone, and a dub already running is still billed."
    ),
    action_label="Delete Dubbing Project",
)

language_create = _elevenlabs(
    name="language_create",
    args_schema=LanguageCreateRequest,
    method="POST",
    url_template="v1/dubbing/project/{project_id}/language",
    description=(
        "Add a language to dub a project into, and queue the dub.\n"
        "\n"
        "This is the call that produces dubbed audio, and it is billed per generation. "
        "The target is created `queued` and starts as soon as the project is `ready`, "
        "so it can be added at any point after the project is created. It inherits the "
        "project's dubbing model and cannot pick another.\n"
        "\n"
        "A project created with `webhook_ids` sends a `dubbing_language_completed` "
        "event carrying the output download URLs, so we recommend subscribing rather "
        "than polling this target to completion."
    ),
    action_label="Create Dubbing Language Target",
)

language_list = _elevenlabs(
    name="language_list",
    args_schema=LanguageListRequest,
    method="GET",
    url_template="v1/dubbing/project/{project_id}/language",
    description=(
        "List a project's language targets, cursor-paginated, each with signed output "
        "URLs once it has produced an output."
    ),
    action_label="List Dubbing Language Targets",
    pagination_override=ELEVENLABS_PAGINATION,
)

language_get = _elevenlabs(
    name="language_get",
    args_schema=LanguageGetRequest,
    method="GET",
    url_template="v1/dubbing/project/{project_id}/language/{language_id}",
    description=(
        "Full language-target detail. Once the target reports `completed`, `outputs` "
        "carries the signed download URLs. To learn when that happens, we recommend the"
        " project's `webhook_ids` subscription rather than polling this endpoint; fetch"
        " here when a delivered URL has expired, or to reconcile after an edit."
    ),
    action_label="Get Dubbing Language Target",
)

language_delete = _elevenlabs(
    name="language_delete",
    args_schema=LanguageDeleteRequest,
    method="DELETE",
    url_template="v1/dubbing/project/{project_id}/language/{language_id}",
    description=(
        "Delete a language target and its outputs, leaving the project and its other "
        "languages intact. This cannot be undone, and a dub already running is still "
        "billed."
    ),
    action_label="Delete Dubbing Language Target",
)

transcript_get = _elevenlabs(
    name="transcript_get",
    args_schema=TranscriptGetRequest,
    method="GET",
    url_template="v1/dubbing/project/{project_id}/transcript",
    description=(
        "The project's source transcript, as editable segments. Available once the "
        "project is `ready`."
    ),
    action_label="Get Dubbing Transcript",
)

transcript_create_segment = _elevenlabs(
    name="transcript_create_segment",
    args_schema=TranscriptCreateSegmentRequest,
    method="POST",
    url_template="v1/dubbing/project/{project_id}/transcript/segment",
    description=(
        "Enterprise only. Add a new source segment to the transcript. Its span must lie"
        " within the source media, last between 0.1 and 25 seconds, and not overlap "
        "another segment by the same speaker. Bumps the project's `revision`, discards "
        "the affected translations in every language target, and marks any target that "
        "had already completed `stale`. No audio changes until you regenerate a target."
    ),
    action_label="Add Dubbing Transcript Segment",
)

transcript_update_segment = _elevenlabs(
    name="transcript_update_segment",
    args_schema=TranscriptUpdateSegmentRequest,
    method="PATCH",
    url_template="v1/dubbing/project/{project_id}/transcript/segment/{segment_id}",
    description=(
        "Enterprise only. Edit a source segment's text, speaker, or timing. Omitted "
        "fields are left unchanged. Bumps the project's `revision`, discards the "
        "affected translations in every language target, and marks any target that had "
        "already completed `stale`. No audio changes until you regenerate a target."
    ),
    action_label="Update Dubbing Transcript Segment",
)

transcript_delete_segment = _elevenlabs(
    name="transcript_delete_segment",
    args_schema=TranscriptDeleteSegmentRequest,
    method="DELETE",
    url_template="v1/dubbing/project/{project_id}/transcript/segment/{segment_id}",
    description=(
        "Enterprise only. Remove a source segment from the transcript so it is no "
        "longer dubbed. Bumps the project's `revision`, discards the affected "
        "translations in every language target, and marks any target that had already "
        "completed `stale`. No audio changes until you regenerate a target."
    ),
    action_label="Delete Dubbing Transcript Segment",
)

transcript_update_segments = _elevenlabs(
    name="transcript_update_segments",
    args_schema=TranscriptUpdateSegmentsRequest,
    method="PATCH",
    url_template="v1/dubbing/project/{project_id}/transcript/segments",
    description=(
        "Enterprise only. Edit several source segments' text, speaker, or timing in one"
        " atomic request: every edit applies or none does. Bumps the project's "
        "`revision`, discards the affected translations in every language target, and "
        "marks any target that had already completed `stale`. No audio changes until "
        "you regenerate a target."
    ),
    action_label="Update Dubbing Transcript Segments",
)

target_transcript_get = _elevenlabs(
    name="target_transcript_get",
    args_schema=TargetTranscriptGetRequest,
    method="GET",
    url_template="v1/dubbing/project/{project_id}/language/{language_id}/transcript",
    description=(
        "A language target's transcript: source segments with their translations. "
        "Available once the target has produced an output. Returns a conflict while the"
        " target is still on its first dub, since it has no translations to return yet."
    ),
    action_label="Get Dubbing Target Transcript",
)

target_transcript_update_segment = _elevenlabs(
    name="target_transcript_update_segment",
    args_schema=TargetTranscriptUpdateSegmentRequest,
    method="PATCH",
    url_template="v1/dubbing/project/{project_id}/language/{language_id}/transcript/segment/{segment_id}",
    description=(
        "Enterprise only. Edit a segment's translation for a language target. Omitted "
        "fields are left unchanged; an explicit null clears the field. Bumps the "
        "target's `revision` and marks it `stale` if it had already completed. The "
        "source transcript and the project's other languages are untouched, and no "
        "audio changes until you regenerate the target."
    ),
    action_label="Update Dubbing Target Transcript Segment",
)

target_transcript_update_segments = _elevenlabs(
    name="target_transcript_update_segments",
    args_schema=TargetTranscriptUpdateSegmentsRequest,
    method="PATCH",
    url_template="v1/dubbing/project/{project_id}/language/{language_id}/transcript/segments",
    description=(
        "Enterprise only. Edit several segments' translations for a language target in "
        "one atomic request: every edit applies or none does. Bumps the target's "
        "`revision` and marks it `stale` if it had already completed. The source "
        "transcript and the project's other languages are untouched, and no audio "
        "changes until you regenerate the target."
    ),
    action_label="Update Dubbing Target Transcript Segments",
)

transcript_regenerate = _elevenlabs(
    name="transcript_regenerate",
    args_schema=TranscriptRegenerateRequest,
    method="POST",
    url_template="v1/dubbing/project/{project_id}/language/{language_id}/transcript/regenerate",
    description=(
        "Enterprise only. Re-dub a target from its edited transcript, re-synthesizing "
        "only the edited regions (charged like a generation, less the free-regeneration"
        " allowance). Accepted asynchronously: the target returns to `processing` and "
        "sends a `dubbing_language_completed` event to the project's `webhook_ids` when"
        " the re-dub lands, carrying the new output URLs. Returns a conflict when the "
        "target has no edits to apply — nothing is dispatched and nothing is charged."
    ),
    action_label="Regenerate Dubbing Target",
)

pronunciation_dictionaries_create = _elevenlabs(
    name="pronunciation_dictionaries_create",
    args_schema=PronunciationDictionariesCreateRequest,
    method="POST",
    url_template="v1/pronunciation-dictionaries/add-from-rules",
    description="Creates a new pronunciation dictionary from provided rules.",
    action_label="Create a pronunciation dictionary from rules",
)

pronunciation_dictionaries_get = _elevenlabs(
    name="pronunciation_dictionaries_get",
    args_schema=PronunciationDictionariesGetRequest,
    method="GET",
    url_template="v1/pronunciation-dictionaries/{pronunciation_dictionary_id}",
    description="Get metadata for a pronunciation dictionary",
    action_label="Get pronunciation dictionary",
)

pronunciation_dictionaries_update = _elevenlabs(
    name="pronunciation_dictionaries_update",
    args_schema=PronunciationDictionariesUpdateRequest,
    method="PATCH",
    url_template="v1/pronunciation-dictionaries/{pronunciation_dictionary_id}",
    description="Partially update the pronunciation dictionary without changing the version",
    action_label="Update Pronunciation Dictionary",
)

pronunciation_dictionaries_download = _elevenlabs(
    name="pronunciation_dictionaries_download",
    args_schema=PronunciationDictionariesDownloadRequest,
    method="GET",
    url_template="v1/pronunciation-dictionaries/{dictionary_id}/{version_id}/download",
    description="Get a PLS file with a pronunciation dictionary version rules",
    action_label="Get pronunciation dictionary by version",
)

pronunciation_dictionaries_list = _elevenlabs(
    name="pronunciation_dictionaries_list",
    args_schema=PronunciationDictionariesListRequest,
    method="GET",
    url_template="v1/pronunciation-dictionaries",
    description=(
        "Get a list of the pronunciation dictionaries you have access to and their metadata"
    ),
    action_label="List pronunciation dictionaries",
    pagination_override=ELEVENLABS_PAGINATION,
)

rules_set = _elevenlabs(
    name="rules_set",
    args_schema=RulesSetRequest,
    method="POST",
    url_template="v1/pronunciation-dictionaries/{pronunciation_dictionary_id}/set-rules",
    description=(
        "Replaces all existing rules on the pronunciation dictionary with the provided ones."
    ),
    action_label="Set pronunciation dictionary rules",
)

rules_add = _elevenlabs(
    name="rules_add",
    args_schema=RulesAddRequest,
    method="POST",
    url_template="v1/pronunciation-dictionaries/{pronunciation_dictionary_id}/add-rules",
    description=(
        "Add rules to the pronunciation dictionary. If a rule with the same "
        "string_to_replace already exists, it will be replaced."
    ),
    action_label="Add pronunciation dictionary rules",
)

rules_remove = _elevenlabs(
    name="rules_remove",
    args_schema=RulesRemoveRequest,
    method="POST",
    url_template="v1/pronunciation-dictionaries/{pronunciation_dictionary_id}/remove-rules",
    description="Remove rules from the pronunciation dictionary",
    action_label="Remove pronunciation dictionary rules",
)

audio_native_create = _elevenlabs(
    name="audio_native_create",
    args_schema=AudioNativeCreateRequest,
    method="POST",
    url_template="v1/audio-native",
    description=(
        "Creates Audio Native enabled project, optionally starts conversion and returns"
        " project ID and embeddable HTML snippet."
    ),
    action_label="Create audio native project",
    body_format_override="multipart",
)

audio_native_get_settings = _elevenlabs(
    name="audio_native_get_settings",
    args_schema=AudioNativeGetSettingsRequest,
    method="GET",
    url_template="v1/audio-native/{project_id}/settings",
    description="Get player settings for the specific project.",
    action_label="Get Audio Native Project Settings",
)

audio_native_update_content_from_url = _elevenlabs(
    name="audio_native_update_content_from_url",
    args_schema=AudioNativeUpdateContentFromUrlRequest,
    method="POST",
    url_template="v1/audio-native/content",
    description=(
        "Finds an AudioNative project matching the provided URL, extracts content from "
        "the URL, updates the project content, and queues it for conversion and "
        "auto-publishing."
    ),
    action_label="Update Audio-Native Content From Url",
)

flows_video_list = _elevenlabs(
    name="flows_video_list",
    args_schema=FlowsVideoListRequest,
    method="GET",
    url_template="v1/flows/video",
    description="List the video generations created through this API, newest first.",
    action_label="List Video Generations",
    pagination_override=ELEVENLABS_PAGINATION,
)

flows_video_create = _elevenlabs(
    name="flows_video_create",
    args_schema=FlowsVideoCreateRequest,
    method="POST",
    url_template="v1/flows/video",
    description="Start a video generation with the selected model.",
    action_label="Create Video Generation",
)

flows_video_get = _elevenlabs(
    name="flows_video_get",
    args_schema=FlowsVideoGetRequest,
    method="GET",
    url_template="v1/flows/video/{generation_id}",
    description=(
        "Retrieve the status of a video generation, and retrieve its output URL once completed."
    ),
    action_label="Get Video Generation",
)

flows_image_list = _elevenlabs(
    name="flows_image_list",
    args_schema=FlowsImageListRequest,
    method="GET",
    url_template="v1/flows/image",
    description="List the image generations created through this API, newest first.",
    action_label="List Image Generations",
    pagination_override=ELEVENLABS_PAGINATION,
)

flows_image_create = _elevenlabs(
    name="flows_image_create",
    args_schema=FlowsImageCreateRequest,
    method="POST",
    url_template="v1/flows/image",
    description="Start an image generation with the selected model.",
    action_label="Create Image Generation",
)

flows_image_get = _elevenlabs(
    name="flows_image_get",
    args_schema=FlowsImageGetRequest,
    method="GET",
    url_template="v1/flows/image/{generation_id}",
    description=(
        "Retrieve the status of an image generation, and retrieve its output URL once completed."
    ),
    action_label="Get Image Generation",
)

flows_text_to_speech_list = _elevenlabs(
    name="flows_text_to_speech_list",
    args_schema=FlowsTextToSpeechListRequest,
    method="GET",
    url_template="v1/flows/text-to-speech",
    description="List the speech generations created through this API, newest first.",
    action_label="List Speech Generations",
    pagination_override=ELEVENLABS_PAGINATION,
)

flows_text_to_speech_create = _elevenlabs(
    name="flows_text_to_speech_create",
    args_schema=FlowsTextToSpeechCreateRequest,
    method="POST",
    url_template="v1/flows/text-to-speech",
    description=(
        "Start a speech generation with the selected model. Charged per character via"
        " text-to-speech billing. Use this over `text_to_speech_convert` for the "
        "asynchronous generation lifecycle or for models not offered there; for "
        "direct, synchronous speech synthesis, prefer `text_to_speech_convert`."
    ),
    action_label="Create Speech Generation",
)

flows_text_to_speech_get = _elevenlabs(
    name="flows_text_to_speech_get",
    args_schema=FlowsTextToSpeechGetRequest,
    method="GET",
    url_template="v1/flows/text-to-speech/{generation_id}",
    description=(
        "Retrieve the status of a speech generation, and retrieve its output URL once completed."
    ),
    action_label="Get Speech Generation",
)

templates_list = _elevenlabs(
    name="templates_list",
    args_schema=TemplatesListRequest,
    method="GET",
    url_template="v1/flows/templates",
    description=(
        "List the published flows templates in your workspace, together with each "
        "runnable version's inputs and outputs. Use the ids here as `template_id` / "
        "`version_id` on `runs_create`. Versions built on models that are not "
        "available to you through the API are left out, so `versions` is empty when "
        "none of a template's published versions is runnable through this API. "
        "Templates shared with you by link, or published to Explore from another "
        "workspace, are not listed but can still be fetched and run by `template_id`."
    ),
    action_label="List Templates",
    pagination_override=ELEVENLABS_PAGINATION,
)

templates_get = _elevenlabs(
    name="templates_get",
    args_schema=TemplatesGetRequest,
    method="GET",
    url_template="v1/flows/templates/{template_id}",
    description=(
        "Retrieve one flows template, together with each runnable version's inputs "
        "and outputs. `versions` is empty when no published version is runnable "
        "through this API. Works for any template you can open, including templates "
        "shared with you by link or published to Explore from another workspace, "
        "which `templates_list` does not list."
    ),
    action_label="Get Template",
)

runs_list = _elevenlabs(
    name="runs_list",
    args_schema=RunsListRequest,
    method="GET",
    url_template="v1/flows/templates/{template_id}/runs",
    description="List this template's runs created through this API, newest first.",
    action_label="List Template Runs",
    pagination_override=ELEVENLABS_PAGINATION,
)

runs_create = _elevenlabs(
    name="runs_create",
    args_schema=RunsCreateRequest,
    method="POST",
    url_template="v1/flows/templates/{template_id}/runs",
    description=(
        "Start a run of a flows template. Pass `version_id` to pin a snapshot, or "
        "omit it / pass `latest` to run the latest published version. Set input "
        "values under `inputs`, keyed by input port id. The response is the run in "
        "its initial state, with every output already listed under its port id in "
        "`outputs`. Include `webhook` to receive a `flows_template_run` event "
        "carrying the finished run once its `status` is `completed` or `failed`; this"
        " is the recommended way to wait. Without one, fetch `runs_get` at a modest "
        "interval until the `status` is terminal."
    ),
    action_label="Create Template Run",
)

runs_get = _elevenlabs(
    name="runs_get",
    args_schema=RunsGetRequest,
    method="GET",
    url_template="v1/flows/templates/{template_id}/runs/{run_id}",
    description=(
        "Retrieve a template run: its `status`, rolled up from its outputs, and each "
        "output's own status and download URL once completed."
    ),
    action_label="Get Template Run",
)

assets_list = _elevenlabs(
    name="assets_list",
    args_schema=AssetsListRequest,
    method="GET",
    url_template="v1/assets",
    description="List assets in the workspace, most recently created first.",
    action_label="List Assets",
    pagination_override=ELEVENLABS_PAGINATION,
)

assets_get = _elevenlabs(
    name="assets_get",
    args_schema=AssetsGetRequest,
    method="GET",
    url_template="v1/assets/{asset_id}",
    description="Retrieve a single asset by ID.",
    action_label="Get Asset",
)

assets_delete = _elevenlabs(
    name="assets_delete",
    args_schema=AssetsDeleteRequest,
    method="DELETE",
    url_template="v1/assets/{asset_id}",
    description="Delete an asset by ID.",
    action_label="Delete Asset",
)

projects_list = _elevenlabs(
    name="projects_list",
    args_schema=ProjectsListRequest,
    method="GET",
    url_template="v1/studio/projects",
    description="Returns a list of your Studio projects with metadata.",
    action_label="List Studio Projects",
)

projects_create = _elevenlabs(
    name="projects_create",
    args_schema=ProjectsCreateRequest,
    method="POST",
    url_template="v1/studio/projects",
    description=(
        "Creates a new Studio project, it can be either initialized as blank, from a "
        "document or from a URL."
    ),
    action_label="Create Studio Project",
    body_format_override="multipart",
)

projects_update = _elevenlabs(
    name="projects_update",
    args_schema=ProjectsUpdateRequest,
    method="POST",
    url_template="v1/studio/projects/{project_id}",
    description=(
        "Updates the specified Studio project by setting the values of the parameters passed."
    ),
    action_label="Update Studio Project",
)

projects_get = _elevenlabs(
    name="projects_get",
    args_schema=ProjectsGetRequest,
    method="GET",
    url_template="v1/studio/projects/{project_id}",
    description=(
        "Returns information about a specific Studio project. This endpoint returns "
        "more detailed information about a project than `projects_list`."
    ),
    action_label="Get Studio Project",
)

projects_delete = _elevenlabs(
    name="projects_delete",
    args_schema=ProjectsDeleteRequest,
    method="DELETE",
    url_template="v1/studio/projects/{project_id}",
    description="Deletes a Studio project.",
    action_label="Delete Studio Project",
)

projects_convert = _elevenlabs(
    name="projects_convert",
    args_schema=ProjectsConvertRequest,
    method="POST",
    url_template="v1/studio/projects/{project_id}/convert",
    description="Starts conversion of a Studio project and all of its chapters.",
    action_label="Convert Studio Project",
)

content_update = _elevenlabs(
    name="content_update",
    args_schema=ContentUpdateRequest,
    method="POST",
    url_template="v1/studio/projects/{project_id}/content",
    description="Updates Studio project content.",
    action_label="Update Studio Project Content",
    body_format_override="multipart",
)

project_snapshots_list = _elevenlabs(
    name="project_snapshots_list",
    args_schema=ProjectSnapshotsListRequest,
    method="GET",
    url_template="v1/studio/projects/{project_id}/snapshots",
    description="Retrieves a list of snapshots for a Studio project.",
    action_label="List Studio Project Snapshots",
)

projects_get_muted_tracks = _elevenlabs(
    name="projects_get_muted_tracks",
    args_schema=ProjectsGetMutedTracksRequest,
    method="GET",
    url_template="v1/studio/projects/{project_id}/muted-tracks",
    description="Returns a list of chapter IDs that have muted tracks in a project.",
    action_label="Get Project Muted Tracks",
)

project_snapshots_stream = _elevenlabs(
    name="project_snapshots_stream",
    args_schema=ProjectSnapshotsStreamRequest,
    method="POST",
    url_template="v1/studio/projects/{project_id}/snapshots/{project_snapshot_id}/stream",
    description="Stream the audio from a Studio project snapshot.",
    action_label="Stream Studio Project Audio",
)

project_snapshots_stream_archive = _elevenlabs(
    name="project_snapshots_stream_archive",
    args_schema=ProjectSnapshotsStreamArchiveRequest,
    method="POST",
    url_template="v1/studio/projects/{project_id}/snapshots/{project_snapshot_id}/archive",
    description="Returns a compressed archive of the Studio project's audio.",
    action_label="Stream Archive With Studio Project Audio",
)

chapters_list = _elevenlabs(
    name="chapters_list",
    args_schema=ChaptersListRequest,
    method="GET",
    url_template="v1/studio/projects/{project_id}/chapters",
    description="Returns a list of a Studio project's chapters.",
    action_label="List Chapters",
)

chapters_create = _elevenlabs(
    name="chapters_create",
    args_schema=ChaptersCreateRequest,
    method="POST",
    url_template="v1/studio/projects/{project_id}/chapters",
    description="Creates a new chapter either as blank or from a URL.",
    action_label="Create Chapter",
)

chapters_get = _elevenlabs(
    name="chapters_get",
    args_schema=ChaptersGetRequest,
    method="GET",
    url_template="v1/studio/projects/{project_id}/chapters/{chapter_id}",
    description="Returns information about a specific chapter.",
    action_label="Get Chapter",
)

chapters_update = _elevenlabs(
    name="chapters_update",
    args_schema=ChaptersUpdateRequest,
    method="POST",
    url_template="v1/studio/projects/{project_id}/chapters/{chapter_id}",
    description="Updates a chapter.",
    action_label="Update Chapter",
)

chapters_delete = _elevenlabs(
    name="chapters_delete",
    args_schema=ChaptersDeleteRequest,
    method="DELETE",
    url_template="v1/studio/projects/{project_id}/chapters/{chapter_id}",
    description="Deletes a chapter.",
    action_label="Delete Chapter",
)

chapters_convert = _elevenlabs(
    name="chapters_convert",
    args_schema=ChaptersConvertRequest,
    method="POST",
    url_template="v1/studio/projects/{project_id}/chapters/{chapter_id}/convert",
    description="Starts conversion of a specific chapter.",
    action_label="Convert Chapter",
)

chapter_snapshots_list = _elevenlabs(
    name="chapter_snapshots_list",
    args_schema=ChapterSnapshotsListRequest,
    method="GET",
    url_template="v1/studio/projects/{project_id}/chapters/{chapter_id}/snapshots",
    description=(
        "Gets information about all the snapshots of a chapter. Each snapshot can be "
        "downloaded as audio. Whenever a chapter is converted a snapshot will "
        "automatically be created."
    ),
    action_label="List Chapter Snapshots",
)

chapter_snapshots_stream = _elevenlabs(
    name="chapter_snapshots_stream",
    args_schema=ChapterSnapshotsStreamRequest,
    method="POST",
    url_template="v1/studio/projects/{project_id}/chapters/{chapter_id}/snapshots/{chapter_snapshot_id}/stream",
    description=(
        "Stream the audio from a chapter snapshot. Use `chapter_snapshots_list` to "
        "return the snapshots of a chapter."
    ),
    action_label="Stream Chapter Audio",
)

projects_pronunciation_dictionaries_add = _elevenlabs(
    name="projects_pronunciation_dictionaries_add",
    args_schema=ProjectsPronunciationDictionariesAddRequest,
    method="POST",
    url_template="v1/studio/projects/{project_id}/pronunciation-dictionaries",
    description=(
        "Create a set of pronunciation dictionaries acting on a project. This will "
        "automatically mark text within this project as requiring reconverting where "
        "the new dictionary would apply or the old one no longer does."
    ),
    action_label="Create Pronunciation Dictionaries",
)

studio_create_podcast = _elevenlabs(
    name="studio_create_podcast",
    args_schema=StudioCreatePodcastRequest,
    method="POST",
    url_template="v1/studio/podcasts",
    description=(
        "Create and auto-convert a podcast project. Currently, the LLM cost is covered "
        "by us but you will still be charged for the audio generation. In the future, "
        "you will be charged for both the LLM and audio generation costs."
    ),
    action_label="Create Podcast",
)

chapter_snapshots_get = _elevenlabs(
    name="chapter_snapshots_get",
    args_schema=ChapterSnapshotsGetRequest,
    method="GET",
    url_template="v1/studio/projects/{project_id}/chapters/{chapter_id}/snapshots/{chapter_snapshot_id}",
    description="Returns the chapter snapshot.",
    action_label="Get Chapter Snapshot",
)

project_snapshots_get = _elevenlabs(
    name="project_snapshots_get",
    args_schema=ProjectSnapshotsGetRequest,
    method="GET",
    url_template="v1/studio/projects/{project_id}/snapshots/{project_snapshot_id}",
    description="Returns the project snapshot.",
    action_label="Get Project Snapshot",
)

history_list = _elevenlabs(
    name="history_list",
    args_schema=HistoryListRequest,
    method="GET",
    url_template="v1/history",
    description=(
        "Returns a list of your generated audio (e.g. text to speech, speech to speech,"
        " Studio, dubbing). Music and SFX generations are not included and cannot "
        "currently be retrieved via the API."
    ),
    action_label="Get generated items",
    pagination_override=HISTORY_PAGINATION,
)

history_get = _elevenlabs(
    name="history_get",
    args_schema=HistoryGetRequest,
    method="GET",
    url_template="v1/history/{history_item_id}",
    description="Retrieves a history item.",
    action_label="Get history item",
)

history_delete = _elevenlabs(
    name="history_delete",
    args_schema=HistoryDeleteRequest,
    method="DELETE",
    url_template="v1/history/{history_item_id}",
    description="Delete a history item by its ID",
    action_label="Delete history item",
)

history_get_audio = _elevenlabs(
    name="history_get_audio",
    args_schema=HistoryGetAudioRequest,
    method="GET",
    url_template="v1/history/{history_item_id}/audio",
    description="Returns the audio of an history item.",
    action_label="Get audio from history item",
)

history_download = _elevenlabs(
    name="history_download",
    args_schema=HistoryDownloadRequest,
    method="POST",
    url_template="v1/history/download",
    description=(
        "Download one or more history items. If one history item ID is provided, we "
        "will return a single audio file. If more than one history item IDs are "
        "provided, we will provide the history items packed into a .zip file."
    ),
    action_label="Download history items",
)

models_list = _elevenlabs(
    name="models_list",
    args_schema=ModelsListRequest,
    method="GET",
    url_template="v1/models",
    description="Gets a list of available models.",
    action_label="List models",
)

single_use_create = _elevenlabs(
    name="single_use_create",
    args_schema=SingleUseCreateRequest,
    method="POST",
    url_template="v1/single-use-token/{token_type}",
    description=(
        "Generate a time limited single-use token with embedded authentication for "
        "frontend clients."
    ),
    action_label="Create Single Use Token",
)

requests_get = _elevenlabs(
    name="requests_get",
    args_schema=RequestsGetRequest,
    method="POST",
    url_template="v1/workspace/analytics/requests",
    description=(
        "Returns a list of API requests. Supports filtering by time range, column "
        "filters, and search terms. At least one of start_time or end_time must be "
        "provided. An optional sort parameter controls timestamp ordering. Results are "
        "ordered by timestamp. Descending if end_time is used, ascending if start_time "
        "is used. The response is a tabular structure with columns, column_types, "
        "column_units, and rows."
    ),
    action_label="List Api Requests",
)

usage_get_usage_by_product_over_time = _elevenlabs(
    name="usage_get_usage_by_product_over_time",
    args_schema=UsageGetUsageByProductOverTimeRequest,
    method="POST",
    url_template="v1/workspace/analytics/query/usage-by-product-over-time",
    description=(
        "Returns credit usage broken down by product type over time. The response is a "
        "tabular structure with columns, column_types, column_units, and rows. Some id "
        "columns also get a display-name column, such as user_label or voice_name, "
        "appended after the existing columns."
    ),
    action_label="Get Workspace Usage",
)

user_get = _elevenlabs(
    name="user_get",
    args_schema=UserGetRequest,
    method="GET",
    url_template="v1/user",
    description="Gets information about the user",
    action_label="Get user",
)

subscription_get = _elevenlabs(
    name="subscription_get",
    args_schema=SubscriptionGetRequest,
    method="GET",
    url_template="v1/user/subscription",
    description="Gets extended information about the users subscription",
    action_label="Get user subscription",
)

service_accounts_list = _elevenlabs(
    name="service_accounts_list",
    args_schema=ServiceAccountsListRequest,
    method="GET",
    url_template="v1/service-accounts",
    description="List all service accounts in the workspace",
    action_label="Get service accounts",
)

service_accounts_create = _elevenlabs(
    name="service_accounts_create",
    args_schema=ServiceAccountsCreateRequest,
    method="POST",
    url_template="v1/service-accounts",
    description=(
        "Create a new service account in the workspace. By default, a workspace can "
        "have up to 20 service accounts. Enterprise customers may request an increase "
        "to this limit, up to 100."
    ),
    action_label="Create Service Account",
)

api_keys_list = _elevenlabs(
    name="api_keys_list",
    args_schema=ApiKeysListRequest,
    method="GET",
    url_template="v1/service-accounts/{service_account_user_id}/api-keys",
    description="Get all API keys for a service account",
    action_label="Get API keys",
)

api_keys_create = _elevenlabs(
    name="api_keys_create",
    args_schema=ApiKeysCreateRequest,
    method="POST",
    url_template="v1/service-accounts/{service_account_user_id}/api-keys",
    description="Create a new API key for a service account",
    action_label="Create API key",
)

api_keys_delete = _elevenlabs(
    name="api_keys_delete",
    args_schema=ApiKeysDeleteRequest,
    method="DELETE",
    url_template="v1/service-accounts/{service_account_user_id}/api-keys/{api_key_id}",
    description="Delete an existing API key for a service account",
    action_label="Delete API key",
)

api_keys_update = _elevenlabs(
    name="api_keys_update",
    args_schema=ApiKeysUpdateRequest,
    method="PATCH",
    url_template="v1/service-accounts/{service_account_user_id}/api-keys/{api_key_id}",
    description="Update an existing API key for a service account",
    action_label="Update API key",
)

api_keys_disable = _elevenlabs(
    name="api_keys_disable",
    args_schema=ApiKeysDisableRequest,
    method="POST",
    url_template="v1/service-accounts/{service_account_user_id}/api-keys/{api_key_id}/disable",
    description=(
        "Disable an existing API key for a service account without changing its other "
        "settings. This stays available after a workspace downgrades off a plan that "
        "includes service accounts. Turning the key back on still requires that plan."
    ),
    action_label="Disable Service Account Api Key",
)

workspace_api_keys_disable = _elevenlabs(
    name="workspace_api_keys_disable",
    args_schema=WorkspaceApiKeysDisableRequest,
    method="POST",
    url_template="v1/workspaces/api-keys/disable",
    description=(
        "Disable the API key used to authenticate this request. Requires the query "
        "parameter `api_key_name=self` as an explicit confirmation."
    ),
    action_label="Disable API key",
)

workspace_set_third_party_policy = _elevenlabs(
    name="workspace_set_third_party_policy",
    args_schema=WorkspaceSetThirdPartyPolicyRequest,
    method="POST",
    url_template="v1/workspaces/api-keys/third-party-disabling",
    description=(
        "Set the workspace-wide Third-Party Disabling policy. When set, it forces, for "
        "every API key in the workspace, whether the holder of a key (potentially a "
        "third party who found it) may disable it via the self-disable endpoint or when"
        " it leaks publicly — overriding each key's own setting. Pass `true` to allow "
        "it for all keys, `false` to forbid it for all keys, or `null` to clear the "
        "override so per-key values and the plan default apply again. Workspace admins "
        "only."
    ),
    action_label="Set Workspace Third-Party Disabling Policy",
)

audit_logs_list = _elevenlabs(
    name="audit_logs_list",
    args_schema=AuditLogsListRequest,
    method="GET",
    url_template="v1/workspace/audit-logs",
    description=(
        "Returns the audit log for the workspace. Requires enterprise tier and the "
        "audit_log_read permission."
    ),
    action_label="Get Workspace Audit Logs",
    pagination_override=ELEVENLABS_PAGINATION,
)

auth_connections_list = _elevenlabs(
    name="auth_connections_list",
    args_schema=AuthConnectionsListRequest,
    method="GET",
    url_template="v1/workspace/auth-connections",
    description="Get all auth connections for the workspace",
    action_label="Get Workspace Auth Connections",
)

auth_connections_create = _elevenlabs(
    name="auth_connections_create",
    args_schema=AuthConnectionsCreateRequest,
    method="POST",
    url_template="v1/workspace/auth-connections",
    description="Create a new OAuth2 auth connection for the workspace",
    action_label="Create Workspace Auth Connection",
)

auth_connections_delete = _elevenlabs(
    name="auth_connections_delete",
    args_schema=AuthConnectionsDeleteRequest,
    method="DELETE",
    url_template="v1/workspace/auth-connections/{auth_connection_id}",
    description="Delete an auth connection",
    action_label="Delete Workspace Auth Connection",
)

auth_connections_update = _elevenlabs(
    name="auth_connections_update",
    args_schema=AuthConnectionsUpdateRequest,
    method="PATCH",
    url_template="v1/workspace/auth-connections/{auth_connection_id}",
    description="Update an auth connection",
    action_label="Update Workspace Auth Connection",
)

groups_list = _elevenlabs(
    name="groups_list",
    args_schema=GroupsListRequest,
    method="GET",
    url_template="v1/workspace/groups",
    description="Get all groups in the workspace",
    action_label="List workspace groups",
)

groups_search = _elevenlabs(
    name="groups_search",
    args_schema=GroupsSearchRequest,
    method="GET",
    url_template="v1/workspace/groups/search",
    description=(
        "Searches for user groups in the workspace. Multiple or no groups may be returned."
    ),
    action_label="Search user group",
)

members_remove = _elevenlabs(
    name="members_remove",
    args_schema=MembersRemoveRequest,
    method="POST",
    url_template="v1/workspace/groups/{group_id}/members/remove",
    description=(
        "Removes a member from the specified group. Requires `group_members_manage` permission."
    ),
    action_label="Remove member from user group",
)

members_add = _elevenlabs(
    name="members_add",
    args_schema=MembersAddRequest,
    method="POST",
    url_template="v1/workspace/groups/{group_id}/members",
    description=(
        "Adds a member of your workspace to the specified group. Requires "
        "`group_members_manage` permission."
    ),
    action_label="Add member to user group",
)

invites_create = _elevenlabs(
    name="invites_create",
    args_schema=InvitesCreateRequest,
    method="POST",
    url_template="v1/workspace/invites/add",
    description=(
        "Sends an email invitation to join your workspace to the provided email. If the"
        " user doesn't have an account they will be prompted to create one. If the user"
        " accepts this invite they will be added as a user to your workspace and your "
        "subscription using one of your seats. This endpoint may only be called by "
        "workspace members with the WORKSPACE_MEMBERS_INVITE permission. If the user is"
        " already in the workspace a 400 error will be returned."
    ),
    action_label="Invite user",
)

invites_create_batch = _elevenlabs(
    name="invites_create_batch",
    args_schema=InvitesCreateBatchRequest,
    method="POST",
    url_template="v1/workspace/invites/add-bulk",
    description=(
        "Sends email invitations to join your workspace to the provided emails. "
        "Requires all email addresses to be part of a verified domain. If the users "
        "don't have an account they will be prompted to create one. If the users accept"
        " these invites they will be added as users to your workspace and your "
        "subscription using one of your seats. This endpoint may only be called by "
        "workspace members with the WORKSPACE_MEMBERS_INVITE permission."
    ),
    action_label="Invite Multiple Users",
)

invites_delete = _elevenlabs(
    name="invites_delete",
    args_schema=InvitesDeleteRequest,
    method="DELETE",
    url_template="v1/workspace/invites",
    description=(
        "Invalidates an existing email invitation. The invitation will still show up in"
        " the inbox it has been delivered to, but activating it to join the workspace "
        "won't work. This endpoint may only be called by workspace members with the "
        "WORKSPACE_MEMBERS_INVITE permission."
    ),
    action_label="Delete invite",
)

members_list = _elevenlabs(
    name="members_list",
    args_schema=MembersListRequest,
    method="GET",
    url_template="v1/workspace/members",
    description=(
        "Gets a list of all members of the workspace, including locked members. Service"
        " accounts are excluded. Requires the workspace_members_read permission."
    ),
    action_label="Get Workspace Members",
)

members_update = _elevenlabs(
    name="members_update",
    args_schema=MembersUpdateRequest,
    method="POST",
    url_template="v1/workspace/members",
    description=(
        "Updates attributes of a workspace member. Apart from the email identifier, all"
        " parameters will remain unchanged unless specified. This endpoint may only be "
        "called by workspace administrators."
    ),
    action_label="Update member",
)

resources_get = _elevenlabs(
    name="resources_get",
    args_schema=ResourcesGetRequest,
    method="GET",
    url_template="v1/workspace/resources/{resource_id}",
    description="Gets the metadata of a resource by ID.",
    action_label="Get Resource",
)

resources_share = _elevenlabs(
    name="resources_share",
    args_schema=ResourcesShareRequest,
    method="POST",
    url_template="v1/workspace/resources/{resource_id}/share",
    description=(
        "Grants a role (one of 'admin', 'editor', 'commenter', or 'viewer') on a "
        "workspace resource to a user, group, or workspace (service account) API key. "
        "This overrides any existing role the target has on the resource. To target a "
        "user or service account, pass only the user email; the user must be in your "
        "workspace. To target a group, pass only the group id. To target a workspace "
        "(service account) API key, pass the api key id; the resource will be shared "
        "with the service account associated with that key. You must have admin access "
        "to the resource to share it."
    ),
    action_label="Share Workspace Resource",
)

resources_unshare = _elevenlabs(
    name="resources_unshare",
    args_schema=ResourcesUnshareRequest,
    method="POST",
    url_template="v1/workspace/resources/{resource_id}/unshare",
    description=(
        "Removes any existing role on a workspace resource from a user, group, or "
        "workspace (service account) API key. To target a user or service account, pass"
        " only the user email; the user must be in your workspace. To target a group, "
        "pass only the group id. To target a workspace (service account) API key, pass "
        "the api key id; the resource will be unshared from the service account "
        "associated with that key. You must have admin access to the resource to "
        "unshare it. You cannot remove permissions from the user who created the "
        "resource."
    ),
    action_label="Unshare Workspace Resource",
)

webhooks_list = _elevenlabs(
    name="webhooks_list",
    args_schema=WebhooksListRequest,
    method="GET",
    url_template="v1/workspace/webhooks",
    description="List all webhooks for a workspace",
    action_label="List Workspace Webhooks",
)

webhooks_create = _elevenlabs(
    name="webhooks_create",
    args_schema=WebhooksCreateRequest,
    method="POST",
    url_template="v1/workspace/webhooks",
    description="Create a new webhook for the workspace with the specified authentication type.",
    action_label="Create Workspace Webhook",
)

webhooks_delete = _elevenlabs(
    name="webhooks_delete",
    args_schema=WebhooksDeleteRequest,
    method="DELETE",
    url_template="v1/workspace/webhooks/{webhook_id}",
    description="Delete the specified workspace webhook",
    action_label="Delete Workspace Webhook",
)

webhooks_update = _elevenlabs(
    name="webhooks_update",
    args_schema=WebhooksUpdateRequest,
    method="PATCH",
    url_template="v1/workspace/webhooks/{webhook_id}",
    description="Update the specified workspace webhook",
    action_label="Update Workspace Webhook",
)

hold_audio_create = _elevenlabs(
    name="hold_audio_create",
    args_schema=HoldAudioCreateRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/hold-audio",
    description=(
        "Sets the custom hold audio played on loop to callers waiting in the agent's "
        "concurrency wait queue. Replaces any previously uploaded clip."
    ),
    action_label="Post Agent Hold Audio",
    body_format_override="multipart",
)

files_create = _elevenlabs(
    name="files_create",
    args_schema=FilesCreateRequest,
    method="POST",
    url_template="v1/convai/conversations/{conversation_id}/files",
    description=(
        "Upload an image, PDF, or text file for a conversation. Returns a unique file "
        "ID that can be used to reference the file in the conversation."
    ),
    action_label="Upload File",
    body_format_override="multipart",
)

documents_create_from_file = _elevenlabs(
    name="documents_create_from_file",
    args_schema=DocumentsCreateFromFileRequest,
    method="POST",
    url_template="v1/convai/knowledge-base/file",
    description="Create a knowledge base document generated form the uploaded file.",
    action_label="Create File Document",
    body_format_override="multipart",
)

document_update_file = _elevenlabs(
    name="document_update_file",
    args_schema=DocumentUpdateFileRequest,
    method="PATCH",
    url_template="v1/convai/knowledge-base/{documentation_id}/update-file",
    description=(
        "Update the source file of a file document. The document name, content, and "
        "metadata are updated to reflect the new file. Any manual content edits will be"
        " overwritten."
    ),
    action_label="Update File Document",
    body_format_override="multipart",
)

avatar_create = _elevenlabs(
    name="avatar_create",
    args_schema=AvatarCreateRequest,
    method="POST",
    url_template="v1/convai/agents/{agent_id}/avatar",
    description="Sets the avatar for an agent displayed in the widget",
    action_label="Post Agent Avatar",
    body_format_override="multipart",
)

music_video_to_music = _elevenlabs(
    name="music_video_to_music",
    args_schema=MusicVideoToMusicRequest,
    method="POST",
    url_template="v1/music/video-to-music",
    description=(
        "Generate background music from one or more video files. Videos are combined in"
        " order. Optional description and style tags influence the generated music."
    ),
    action_label="Video To Music",
    body_format_override="multipart",
)

music_upload = _elevenlabs(
    name="music_upload",
    args_schema=MusicUploadRequest,
    method="POST",
    url_template="v1/music/upload",
    description=(
        "Upload a music file to be later used for inpainting. Price for uploading is "
        "the same as the one for song generation. All uploaded content gets inspected "
        "for copyright infringement. If copyrighted content is detected, half of the "
        "request cost is still charged."
    ),
    action_label="Upload Music",
    body_format_override="multipart",
)

music_separate_stems = _elevenlabs(
    name="music_separate_stems",
    args_schema=MusicSeparateStemsRequest,
    method="POST",
    url_template="v1/music/stem-separation",
    description=(
        "Separate an audio file into individual stems. This endpoint might have high "
        "latency, depending on the length of the audio file."
    ),
    action_label="Stem Separation",
    body_format_override="multipart",
)

finetunes_create = _elevenlabs(
    name="finetunes_create",
    args_schema=FinetunesCreateRequest,
    method="POST",
    url_template="v1/music/finetunes",
    description="Create a new music finetune",
    action_label="Create Music Finetune",
    body_format_override="multipart",
)

samples_create = _elevenlabs(
    name="samples_create",
    args_schema=SamplesCreateRequest,
    method="POST",
    url_template="v1/voices/pvc/{voice_id}/samples",
    description="Add audio samples to a PVC voice",
    action_label="Add Samples To Pvc Voice",
    body_format_override="multipart",
)

verification_request = _elevenlabs(
    name="verification_request",
    args_schema=VerificationRequestRequest,
    method="POST",
    url_template="v1/voices/pvc/{voice_id}/verification",
    description="Request manual verification for a PVC voice.",
    action_label="Request Manual Verification",
    body_format_override="multipart",
)

captcha_verify = _elevenlabs(
    name="captcha_verify",
    args_schema=CaptchaVerifyRequest,
    method="POST",
    url_template="v1/voices/pvc/{voice_id}/captcha",
    description="Submit captcha verification for PVC voice.",
    action_label="Verify Pvc Voice Captcha",
    body_format_override="multipart",
)

ivc_create = _elevenlabs(
    name="ivc_create",
    args_schema=IvcCreateRequest,
    method="POST",
    url_template="v1/voices/add",
    description="Create a voice clone and add it to your Voices",
    action_label="Create voice clone",
    body_format_override="multipart",
)

voices_find_similar_voices = _elevenlabs(
    name="voices_find_similar_voices",
    args_schema=VoicesFindSimilarVoicesRequest,
    method="POST",
    url_template="v1/similar-voices",
    description=(
        "Returns a list of shared voices similar to the provided audio sample. If "
        "neither similarity_threshold nor top_k is provided, we will apply default "
        "values."
    ),
    action_label="List similar voices",
    body_format_override="multipart",
)

speech_to_speech_convert = _elevenlabs(
    name="speech_to_speech_convert",
    args_schema=SpeechToSpeechConvertRequest,
    method="POST",
    url_template="v1/voice-changer/{voice_id}",
    description=(
        "Transform audio from one voice to another. Maintain full control over emotion,"
        " timing and delivery."
    ),
    action_label="Voice changer",
    body_format_override="multipart",
)

audio_isolation_convert = _elevenlabs(
    name="audio_isolation_convert",
    args_schema=AudioIsolationConvertRequest,
    method="POST",
    url_template="v1/audio-isolation",
    description="Removes background noise from audio.",
    action_label="Audio isolation",
    body_format_override="multipart",
)

forced_alignment_create = _elevenlabs(
    name="forced_alignment_create",
    args_schema=ForcedAlignmentCreateRequest,
    method="POST",
    url_template="v1/forced-alignment",
    description=(
        "Force align an audio file to text. Use this endpoint to get the timing "
        "information for each character and word in an audio file based on a provided "
        "text transcript."
    ),
    action_label="Create Forced Alignment",
    body_format_override="multipart",
)

pronunciation_dictionaries_upload = _elevenlabs(
    name="pronunciation_dictionaries_upload",
    args_schema=PronunciationDictionariesUploadRequest,
    method="POST",
    url_template="v1/pronunciation-dictionaries/add-from-file",
    description="Creates a new pronunciation dictionary from a lexicon .PLS file",
    action_label="Create a pronunciation dictionary from a file",
    body_format_override="multipart",
)

audio_native_update = _elevenlabs(
    name="audio_native_update",
    args_schema=AudioNativeUpdateRequest,
    method="POST",
    url_template="v1/audio-native/{project_id}/content",
    description="Updates content for the specific AudioNative Project.",
    action_label="Update audio native project",
    body_format_override="multipart",
)

assets_create = _elevenlabs(
    name="assets_create",
    args_schema=AssetsCreateRequest,
    method="POST",
    url_template="v1/assets",
    description="Upload a new asset.",
    action_label="Upload Asset",
    body_format_override="multipart",
)

TOOLS: list[Tool] = [
    assets_create,
    audio_native_update,
    pronunciation_dictionaries_upload,
    forced_alignment_create,
    audio_isolation_convert,
    speech_to_speech_convert,
    voices_find_similar_voices,
    ivc_create,
    captcha_verify,
    verification_request,
    samples_create,
    finetunes_create,
    music_separate_stems,
    music_upload,
    music_video_to_music,
    avatar_create,
    document_update_file,
    documents_create_from_file,
    files_create,
    hold_audio_create,
    branches_list,
    branches_create,
    branches_get,
    branches_update,
    branches_preview_merge,
    branches_merge,
    branches_preview_rebase,
    branches_rebase,
    procedures_list,
    procedures_create,
    procedures_compile,
    procedures_get,
    procedures_remove,
    drafts_get,
    drafts_delete,
    drafts_update,
    merge_proposals_list,
    merge_proposals_create,
    merge_proposals_get,
    merge_proposals_update,
    merge_proposals_submit_review,
    merge_proposals_add_comment,
    merge_proposals_merge,
    deployments_create,
    deployments_list,
    drafts_create,
    agent_drafts_delete,
    versions_get,
    hold_audio_delete,
    agents_create,
    agents_get,
    agents_update,
    agents_delete,
    agents_list,
    agents_duplicate,
    link_get,
    llm_usage_calculate,
    agent_summaries_get,
    analysis_run,
    analysis_run_evaluation,
    messages_text_search,
    messages_search,
    topics_get,
    tags_list,
    tags_create,
    tags_get,
    tags_update,
    tags_delete,
    tags_assign,
    tags_unassign,
    conversations_list,
    conversations_get,
    conversations_delete,
    conversations_get_summary,
    conversations_audio_get,
    conversations_get_signed_url,
    conversations_get_webrtc_token,
    realtime_create_client_secret,
    feedback_create,
    files_delete,
    conversations_get_sip_messages,
    conversations_resolve,
    triage_tickets_list_for_workspace,
    triage_tickets_create,
    triage_tickets_list,
    triage_tickets_create_manual,
    triage_tickets_list_assignable_users,
    triage_tickets_get,
    triage_tickets_update,
    triage_tickets_delete,
    triage_tickets_add_comment,
    triage_tickets_add_turn_comment,
    triage_tickets_merge,
    users_list,
    tools_list,
    tools_create,
    tools_get,
    tools_update,
    tools_delete,
    tools_get_dependent_agents,
    executions_get,
    knowledge_base_list,
    documents_delete,
    documents_get,
    documents_update,
    documents_bulk_delete,
    documents_create_from_url,
    documents_create_from_text,
    documents_get_content,
    chunk_get,
    documents_get_source_file_url,
    document_refresh,
    chunks_list,
    documents_create_folder,
    documents_move,
    documents_bulk_move,
    document_compute_rag_index,
    document_rag_indexes_list,
    conversational_ai_rag_index_overview,
    rag_indexes_get_or_create,
    document_rag_index_delete,
    crawl_jobs_list,
    crawl_jobs_create,
    crawl_jobs_get,
    crawl_jobs_cancel,
    knowledge_base_search,
    documents_get_agents,
    documents_get_bulk_agents,
    knowledge_base_size,
    knowledge_base_summaries_get,
    tests_list,
    tests_get,
    tests_update,
    tests_delete,
    tests_create,
    tests_summaries,
    agents_run_tests,
    folders_create,
    folders_get,
    folders_update,
    folders_delete,
    tests_move,
    invocations_get,
    invocations_update,
    invocations_resubmit,
    invocations_cancel,
    invocations_list,
    phone_numbers_create,
    phone_numbers_list,
    phone_numbers_get,
    phone_numbers_update,
    phone_numbers_delete,
    phone_numbers_get_sip_messages,
    phone_numbers_list_v2,
    widget_get,
    settings_get,
    settings_update,
    secrets_list,
    secrets_create,
    secrets_get,
    secrets_update,
    secrets_delete,
    secrets_get_dependencies,
    dashboard_settings_get,
    dashboard_settings_update,
    sip_trunk_outbound_call,
    twilio_outbound_call,
    twilio_register_call,
    exotel_outbound_call,
    whatsapp_accounts_list,
    whatsapp_accounts_get,
    whatsapp_accounts_update,
    whatsapp_accounts_delete,
    whatsapp_outbound_call,
    whatsapp_outbound_message,
    batch_calls_create,
    batch_calls_list,
    batch_calls_get,
    batch_calls_delete,
    batch_calls_export,
    batch_calls_cancel,
    batch_calls_retry,
    llm_list,
    llm_usage_calculate_for_config,
    mcp_servers_create,
    mcp_servers_list,
    mcp_servers_delete,
    mcp_servers_get,
    mcp_servers_update,
    mcp_server_tools_list,
    tool_approvals_create,
    tool_approvals_delete,
    tool_configs_create,
    tool_configs_get,
    tool_configs_update,
    tool_configs_delete,
    live_count_get,
    environment_variables_list,
    environment_variables_create,
    environment_variables_get,
    environment_variables_update,
    environment_variables_delete,
    environments_list,
    environments_create,
    environments_delete,
    text_to_speech_convert,
    text_to_speech_with_timestamps,
    transcripts_get,
    transcripts_delete,
    speech_to_text_convert,
    music_compose,
    music_compose_detailed,
    composition_plan_create,
    finetunes_list,
    finetunes_get,
    finetunes_delete,
    finetunes_update,
    speech_engine_create,
    speech_engine_list,
    speech_engine_get,
    speech_engine_update,
    speech_engine_delete,
    speech_engine_duplicate,
    voices_get_shared,
    voices_share,
    pvc_create,
    pvc_update,
    pvc_train,
    samples_update,
    samples_delete,
    pvc_samples_audio_get,
    waveform_get,
    speakers_get,
    speakers_separate,
    pvc_samples_speakers_audio_get,
    captcha_get,
    samples_audio_get,
    voice_samples_delete,
    settings_get_default,
    voice_settings_get,
    voice_settings_update,
    voices_get,
    voices_delete,
    voices_update,
    voices_search,
    voices_replicate_to_isolated_env,
    collections_list,
    collections_create,
    collections_get,
    collections_delete,
    collections_update,
    collections_add_voice,
    collections_remove_voice,
    accents_get,
    text_to_dialogue_convert,
    text_to_dialogue_with_timestamps,
    audio_effects_get_catalog,
    text_to_voice_design,
    text_to_voice_create,
    text_to_voice_remix,
    preview_stream,
    text_to_sound_effects_convert,
    audio_isolation_list,
    audio_isolation_delete,
    dubbing_project_create,
    dubbing_project_list,
    dubbing_project_get,
    dubbing_project_delete,
    language_create,
    language_list,
    language_get,
    language_delete,
    transcript_get,
    transcript_create_segment,
    transcript_update_segment,
    transcript_delete_segment,
    transcript_update_segments,
    target_transcript_get,
    target_transcript_update_segment,
    target_transcript_update_segments,
    transcript_regenerate,
    pronunciation_dictionaries_create,
    pronunciation_dictionaries_get,
    pronunciation_dictionaries_update,
    pronunciation_dictionaries_download,
    pronunciation_dictionaries_list,
    rules_set,
    rules_add,
    rules_remove,
    audio_native_create,
    audio_native_get_settings,
    audio_native_update_content_from_url,
    flows_video_list,
    flows_video_create,
    flows_video_get,
    flows_image_list,
    flows_image_create,
    flows_image_get,
    flows_text_to_speech_list,
    flows_text_to_speech_create,
    flows_text_to_speech_get,
    templates_list,
    templates_get,
    runs_list,
    runs_create,
    runs_get,
    assets_list,
    assets_get,
    assets_delete,
    projects_list,
    projects_create,
    projects_update,
    projects_get,
    projects_delete,
    projects_convert,
    content_update,
    project_snapshots_list,
    projects_get_muted_tracks,
    project_snapshots_stream,
    project_snapshots_stream_archive,
    chapters_list,
    chapters_create,
    chapters_get,
    chapters_update,
    chapters_delete,
    chapters_convert,
    chapter_snapshots_list,
    chapter_snapshots_stream,
    projects_pronunciation_dictionaries_add,
    studio_create_podcast,
    chapter_snapshots_get,
    project_snapshots_get,
    history_list,
    history_get,
    history_delete,
    history_get_audio,
    history_download,
    models_list,
    single_use_create,
    requests_get,
    usage_get_usage_by_product_over_time,
    user_get,
    subscription_get,
    service_accounts_list,
    service_accounts_create,
    api_keys_list,
    api_keys_create,
    api_keys_delete,
    api_keys_update,
    api_keys_disable,
    workspace_api_keys_disable,
    workspace_set_third_party_policy,
    audit_logs_list,
    auth_connections_list,
    auth_connections_create,
    auth_connections_delete,
    auth_connections_update,
    groups_list,
    groups_search,
    members_remove,
    members_add,
    invites_create,
    invites_create_batch,
    invites_delete,
    members_list,
    members_update,
    resources_get,
    resources_share,
    resources_unshare,
    webhooks_list,
    webhooks_create,
    webhooks_delete,
    webhooks_update,
]

__all__ = [
    "assets_create",
    "audio_native_update",
    "pronunciation_dictionaries_upload",
    "forced_alignment_create",
    "audio_isolation_convert",
    "speech_to_speech_convert",
    "voices_find_similar_voices",
    "ivc_create",
    "captcha_verify",
    "verification_request",
    "samples_create",
    "finetunes_create",
    "music_separate_stems",
    "music_upload",
    "music_video_to_music",
    "avatar_create",
    "document_update_file",
    "documents_create_from_file",
    "files_create",
    "hold_audio_create",
    "TOOLS",
    "configure",
    "BASE_URL",
    "API_VERSION",
    "SPEC_URL",
    "BATCH_CALLS_PAGINATION",
    "ELEVENLABS_PAGINATION",
    "HISTORY_PAGINATION",
    "VOICES_PAGINATION",
    "branches_list",
    "branches_create",
    "branches_get",
    "branches_update",
    "branches_preview_merge",
    "branches_merge",
    "branches_preview_rebase",
    "branches_rebase",
    "procedures_list",
    "procedures_create",
    "procedures_compile",
    "procedures_get",
    "procedures_remove",
    "drafts_get",
    "drafts_delete",
    "drafts_update",
    "merge_proposals_list",
    "merge_proposals_create",
    "merge_proposals_get",
    "merge_proposals_update",
    "merge_proposals_submit_review",
    "merge_proposals_add_comment",
    "merge_proposals_merge",
    "deployments_create",
    "deployments_list",
    "drafts_create",
    "agent_drafts_delete",
    "versions_get",
    "hold_audio_delete",
    "agents_create",
    "agents_get",
    "agents_update",
    "agents_delete",
    "agents_list",
    "agents_duplicate",
    "link_get",
    "llm_usage_calculate",
    "agent_summaries_get",
    "analysis_run",
    "analysis_run_evaluation",
    "messages_text_search",
    "messages_search",
    "topics_get",
    "tags_list",
    "tags_create",
    "tags_get",
    "tags_update",
    "tags_delete",
    "tags_assign",
    "tags_unassign",
    "conversations_list",
    "conversations_get",
    "conversations_delete",
    "conversations_get_summary",
    "conversations_audio_get",
    "conversations_get_signed_url",
    "conversations_get_webrtc_token",
    "realtime_create_client_secret",
    "feedback_create",
    "files_delete",
    "conversations_get_sip_messages",
    "conversations_resolve",
    "triage_tickets_list_for_workspace",
    "triage_tickets_create",
    "triage_tickets_list",
    "triage_tickets_create_manual",
    "triage_tickets_list_assignable_users",
    "triage_tickets_get",
    "triage_tickets_update",
    "triage_tickets_delete",
    "triage_tickets_add_comment",
    "triage_tickets_add_turn_comment",
    "triage_tickets_merge",
    "users_list",
    "tools_list",
    "tools_create",
    "tools_get",
    "tools_update",
    "tools_delete",
    "tools_get_dependent_agents",
    "executions_get",
    "knowledge_base_list",
    "documents_delete",
    "documents_get",
    "documents_update",
    "documents_bulk_delete",
    "documents_create_from_url",
    "documents_create_from_text",
    "documents_get_content",
    "chunk_get",
    "documents_get_source_file_url",
    "document_refresh",
    "chunks_list",
    "documents_create_folder",
    "documents_move",
    "documents_bulk_move",
    "document_compute_rag_index",
    "document_rag_indexes_list",
    "conversational_ai_rag_index_overview",
    "rag_indexes_get_or_create",
    "document_rag_index_delete",
    "crawl_jobs_list",
    "crawl_jobs_create",
    "crawl_jobs_get",
    "crawl_jobs_cancel",
    "knowledge_base_search",
    "documents_get_agents",
    "documents_get_bulk_agents",
    "knowledge_base_size",
    "knowledge_base_summaries_get",
    "tests_list",
    "tests_get",
    "tests_update",
    "tests_delete",
    "tests_create",
    "tests_summaries",
    "agents_run_tests",
    "folders_create",
    "folders_get",
    "folders_update",
    "folders_delete",
    "tests_move",
    "invocations_get",
    "invocations_update",
    "invocations_resubmit",
    "invocations_cancel",
    "invocations_list",
    "phone_numbers_create",
    "phone_numbers_list",
    "phone_numbers_get",
    "phone_numbers_update",
    "phone_numbers_delete",
    "phone_numbers_get_sip_messages",
    "phone_numbers_list_v2",
    "widget_get",
    "settings_get",
    "settings_update",
    "secrets_list",
    "secrets_create",
    "secrets_get",
    "secrets_update",
    "secrets_delete",
    "secrets_get_dependencies",
    "dashboard_settings_get",
    "dashboard_settings_update",
    "sip_trunk_outbound_call",
    "twilio_outbound_call",
    "twilio_register_call",
    "exotel_outbound_call",
    "whatsapp_accounts_list",
    "whatsapp_accounts_get",
    "whatsapp_accounts_update",
    "whatsapp_accounts_delete",
    "whatsapp_outbound_call",
    "whatsapp_outbound_message",
    "batch_calls_create",
    "batch_calls_list",
    "batch_calls_get",
    "batch_calls_delete",
    "batch_calls_export",
    "batch_calls_cancel",
    "batch_calls_retry",
    "llm_list",
    "llm_usage_calculate_for_config",
    "mcp_servers_create",
    "mcp_servers_list",
    "mcp_servers_delete",
    "mcp_servers_get",
    "mcp_servers_update",
    "mcp_server_tools_list",
    "tool_approvals_create",
    "tool_approvals_delete",
    "tool_configs_create",
    "tool_configs_get",
    "tool_configs_update",
    "tool_configs_delete",
    "live_count_get",
    "environment_variables_list",
    "environment_variables_create",
    "environment_variables_get",
    "environment_variables_update",
    "environment_variables_delete",
    "environments_list",
    "environments_create",
    "environments_delete",
    "text_to_speech_convert",
    "text_to_speech_with_timestamps",
    "transcripts_get",
    "transcripts_delete",
    "speech_to_text_convert",
    "music_compose",
    "music_compose_detailed",
    "composition_plan_create",
    "finetunes_list",
    "finetunes_get",
    "finetunes_delete",
    "finetunes_update",
    "speech_engine_create",
    "speech_engine_list",
    "speech_engine_get",
    "speech_engine_update",
    "speech_engine_delete",
    "speech_engine_duplicate",
    "voices_get_shared",
    "voices_share",
    "pvc_create",
    "pvc_update",
    "pvc_train",
    "samples_update",
    "samples_delete",
    "pvc_samples_audio_get",
    "waveform_get",
    "speakers_get",
    "speakers_separate",
    "pvc_samples_speakers_audio_get",
    "captcha_get",
    "samples_audio_get",
    "voice_samples_delete",
    "settings_get_default",
    "voice_settings_get",
    "voice_settings_update",
    "voices_get",
    "voices_delete",
    "voices_update",
    "voices_search",
    "voices_replicate_to_isolated_env",
    "collections_list",
    "collections_create",
    "collections_get",
    "collections_delete",
    "collections_update",
    "collections_add_voice",
    "collections_remove_voice",
    "accents_get",
    "text_to_dialogue_convert",
    "text_to_dialogue_with_timestamps",
    "audio_effects_get_catalog",
    "text_to_voice_design",
    "text_to_voice_create",
    "text_to_voice_remix",
    "preview_stream",
    "text_to_sound_effects_convert",
    "audio_isolation_list",
    "audio_isolation_delete",
    "dubbing_project_create",
    "dubbing_project_list",
    "dubbing_project_get",
    "dubbing_project_delete",
    "language_create",
    "language_list",
    "language_get",
    "language_delete",
    "transcript_get",
    "transcript_create_segment",
    "transcript_update_segment",
    "transcript_delete_segment",
    "transcript_update_segments",
    "target_transcript_get",
    "target_transcript_update_segment",
    "target_transcript_update_segments",
    "transcript_regenerate",
    "pronunciation_dictionaries_create",
    "pronunciation_dictionaries_get",
    "pronunciation_dictionaries_update",
    "pronunciation_dictionaries_download",
    "pronunciation_dictionaries_list",
    "rules_set",
    "rules_add",
    "rules_remove",
    "audio_native_create",
    "audio_native_get_settings",
    "audio_native_update_content_from_url",
    "flows_video_list",
    "flows_video_create",
    "flows_video_get",
    "flows_image_list",
    "flows_image_create",
    "flows_image_get",
    "flows_text_to_speech_list",
    "flows_text_to_speech_create",
    "flows_text_to_speech_get",
    "templates_list",
    "templates_get",
    "runs_list",
    "runs_create",
    "runs_get",
    "assets_list",
    "assets_get",
    "assets_delete",
    "projects_list",
    "projects_create",
    "projects_update",
    "projects_get",
    "projects_delete",
    "projects_convert",
    "content_update",
    "project_snapshots_list",
    "projects_get_muted_tracks",
    "project_snapshots_stream",
    "project_snapshots_stream_archive",
    "chapters_list",
    "chapters_create",
    "chapters_get",
    "chapters_update",
    "chapters_delete",
    "chapters_convert",
    "chapter_snapshots_list",
    "chapter_snapshots_stream",
    "projects_pronunciation_dictionaries_add",
    "studio_create_podcast",
    "chapter_snapshots_get",
    "project_snapshots_get",
    "history_list",
    "history_get",
    "history_delete",
    "history_get_audio",
    "history_download",
    "models_list",
    "single_use_create",
    "requests_get",
    "usage_get_usage_by_product_over_time",
    "user_get",
    "subscription_get",
    "service_accounts_list",
    "service_accounts_create",
    "api_keys_list",
    "api_keys_create",
    "api_keys_delete",
    "api_keys_update",
    "api_keys_disable",
    "workspace_api_keys_disable",
    "workspace_set_third_party_policy",
    "audit_logs_list",
    "auth_connections_list",
    "auth_connections_create",
    "auth_connections_delete",
    "auth_connections_update",
    "groups_list",
    "groups_search",
    "members_remove",
    "members_add",
    "invites_create",
    "invites_create_batch",
    "invites_delete",
    "members_list",
    "members_update",
    "resources_get",
    "resources_share",
    "resources_unshare",
    "webhooks_list",
    "webhooks_create",
    "webhooks_delete",
    "webhooks_update",
]
