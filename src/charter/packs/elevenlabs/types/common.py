# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""
Models shared by the elevenlabs requests: the spec's component schemas and the
objects it declares inline, one class per shape.

Drafted from https://elevenlabs.io/docs/openapi/api-reference-2.json by scripts/openapi_to_pack.py.
"""

from __future__ import annotations

from typing import Annotated, Any, Dict, List, Literal, Optional, Union

from pydantic import Field, model_validator

from charter.types import Gloss, Mode, WireName
from charter.types.model import PackModel, resolve_forward_refs

__all__ = [
    "ExportOptionsDocx",
    "ExportOptionsHtml",
    "ExportOptionsPdf",
    "ExportOptionsSegmentedJson",
    "ExportOptionsSrt",
    "ExportOptionsTxt",
    "ExportOptions",
    "AdditionalFormats",
    "V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaWebhookMetadata",
    "V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaEntityDetection",
    "V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaEntityRedaction",
    "V1MusicUploadPostRequestBodyContentMultipartFormDataSchemaExtractCompositionPlan",
    "V1MusicStemSeparationPostRequestBodyContentMultipartFormDataSchemaStemVariationId",
    "V1MusicFinetunesPostRequestBodyContentMultipartFormDataSchemaVisibility",
    "V1VoicesVoiceIdEditPostRequestBodyContentMultipartFormDataSchemaLabels",
    "V1VoicesAddPostRequestBodyContentMultipartFormDataSchemaLabels",
    "V1VoiceChangerVoiceIdPostParametersOutputFormat",
    "V1VoiceChangerVoiceIdPostRequestBodyContentMultipartFormDataSchemaFileFormat",
    "V1AudioIsolationPostRequestBodyContentMultipartFormDataSchemaFileFormat",
    "PositionInput",
    "WorkflowEndNodeOutcome",
    "AgentWorkflowRequestModelNodesEnd",
    "ASRInputFormat",
    "ASRProvider",
    "ASRQuality",
    "ASRConversationalConfigWorkflowOverride",
    "InteractionBudget",
    "OutputFormat",
    "Verbosity",
    "BehaviorOverride",
    "DynamicVariablesConfigWorkflowOverride",
    "DynamicVariableAssignment",
    "PreToolSpeechMode",
    "ToolCallSoundBehavior",
    "ToolCallSoundType",
    "ToolErrorHandlingMode",
    "ToolInterruptionMode",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsEndCall",
    "ProcedureDraftRef",
    "ProcedureVersionRef",
    "ToolResponseModelToolConfigDiscriminatorMappingSystemParamsDiscriminatorMappingEndProcedureProcedures",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsEndProcedure",
    "SearchStrategy",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsKnowledgeBase",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsKnowledgeBaseRag",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsLanguageDetection",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsPlayKeypadTouchTone",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsSkipTurn",
    "ToolResponseModelToolConfigDiscriminatorMappingSystemParamsDiscriminatorMappingStartProcedureProcedures",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsStartProcedure",
    "AgentTransferInput",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsTransferToAgent",
    "PhoneNumberTransferCustomSipHeadersItemsDynamic",
    "PhoneNumberTransferCustomSipHeadersItemsStatic",
    "PhoneNumberTransferCustomSipHeadersItems",
    "PhoneNumberTransferPostDialDigitsDynamic",
    "PhoneNumberTransferPostDialDigitsStatic",
    "PhoneNumberTransferPostDialDigits",
    "PhoneNumberTransferTransferDestinationPhone",
    "PhoneNumberTransferTransferDestinationPhoneDynamicVariable",
    "PhoneNumberTransferTransferDestinationSipUri",
    "PhoneNumberTransferTransferDestinationSipUriDynamicVariable",
    "PhoneNumberTransferTransferDestination",
    "TransferTypeEnum",
    "UuiTransferConfigProtocolDiscriminatorMode",
    "UUITransferConfig",
    "PhoneNumberTransfer",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsTransferToNumber",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParamsVoicemailDetection",
    "ToolRequestModelToolConfigDiscriminatorMappingSystemParams",
    "SystemToolConfigInput",
    "BuiltInToolsWorkflowOverrideInput",
    "CustomLLMAPIType",
    "ConvAIEnvVarLocator",
    "ConvAISecretLocator",
    "CustomLlmApiKey",
    "AuthConnectionLocator",
    "EnvironmentAuthConnectionLocator",
    "CustomLlmAuthConnection",
    "ConvAIDynamicVariable",
    "CustomLlmRequestHeaders",
    "CustomLLM",
    "DocumentUsageModeEnum",
    "KnowledgeBaseDocumentType",
    "KnowledgeBaseLocator",
    "LLM",
    "LLMReasoningEffort",
    "LLMServiceTier",
    "BackupLLMDefault",
    "BackupLLMDisabled",
    "BackupLLMOverride",
    "PromptAgentApiModelWorkflowOverrideInputBackupLlmConfig",
    "ApiIntegrationWebhookOverridesRequestHeaders",
    "WorkflowToolLocatorSchemaOverridesDiscriminatorMappingConstantConstantValue",
    "ApiIntegrationWebhookOverridesSchemaOverridesConstant",
    "ApiIntegrationWebhookOverridesSchemaOverridesDynamicVariable",
    "ApiIntegrationWebhookOverridesSchemaOverridesLlm",
    "ApiIntegrationWebhookOverridesSchemaOverridesOmit",
    "ApiIntegrationWebhookOverridesSchemaOverrides",
    "ResponseFilterMode",
    "ApiIntegrationWebhookOverrides",
    "DynamicVariablesConfig",
    "ToolExecutionMode",
    "PromptAgentApiModelWorkflowOverrideInputToolsItemsApiIntegrationWebhook",
    "AllowedValues",
    "LiteralJsonSchemaPropertyConstantValue",
    "LiteralJsonSchemaPropertyType0",
    "LiteralJsonSchemaPropertyType",
    "LiteralJsonSchemaProperty",
    "ArrayJsonSchemaPropertyInputItems",
    "ArrayJsonSchemaPropertyInputPropertyKind",
    "ArrayJsonSchemaPropertyInput",
    "ObjectJsonSchemaPropertyInputModel",
    "ObjectJsonSchemaPropertyInputPropertyKind",
    "RequiredConstraint",
    "RequiredConstraints",
    "ObjectJsonSchemaPropertyInput",
    "PromptAgentApiModelWorkflowOverrideInputToolsItemsClient",
    "PromptAgentApiModelWorkflowOverrideInputToolsItemsMcp",
    "PromptAgentApiModelWorkflowOverrideInputToolsItemsSmb",
    "PromptAgentApiModelWorkflowOverrideInputToolsItemsSystem",
    "QueryParamsJsonSchemaInput",
    "ResponseFilter",
    "WebhookToolApiSchemaConfigInputAuthConnection",
    "WebhookToolApiSchemaConfigInputContentType",
    "WebhookToolApiSchemaConfigInputMethod",
    "WebhookToolApiSchemaConfigInputRequestHeaders",
    "WebhookToolApiSchemaConfigInput",
    "PromptAgentApiModelWorkflowOverrideInputToolsItemsWebhook",
    "PromptAgentApiModelWorkflowOverrideInputToolsItems",
    "EmbeddingModelEnum",
    "KnowledgeBaseToolInfo",
    "RagConfigWorkflowOverrideInput",
    "PromptAgentAPIModelWorkflowOverrideInput",
    "AgentConfigAPIModelWorkflowOverrideInput",
    "BackgroundSoundPresetId",
    "BackgroundSoundSourceType",
    "BackgroundSoundConfigWorkflowOverride",
    "ClientEvent",
    "DTMFInputConfig",
    "FileInputConfigWorkflowOverride",
    "ConversationConfigWorkflowOverrideInput",
    "ASRConversationalConfigOverride",
    "PromptAgentAPIModelOverrideInput",
    "AgentConfigOverrideInput",
    "ConversationConfigOverride",
    "PydanticPronunciationDictionaryVersionLocator",
    "TTSModelFamily",
    "TTSOptimizeStreamingLatency",
    "SupportedVoice",
    "TTSConversationalModel",
    "TTSConversationalConfigOverride",
    "SoftTimeoutConfigOverride",
    "TurnConfigOverride",
    "ConversationConfigClientOverrideInput",
    "LanguagePresetTranslation",
    "LanguagePresetInput",
    "EffectsSpecInput",
    "SuggestedAudioTag",
    "TTSOutputFormat",
    "TextNormalisationType",
    "TTSConversationalConfigWorkflowOverrideInput",
    "SoftTimeoutConfigWorkflowOverride",
    "SpellingPatience",
    "TurnEagerness",
    "TurnModel",
    "TurnConfigWorkflowOverride",
    "VADConfigWorkflowOverride",
    "ConversationalConfigAPIModelWorkflowOverrideInput",
    "EntryBehavior",
    "AgentWorkflowRequestModelNodesOverrideAgent",
    "WorkflowPhoneNumberNodeModelInputCustomSipHeadersItems",
    "WorkflowPhoneNumberNodeModelInputPostDialDigits",
    "WorkflowPhoneNumberNodeModelInputTransferDestination",
    "AgentWorkflowRequestModelNodesPhoneNumber",
    "TranslatedString",
    "WorkflowSayNodeModelInputMessageLiteral",
    "WorkflowSayNodeModelInputMessagePrompt",
    "WorkflowSayNodeModelInputMessage",
    "AgentWorkflowRequestModelNodesSay",
    "AgentWorkflowRequestModelNodesStandaloneAgent",
    "AgentWorkflowRequestModelNodesStart",
    "WorkflowToolLocatorSchemaOverrides",
    "WorkflowToolLocator",
    "AgentWorkflowRequestModelNodesTool",
    "ASTNodeInputAddOperator",
    "ASTNodeInputAndOperator",
    "ASTNodeInputBooleanLiteral",
    "ASTNodeInputConditionalOperator",
    "ASTNodeInputDivOperator",
    "ASTNodeInputDynamicVariable",
    "ASTNodeInputEqOperator",
    "ASTNodeInputGtOperator",
    "ASTNodeInputGteOperator",
    "ASTNodeInputLlm",
    "ASTNodeInputLtOperator",
    "ASTNodeInputLteOperator",
    "ASTNodeInputMulOperator",
    "ASTNodeInputNeqOperator",
    "ASTNodeInputNullLiteral",
    "AstNumberNodeInputValue",
    "ASTNodeInputNumberLiteral",
    "ASTNodeInputOrOperator",
    "ASTNodeInputStringLiteral",
    "ASTNodeInputSubOperator",
    "ASTNodeInput",
    "WorkflowStateUpdateInput",
    "AgentWorkflowRequestModelNodesUpdateState",
    "AgentWorkflowRequestModelNodes",
    "WorkflowEdgeModelInputForwardConditionExpression",
    "WorkflowEdgeModelInputForwardConditionLlm",
    "WorkflowEdgeModelInputForwardConditionResult",
    "WorkflowEdgeModelInputForwardConditionUnconditional",
    "WorkflowEdgeModelInputBackwardCondition",
    "WorkflowEdgeModelInputForwardCondition",
    "WorkflowEdgeModelInput",
    "AgentWorkflowRequestModel",
    "ProcedureType",
    "CreateProcedureRequestModel",
    "AgentDeploymentPercentageStrategy",
    "AgentDeploymentRequestItem",
    "AgentDeploymentRequest",
    "ASRConversationalConfig",
    "BuiltInToolsInput",
    "PromptAgentApiModelInputBackupLlmConfigDefault",
    "PromptAgentApiModelInputBackupLlmConfigDisabled",
    "PromptAgentApiModelInputBackupLlmConfigOverride",
    "PromptAgentApiModelInputBackupLlmConfig",
    "PromptAgentApiModelInputToolsItems",
    "RagConfigInput",
    "PromptAgentAPIModelInput",
    "AgentConfigAPIModelInput",
    "BackgroundSoundConfig",
    "FileInputConfig",
    "ConversationConfigInput",
    "TTSConversationalConfigInput",
    "SoftTimeoutConfig",
    "TurnConfig",
    "VADConfig",
    "ConversationalConfigAPIModelInput",
    "AnalysisScope",
    "SystemDataCollectionId",
    "AgentAnalysisItemsInputDataCollectionItemsSystem",
    "AgentAnalysisItemsInputDataCollectionItemsUser",
    "AgentAnalysisItemsInputDataCollectionItems",
    "SystemEvaluationId",
    "AgentAnalysisItemsInputEvaluationCriteriaItemsSystem",
    "AgentAnalysisItemsInputEvaluationCriteriaItemsUser",
    "AgentAnalysisItemsInputEvaluationCriteriaItems",
    "AgentAnalysisItemsInput",
    "AgentCallLimits",
    "AgentHoldAudioConfig",
    "AgentQueueingConfig",
    "AttachedTestModel",
    "AgentTestingSettings",
    "AgentTrustContext",
    "WebhookEventType",
    "WebhookTranscriptFormat",
    "ConvAIWebhooks",
    "ConversationInitiationClientDataWebhookRequestHeaders",
    "ConversationInitiationClientDataWebhook",
    "AgentWorkspaceOverridesInput",
    "AlertingMonitorConfig",
    "AlertingIntegrationNotifierIntegrationType",
    "AlertingSettingsNotifiersItemsIntegration",
    "AlertingSettingsNotifiersItemsWebhook",
    "AlertingSettingsNotifiersItems",
    "AlertingSettings",
    "AnalysisPropertyConstantValue",
    "AnalysisPropertyType",
    "AnalysisProperty",
    "AllowlistItem",
    "AuthSettings",
    "ASRConversationalConfigOverrideConfig",
    "PromptAgentAPIModelOverrideConfig",
    "AgentConfigOverrideConfig",
    "ConversationConfigOverrideConfig",
    "TTSConversationalConfigOverrideConfig",
    "SoftTimeoutConfigOverrideConfig",
    "TurnConfigOverrideConfig",
    "ConversationConfigClientOverrideConfigInput",
    "ConversationInitiationClientDataConfigInput",
    "CriteriaScoringMode",
    "PromptEvaluationCriteria",
    "EvaluationSettingsInput",
    "ContentThresholdGuardrailThreshold1",
    "ContentThresholdGuardrailThreshold",
    "ContentThresholdGuardrail",
    "ContentConfig",
    "ContentGuardrailInputTriggerActionEndCall",
    "ContentGuardrailInputTriggerActionRetry",
    "ContentGuardrailInputTriggerAction",
    "GuardrailExecutionMode",
    "ContentGuardrailInput",
    "CustomGuardrailConfigModel",
    "CustomGuardrailConfigTriggerAction",
    "CustomGuardrailConfig",
    "CustomGuardrailsConfigInput",
    "CustomGuardrailInput",
    "FocusGuardrail",
    "PromptInjectionGuardrail",
    "GuardrailsV1Input",
    "ConfigEntityType",
    "ConversationHistoryRedactionConfig",
    "PrivacyConfigInput",
    "SentimentAnalysisSettings",
    "TopicDiscoverySettings",
    "EmbedVariant",
    "ImageAvatar",
    "OrbAvatar",
    "URLAvatar",
    "WidgetConfigInputAvatar",
    "WidgetConfigInputSyntaxHighlightTheme",
    "WidgetEndFeedbackType",
    "WidgetEndFeedbackConfig",
    "WidgetExpandable",
    "WidgetFeedbackMode",
    "WidgetTermsTranslation",
    "WidgetTextContents",
    "WidgetTextContentsTranslation",
    "WidgetLanguagePreset",
    "WidgetPlacement",
    "WidgetStyles",
    "WidgetConfigInput",
    "AgentPlatformSettingsRequestModel",
    "AgentMetadata",
    "ChatSourceMedium",
    "ConversationHistoryMultivoiceMessagePartModel",
    "ConversationHistoryMultivoiceMessageModel",
    "ConversationHistoryTranscriptCommonModelInputRole",
    "DynamicVariableUpdateCommonModel",
    "ConversationHistoryTranscriptApiIntegrationWebhookToolsResultCommonModelInput",
    "ConversationHistoryTranscriptOtherToolsResultCommonModelType",
    "ConversationHistoryTranscriptOtherToolsResultCommonModel",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultDummy",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultEndCallSuccess",
    "EndProcedureToolErrorStatus",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultEndProcedureError",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultEndProcedureSuccess",
    "KnowledgeBaseRagChunkModel",
    "KnowledgeBaseRagToolStatus",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultKnowledgeBaseRagSuccess",
    "KnowledgeBaseToolStatus",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultKnowledgeBaseSuccess",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultLanguageDetectionSuccess",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultPlayDtmfError",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultPlayDtmfSuccess",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultSkipTurnSuccess",
    "StartProcedureToolErrorStatus",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultStartProcedureError",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultStartProcedureSuccess",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTestingToolResult",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToAgentError",
    "TransferToAgentToolResultSuccessModelInputBranchInfoConfigured",
    "TransferToAgentToolResultSuccessModelInputBranchInfoDefaultingToMain",
    "TransferToAgentToolResultSuccessModelInputBranchInfoTrafficSplit",
    "TransferToAgentToolResultSuccessModelInputBranchInfo",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToAgentSuccess",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberAmazonConnectSuccess",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberError",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberExotelSuccess",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberSipSuccess",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberTwilioSuccess",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResultVoicemailDetectionSuccess",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInputResult",
    "ConversationHistoryTranscriptSystemToolResultCommonModelInput",
    "WorkflowToolResponseModelInputStepsItemsEdge",
    "WorkflowToolResponseModelInputStepsItemsMaxIterationsExceeded",
    "ConversationHistoryTranscriptToolCallWebhookDetails",
    "ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsApiIntegrationWebhook",
    "ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsClient",
    "ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsMcp",
    "ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsWebhook",
    "ConversationHistoryTranscriptToolCallCommonModelInputToolDetails",
    "ToolType",
    "ConversationHistoryTranscriptToolCallCommonModelInput",
    "WorkflowToolResponseModelInputStepsItemsDiscriminatorMappingNestedToolsResultsItems",
    "WorkflowToolResponseModelInputStepsItemsNestedTools",
    "WorkflowToolResponseModelInputStepsItems",
    "WorkflowToolResponseModelInput",
    "ConversationHistoryTranscriptWorkflowToolsResultCommonModelInput",
    "ConversationHistoryTranscriptCommonModelInputToolResultsItems",
    "ConversationReasoningModel",
    "MetricRecord",
    "ConversationTurnMetrics",
    "LLMTokensCategoryUsage",
    "LLMInputOutputTokensUsage",
    "LLMUsageInput",
    "RagChunkMetadata",
    "RagRetrievalInfo",
    "TranscriptPlatformEvent",
    "GuardrailType",
    "TriggeredGuardrailCommonModel",
    "UserFeedbackScore",
    "UserFeedback",
    "ConversationHistoryTranscriptCommonModelInput",
    "ToolMockConfig",
    "ExpiresAfter",
    "AudioInputPacing",
    "AudioFormat",
    "OpenAIAudioInputFormat",
    "OpenAIAudioInputTranscription",
    "Eagerness",
    "TurnDetectionType",
    "OpenAITurnDetection",
    "OpenAIAudioInputConfigInput",
    "OpenAIAudioOutputFormat",
    "OpenAIAudioOutputConfigInput",
    "OpenAIAudioConfigInput",
    "OpenAiSessionConfigInputMaxResponseOutputTokens",
    "OpenAIToolChoiceFunctionInner",
    "OpenAIToolChoiceFunction",
    "OpenAiSessionConfigInputToolChoice",
    "OpenAiSessionConfigInputToolsItemsFunction",
    "OpenAiSessionConfigOutputToolsItemsDiscriminatorMappingMcpRequireApproval",
    "OpenAiSessionConfigInputToolsItemsMcp",
    "OpenAiSessionConfigInputToolsItems",
    "OpenAITracingConfiguration",
    "OpenAiSessionConfigInputTracing",
    "OpenAiSessionConfigInputTruncation",
    "OpenAiSessionConfigInputTurnDetection",
    "RealtimeModel",
    "OpenAISessionConfigInput",
    "CreateClientSecretRequest",
    "TurnCommentRequestModel",
    "UnitTestToolCallParameterEvalAnything",
    "UnitTestToolCallParameterEvalExact",
    "UnitTestToolCallParameterEvalLlm",
    "UnitTestToolCallParameterEvalRegex",
    "UnitTestToolCallParameterEval",
    "UnitTestToolCallParameter",
    "ToolResponseMockConfigInput",
    "GetOrCreateRAGIndexRequestModel",
    "AgentFailureResponseExample",
    "AgentSuccessfulResponseExample",
    "ConversationInitiationSource",
    "TestFromConversationMetadataInput",
    "UpdateResponseUnitTestRequest",
    "ReferencedToolCommonModelType",
    "ReferencedToolCommonModel",
    "UnitTestWorkflowNodeTransitionEvaluationNodeId",
    "UnitTestToolCallEvaluationModelInput",
    "UpdateToolCallUnitTestRequest",
    "MockNoMatchBehavior",
    "MockingStrategy",
    "SimulationToolMockBehaviorConfig",
    "UpdateSimulationTestRequest",
    "CreateResponseUnitTestRequest",
    "CreateToolCallUnitTestRequest",
    "CreateSimulationTestRequest",
    "SingleTestRunRequestModel",
    "AdhocAgentConfigOverrideForTestRequestModel",
    "TwilioEdgeLocation",
    "TwilioRegionId",
    "RegionConfigRequest",
    "CreateTwilioPhoneNumberRequest",
    "ExotelApiSubdomain",
    "CreateExotelPhoneNumberRequest",
    "SIPMediaEncryptionEnum",
    "SIPTrunkCredentialsRequestModel",
    "InboundSIPTrunkConfigRequestModel",
    "MediaCodec",
    "SIPTrunkTransportEnum",
    "OutboundSIPTrunkConfigRequestModel",
    "CreateSIPTrunkPhoneNumberRequestV2",
    "PatchConvAiDashboardSettingsRequestChartsItemsCallSuccess",
    "PatchConvAiDashboardSettingsRequestChartsItemsCriteria",
    "PatchConvAiDashboardSettingsRequestChartsItemsDataCollection",
    "ConversationInitiationSourceInfo",
    "ConversationInitiationClientDataRequestInput",
    "TwilioMachineDetectionMode",
    "TwilioAnsweredBy",
    "TwilioMachineDetectionAction",
    "TwilioMachineDetectionRule",
    "TwilioMachineDetectionConfig",
    "TelephonyCallConfigInput",
    "WhatsAppTemplateTextParam",
    "BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItemsBody",
    "BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItemsButton",
    "WhatsAppTemplateDocumentParamDetails",
    "WhatsAppTemplateHeaderComponentParamsParametersItemsDocument",
    "WhatsAppTemplateImageParamDetails",
    "WhatsAppTemplateHeaderComponentParamsParametersItemsImage",
    "WhatsAppTemplateLocationParamDetails",
    "WhatsAppTemplateHeaderComponentParamsParametersItemsLocation",
    "WhatsAppTemplateHeaderComponentParamsParametersItemsText",
    "WhatsAppTemplateHeaderComponentParamsParametersItems",
    "BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItemsHeader",
    "OutboundCallRecipient",
    "BatchCallWhatsAppParams",
    "MCPApprovalPolicy",
    "MCPServerTransport",
    "MCPToolApprovalPolicy",
    "MCPToolApprovalHash",
    "McpToolConfigOverrideInputInputOverrides",
    "McpToolConfigOverrideInputToolCallSound",
    "MCPToolConfigOverrideInput",
    "McpServerConfigInputAuthConnection",
    "McpServerConfigInputRequestHeaders",
    "McpServerConfigInputRequestMeta",
    "ConvAIUserSecretDBModel",
    "McpServerConfigInputSecretToken",
    "McpServerConfigInputUrl",
    "MCPServerConfigInput",
    "EnvironmentVariablesCreateRequestInlineString",
    "EnvironmentVariableSecretValueRequest",
    "EnvironmentVariablesCreateRequestInlineSecret",
    "EnvironmentVariableAuthConnectionValueRequest",
    "EnvironmentVariablesCreateRequestInlineAuthConnection",
    "VoiceSettingsResponseModel",
    "PronunciationDictionaryVersionLocatorRequestModel",
    "TimeRange",
    "SectionSource",
    "SongSection",
    "MusicPrompt",
    "AudioRefChunk",
    "ConditionStrength",
    "GenerationChunkInputContextAdherence",
    "GenerationChunkInput",
    "CompositionPlanChunksItems",
    "CompositionPlan",
    "SpeechEngineConfigRequestHeaders",
    "SpeechEngineConfig",
    "BaseTurnConfig",
    "SpeechEngineConversationInitiationClientDataConfig",
    "DuplicateSpeechEngineRequest",
    "DialogueInput",
    "ToDialogueSettingsResponseModel",
    "VoiceSettings",
    "DubbingSegmentUpdateRequest",
    "DubbingTargetSegmentUpdateRequest",
    "PronunciationDictionaryAliasRuleRequestModel",
    "PronunciationDictionaryPhonemeRuleRequestModel",
    "InlineAudioReferenceMimeType",
    "AudioReferenceInlineBase64",
    "ImageReferenceAsset",
    "ImageReferenceGeneration",
    "AudioReference",
    "InlineImageReferenceMimeType",
    "ImageReferenceInlineBase64",
    "ImageReference",
    "VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2AspectRatio",
    "VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2Resolution",
    "VideoReferenceDiscriminatorMappingInlineBase64MimeType",
    "VideoReferenceInlineBase64",
    "VideoReference",
    "WebhookTargetAll",
    "WebhookTargetIds",
    "WebhookTarget",
    "VideoGenerationRequestBytedanceSeedanceV2",
    "VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2FastAspectRatio",
    "VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2FastResolution",
    "VideoGenerationRequestBytedanceSeedanceV2Fast",
    "VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2MiniAspectRatio",
    "VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2MiniResolution",
    "VideoGenerationRequestBytedanceSeedanceV2Mini",
    "VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV25AspectRatio",
    "VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV25Resolution",
    "VideoGenerationRequestBytedanceSeedanceV25",
    "VideoGenerationRequestDiscriminatorMappingCreatifyAuroraResolution",
    "VideoGenerationRequestCreatifyAurora",
    "VeoImageReferenceRole",
    "VeoImageReference",
    "VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001AspectRatio",
    "VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001DurationSecs",
    "VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001Resolution",
    "VideoGenerationRequestVeo31FastGenerate001",
    "VideoGenerationRequestDiscriminatorMappingVeo31Generate001AspectRatio",
    "VideoGenerationRequestDiscriminatorMappingVeo31Generate001DurationSecs",
    "VideoGenerationRequestDiscriminatorMappingVeo31Generate001Resolution",
    "VideoGenerationRequestVeo31Generate001",
    "ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5LiteAspectRatio",
    "ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5LiteResolution",
    "ImageGenerationRequestBytedanceSeedream5Lite",
    "ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5ProAspectRatio",
    "ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5ProResolution",
    "ImageGenerationRequestBytedanceSeedream5Pro",
    "ImageGenerationRequestDiscriminatorMappingGemini25FlashImageAspectRatio",
    "ImageGenerationRequestGemini25FlashImage",
    "ImageGenerationRequestDiscriminatorMappingGemini3ProImageAspectRatio",
    "ImageGenerationRequestDiscriminatorMappingGemini3ProImageResolution",
    "ImageGenerationRequestGemini3ProImage",
    "ImageGenerationRequestDiscriminatorMappingGemini31FlashImageAspectRatio",
    "ImageGenerationRequestDiscriminatorMappingGemini31FlashImageResolution",
    "ImageGenerationRequestGemini31FlashImage",
    "ImageGenerationRequestDiscriminatorMappingGemini31FlashLiteImageAspectRatio",
    "ImageGenerationRequestGemini31FlashLiteImage",
    "ImageGenerationRequestDiscriminatorMappingGptImage1AspectRatio",
    "ImageGenerationRequestDiscriminatorMappingGptImage1Background",
    "ImageGenerationRequestDiscriminatorMappingGptImage1Quality",
    "ImageGenerationRequestGptImage1",
    "ImageGenerationRequestDiscriminatorMappingGptImage15AspectRatio",
    "ImageGenerationRequestDiscriminatorMappingGptImage15Background",
    "ImageGenerationRequestDiscriminatorMappingGptImage15Quality",
    "ImageGenerationRequestGptImage15",
    "ImageGenerationRequestDiscriminatorMappingGptImage2AspectRatio",
    "ImageGenerationRequestDiscriminatorMappingGptImage2Quality",
    "ImageGenerationRequestDiscriminatorMappingGptImage2Resolution",
    "ImageGenerationRequestGptImage2",
    "ImageGenerationRequestDiscriminatorMappingGptImage25FlareAspectRatio",
    "ImageGenerationRequestDiscriminatorMappingGptImage25FlareQuality",
    "ImageGenerationRequestDiscriminatorMappingGptImage25FlareResolution",
    "ImageGenerationRequestGptImage25Flare",
    "ImageGenerationRequestDiscriminatorMappingGptImage25SunburstAspectRatio",
    "ImageGenerationRequestDiscriminatorMappingGptImage25SunburstQuality",
    "ImageGenerationRequestDiscriminatorMappingGptImage25SunburstResolution",
    "ImageGenerationRequestGptImage25Sunburst",
    "ElevenFlashV25VoiceSettings",
    "PronunciationDictionaryVersionLocator",
    "TextToSpeechGenerationRequestDiscriminatorMappingElevenFlashV25OutputFormat",
    "TextToSpeechGenerationRequestElevenFlashV25",
    "TextToSpeechGenerationRequestDiscriminatorMappingElevenMultilingualV2OutputFormat",
    "TtsVoiceSettings",
    "TextToSpeechGenerationRequestElevenMultilingualV2",
    "ElevenV3VoiceSettings",
    "TextToSpeechGenerationRequestDiscriminatorMappingElevenV3OutputFormat",
    "TextToSpeechGenerationRequestElevenV3",
    "TemplateInputReferenceDiscriminatorMappingInlineBase64MimeType",
    "TemplateInputReferenceInlineBase64",
    "TemplateInputReferenceVoice",
    "ChapterContentBlockInputModelSubType",
    "ChapterContentParagraphTtsNodeInputModel",
    "ChapterContentBlockInputModel",
    "ChapterContentInputModel",
    "PronunciationDictionaryVersionLocatorDBModel",
    "PodcastConversationModeData",
    "PodcastConversationMode",
    "PodcastBulletinModeData",
    "PodcastBulletinMode",
    "PodcastTextSource",
    "PodcastURLSource",
    "ColumnFilterOperation",
    "ColumnFilterValuesItems",
    "ColumnFilter",
    "DefaultSharingGroupConfigPermissionLevel",
    "DefaultSharingGroupConfig",
    "CreateOAuth2ClientCredsRequest",
    "CreateCustomHeaderAuthRequest",
    "CreateBasicAuthRequest",
    "CreateBearerAuthRequest",
    "CreateOAuth2JwtRequestAlgorithm",
    "CreateOAuth2JwtRequestTokenResponseField",
    "CreateOAuth2JWTRequest",
    "CreatePrivateKeyJwtRequestAlgorithm",
    "CreatePrivateKeyJWTRequest",
    "CreateMTLSAuthRequest",
    "UpdateOAuth2ClientCredsRequest",
    "UpdateBasicAuthRequest",
    "UpdateBearerAuthRequest",
    "UpdateOAuth2JwtRequestAlgorithm",
    "UpdateOAuth2JwtRequestTokenResponseField",
    "UpdateOAuth2JWTRequest",
    "WebhookHMACSettings",
    "BranchProtectionStatus",
    "MergeProposalStatus",
    "MergeProposalReviewState",
    "SortDirection",
    "AgentSortBy",
    "EvaluationResultFilter",
    "V1ConvaiConversationsMessagesTextSearchGetParametersExcludeStatusesSchemaItems",
    "V1ConvaiConversationsMessagesTextSearchGetParametersSummaryMode",
    "ConversationProduct",
    "MessageSearchSortBy",
    "TopicSortBy",
    "V1ConvaiConversationsGetParametersSummaryMode",
    "V1ConvaiConversationsGetParametersExcludeStatusesSchemaItems",
    "V1ConvaiConversationsConversationIdGetParametersFormat",
    "AgentConversationTicketStatus",
    "AgentConversationTicketSource",
    "AgentConversationTicketPriority",
    "AgentConversationTicketSortBy",
    "AgentConversationTicketIssueType",
    "UsersSortBy",
    "ToolTypeFilter",
    "ToolSortBy",
    "ToolRequestModelToolConfig",
    "KnowledgeBaseSortBy",
    "KnowledgeBaseDependentType",
    "TestType",
    "V1ConvaiAgentTestingGetParametersSortMode",
    "TestSharingMode",
    "ConversationalAiTestsUpdateRequest",
    "ConversationalAiTestsCreateRequest",
    "ConversationalAiPhoneNumbersCreateRequest",
    "TelephonyProvider",
    "LivekitStackType",
    "PhoneNumberSortBy",
    "SecretDependencyResourceType",
    "PatchConvAiDashboardSettingsRequestChartsItems",
    "TelephonyDirection",
    "BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItems",
    "McpServerConfigUpdateRequestModelRequestHeaders",
    "McpServerConfigUpdateRequestModelRequestMeta",
    "McpServerConfigUpdateRequestModelAuthConnection",
    "McpToolConfigOverrideCreateRequestModelToolCallSound",
    "McpToolConfigOverrideCreateRequestModelInputOverrides",
    "McpToolConfigOverrideUpdateRequestModelToolCallSound",
    "McpToolConfigOverrideUpdateRequestModelInputOverrides",
    "V1ConvaiEnvironmentVariablesGetParametersTypeSchema",
    "EnvironmentVariablesCreateRequestInline",
    "EnvironmentVariablesCreateRequestModel",
    "UpdateEnvironmentVariableRequestValues",
    "V1TextToSpeechVoiceIdPostParametersOutputFormat",
    "BodyTextToSpeechFullApplyTextNormalization",
    "V1TextToSpeechVoiceIdWithTimestampsPostParametersOutputFormat",
    "BodyTextToSpeechFullWithTimestampsApplyTextNormalization",
    "V1TextToSpeechVoiceIdStreamPostParametersOutputFormat",
    "V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaTimestampsGranularity",
    "V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaFileFormat",
    "V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaMultichannelOutputStyle",
    "V1MusicPostParametersOutputFormat",
    "BodyComposeMusicV1MusicPostCompositionPlan",
    "MusicModelID",
    "V1MusicDetailedPostParametersOutputFormat",
    "BodyComposeMusicWithADetailedResponseV1MusicDetailedPostCompositionPlan",
    "BodyGenerateCompositionPlanV1MusicPlanPostSourceCompositionPlan",
    "AllowedOutputFormats",
    "FinetuneVisibility",
    "FinetuneCreatedBy",
    "V1MusicFinetunesGetParametersSort",
    "V1MusicFinetunesGetParametersSortDirection",
    "UpdateMusicFinetuneRequestModelVisibility",
    "V1SharedVoicesGetParametersCategory",
    "V1SharedVoicesGetParametersSort",
    "V1TextToDialoguePostParametersOutputFormat",
    "BodyTextToDialogueMultiVoiceV1TextToDialoguePostApplyTextNormalization",
    "V1TextToDialogueWithTimestampsPostParametersOutputFormat",
    "BodyTextToDialogueFullWithTimestampsApplyTextNormalization",
    "VoiceDesignRequestModelModelId",
    "V1SoundGenerationPostParametersOutputFormat",
    "SFXModelId",
    "V1DubbingProjectPostRequestBodyContentMultipartFormDataSchemaModelId0",
    "V1DubbingProjectPostRequestBodyContentMultipartFormDataSchemaModelId",
    "V1DubbingProjectGetParametersSortDirection",
    "V1PronunciationDictionariesAddFromFilePostRequestBodyContentMultipartFormDataSchemaWorkspaceAccess",
    "BodyAddAPronunciationDictionaryV1PronunciationDictionariesAddFromRulesPostRulesItems",
    "BodyAddAPronunciationDictionaryV1PronunciationDictionariesAddFromRulesPostWorkspaceAccess",
    "V1PronunciationDictionariesGetParametersSortSchema",
    "BodySetRulesOnThePronunciationDictionaryV1PronunciationDictionariesPronunciationDictionaryIdSetRulesPostRulesItems",
    "BodyAddRulesToThePronunciationDictionaryV1PronunciationDictionariesPronunciationDictionaryIdAddRulesPostRulesItems",
    "V1AudioNativePostRequestBodyContentMultipartFormDataSchemaApplyTextNormalization",
    "V1FlowsVideoGetParametersStatusSchema",
    "VideoGenerationRequest",
    "V1FlowsImageGetParametersStatusSchema",
    "ImageGenerationRequest",
    "V1FlowsTextToSpeechGetParametersStatusSchema",
    "TextToSpeechGenerationRequest",
    "TemplateInputReference",
    "TemplateRunInput",
    "QualityPresetType",
    "V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaTargetAudience",
    "V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaFiction",
    "V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaApplyTextNormalization",
    "V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaSourceType",
    "BodyCreatePodcastV1StudioPodcastsPostMode",
    "BodyCreatePodcastV1StudioPodcastsPostSourceOneOf2Items",
    "BodyCreatePodcastV1StudioPodcastsPostSource2",
    "BodyCreatePodcastV1StudioPodcastsPostSource",
    "BodyCreatePodcastV1StudioPodcastsPostDurationScale",
    "BodyCreatePodcastV1StudioPodcastsPostApplyTextNormalization",
    "V1HistoryGetParametersSortDirectionSchema",
    "V1HistoryGetParametersSourceSchema",
    "SingleUseTokenType",
    "BodyListApiRequestsV1WorkspaceAnalyticsRequestsPostSort",
    "BodyGetWorkspaceUsageV1WorkspaceAnalyticsQueryUsageByProductOverTimePostGroupByItems",
    "PermissionType",
    "AuditClassName",
    "AuditActivityName",
    "SpeechEngineAuthConfig",
    "UnitTestGuardrailTriggerEvaluationModel",
    "BodyCreateServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysPostPermissions0",
    "BodyCreateServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysPostPermissions",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchIsEnabled",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchPermissions0",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchPermissions1",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchPermissions",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchCharacterLimit1",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchCharacterLimit",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchAllowedIps1",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchAllowedIps",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchThirdPartyDisableAllowed1",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchThirdPartyDisableAllowed",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchTtsConcurrencyLimit1",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchTtsConcurrencyLimit",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchDubbingConcurrencyLimit1",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchDubbingConcurrencyLimit",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchMusicConcurrencyLimit1",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchMusicConcurrencyLimit",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchExpiresAtUnix1",
    "BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchExpiresAtUnix",
    "WorkspaceAuthConnectionsCreateRequest",
    "WorkspaceAuthConnectionsUpdateRequest",
    "SeatType",
    "WorkspaceResourceType",
    "BodyShareWorkspaceResourceV1WorkspaceResourcesResourceIdSharePostRole",
    "WorkspaceWebhookEventType",
]


class PositionInput(PackModel):
    """Position-Input"""

    x: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]
    y: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]


WorkflowEndNodeOutcome = Literal["success", "failure"]


class AgentWorkflowRequestModelNodesEnd(PackModel):
    """WorkflowEndNodeModel variant"""

    type: Annotated[
        Literal["end"],
        Field(...),
    ]
    position: Annotated[
        Optional[PositionInput],
        Field(None, description="Position of the node in the workflow."),
    ]
    edge_order: Annotated[
        Optional[List[str]],
        Field(None, description="The ids of outgoing edges in the order they should be evaluated."),
    ]
    outcome: Annotated[
        Optional[WorkflowEndNodeOutcome],
        Field(
            None,
            description=(
                "Whether reaching this End node ends the conversation as a success or a failure."
            ),
        ),
        Gloss("Defaults to `success` when omitted."),
    ]


ASRInputFormat = Literal[
    "pcm_8000", "pcm_16000", "pcm_22050", "pcm_24000", "pcm_44100", "pcm_48000", "ulaw_8000"
]


ASRProvider = Literal["elevenlabs", "scribe_realtime", "scribe_v2_turbo"]


ASRQuality = Literal["high"]


class ASRConversationalConfigWorkflowOverride(PackModel):
    """ASRConversationalConfigWorkflowOverride"""

    quality: Annotated[
        Optional[ASRQuality],
        Field(None, description="The quality of the transcription"),
    ]
    provider: Annotated[
        Optional[ASRProvider],
        Field(None, description="The provider of the transcription service"),
    ]
    user_input_audio_format: Annotated[
        Optional[ASRInputFormat],
        Field(None, description="The format of the audio to be transcribed"),
    ]
    keywords: Annotated[
        Optional[List[str]],
        Field(None, description="Keywords to boost prediction probability for"),
    ]


InteractionBudget = Literal["realtime", "5_minutes", "10_minutes", "1_hour"]


OutputFormat = Literal[
    "mp3_22050_32",
    "mp3_44100_32",
    "mp3_44100_64",
    "mp3_44100_96",
    "mp3_44100_128",
    "mp3_44100_192",
    "pcm_16000",
    "pcm_22050",
    "pcm_24000",
    "pcm_44100",
    "ulaw_8000",
]


Verbosity = Literal["auto", "concise", "thorough"]


class BehaviorOverride(PackModel):
    """BehaviorOverride"""

    verbosity: Annotated[
        Optional[Verbosity],
        Field(None, description="Verbosity override. Underlying default applies when unset."),
    ]
    output_format: Annotated[
        Optional[OutputFormat],
        Field(None, description="Output format override. Underlying default applies when unset."),
    ]
    interaction_budget: Annotated[
        Optional[InteractionBudget],
        Field(
            None, description="Interaction budget override. Underlying default applies when unset."
        ),
    ]


class DynamicVariablesConfigWorkflowOverride(PackModel):
    """DynamicVariablesConfigWorkflowOverride"""

    dynamic_variable_placeholders: Annotated[
        Optional[Dict[str, Any]],
        Field(None, description="A dictionary of dynamic variable placeholders and their values"),
    ]


class DynamicVariableAssignment(PackModel):
    """Configuration for extracting values from tool responses and assigning them to dynamic variables."""

    source: Annotated[
        Optional[Literal["response"]],
        Field(
            None,
            description=(
                "The source to extract the value from. Currently only 'response' is supported."
            ),
        ),
        Gloss("Defaults to `response` when omitted."),
    ]
    dynamic_variable: Annotated[
        str,
        Field(..., description="The name of the dynamic variable to assign the extracted value to"),
    ]
    value_path: Annotated[
        str,
        Field(
            ...,
            description=(
                "Dot notation path to extract the value from the source (e.g., "
                "'user.name' or 'data.0.id')"
            ),
        ),
    ]
    sanitize: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, this assignment's value will be removed from the tool "
                "response before sending to the LLM and transcript, but still processed"
                " for variable assignment."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    preserve_native_type: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, non-scalar values (lists, objects) extracted from the tool "
                "response are stored as their native type instead of being stringified "
                "to JSON. Enable this to use extracted arrays directly as list dynamic "
                "variables."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


PreToolSpeechMode = Literal["auto", "force", "off"]


ToolCallSoundBehavior = Literal["auto", "always"]


ToolCallSoundType = Literal["typing", "elevator1", "elevator2", "elevator3", "elevator4"]


ToolErrorHandlingMode = Literal["auto", "summarized", "passthrough", "hide"]


ToolInterruptionMode = Literal["allow", "disable_during_tool", "disable_during_tool_and_turn"]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsEndCall(PackModel):
    """EndCallToolConfig variant"""

    system_tool_type: Annotated[
        Literal["end_call"],
        Field(..., description="Discriminator value: end_call"),
    ]


class ProcedureDraftRef(PackModel):
    """ProcedureDraftRef"""

    procedure_id: Annotated[
        str,
        Field(..., description="Procedure ID"),
    ]
    version_id: Annotated[
        Optional[Any],
        Field(None, description="Any type"),
    ]


class ProcedureVersionRef(PackModel):
    """ProcedureVersionRef"""

    procedure_id: Annotated[
        str,
        Field(..., description="Procedure ID"),
    ]
    version_id: Annotated[
        str,
        Field(..., description="Version ID of the procedure version."),
    ]


ToolResponseModelToolConfigDiscriminatorMappingSystemParamsDiscriminatorMappingEndProcedureProcedures = Union[
    ProcedureVersionRef, ProcedureDraftRef
]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsEndProcedure(PackModel):
    """EndProcedureToolConfig variant"""

    system_tool_type: Annotated[
        Literal["end_procedure"],
        Field(..., description="Discriminator value: end_procedure"),
    ]
    procedures: Annotated[
        Optional[
            Dict[
                str,
                ToolResponseModelToolConfigDiscriminatorMappingSystemParamsDiscriminatorMappingEndProcedureProcedures,
            ]
        ],
        Field(None),
    ]


SearchStrategy = Literal["cat", "keyword", "semantic", "ls"]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsKnowledgeBase(PackModel):
    """KnowledgeBaseToolConfig variant"""

    system_tool_type: Annotated[
        Literal["knowledge_base"],
        Field(..., description="Discriminator value: knowledge_base"),
    ]
    enabled_strategies: Annotated[
        Optional[List[SearchStrategy]],
        Field(None),
    ]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsKnowledgeBaseRag(PackModel):
    """KnowledgeBaseRagToolConfig variant"""

    system_tool_type: Annotated[
        Literal["knowledge_base_rag"],
        Field(..., description="Discriminator value: knowledge_base_rag"),
    ]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsLanguageDetection(PackModel):
    """LanguageDetectionToolConfig variant"""

    system_tool_type: Annotated[
        Literal["language_detection"],
        Field(..., description="Discriminator value: language_detection"),
    ]
    only_at_conversation_start: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If no language switch happens in the first 2 user turns, later "
                "attempts fail and the conversation stays in the current language. If "
                "the language switches during those turns, later switching stays "
                "available. Enable to reduce the possibility of false switching."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsPlayKeypadTouchTone(PackModel):
    """Allows the agent to play DTMF tones during a phone call.

    This tool can be used to interact with automated phone systems, such as
    navigating phone menus, entering extensions, or inputting numeric codes.
    """

    system_tool_type: Annotated[
        Literal["play_keypad_touch_tone"],
        Field(..., description="Discriminator value: play_keypad_touch_tone"),
    ]
    use_out_of_band_dtmf: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Send DTMF tones as out-of-band RTP events (RFC 4733) instead of "
                "in-band audio. Only effective for SIP trunk imported numbers."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]
    suppress_turn_after_dtmf: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, the agent will not generate further speech after playing DTMF"
                " tones. This prevents the agent's speech from interfering with IVR "
                "systems."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsSkipTurn(PackModel):
    """Allows the agent to explicitly skip its turn.

    This tool should be invoked by the LLM when the user indicates they would like
    to think or take a short pause before continuing the conversation—e.g. when
    they say: "Give me a second", "Let me think", or "One moment please".  After
    calling this tool, the assistant should not speak until the user speaks
    again, or if wait_timeout_secs is set, until that wait elapses and the
    agent generates a check-in.
    """

    system_tool_type: Annotated[
        Literal["skip_turn"],
        Field(..., description="Discriminator value: skip_turn"),
    ]
    wait_timeout_secs: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "Seconds to wait after skip_turn before the agent generates a "
                'contextual check-in. The "End conversation after silence" timer is '
                "paused during the wait. -1 disables the wait: after skip_turn the "
                "agent stays silent until the caller speaks, and that timer keeps "
                "running. Applies to voice conversations only."
            ),
        ),
        Gloss("Defaults to `-1` when omitted."),
    ]


ToolResponseModelToolConfigDiscriminatorMappingSystemParamsDiscriminatorMappingStartProcedureProcedures = Union[
    ProcedureVersionRef, ProcedureDraftRef
]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsStartProcedure(PackModel):
    """StartProcedureToolConfig variant"""

    system_tool_type: Annotated[
        Literal["start_procedure"],
        Field(..., description="Discriminator value: start_procedure"),
    ]
    procedures: Annotated[
        Optional[
            Dict[
                str,
                ToolResponseModelToolConfigDiscriminatorMappingSystemParamsDiscriminatorMappingStartProcedureProcedures,
            ]
        ],
        Field(None),
    ]


class AgentTransferInput(PackModel):
    """AgentTransfer-Input"""

    agent_id: Annotated[
        Optional[str],
        Field(None),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None),
    ]
    node_id: Annotated[
        Optional[str],
        Field(None),
    ]
    condition: Annotated[
        str,
        Field(...),
    ]
    delay_ms: Annotated[
        Optional[int],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]
    transfer_message: Annotated[
        Optional[str],
        Field(None),
    ]
    enable_transferred_agent_first_message: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    is_workflow_node_transfer: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    preserve_client_tts_overrides: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Defines whether TTS client overrides should be carried over to the "
                "transferred agent."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    preserve_voice_settings: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Defines whether the base voice, TTS model and voice settings should be"
                " carried over to the transferred agent."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsTransferToAgent(PackModel):
    """TransferToAgentToolConfig variant"""

    system_tool_type: Annotated[
        Literal["transfer_to_agent"],
        Field(...),
    ]
    transfers: Annotated[
        List[AgentTransferInput],
        Field(...),
    ]


class PhoneNumberTransferCustomSipHeadersItemsDynamic(PackModel):
    """Custom SIP header for phone transfers with a dynamic variable reference.
    The value is a variable name that will be resolved at runtime.
    Value is not validated here since it will be substituted with actual value later.
    """

    type: Annotated[
        Literal["dynamic"],
        Field(..., description="Discriminator value: dynamic"),
    ]
    value: Annotated[
        str,
        Field(..., min_length=1, description="The dynamic variable name to resolve"),
    ]
    key: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=64,
            pattern=r"^[A-Za-z0-9]+(-[A-Za-z0-9]+)*$",
            description="The SIP header name (e.g., 'X-Customer-ID')",
        ),
    ]


class PhoneNumberTransferCustomSipHeadersItemsStatic(PackModel):
    """Custom SIP header for phone transfers with a static (validated) value."""

    type: Annotated[
        Literal["static"],
        Field(..., description="Discriminator value: static"),
    ]
    key: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=64,
            pattern=r"^[A-Za-z0-9]+(-[A-Za-z0-9]+)*$",
            description="The SIP header name (e.g., 'X-Customer-ID')",
        ),
    ]
    value: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=512,
            pattern=r"^[\x09\x20-\x7E]+$",
            description="The header value",
        ),
    ]


PhoneNumberTransferCustomSipHeadersItems = Union[
    PhoneNumberTransferCustomSipHeadersItemsDynamic, PhoneNumberTransferCustomSipHeadersItemsStatic
]


class PhoneNumberTransferPostDialDigitsDynamic(PackModel):
    """PostDialDigitsDynamicVariable variant"""

    type: Annotated[
        Literal["dynamic"],
        Field(..., description="Discriminator value: dynamic"),
    ]
    value: Annotated[
        str,
        Field(..., min_length=1, description="The dynamic variable name to resolve"),
    ]


class PhoneNumberTransferPostDialDigitsStatic(PackModel):
    """PostDialDigitsStatic variant"""

    type: Annotated[
        Literal["static"],
        Field(..., description="Discriminator value: static"),
    ]
    value: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            pattern=r"^[0-9*#wW]*$",
            description="DTMF digits to send after call connects (e.g., 'ww1234' for extension)",
        ),
    ]


PhoneNumberTransferPostDialDigits = Union[
    PhoneNumberTransferPostDialDigitsDynamic, PhoneNumberTransferPostDialDigitsStatic
]


class PhoneNumberTransferTransferDestinationPhone(PackModel):
    """PhoneNumberTransferDestination variant"""

    type: Annotated[
        Literal["phone"],
        Field(..., description="Discriminator value: phone"),
    ]
    phone_number: Annotated[
        str,
        Field(...),
    ]


class PhoneNumberTransferTransferDestinationPhoneDynamicVariable(PackModel):
    """PhoneNumberDynamicVariableTransferDestination variant"""

    type: Annotated[
        Literal["phone_dynamic_variable"],
        Field(..., description="Discriminator value: phone_dynamic_variable"),
    ]
    phone_number: Annotated[
        str,
        Field(...),
    ]


class PhoneNumberTransferTransferDestinationSipUri(PackModel):
    """SIPUriTransferDestination variant"""

    type: Annotated[
        Literal["sip_uri"],
        Field(..., description="Discriminator value: sip_uri"),
    ]
    sip_uri: Annotated[
        str,
        Field(...),
    ]


class PhoneNumberTransferTransferDestinationSipUriDynamicVariable(PackModel):
    """SIPUriDynamicVariableTransferDestination variant"""

    type: Annotated[
        Literal["sip_uri_dynamic_variable"],
        Field(..., description="Discriminator value: sip_uri_dynamic_variable"),
    ]
    sip_uri: Annotated[
        str,
        Field(...),
    ]


PhoneNumberTransferTransferDestination = Union[
    PhoneNumberTransferTransferDestinationPhone,
    PhoneNumberTransferTransferDestinationPhoneDynamicVariable,
    PhoneNumberTransferTransferDestinationSipUri,
    PhoneNumberTransferTransferDestinationSipUriDynamicVariable,
]


TransferTypeEnum = Literal["blind", "conference", "sip_refer"]


UuiTransferConfigProtocolDiscriminatorMode = Literal["prefix", "pd_parameter"]


class UUITransferConfig(PackModel):
    """User-to-User Information envelope for SIP REFER transfers (RFC 7433).

    Outbound payloads are hex-encoded (the only encoding RFC 7433 defines). The
    protocol discriminator axis lets per-platform formats (Talkdesk, Genesys, ...)
    be expressed by configuration rather than scattered transfer flags. Further
    axes (ASCII encoding, header name, purpose/content parameters) can be added
    here without touching the transfer model.
    """

    data: Annotated[
        str,
        Field(
            ...,
            max_length=8192,
            description=(
                "UUI payload to send on SIP REFER transfers. Supports inline dynamic "
                "variables and is hex-encoded at transfer time."
            ),
        ),
    ]
    protocol_discriminator: Annotated[
        Optional[str],
        Field(
            None,
            pattern=r"^[0-9A-Fa-f]{2}$",
            description=(
                "Optional one-octet protocol discriminator (two hex digits, e.g. '00')."
                " Required by platforms such as Genesys Cloud, which otherwise strip "
                "the first octet of the payload. Leave unset for platforms like "
                "Talkdesk that expect a bare hex payload."
            ),
        ),
    ]
    protocol_discriminator_mode: Annotated[
        Optional[UuiTransferConfigProtocolDiscriminatorMode],
        Field(
            None,
            description=(
                "How to attach protocol_discriminator. 'prefix' prepends the octet to "
                "the hex payload (User-to-User=XX<hex>;encoding=hex). 'pd_parameter' "
                "sends it as a separate parameter "
                "(User-to-User=<hex>;pd=XX;encoding=hex). Ignored when "
                "protocol_discriminator is unset."
            ),
        ),
        Gloss("Defaults to `prefix` when omitted."),
    ]


class PhoneNumberTransfer(PackModel):
    """PhoneNumberTransfer"""

    custom_sip_headers: Annotated[
        Optional[List[PhoneNumberTransferCustomSipHeadersItems]],
        Field(
            None,
            description=(
                "Custom SIP headers to include when transferring the call. Each header "
                "can be either a static value or a dynamic variable reference."
            ),
        ),
    ]
    transfer_destination: Annotated[
        PhoneNumberTransferTransferDestination,
        Field(...),
    ]
    transfer_type: Annotated[
        Optional[TransferTypeEnum],
        Field(None),
        Gloss("Defaults to `conference` when omitted."),
    ]
    sip_refer_play_dialtone: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When True, a ringing tone is played on the original call leg while a "
                "SIP REFER transfer completes. The tone is carried over RTP to the SIP "
                "peer executing the REFER, so disable this if the receiving system "
                "(e.g. an SBC or contact center) should not hear it. When disabled the "
                "caller hears silence until the transfer completes. SIP REFER transfers"
                " only."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]
    uui: Annotated[
        Optional[UUITransferConfig],
        Field(
            None,
            description=(
                "User-to-User Information (RFC 7433) to attach to SIP REFER transfers. "
                "Carries call context such as CRM identifiers or escalation reason "
                "across the transfer boundary."
            ),
        ),
    ]
    post_dial_digits: Annotated[
        Optional[PhoneNumberTransferPostDialDigits],
        Field(
            None,
            description=(
                "DTMF digits to send after call connects (e.g., 'ww1234' for "
                "extension). Can be either a static value or a dynamic variable "
                "reference. Use 'w' for 0.5s pause. Only supported for Twilio "
                "transfers."
            ),
        ),
    ]
    phone_number: Annotated[
        Optional[str],
        Field(None),
        Mode("disabled"),
    ]
    condition: Annotated[
        str,
        Field(...),
    ]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsTransferToNumber(PackModel):
    """TransferToNumberToolConfig variant"""

    system_tool_type: Annotated[
        Literal["transfer_to_number"],
        Field(...),
    ]
    transfers: Annotated[
        List[PhoneNumberTransfer],
        Field(...),
    ]
    enable_client_message: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to play a message to the client while they wait for transfer. "
                "Defaults to true for backward compatibility."
            ),
        ),
    ]


class ToolRequestModelToolConfigDiscriminatorMappingSystemParamsVoicemailDetection(PackModel):
    """Allows the agent to detect when a voicemail system is encountered.

    This tool should be invoked by the LLM when it detects that the call has been
    answered by a voicemail system rather than a human. If a voicemail message
    is configured, it will be played; otherwise the call will end immediately.
    """

    system_tool_type: Annotated[
        Literal["voicemail_detection"],
        Field(...),
    ]
    voicemail_message: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Optional message to leave on voicemail when detected. If not provided,"
                " the call will end immediately when voicemail is detected. Supports "
                "dynamic variables (e.g., {{system__time}}, "
                "{{system__call_duration_secs}}, {{custom_variable}})."
            ),
        ),
    ]


ToolRequestModelToolConfigDiscriminatorMappingSystemParams = Union[
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsEndCall,
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsEndProcedure,
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsKnowledgeBase,
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsKnowledgeBaseRag,
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsLanguageDetection,
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsPlayKeypadTouchTone,
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsSkipTurn,
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsStartProcedure,
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsTransferToAgent,
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsTransferToNumber,
    ToolRequestModelToolConfigDiscriminatorMappingSystemParamsVoicemailDetection,
]


class SystemToolConfigInput(PackModel):
    """A system tool is a tool that is used to call a system method in the server"""

    name: Annotated[
        str,
        Field(..., min_length=0, pattern=r"^[a-zA-Z0-9_-]{1,64}$"),
    ]
    description: Annotated[
        Optional[str],
        Field(
            None,
            min_length=0,
            description=(
                "Description of when the tool should be used and what it does. Leave "
                "empty to use the default description that's optimized for the specific"
                " tool type."
            ),
        ),
    ]
    response_timeout_secs: Annotated[
        Optional[int],
        Field(
            None, description="The maximum time in seconds to wait for the tool call to complete."
        ),
        Gloss("Defaults to `20` when omitted."),
    ]
    disable_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `interruption_mode` instead. If true, the user will "
                "not be able to interrupt the agent while this tool is running."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    interruption_mode: Annotated[
        Optional[ToolInterruptionMode],
        Field(
            None,
            description=(
                "Controls whether the user can interrupt the agent around this tool "
                "call. 'allow' (default) lets the user interrupt at any time, "
                "'disable_during_tool' suppresses interruptions only while the tool is "
                "running, 'disable_during_tool_and_turn' suppresses interruptions while"
                " the tool runs and for the agent response that follows it."
            ),
        ),
    ]
    force_pre_tool_speech: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `pre_tool_speech` instead. If true, the agent will "
                "speak before the tool call."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    pre_tool_speech: Annotated[
        Optional[PreToolSpeechMode],
        Field(
            None,
            description=(
                "Controls whether the agent speaks before this tool is called. 'auto' "
                "(default) decides based on recent tool latency, 'force' always asks "
                "the agent to speak, 'off' fully opts out regardless of latency."
            ),
        ),
    ]
    assignments: Annotated[
        Optional[List[DynamicVariableAssignment]],
        Field(
            None,
            description=(
                "Configuration for extracting values from tool responses and assigning "
                "them to dynamic variables"
            ),
        ),
    ]
    tool_call_sound: Annotated[
        Optional[ToolCallSoundType],
        Field(
            None,
            description=(
                "Predefined tool call sound type to play during tool execution. If not "
                "specified, no tool call sound will be played."
            ),
        ),
    ]
    tool_call_sound_behavior: Annotated[
        Optional[ToolCallSoundBehavior],
        Field(
            None,
            description=(
                "Determines when the tool call sound should play. 'auto' only plays "
                "when there's pre-tool speech, 'always' plays for every tool call."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    tool_error_handling_mode: Annotated[
        Optional[ToolErrorHandlingMode],
        Field(
            None,
            description=(
                "Controls how tool errors are processed before being shared with the "
                "agent. 'auto' determines handling based on tool type (summarized for "
                "native integrations, hide for others), 'summarized' sends an "
                "LLM-generated summary, 'passthrough' sends the raw error, 'hide' does "
                "not share the error with the agent."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    params: Annotated[
        ToolRequestModelToolConfigDiscriminatorMappingSystemParams,
        Field(...),
    ]


class BuiltInToolsWorkflowOverrideInput(PackModel):
    """BuiltInToolsWorkflowOverride-Input"""

    transfer_to_agent: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The transfer to agent tool"),
    ]
    end_call: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The end call tool"),
    ]
    language_detection: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The language detection tool"),
    ]
    transfer_to_number: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The transfer to number tool"),
    ]
    skip_turn: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The skip turn tool"),
    ]
    play_keypad_touch_tone: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The play DTMF tool"),
    ]
    voicemail_detection: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The voicemail detection tool"),
    ]


CustomLLMAPIType = Literal["chat_completions", "responses", "websocket"]


class ConvAIEnvVarLocator(PackModel):
    """Used to reference an environment variable by label."""

    env_var_label: Annotated[
        str,
        Field(...),
    ]


class ConvAISecretLocator(PackModel):
    """Used to reference a secret from the agent's secret store."""

    secret_id: Annotated[
        str,
        Field(...),
    ]


CustomLlmApiKey = Union[ConvAISecretLocator, ConvAIEnvVarLocator]


class AuthConnectionLocator(PackModel):
    """Used to reference an auth connection from the workspace's auth connection store."""

    auth_connection_id: Annotated[
        str,
        Field(...),
    ]


class EnvironmentAuthConnectionLocator(PackModel):
    """References an environment variable of type 'auth_connection' by label.
    At runtime, resolves to the auth connection for the current environment,
    falling back to the default environment.
    """

    env_var_label: Annotated[
        str,
        Field(...),
    ]


CustomLlmAuthConnection = Union[AuthConnectionLocator, EnvironmentAuthConnectionLocator]


class ConvAIDynamicVariable(PackModel):
    """Used to reference a dynamic variable."""

    variable_name: Annotated[
        str,
        Field(...),
    ]


CustomLlmRequestHeaders = Union[
    str, ConvAISecretLocator, ConvAIDynamicVariable, ConvAIEnvVarLocator
]


class CustomLLM(PackModel):
    """CustomLLM"""

    url: Annotated[
        str,
        Field(..., description="The URL of the Chat Completions compatible endpoint"),
    ]
    model_id_: Annotated[
        Optional[str],
        Field(None, description="The model ID to be used if URL serves multiple models"),
        WireName("model_id"),
    ]
    api_key: Annotated[
        Optional[CustomLlmApiKey],
        Field(
            None,
            description=(
                "The API key for authentication. Either a workspace secret reference "
                "{'secret_id': '...'} or an environment variable reference "
                "{'env_var_label': '...'}."
            ),
        ),
    ]
    auth_connection: Annotated[
        Optional[CustomLlmAuthConnection],
        Field(
            None,
            description=(
                "Optional workspace auth connection for authentication. Only auth "
                "connections that produce an Authorization Bearer token are supported; "
                "Basic auth, mTLS, custom header, and URL secret auth connections are "
                "not supported."
            ),
        ),
    ]
    request_headers: Annotated[
        Optional[Dict[str, CustomLlmRequestHeaders]],
        Field(None, description="Headers that should be included in the request"),
    ]
    api_version: Annotated[
        Optional[str],
        Field(None, description="The API version to use for the request"),
    ]
    api_type: Annotated[
        Optional[CustomLLMAPIType],
        Field(None, description="The API type to use (chat_completions, responses or websocket)"),
        Gloss("Defaults to `chat_completions` when omitted."),
    ]


DocumentUsageModeEnum = Literal["prompt", "auto"]


KnowledgeBaseDocumentType = Literal["file", "url", "text", "folder"]


class KnowledgeBaseLocator(PackModel):
    """KnowledgeBaseLocator"""

    type: Annotated[
        KnowledgeBaseDocumentType,
        Field(..., description="The type of the knowledge base"),
    ]
    name: Annotated[
        str,
        Field(..., description="The name of the knowledge base"),
    ]
    id: Annotated[
        str,
        Field(..., description="The ID of the knowledge base"),
    ]
    usage_mode: Annotated[
        Optional[DocumentUsageModeEnum],
        Field(None, description="The usage mode of the knowledge base"),
        Gloss("Defaults to `auto` when omitted."),
    ]


LLM = Literal[
    "gpt-4o-mini",
    "gpt-4o",
    "gpt-4",
    "gpt-4-turbo",
    "gpt-4.1",
    "gpt-4.1-mini",
    "gpt-4.1-nano",
    "gpt-5",
    "gpt-5.1",
    "gpt-5.2",
    "gpt-5.2-chat-latest",
    "gpt-5.4",
    "gpt-5.4-mini",
    "gpt-5.4-nano",
    "gpt-5.5",
    "gpt-5.6-sol",
    "gpt-5.6-terra",
    "gpt-5.6-luna",
    "gpt-6-astra",
    "gpt-6-sol",
    "gpt-6-luna",
    "gpt-6.1-sol",
    "gpt-6.1-terra",
    "gpt-5-mini",
    "gpt-5-nano",
    "gpt-3.5-turbo",
    "gemini-1.5-pro",
    "gemini-1.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-3-pro-preview",
    "gemini-3-flash-preview",
    "gemini-3.1-pro-preview",
    "gemini-3.1-flash-lite-preview",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-4-argon",
    "claude-sonnet-4-5",
    "claude-opus-4-6",
    "claude-opus-4-7",
    "claude-opus-4-8",
    "claude-opus-5",
    "claude-opus-5-5",
    "claude-sonnet-4-6",
    "claude-sonnet-5",
    "claude-sonnet-5-5",
    "claude-sonnet-4",
    "claude-haiku-4-5",
    "claude-haiku-5-5",
    "claude-3-7-sonnet",
    "claude-3-5-sonnet",
    "claude-3-5-sonnet-v1",
    "claude-3-haiku",
    "grok-beta",
    "custom-llm",
    "qwen3-4b",
    "qwen3-30b-a3b",
    "qwen36-35b-a3b",
    "qwen35-397b-a17b",
    "gpt-oss-20b",
    "gpt-oss-120b",
    "glm-45-air-fp8",
    "glm-52",
    "deepseek-v41-flash",
    "nemotron-35-super-vl-nvfp4",
    "gemini-2.5-flash-preview-09-2025",
    "gemini-2.5-flash-lite-preview-09-2025",
    "gemini-2.5-flash-preview-05-20",
    "gemini-2.5-flash-preview-04-17",
    "gemini-2.5-flash-lite-preview-06-17",
    "gemini-2.0-flash-lite-001",
    "gemini-2.0-flash-001",
    "gemini-1.5-flash-002",
    "gemini-1.5-flash-001",
    "gemini-1.5-pro-002",
    "gemini-1.5-pro-001",
    "claude-sonnet-4@20250514",
    "claude-sonnet-4-5@20250929",
    "claude-haiku-4-5@20251001",
    "claude-3-7-sonnet@20250219",
    "claude-3-5-sonnet@20240620",
    "claude-3-5-sonnet-v2@20241022",
    "claude-3-haiku@20240307",
    "gpt-5-2025-08-07",
    "gpt-5.1-2025-11-13",
    "gpt-5.2-2025-12-11",
    "gpt-5.4-2026-03-05",
    "gpt-5.4-mini-2026-03-17",
    "gpt-5.4-nano-2026-03-17",
    "gpt-5.5-2026-04-23",
    "gpt-5-mini-2025-08-07",
    "gpt-5-nano-2025-08-07",
    "gpt-4.1-2025-04-14",
    "gpt-4.1-mini-2025-04-14",
    "gpt-4.1-nano-2025-04-14",
    "gpt-4o-mini-2024-07-18",
    "gpt-4o-2024-11-20",
    "gpt-4o-2024-08-06",
    "gpt-4o-2024-05-13",
    "gpt-4-0613",
    "gpt-4-0314",
    "gpt-4-turbo-2024-04-09",
    "gpt-3.5-turbo-0125",
    "gpt-3.5-turbo-1106",
    "watt-tool-8b",
    "watt-tool-70b",
]


LLMReasoningEffort = Literal["none", "minimal", "low", "medium", "high", "xhigh", "max"]


LLMServiceTier = Literal["standard", "fast"]


class BackupLLMDefault(PackModel):
    """BackupLLMDefault"""


class BackupLLMDisabled(PackModel):
    """BackupLLMDisabled"""


class BackupLLMOverride(PackModel):
    """BackupLLMOverride"""

    order: Annotated[
        List[LLM],
        Field(...),
    ]


PromptAgentApiModelWorkflowOverrideInputBackupLlmConfig = Union[
    BackupLLMDefault, BackupLLMDisabled, BackupLLMOverride
]


ApiIntegrationWebhookOverridesRequestHeaders = Union[str, ConvAIDynamicVariable]


WorkflowToolLocatorSchemaOverridesDiscriminatorMappingConstantConstantValue = Union[
    str, int, float, bool, List[Any], Dict[str, Any]
]


class ApiIntegrationWebhookOverridesSchemaOverridesConstant(PackModel):
    """ConstantSchemaOverride variant"""

    source: Annotated[
        Literal["constant"],
        Field(..., description="Discriminator value: constant"),
    ]
    constant_value: Annotated[
        WorkflowToolLocatorSchemaOverridesDiscriminatorMappingConstantConstantValue,
        Field(..., description="The constant value to use"),
    ]


class ApiIntegrationWebhookOverridesSchemaOverridesDynamicVariable(PackModel):
    """DynamicVariableSchemaOverride variant"""

    source: Annotated[
        Literal["dynamic_variable"],
        Field(..., description="Discriminator value: dynamic_variable"),
    ]
    dynamic_variable: Annotated[
        str,
        Field(..., min_length=1, description="The name of the dynamic variable to use"),
    ]


class ApiIntegrationWebhookOverridesSchemaOverridesLlm(PackModel):
    """LLMSchemaOverride variant"""

    source: Annotated[
        Literal["llm"],
        Field(..., description="Discriminator value: llm"),
    ]
    prompt: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Prompt override for the LLM. If not provided, the original schema "
                "description is used."
            ),
        ),
    ]


class ApiIntegrationWebhookOverridesSchemaOverridesOmit(PackModel):
    """OmitSchemaOverride variant"""

    source: Annotated[
        Literal["omit"],
        Field(..., description="Discriminator value: omit"),
    ]


ApiIntegrationWebhookOverridesSchemaOverrides = Union[
    ApiIntegrationWebhookOverridesSchemaOverridesConstant,
    ApiIntegrationWebhookOverridesSchemaOverridesDynamicVariable,
    ApiIntegrationWebhookOverridesSchemaOverridesLlm,
    ApiIntegrationWebhookOverridesSchemaOverridesOmit,
]


ResponseFilterMode = Literal["all", "allow", "hide_all"]


class ApiIntegrationWebhookOverrides(PackModel):
    """ApiIntegrationWebhookOverrides"""

    schema_overrides: Annotated[
        Optional[Dict[str, ApiIntegrationWebhookOverridesSchemaOverrides]],
        Field(None),
    ]
    response_filter_mode: Annotated[
        Optional[ResponseFilterMode],
        Field(None),
    ]
    response_filters: Annotated[
        Optional[List[str]],
        Field(None),
    ]
    request_headers: Annotated[
        Optional[Dict[str, ApiIntegrationWebhookOverridesRequestHeaders]],
        Field(None),
    ]


class DynamicVariablesConfig(PackModel):
    """DynamicVariablesConfig"""

    dynamic_variable_placeholders: Annotated[
        Optional[Dict[str, Any]],
        Field(None, description="A dictionary of dynamic variable placeholders and their values"),
    ]


ToolExecutionMode = Literal["immediate", "post_tool_speech", "async"]


class PromptAgentApiModelWorkflowOverrideInputToolsItemsApiIntegrationWebhook(PackModel):
    """ApiIntegrationWebhookToolConfig variant"""

    type: Annotated[
        Literal["api_integration_webhook"],
        Field(..., description="Discriminator value: api_integration_webhook"),
    ]
    name: Annotated[
        str,
        Field(..., min_length=0, pattern=r"^[a-zA-Z0-9_-]{1,64}$"),
    ]
    description: Annotated[
        str,
        Field(
            ...,
            min_length=0,
            description="Description of when the tool should be used and what it does.",
        ),
    ]
    response_timeout_secs: Annotated[
        Optional[int],
        Field(
            None,
            ge=5,
            le=300,
            description=(
                "The maximum time in seconds to wait for the tool call to complete. "
                "Must be between 5 and 300 seconds (inclusive)."
            ),
        ),
        Gloss("Defaults to `20` when omitted."),
    ]
    disable_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `interruption_mode` instead. If true, the user will "
                "not be able to interrupt the agent while this tool is running."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    interruption_mode: Annotated[
        Optional[ToolInterruptionMode],
        Field(
            None,
            description=(
                "Controls whether the user can interrupt the agent around this tool "
                "call. 'allow' (default) lets the user interrupt at any time, "
                "'disable_during_tool' suppresses interruptions only while the tool is "
                "running, 'disable_during_tool_and_turn' suppresses interruptions while"
                " the tool runs and for the agent response that follows it."
            ),
        ),
    ]
    force_pre_tool_speech: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `pre_tool_speech` instead. If true, the agent will "
                "speak before the tool call."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    pre_tool_speech: Annotated[
        Optional[PreToolSpeechMode],
        Field(
            None,
            description=(
                "Controls whether the agent speaks before this tool is called. 'auto' "
                "(default) decides based on recent tool latency, 'force' always asks "
                "the agent to speak, 'off' fully opts out regardless of latency."
            ),
        ),
    ]
    assignments: Annotated[
        Optional[List[DynamicVariableAssignment]],
        Field(
            None,
            description=(
                "Configuration for extracting values from tool responses and assigning "
                "them to dynamic variables"
            ),
        ),
    ]
    tool_call_sound: Annotated[
        Optional[ToolCallSoundType],
        Field(
            None,
            description=(
                "Predefined tool call sound type to play during tool execution. If not "
                "specified, no tool call sound will be played."
            ),
        ),
    ]
    tool_call_sound_behavior: Annotated[
        Optional[ToolCallSoundBehavior],
        Field(
            None,
            description=(
                "Determines when the tool call sound should play. 'auto' only plays "
                "when there's pre-tool speech, 'always' plays for every tool call."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    tool_error_handling_mode: Annotated[
        Optional[ToolErrorHandlingMode],
        Field(
            None,
            description=(
                "Controls how tool errors are processed before being shared with the "
                "agent. 'auto' determines handling based on tool type (summarized for "
                "native integrations, hide for others), 'summarized' sends an "
                "LLM-generated summary, 'passthrough' sends the raw error, 'hide' does "
                "not share the error with the agent."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    dynamic_variables: Annotated[
        Optional[DynamicVariablesConfig],
        Field(None, description="Configuration for dynamic variables"),
    ]
    execution_mode: Annotated[
        Optional[ToolExecutionMode],
        Field(
            None,
            description=(
                "Determines when and how the tool executes: 'immediate' executes the "
                "tool right away when requested by the LLM, 'post_tool_speech' waits "
                "for the agent to finish speaking before executing, 'async' runs the "
                "tool in the background without blocking - best for long-running "
                "operations."
            ),
        ),
        Gloss("Defaults to `immediate` when omitted."),
    ]
    tool_version: Annotated[
        Optional[str],
        Field(None, description="The version of the API integration tool"),
        Gloss("Defaults to `1.0.0` when omitted."),
    ]
    api_integration_id: Annotated[
        str,
        Field(...),
    ]
    api_integration_connection_id: Annotated[
        str,
        Field(...),
    ]
    api_schema_overrides: Annotated[
        Optional[ApiIntegrationWebhookOverrides],
        Field(None, description="User overrides applied on top of the base api_schema"),
    ]


class AllowedValues(PackModel):
    """AllowedValues"""

    dynamic_variable: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            description=(
                "Name of a dynamic variable that must resolve to a JSON array of "
                'permitted values, e.g. ["ws_alpha", "ws_beta"]. System variables work '
                "only if they resolve to a list."
            ),
        ),
    ]


LiteralJsonSchemaPropertyConstantValue = Union[str, int, float, bool]


LiteralJsonSchemaPropertyType0 = Literal["boolean", "string", "integer", "number"]


LiteralJsonSchemaPropertyType = Union[LiteralJsonSchemaPropertyType0, List[str]]

# Where a tool parameter's value comes from: the LLM, reading `description`; a
# dynamic variable; the system; a constant; or nowhere, omitted. ElevenLabs
# documents each as "mutually exclusive" with the others, on every one of them.
# The unset state is the spec's own default — "" for the strings, false for the
# flags — and a constant of 0 or false is still a constant.
_VALUE_SOURCES = (
    "description",
    "dynamic_variable",
    "is_system_provided",
    "constant_value",
    "is_omitted",
)
_VALUE_FLAGS = ("is_system_provided", "is_omitted")


def _one_value_source(model: PackModel) -> None:
    chosen = [
        name
        for name in _VALUE_SOURCES
        if name in type(model).model_fields
        and (
            getattr(model, name) is True
            if name in _VALUE_FLAGS
            else getattr(model, name) not in (None, "")
        )
    ]
    if len(chosen) > 1:
        raise ValueError(
            f"{' and '.join(chosen)} are mutually exclusive: a property's value comes "
            "from one of description (the LLM fills it), dynamic_variable, "
            "is_system_provided, constant_value or is_omitted. Keep the one you mean."
        )


class LiteralJsonSchemaProperty(PackModel):
    """Schema property for literal JSON types. IMPORTANT: Only ONE of the following fields can be set: description (LLM provides value), dynamic_variable (value from variable), is_system_provided (system provides value), constant_value (fixed value), or is_omitted (parameter is omitted). These are mutually exclusive."""

    type: Annotated[
        LiteralJsonSchemaPropertyType,
        Field(...),
    ]
    description: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The description of the property. When set, the LLM will provide the "
                "value based on this description. Mutually exclusive with "
                "dynamic_variable, is_system_provided, constant_value, and is_omitted."
            ),
        ),
    ]
    enum: Annotated[
        Optional[List[str]],
        Field(None, description="List of allowed string values for string type parameters"),
    ]
    is_system_provided: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, the value will be populated by the system at runtime. Used by"
                " API Integration Webhook tools for templating. Mutually exclusive with"
                " description, dynamic_variable, constant_value, and is_omitted."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    dynamic_variable: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The name of the dynamic variable to use for this property's value. "
                "Mutually exclusive with description, is_system_provided, "
                "constant_value, and is_omitted."
            ),
        ),
    ]
    allowed_values: Annotated[
        Optional[AllowedValues],
        Field(
            None,
            description=(
                "Server-side rejection guard for an LLM-provided value: the runtime "
                "rejects any value outside the permitted set this object names, and the"
                " set is not advertised to the LLM as an enum. Only supported when the "
                "value source is `description`; combining it with dynamic_variable, "
                "is_system_provided, constant_value, or is_omitted is rejected."
            ),
        ),
    ]
    allowed_values_dynamic_variable: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "DEPRECATED: use `allowed_values` instead. When set, the LLM provides "
                "the value but the runtime rejects any value not present in the list "
                "held by this dynamic variable (must be a JSON array such as "
                '["ws_alpha", "ws_beta"]). Use to let the LLM pick from a '
                "server-verified set (e.g. the IDs the current user is allowed to "
                "access). Requires description; mutually exclusive with "
                "dynamic_variable, is_system_provided, constant_value, and is_omitted."
            ),
        ),
        Mode("disabled"),
    ]
    constant_value: Annotated[
        Optional[LiteralJsonSchemaPropertyConstantValue],
        Field(
            None,
            description=(
                "A constant value to use for this property. Mutually exclusive with "
                "description, dynamic_variable, is_system_provided, and is_omitted."
            ),
        ),
    ]
    is_omitted: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, this parameter will be completely omitted from the request. "
                "Only valid for optional parameters. Mutually exclusive with "
                "description, dynamic_variable, is_system_provided, and constant_value."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]

    @model_validator(mode="after")
    def _one_source_of_value(self) -> LiteralJsonSchemaProperty:
        """ElevenLabs: each source of a value is "mutually exclusive" with the rest."""
        _one_value_source(self)
        return self


ArrayJsonSchemaPropertyInputItems = Union[
    LiteralJsonSchemaProperty, "ObjectJsonSchemaPropertyInput", "ArrayJsonSchemaPropertyInput"
]


ArrayJsonSchemaPropertyInputPropertyKind = Literal["array", "object"]


class ArrayJsonSchemaPropertyInput(PackModel):
    """ArrayJsonSchemaProperty-Input"""

    property_kind: Annotated[
        Optional[ArrayJsonSchemaPropertyInputPropertyKind],
        Field(None),
        Gloss("Defaults to `array` when omitted."),
    ]
    description: Annotated[
        Optional[str],
        Field(None),
    ]
    dynamic_variable: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "When set, the entire parameter is populated from this dynamic variable"
                " at runtime. Mutually exclusive with description (LLM-provided value),"
                " constant_value, and is_omitted."
            ),
        ),
    ]
    constant_value: Annotated[
        Optional[List[Any]],
        Field(
            None,
            description=(
                "When set, the entire array uses this constant value at runtime. "
                "Mutually exclusive with description (LLM-provided array), "
                "dynamic_variable, and is_omitted."
            ),
        ),
    ]
    is_omitted: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, this parameter will be completely omitted from the request. "
                "Only valid for optional parameters. Mutually exclusive with "
                "description, dynamic_variable, and constant_value."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    type: Annotated[
        Optional[Literal["array"]],
        Field(None),
        Gloss("Defaults to `array` when omitted."),
    ]
    items: Annotated[
        Optional[ArrayJsonSchemaPropertyInputItems],
        Field(None, description="Schema for array elements."),
        Gloss(
            'Defaults to `{"allowed_values_dynamic_variable": "", "constant_value": "",'
            ' "description": "Array element", "dynamic_variable": "", "is_omitted": '
            'false, "is_system_provided": false, "type": "string"}` when omitted.'
        ),
    ]

    @model_validator(mode="after")
    def _one_source_of_value(self) -> ArrayJsonSchemaPropertyInput:
        """ElevenLabs: each source of a value is "mutually exclusive" with the rest."""
        _one_value_source(self)
        return self


ObjectJsonSchemaPropertyInputModel = Union[
    LiteralJsonSchemaProperty, "ObjectJsonSchemaPropertyInput", ArrayJsonSchemaPropertyInput
]


ObjectJsonSchemaPropertyInputPropertyKind = Literal["array", "object"]


class RequiredConstraint(PackModel):
    """A set of fields that must all be present to satisfy this constraint."""

    required: Annotated[
        List[str],
        Field(...),
    ]


class RequiredConstraints(PackModel):
    """Wrapper for anyOf/allOf composition constraints scoped to required fields."""

    any_of: Annotated[
        Optional[List[RequiredConstraint]],
        Field(None),
    ]
    all_of: Annotated[
        Optional[List[RequiredConstraint]],
        Field(None),
    ]


class ObjectJsonSchemaPropertyInput(PackModel):
    """ObjectJsonSchemaProperty-Input"""

    property_kind: Annotated[
        Optional[ObjectJsonSchemaPropertyInputPropertyKind],
        Field(None),
        Gloss("Defaults to `object` when omitted."),
    ]
    description: Annotated[
        Optional[str],
        Field(None),
    ]
    dynamic_variable: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "When set, the entire parameter is populated from this dynamic variable"
                " at runtime. Mutually exclusive with description (LLM-provided value),"
                " constant_value, and is_omitted."
            ),
        ),
    ]
    constant_value: Annotated[
        Optional[Dict[str, Any]],
        Field(
            None,
            description=(
                "When set, the entire object uses this constant JSON value at runtime. "
                "Mutually exclusive with description (LLM-provided object), "
                "dynamic_variable, and is_omitted."
            ),
        ),
    ]
    is_omitted: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, this parameter will be completely omitted from the request. "
                "Only valid for optional parameters. Mutually exclusive with "
                "description, dynamic_variable, and constant_value."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    type: Annotated[
        Optional[Literal["object"]],
        Field(None),
        Gloss("Defaults to `object` when omitted."),
    ]
    required: Annotated[
        Optional[List[str]],
        Field(None),
    ]
    properties: Annotated[
        Optional[Dict[str, ObjectJsonSchemaPropertyInputModel]],
        Field(None),
    ]
    required_constraints: Annotated[
        Optional[RequiredConstraints],
        Field(None),
    ]

    @model_validator(mode="after")
    def _one_source_of_value(self) -> ObjectJsonSchemaPropertyInput:
        """ElevenLabs: each source of a value is "mutually exclusive" with the rest."""
        _one_value_source(self)
        return self


class PromptAgentApiModelWorkflowOverrideInputToolsItemsClient(PackModel):
    """A client tool is one that sends an event to the user's client to trigger something client side"""

    type: Annotated[
        Literal["client"],
        Field(..., description="Discriminator value: client"),
    ]
    name: Annotated[
        str,
        Field(..., min_length=0, pattern=r"^[a-zA-Z0-9_-]{1,64}$"),
    ]
    description: Annotated[
        str,
        Field(
            ...,
            min_length=0,
            description="Description of when the tool should be used and what it does.",
        ),
    ]
    response_timeout_secs: Annotated[
        Optional[int],
        Field(
            None,
            ge=-1,
            le=120,
            description=(
                "The maximum time in seconds to wait for the tool call to complete. "
                "Must be between 1 and 120 seconds (inclusive), or -1 to wait for the "
                "client's response indefinitely (requires expects_response)."
            ),
        ),
        Gloss("Defaults to `20` when omitted."),
    ]
    disable_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `interruption_mode` instead. If true, the user will "
                "not be able to interrupt the agent while this tool is running."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    interruption_mode: Annotated[
        Optional[ToolInterruptionMode],
        Field(
            None,
            description=(
                "Controls whether the user can interrupt the agent around this tool "
                "call. 'allow' (default) lets the user interrupt at any time, "
                "'disable_during_tool' suppresses interruptions only while the tool is "
                "running, 'disable_during_tool_and_turn' suppresses interruptions while"
                " the tool runs and for the agent response that follows it."
            ),
        ),
    ]
    force_pre_tool_speech: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `pre_tool_speech` instead. If true, the agent will "
                "speak before the tool call."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    pre_tool_speech: Annotated[
        Optional[PreToolSpeechMode],
        Field(
            None,
            description=(
                "Controls whether the agent speaks before this tool is called. 'auto' "
                "(default) decides based on recent tool latency, 'force' always asks "
                "the agent to speak, 'off' fully opts out regardless of latency."
            ),
        ),
    ]
    assignments: Annotated[
        Optional[List[DynamicVariableAssignment]],
        Field(
            None,
            description=(
                "Configuration for extracting values from tool responses and assigning "
                "them to dynamic variables"
            ),
        ),
    ]
    tool_call_sound: Annotated[
        Optional[ToolCallSoundType],
        Field(
            None,
            description=(
                "Predefined tool call sound type to play during tool execution. If not "
                "specified, no tool call sound will be played."
            ),
        ),
    ]
    tool_call_sound_behavior: Annotated[
        Optional[ToolCallSoundBehavior],
        Field(
            None,
            description=(
                "Determines when the tool call sound should play. 'auto' only plays "
                "when there's pre-tool speech, 'always' plays for every tool call."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    tool_error_handling_mode: Annotated[
        Optional[ToolErrorHandlingMode],
        Field(
            None,
            description=(
                "Controls how tool errors are processed before being shared with the "
                "agent. 'auto' determines handling based on tool type (summarized for "
                "native integrations, hide for others), 'summarized' sends an "
                "LLM-generated summary, 'passthrough' sends the raw error, 'hide' does "
                "not share the error with the agent."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    parameters: Annotated[
        Optional[ObjectJsonSchemaPropertyInput],
        Field(None, description="Schema for any parameters to pass to the client"),
    ]
    expects_response: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, calling this tool should block the conversation until the "
                "client responds with some response which is passed to the llm. If "
                "false then we will continue the conversation without waiting for the "
                "client to respond, this is useful to show content to a user but not "
                "block the conversation"
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    dynamic_variables: Annotated[
        Optional[DynamicVariablesConfig],
        Field(None, description="Configuration for dynamic variables"),
    ]
    execution_mode: Annotated[
        Optional[ToolExecutionMode],
        Field(
            None,
            description=(
                "Determines when and how the tool executes: 'immediate' executes the "
                "tool right away when requested by the LLM, 'post_tool_speech' waits "
                "for the agent to finish speaking before executing, 'async' runs the "
                "tool in the background without blocking - best for long-running "
                "operations."
            ),
        ),
        Gloss("Defaults to `immediate` when omitted."),
    ]


class PromptAgentApiModelWorkflowOverrideInputToolsItemsMcp(PackModel):
    """mcp variant"""

    type: Annotated[
        Literal["mcp"],
        Field(..., description="Discriminator value: mcp"),
    ]


class PromptAgentApiModelWorkflowOverrideInputToolsItemsSmb(PackModel):
    """smb variant"""

    type: Annotated[
        Literal["smb"],
        Field(..., description="Discriminator value: smb"),
    ]


class PromptAgentApiModelWorkflowOverrideInputToolsItemsSystem(PackModel):
    """A system tool is a tool that is used to call a system method in the server"""

    type: Annotated[
        Literal["system"],
        Field(..., description="Discriminator value: system"),
    ]
    name: Annotated[
        str,
        Field(..., min_length=0, pattern=r"^[a-zA-Z0-9_-]{1,64}$"),
    ]
    description: Annotated[
        Optional[str],
        Field(
            None,
            min_length=0,
            description=(
                "Description of when the tool should be used and what it does. Leave "
                "empty to use the default description that's optimized for the specific"
                " tool type."
            ),
        ),
    ]
    response_timeout_secs: Annotated[
        Optional[int],
        Field(
            None, description="The maximum time in seconds to wait for the tool call to complete."
        ),
        Gloss("Defaults to `20` when omitted."),
    ]
    disable_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `interruption_mode` instead. If true, the user will "
                "not be able to interrupt the agent while this tool is running."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    interruption_mode: Annotated[
        Optional[ToolInterruptionMode],
        Field(
            None,
            description=(
                "Controls whether the user can interrupt the agent around this tool "
                "call. 'allow' (default) lets the user interrupt at any time, "
                "'disable_during_tool' suppresses interruptions only while the tool is "
                "running, 'disable_during_tool_and_turn' suppresses interruptions while"
                " the tool runs and for the agent response that follows it."
            ),
        ),
    ]
    force_pre_tool_speech: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `pre_tool_speech` instead. If true, the agent will "
                "speak before the tool call."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    pre_tool_speech: Annotated[
        Optional[PreToolSpeechMode],
        Field(
            None,
            description=(
                "Controls whether the agent speaks before this tool is called. 'auto' "
                "(default) decides based on recent tool latency, 'force' always asks "
                "the agent to speak, 'off' fully opts out regardless of latency."
            ),
        ),
    ]
    assignments: Annotated[
        Optional[List[DynamicVariableAssignment]],
        Field(
            None,
            description=(
                "Configuration for extracting values from tool responses and assigning "
                "them to dynamic variables"
            ),
        ),
    ]
    tool_call_sound: Annotated[
        Optional[ToolCallSoundType],
        Field(
            None,
            description=(
                "Predefined tool call sound type to play during tool execution. If not "
                "specified, no tool call sound will be played."
            ),
        ),
    ]
    tool_call_sound_behavior: Annotated[
        Optional[ToolCallSoundBehavior],
        Field(
            None,
            description=(
                "Determines when the tool call sound should play. 'auto' only plays "
                "when there's pre-tool speech, 'always' plays for every tool call."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    tool_error_handling_mode: Annotated[
        Optional[ToolErrorHandlingMode],
        Field(
            None,
            description=(
                "Controls how tool errors are processed before being shared with the "
                "agent. 'auto' determines handling based on tool type (summarized for "
                "native integrations, hide for others), 'summarized' sends an "
                "LLM-generated summary, 'passthrough' sends the raw error, 'hide' does "
                "not share the error with the agent."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    params: Annotated[
        ToolRequestModelToolConfigDiscriminatorMappingSystemParams,
        Field(...),
    ]


class QueryParamsJsonSchemaInput(PackModel):
    """QueryParamsJsonSchema-Input"""

    properties: Annotated[
        Dict[str, LiteralJsonSchemaProperty],
        Field(...),
    ]
    required: Annotated[
        Optional[List[str]],
        Field(None),
    ]


class ResponseFilter(PackModel):
    """Configuration for filtering tool responses before they are visible to the agent."""

    mode: Annotated[
        Optional[ResponseFilterMode],
        Field(
            None,
            description=(
                "Controls how tool responses are filtered. 'all' returns entire "
                "response, 'allow' returns only specified paths, 'hide_all' hides the "
                "entire response."
            ),
        ),
        Gloss("Defaults to `all` when omitted."),
    ]
    filters: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Dot notation paths to include when mode is 'allow' (e.g., "
                "['ticket.id', 'ticket.status'])."
            ),
        ),
    ]
    content_type: Annotated[
        Optional[Literal["application/json"]],
        Field(
            None,
            description=(
                "Content type for response filtering. Only 'application/json' responses"
                " are filtered."
            ),
        ),
        Gloss("Defaults to `application/json` when omitted."),
    ]


WebhookToolApiSchemaConfigInputAuthConnection = Union[
    AuthConnectionLocator, EnvironmentAuthConnectionLocator
]


WebhookToolApiSchemaConfigInputContentType = Literal[
    "application/json", "application/x-www-form-urlencoded"
]


WebhookToolApiSchemaConfigInputMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]


WebhookToolApiSchemaConfigInputRequestHeaders = Union[
    str, ConvAISecretLocator, ConvAIDynamicVariable, ConvAIEnvVarLocator
]


class WebhookToolApiSchemaConfigInput(PackModel):
    """WebhookToolApiSchemaConfig-Input"""

    request_headers: Annotated[
        Optional[Dict[str, WebhookToolApiSchemaConfigInputRequestHeaders]],
        Field(None, description="Headers that should be included in the request"),
    ]
    url: Annotated[
        str,
        Field(
            ...,
            description=(
                "The URL that the webhook will be sent to. May include path parameters,"
                " e.g. https://example.com/agents/{agent_id}"
            ),
        ),
    ]
    method: Annotated[
        Optional[WebhookToolApiSchemaConfigInputMethod],
        Field(None, description="The HTTP method to use for the webhook"),
        Gloss("Defaults to `GET` when omitted."),
    ]
    path_params_schema: Annotated[
        Optional[Dict[str, LiteralJsonSchemaProperty]],
        Field(
            None,
            description=(
                "Schema for path parameters, if any. The keys should match the "
                "placeholders in the URL."
            ),
        ),
    ]
    query_params_schema: Annotated[
        Optional[QueryParamsJsonSchemaInput],
        Field(
            None,
            description=(
                "Schema for any query params, if any. These will be added to end of the"
                " URL as query params. Note: properties in a query param must all be "
                "literal types"
            ),
        ),
    ]
    request_body_schema: Annotated[
        Optional[ObjectJsonSchemaPropertyInput],
        Field(
            None,
            description=(
                "Schema for the body parameters, if any. Used for POST/PATCH/PUT "
                "requests. The schema should be an object which will be sent as the "
                "json body"
            ),
        ),
    ]
    response_body_schema: Annotated[
        Optional[ObjectJsonSchemaPropertyInput],
        Field(
            None,
            description=(
                "Schema describing the expected response body structure. For "
                "documentation only; not surfaced to the LLM."
            ),
        ),
    ]
    response_filter: Annotated[
        Optional[ResponseFilter],
        Field(
            None,
            description=(
                "Optional allow-list filter applied to the response before the LLM sees"
                " it, so large responses don't pollute the context. Defaults to the "
                "full response."
            ),
        ),
    ]
    content_type: Annotated[
        Optional[WebhookToolApiSchemaConfigInputContentType],
        Field(
            None,
            description=(
                "Content type for the request body. Only applies to POST/PUT/PATCH requests."
            ),
        ),
        Gloss("Defaults to `application/json` when omitted."),
    ]
    auth_resolved_params: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "URL placeholders resolved from the auth connection (e.g. secrets "
                "injected via UrlSecretAuthConnection) rather than from "
                "path_params_schema."
            ),
        ),
    ]
    auth_connection: Annotated[
        Optional[WebhookToolApiSchemaConfigInputAuthConnection],
        Field(
            None, description="Optional auth connection to use for authentication with this webhook"
        ),
    ]


class PromptAgentApiModelWorkflowOverrideInputToolsItemsWebhook(PackModel):
    """A webhook tool is a tool that calls an external webhook from our server"""

    type: Annotated[
        Literal["webhook"],
        Field(..., description="The type of tool"),
    ]
    name: Annotated[
        str,
        Field(..., min_length=0, pattern=r"^[a-zA-Z0-9_-]{1,64}$"),
    ]
    description: Annotated[
        str,
        Field(
            ...,
            min_length=0,
            description="Description of when the tool should be used and what it does.",
        ),
    ]
    response_timeout_secs: Annotated[
        Optional[int],
        Field(
            None,
            ge=5,
            le=300,
            description=(
                "The maximum time in seconds to wait for the tool call to complete. "
                "Must be between 5 and 300 seconds (inclusive)."
            ),
        ),
        Gloss("Defaults to `20` when omitted."),
    ]
    disable_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `interruption_mode` instead. If true, the user will "
                "not be able to interrupt the agent while this tool is running."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    interruption_mode: Annotated[
        Optional[ToolInterruptionMode],
        Field(
            None,
            description=(
                "Controls whether the user can interrupt the agent around this tool "
                "call. 'allow' (default) lets the user interrupt at any time, "
                "'disable_during_tool' suppresses interruptions only while the tool is "
                "running, 'disable_during_tool_and_turn' suppresses interruptions while"
                " the tool runs and for the agent response that follows it."
            ),
        ),
    ]
    force_pre_tool_speech: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `pre_tool_speech` instead. If true, the agent will "
                "speak before the tool call."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    pre_tool_speech: Annotated[
        Optional[PreToolSpeechMode],
        Field(
            None,
            description=(
                "Controls whether the agent speaks before this tool is called. 'auto' "
                "(default) decides based on recent tool latency, 'force' always asks "
                "the agent to speak, 'off' fully opts out regardless of latency."
            ),
        ),
    ]
    assignments: Annotated[
        Optional[List[DynamicVariableAssignment]],
        Field(
            None,
            description=(
                "Configuration for extracting values from tool responses and assigning "
                "them to dynamic variables"
            ),
        ),
    ]
    tool_call_sound: Annotated[
        Optional[ToolCallSoundType],
        Field(
            None,
            description=(
                "Predefined tool call sound type to play during tool execution. If not "
                "specified, no tool call sound will be played."
            ),
        ),
    ]
    tool_call_sound_behavior: Annotated[
        Optional[ToolCallSoundBehavior],
        Field(
            None,
            description=(
                "Determines when the tool call sound should play. 'auto' only plays "
                "when there's pre-tool speech, 'always' plays for every tool call."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    tool_error_handling_mode: Annotated[
        Optional[ToolErrorHandlingMode],
        Field(
            None,
            description=(
                "Controls how tool errors are processed before being shared with the "
                "agent. 'auto' determines handling based on tool type (summarized for "
                "native integrations, hide for others), 'summarized' sends an "
                "LLM-generated summary, 'passthrough' sends the raw error, 'hide' does "
                "not share the error with the agent."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    dynamic_variables: Annotated[
        Optional[DynamicVariablesConfig],
        Field(None, description="Configuration for dynamic variables"),
    ]
    execution_mode: Annotated[
        Optional[ToolExecutionMode],
        Field(
            None,
            description=(
                "Determines when and how the tool executes: 'immediate' executes the "
                "tool right away when requested by the LLM, 'post_tool_speech' waits "
                "for the agent to finish speaking before executing, 'async' runs the "
                "tool in the background without blocking - best for long-running "
                "operations."
            ),
        ),
        Gloss("Defaults to `immediate` when omitted."),
    ]
    api_schema: Annotated[
        WebhookToolApiSchemaConfigInput,
        Field(
            ...,
            description=(
                "The schema for the outgoing webhoook, including parameters and URL specification"
            ),
        ),
    ]
    follow_redirects: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to resolve a redirect from the endpoint and return the final "
                "response. One redirect is followed, as a GET without the request body;"
                " nothing configured on this tool (headers, authentication, client "
                "certificate) is sent to the redirect target. Both the endpoint and the"
                " redirect target must use HTTPS. Not supported for API integration "
                "tools."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    follow_redirects_allowed_domains: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Domains a redirect may point at, e.g. 'test.example.com'. Required "
                "when following redirects, and a target outside the list is refused."
            ),
        ),
    ]


PromptAgentApiModelWorkflowOverrideInputToolsItems = Union[
    PromptAgentApiModelWorkflowOverrideInputToolsItemsApiIntegrationWebhook,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsClient,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsMcp,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsSmb,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsSystem,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsWebhook,
]


EmbeddingModelEnum = Literal["e5_mistral_7b_instruct", "multilingual_e5_large_instruct"]


class KnowledgeBaseToolInfo(PackModel):
    """KnowledgeBaseToolInfo"""

    enabled_strategies: Annotated[
        Optional[List[SearchStrategy]],
        Field(None, description="Search strategies exposed to the model. Must be non-empty."),
    ]


class RagConfigWorkflowOverrideInput(PackModel):
    """RagConfigWorkflowOverride-Input"""

    enabled: Annotated[
        Optional[bool],
        Field(None),
    ]
    embedding_model: Annotated[
        Optional[EmbeddingModelEnum],
        Field(None),
    ]
    max_vector_distance: Annotated[
        Optional[float],
        Field(None, description="Maximum vector distance of retrieved chunks."),
    ]
    max_documents_length: Annotated[
        Optional[int],
        Field(None, description="Maximum total length of document chunks retrieved from RAG."),
    ]
    max_retrieved_rag_chunks_count: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Maximum number of RAG document chunks to initially retrieve from the "
                "vector store. These are then further filtered by vector distance and "
                "total length."
            ),
        ),
    ]
    num_candidates: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Number of candidates evaluated in ANN vector search. Higher number "
                "means better results, but higher latency. Minimum recommended value is"
                " 100. If disabled, the default value is used."
            ),
        ),
    ]
    query_rewrite_prompt_override: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Custom prompt for rewriting user queries before RAG retrieval. The "
                "conversation history will be automatically appended at the end. If not"
                " set, the default prompt will be used."
            ),
        ),
    ]
    knowledge_base_tool_info: Annotated[
        Optional[KnowledgeBaseToolInfo],
        Field(
            None,
            description=(
                "When set, the agent uses the knowledge_base tool instead of the legacy"
                " knowledge_base_rag tool. None means the agent is not opted in."
            ),
        ),
    ]


class PromptAgentAPIModelWorkflowOverrideInput(PackModel):
    """PromptAgentAPIModelWorkflowOverride-Input"""

    prompt: Annotated[
        Optional[str],
        Field(None, description="The prompt for the agent"),
    ]
    llm: Annotated[
        Optional[LLM],
        Field(
            None,
            description=(
                "The LLM to query with the prompt and the chat history. If using data "
                "residency, the LLM must be supported in the data residency environment"
            ),
        ),
    ]
    reasoning_effort: Annotated[
        Optional[LLMReasoningEffort],
        Field(None, description="Reasoning effort of the model. Only available for some models."),
    ]
    service_tier: Annotated[
        Optional[LLMServiceTier],
        Field(
            None,
            description=(
                "Service tier of the model, trading a per-token price premium for "
                "higher token throughput. Only available for some models."
            ),
        ),
    ]
    thinking_budget: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Max number of tokens used for thinking. Use 0 to turn off if supported"
                " by the model."
            ),
        ),
    ]
    enable_reasoning_summary: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Enable model reasoning summaries. When disabled, we do not request "
                "summaries from provider if possible for faster TTFB. Not ZRM "
                "compatible."
            ),
        ),
    ]
    temperature: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "The temperature for the LLM. Defaults to 0. Set to null to omit the "
                "parameter from the LLM request entirely (useful for custom LLMs that "
                "reject the temperature field)."
            ),
        ),
    ]
    max_tokens: Annotated[
        Optional[int],
        Field(None, description="If greater than 0, maximum number of tokens the LLM can predict"),
    ]
    tool_ids: Annotated[
        Optional[List[str]],
        Field(None, description="A list of IDs of tools used by the agent"),
    ]
    tool_ids_strict: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Only applies as a conversation override, allowed whenever tool_ids may"
                " be overridden. When true, the overridden tool_ids is the full list of"
                " tools allowed in the conversation, including tools on workflow nodes."
                " Ignored when set on the agent."
            ),
        ),
    ]
    built_in_tools: Annotated[
        Optional[BuiltInToolsWorkflowOverrideInput],
        Field(None, description="Built-in system tools to be used by the agent"),
    ]
    enable_parallel_tool_calls: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Enable parallel tool calling. When enabled, the agent can execute "
                "multiple tools in parallel within a single turn. Not supported by all "
                "models."
            ),
        ),
    ]
    mcp_server_ids: Annotated[
        Optional[List[str]],
        Field(None, description="A list of MCP server ids to be used by the agent"),
    ]
    native_mcp_server_ids: Annotated[
        Optional[List[str]],
        Field(None, description="A list of Native MCP server ids to be used by the agent"),
    ]
    knowledge_base: Annotated[
        Optional[List[KnowledgeBaseLocator]],
        Field(None, description="A list of knowledge bases to be used by the agent"),
    ]
    custom_llm: Annotated[
        Optional[CustomLLM],
        Field(None, description="Definition for a custom LLM if LLM field is set to 'CUSTOM_LLM'"),
    ]
    ignore_default_personality: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to remove the default personality lines from the system prompt",
        ),
    ]
    rag: Annotated[
        Optional[RagConfigWorkflowOverrideInput],
        Field(None, description="Configuration for RAG"),
    ]
    timezone: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Timezone for displaying current time in system prompt. If set, the "
                "current time will be included in the system prompt using this "
                "timezone. Must be a valid timezone name (e.g., 'America/New_York', "
                "'Europe/London', 'UTC'). Recommended for accurate time-aware "
                "responses; without this, the agent has no knowledge of the current "
                "date/time unless you provide it via dynamic variables or tools, which "
                "can lead to incorrect or hallucinated time references."
            ),
        ),
    ]
    backup_llm_config: Annotated[
        Optional[PromptAgentApiModelWorkflowOverrideInputBackupLlmConfig],
        Field(
            None,
            description=(
                "Configuration for backup LLM cascading. Can be disabled, use system "
                "defaults, or specify custom order."
            ),
        ),
    ]
    cascade_timeout_seconds: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "Time in seconds before cascading to backup LLM. Must be between 2 and 15 seconds."
            ),
        ),
    ]
    tools: Annotated[
        Optional[List[PromptAgentApiModelWorkflowOverrideInputToolsItems]],
        Field(
            None,
            description=(
                "A list of tools that the agent can use over the course of the "
                "conversation, use tool_ids instead"
            ),
        ),
    ]


class AgentConfigAPIModelWorkflowOverrideInput(PackModel):
    """AgentConfigAPIModelWorkflowOverride-Input"""

    first_message: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If non-empty, the first message the agent will say. If empty, the "
                "agent waits for the user to start the discussion."
            ),
        ),
    ]
    language: Annotated[
        Optional[str],
        Field(None, description="Language of the agent - used for ASR and TTS"),
    ]
    hinglish_mode: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, the agent mixes English words and phrases into responses"
                " in Hindi, Malayalam, Telugu, or Kannada."
            ),
        ),
    ]
    dynamic_variables: Annotated[
        Optional[DynamicVariablesConfigWorkflowOverride],
        Field(None, description="Configuration for dynamic variables"),
    ]
    disable_first_message_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, the user will not be able to interrupt the agent while the "
                "first message is being delivered."
            ),
        ),
    ]
    max_conversation_duration_message: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If non-empty, the message the agent will send when max conversation "
                "duration is reached."
            ),
        ),
    ]
    text_behavior_overrides: Annotated[
        Optional[Dict[str, BehaviorOverride]],
        Field(
            None,
            description=(
                "Per-channel response behavior overrides for text conversations. "
                "Built-in channel defaults apply when unset."
            ),
        ),
    ]
    prompt: Annotated[
        Optional[PromptAgentAPIModelWorkflowOverrideInput],
        Field(None, description="The prompt for the agent"),
    ]


BackgroundSoundPresetId = Literal[
    "office2",
    "office1",
    "restaurant",
    "city",
    "typing",
    "elevator1",
    "elevator2",
    "elevator3",
    "elevator4",
]


BackgroundSoundSourceType = Literal["preset"]


class BackgroundSoundConfigWorkflowOverride(PackModel):
    """BackgroundSoundConfigWorkflowOverride"""

    source_type: Annotated[
        Optional[BackgroundSoundSourceType],
        Field(None, description="The type of background sound source."),
    ]
    source_id: Annotated[
        Optional[BackgroundSoundPresetId],
        Field(None, description="Identifier for the sound source."),
    ]
    volume: Annotated[
        Optional[float],
        Field(None, description="Volume level for background sound (0.01 to 1.0)."),
    ]
    crossfade_loop: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Apply a crossfade at the loop boundary to avoid audible pops when the sound loops."
            ),
        ),
    ]


ClientEvent = Literal[
    "conversation_initiation_metadata",
    "asr_initiation_metadata",
    "ping",
    "audio",
    "interruption",
    "user_transcript",
    "tentative_user_transcript",
    "agent_response",
    "agent_response_correction",
    "client_tool_call",
    "mcp_tool_call",
    "mcp_connection_status",
    "agent_tool_request",
    "agent_tool_response",
    "agent_tool_response_full_payload",
    "agent_response_metadata",
    "vad_score",
    "agent_chat_response_part",
    "client_error",
    "guardrail_triggered",
    "dtmf_request",
    "agent_response_complete",
    "context_usage",
    "internal_turn_probability",
    "internal_tentative_agent_response",
]


class DTMFInputConfig(PackModel):
    """Configuration for DTMF (keypad) input collection during phone calls."""

    dtmf_input_timeout: Annotated[
        Optional[float],
        Field(
            None, ge=0.5, le=10, description="Timeout in seconds to wait for additional DTMF digits"
        ),
        Gloss("Defaults to `2` when omitted."),
    ]
    hash_terminator: Annotated[
        Optional[bool],
        Field(None, description="If true, pressing # immediately completes DTMF input"),
        Gloss("Defaults to `true` when omitted."),
    ]
    redact_input: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, replace the caller's DTMF (keypad) entries with a redaction "
                "marker in the transcript, conversation log and analysis. Digits the "
                "agent repeats back or passes to a tool are not affected."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class FileInputConfigWorkflowOverride(PackModel):
    """FileInputConfigWorkflowOverride"""

    enabled: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, users may attach images, PDFs, or text files in chat "
                "when the LLM supports multimodal input."
            ),
        ),
    ]
    max_files_in_memory: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Number of most-recent files kept in memory during a conversation. "
                "Older files are summarized and their bytes freed."
            ),
        ),
    ]
    max_files_per_conversation: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Total files a user can upload in one conversation. Uploads are billed "
                "per file. Use -1 for no limit, or a value >= max_files_in_memory."
            ),
        ),
    ]


class ConversationConfigWorkflowOverrideInput(PackModel):
    """ConversationConfigWorkflowOverride-Input"""

    text_only: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If enabled audio will not be processed and only text will be used, use"
                " to avoid audio pricing."
            ),
        ),
    ]
    max_duration_seconds: Annotated[
        Optional[int],
        Field(None, description="The maximum duration of a conversation in seconds"),
    ]
    client_events: Annotated[
        Optional[List[ClientEvent]],
        Field(None, description="The events that will be sent to the client"),
    ]
    file_input: Annotated[
        Optional[FileInputConfigWorkflowOverride],
        Field(
            None,
            description="Configuration for file input (image/PDF uploads) during conversations.",
        ),
    ]
    monitoring_enabled: Annotated[
        Optional[bool],
        Field(None, description="Enable real-time monitoring of conversations via WebSocket"),
    ]
    monitoring_events: Annotated[
        Optional[List[ClientEvent]],
        Field(None, description="The events that will be sent to monitoring connections."),
    ]
    dtmf_input_settings: Annotated[
        Optional[DTMFInputConfig],
        Field(None, description="Configure DTMF (keypad) input collection during phone calls"),
    ]
    background_sound: Annotated[
        Optional[BackgroundSoundConfigWorkflowOverride],
        Field(None, description="Configuration for background sound during conversations."),
    ]
    source_attribution: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled and knowledge base content is present, the LLM is "
                "instructed to report which sources it used."
            ),
        ),
    ]


class ASRConversationalConfigOverride(PackModel):
    """ASRConversationalConfigOverride"""

    keywords: Annotated[
        Optional[List[str]],
        Field(None, description="Keywords to boost prediction probability for"),
    ]


class PromptAgentAPIModelOverrideInput(PackModel):
    """PromptAgentAPIModelOverride-Input"""

    prompt: Annotated[
        Optional[str],
        Field(None, description="The prompt for the agent"),
    ]
    llm: Annotated[
        Optional[LLM],
        Field(
            None,
            description=(
                "The LLM to query with the prompt and the chat history. If using data "
                "residency, the LLM must be supported in the data residency environment"
            ),
        ),
    ]
    tool_ids: Annotated[
        Optional[List[str]],
        Field(None, description="A list of IDs of tools used by the agent"),
    ]
    tool_ids_strict: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Only applies as a conversation override, allowed whenever tool_ids may"
                " be overridden. When true, the overridden tool_ids is the full list of"
                " tools allowed in the conversation, including tools on workflow nodes."
                " Ignored when set on the agent."
            ),
        ),
    ]
    native_mcp_server_ids: Annotated[
        Optional[List[str]],
        Field(None, description="A list of Native MCP server ids to be used by the agent"),
    ]
    knowledge_base: Annotated[
        Optional[List[KnowledgeBaseLocator]],
        Field(None, description="A list of knowledge bases to be used by the agent"),
    ]


class AgentConfigOverrideInput(PackModel):
    """AgentConfigOverride-Input"""

    first_message: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If non-empty, the first message the agent will say. If empty, the "
                "agent waits for the user to start the discussion."
            ),
        ),
    ]
    language: Annotated[
        Optional[str],
        Field(None, description="Language of the agent - used for ASR and TTS"),
    ]
    max_conversation_duration_message: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If non-empty, the message the agent will send when max conversation "
                "duration is reached."
            ),
        ),
    ]
    prompt: Annotated[
        Optional[PromptAgentAPIModelOverrideInput],
        Field(None, description="The prompt for the agent"),
    ]


class ConversationConfigOverride(PackModel):
    """ConversationConfigOverride"""

    text_only: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If enabled audio will not be processed and only text will be used, use"
                " to avoid audio pricing."
            ),
        ),
    ]
    max_duration_seconds: Annotated[
        Optional[int],
        Field(None, description="The maximum duration of a conversation in seconds"),
    ]


class PydanticPronunciationDictionaryVersionLocator(PackModel):
    """A locator for other documents to be able to reference a specific dictionary and it's version.
    This is a pydantic version of PronunciationDictionaryVersionLocatorDBModel.
    Required to ensure compat with the rest of the agent data models.
    """

    pronunciation_dictionary_id: Annotated[
        str,
        Field(..., description="The ID of the pronunciation dictionary"),
    ]
    version_id: Annotated[
        str,
        Field(..., description="The ID of the version of the pronunciation dictionary"),
    ]


TTSModelFamily = Literal["turbo", "flash", "multilingual", "v3_conversational", "v4", "v4_turbo"]


TTSOptimizeStreamingLatency = Literal["0", "1", "2", "3", "4"]


class SupportedVoice(PackModel):
    """SupportedVoice"""

    label: Annotated[
        str,
        Field(..., min_length=1),
    ]
    voice_id: Annotated[
        str,
        Field(..., min_length=1),
    ]
    description: Annotated[
        Optional[str],
        Field(None),
    ]
    language: Annotated[
        Optional[str],
        Field(None),
    ]
    model_family_: Annotated[
        Optional[TTSModelFamily],
        Field(None),
        WireName("model_family"),
    ]
    optimize_streaming_latency: Annotated[
        Optional[TTSOptimizeStreamingLatency],
        Field(None),
    ]
    stability: Annotated[
        Optional[float],
        Field(None, ge=0, le=1),
    ]
    speed: Annotated[
        Optional[float],
        Field(None, ge=0.7, le=1.2),
    ]
    similarity_boost: Annotated[
        Optional[float],
        Field(None, ge=0, le=1),
    ]


TTSConversationalModel = Literal[
    "eleven_turbo_v2",
    "eleven_turbo_v2_5",
    "eleven_flash_v2",
    "eleven_flash_v2_5",
    "eleven_multilingual_v2",
    "eleven_v3_conversational",
    "eleven_v4",
    "eleven_v4_turbo",
]


class TTSConversationalConfigOverride(PackModel):
    """TTSConversationalConfigOverride"""

    model_id_: Annotated[
        Optional[TTSConversationalModel],
        Field(None, description="The model to use for TTS"),
        WireName("model_id"),
    ]
    voice_id: Annotated[
        Optional[str],
        Field(None, description="The voice ID to use for TTS"),
    ]
    supported_voices: Annotated[
        Optional[List[SupportedVoice]],
        Field(None, description="Additional supported voices for the agent"),
    ]
    stability: Annotated[
        Optional[float],
        Field(None, description="The stability of generated speech"),
    ]
    speed: Annotated[
        Optional[float],
        Field(None, description="The speed of generated speech"),
    ]
    similarity_boost: Annotated[
        Optional[float],
        Field(None, description="The similarity boost for generated speech"),
    ]
    pronunciation_dictionary_locators: Annotated[
        Optional[List[PydanticPronunciationDictionaryVersionLocator]],
        Field(None, description="The pronunciation dictionary locators"),
    ]


class SoftTimeoutConfigOverride(PackModel):
    """SoftTimeoutConfigOverride"""

    message: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Message to show when the first soft timeout is reached while waiting "
                "for LLM response. Supports dynamic variables (e.g., {{system__time}}, "
                "{{custom_variable}})."
            ),
        ),
    ]
    additional_soft_timeout_messages: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Extra static filler messages for subsequent soft timeouts in the same "
                "LLM generation. The first timeout uses `message`. If fewer messages "
                "are configured than `max_soft_timeouts_per_generation`, the last "
                "configured message is repeated; otherwise a built-in filler is used."
            ),
        ),
    ]


class TurnConfigOverride(PackModel):
    """TurnConfigOverride"""

    soft_timeout_config: Annotated[
        Optional[SoftTimeoutConfigOverride],
        Field(
            None,
            description=(
                "Configuration for soft timeout functionality. Provides immediate "
                "feedback during longer LLM responses."
            ),
        ),
    ]

    noisy_environment_message: Annotated[
        Optional[str],
        Field(None, description="What the agent says when it detects a noisy environment."),
    ]


class ConversationConfigClientOverrideInput(PackModel):
    """ConversationConfigClientOverride-Input"""

    asr: Annotated[
        Optional[ASRConversationalConfigOverride],
        Field(None, description="Configuration for conversational transcription"),
    ]
    turn: Annotated[
        Optional[TurnConfigOverride],
        Field(None, description="Configuration for turn detection"),
    ]
    tts: Annotated[
        Optional[TTSConversationalConfigOverride],
        Field(None, description="Configuration for conversational text to speech"),
    ]
    conversation: Annotated[
        Optional[ConversationConfigOverride],
        Field(None, description="Configuration for conversational events"),
    ]
    agent: Annotated[
        Optional[AgentConfigOverrideInput],
        Field(None, description="Agent specific configuration"),
    ]


class LanguagePresetTranslation(PackModel):
    """LanguagePresetTranslation"""

    source_hash: Annotated[
        str,
        Field(...),
    ]
    text: Annotated[
        str,
        Field(...),
    ]


class LanguagePresetInput(PackModel):
    """LanguagePreset-Input"""

    overrides: Annotated[
        ConversationConfigClientOverrideInput,
        Field(..., description="The overrides for the language preset"),
    ]
    first_message_translation: Annotated[
        Optional[LanguagePresetTranslation],
        Field(None, description="The translation of the first message"),
    ]
    soft_timeout_translation: Annotated[
        Optional[LanguagePresetTranslation],
        Field(None, description="The translation of the soft timeout message"),
    ]

    noisy_environment_message_translation: Annotated[
        Optional[LanguagePresetTranslation],
        Field(None, description="The translation of the noisy environment message"),
    ]


class EffectsSpecInput(PackModel):
    """Audio effects applied to generated speech: a filter preset, perceived distance, a reverb
    environment, a background noise bed, and stereo panning. Leave every field at its
    default
    to get unprocessed audio.
    """

    filter_preset_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ID of a filter preset that colors the voice, such as `phone` or "
                "`old_radio`. List valid IDs with `GET /v1/audio-effects/catalog`."
            ),
        ),
    ]
    distance: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "How far the speaker sounds from the microphone, from 0 (close, "
                "unchanged) to 1 (far). Higher values roll off low and high frequencies"
                " and, when an environment is set, shift the balance from the dry voice"
                " toward the reverb."
            ),
        ),
        Gloss("Defaults to `0` when omitted."),
    ]
    environment_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ID of a reverb environment that places the voice in a space, such as "
                "`small_room` or `hall`. List valid IDs with `GET "
                "/v1/audio-effects/catalog`. Reverb is rendered in stereo and adds a "
                "tail of up to several seconds after the speech ends."
            ),
        ),
    ]
    background_noise_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ID of a background noise bed looped under the voice, such as `cafe` or"
                " `keyboard`. List valid IDs with `GET /v1/audio-effects/catalog`."
            ),
        ),
    ]
    send_level: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "How much of the voice feeds the reverb, from 0 (none) to 1 (full). "
                "Only applies when `environment_id` is set; 0 turns the reverb off."
            ),
        ),
        Gloss("Defaults to `1` when omitted."),
    ]
    pan: Annotated[
        Optional[float],
        Field(
            None,
            ge=-1,
            le=1,
            description=(
                "Stereo position of the voice, from -1 (hard left) through 0 (center) "
                "to 1 (hard right). Only the voice is panned; reverb and background "
                "noise stay centered."
            ),
        ),
        Gloss("Defaults to `0` when omitted."),
    ]


class SuggestedAudioTag(PackModel):
    """SuggestedAudioTag"""

    tag: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=30,
            description=(
                "Audio tag to use (for best performance, 1-2 words, e.g., 'happy', 'excited')"
            ),
        ),
    ]
    description: Annotated[
        Optional[str],
        Field(None, max_length=200, description="Optional description of when to use this tag"),
    ]


TTSOutputFormat = ASRInputFormat


TextNormalisationType = Literal["system_prompt", "elevenlabs"]


class TTSConversationalConfigWorkflowOverrideInput(PackModel):
    """TTSConversationalConfigWorkflowOverride-Input"""

    model_id_: Annotated[
        Optional[TTSConversationalModel],
        Field(None, description="The model to use for TTS"),
        WireName("model_id"),
    ]
    voice_id: Annotated[
        Optional[str],
        Field(None, description="The voice ID to use for TTS"),
    ]
    supported_voices: Annotated[
        Optional[List[SupportedVoice]],
        Field(None, description="Additional supported voices for the agent"),
    ]
    expressive_mode: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, applies expressive audio tags prompt. Automatically "
                "disabled for non-v3 models."
            ),
        ),
    ]
    suggested_audio_tags: Annotated[
        Optional[List[SuggestedAudioTag]],
        Field(
            None,
            description=(
                "Suggested audio tags to boost expressive speech (for eleven_v3 and "
                "eleven_v3_conversational models). The agent can still use other tags "
                "not listed here."
            ),
        ),
    ]
    agent_output_audio_format: Annotated[
        Optional[TTSOutputFormat],
        Field(None, description="The audio format to use for TTS"),
    ]
    optimize_streaming_latency: Annotated[
        Optional[TTSOptimizeStreamingLatency],
        Field(None, description="Deprecated: this field is a no-op and is ignored."),
    ]
    stability: Annotated[
        Optional[float],
        Field(None, description="The stability of generated speech"),
    ]
    speed: Annotated[
        Optional[float],
        Field(None, description="The speed of generated speech"),
    ]
    similarity_boost: Annotated[
        Optional[float],
        Field(None, description="The similarity boost for generated speech"),
    ]
    text_normalisation_type: Annotated[
        Optional[TextNormalisationType],
        Field(
            None,
            description=(
                "Method for converting numbers to words before converting text to "
                "speech. If set to SYSTEM_PROMPT, the system prompt will be updated to "
                "include normalization instructions. If set to ELEVENLABS, the text "
                "will be normalized after generation, incurring slight additional "
                "latency."
            ),
        ),
    ]
    pronunciation_dictionary_locators: Annotated[
        Optional[List[PydanticPronunciationDictionaryVersionLocator]],
        Field(None, description="The pronunciation dictionary locators"),
    ]
    enable_phoneme_tags: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Opt-in to SSML phoneme tag handling for V3 models. When enabled, "
                "phoneme tags (inline and from pronunciation dictionaries) are parsed "
                "into inline IPA before being sent to the model."
            ),
        ),
    ]
    audio_effects: Annotated[
        Optional[EffectsSpecInput],
        Field(
            None,
            description=(
                "Optional TTS effects spec: filter preset, distance (proximity EQ), and"
                " environment (convolution reverb)."
            ),
        ),
    ]


class SoftTimeoutConfigWorkflowOverride(PackModel):
    """SoftTimeoutConfigWorkflowOverride"""

    timeout_seconds: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "Time in seconds before showing the predefined message while waiting "
                "for LLM response. Set to -1 to disable."
            ),
        ),
    ]
    message: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Message to show when the first soft timeout is reached while waiting "
                "for LLM response. Supports dynamic variables (e.g., {{system__time}}, "
                "{{custom_variable}})."
            ),
        ),
    ]
    additional_soft_timeout_messages: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Extra static filler messages for subsequent soft timeouts in the same "
                "LLM generation. The first timeout uses `message`. If fewer messages "
                "are configured than `max_soft_timeouts_per_generation`, the last "
                "configured message is repeated; otherwise a built-in filler is used."
            ),
        ),
    ]
    use_llm_generated_message: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If enabled, the soft timeout message will be generated dynamically "
                "instead of using the static message."
            ),
        ),
    ]
    randomize_fillers: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If enabled, shuffle the order of static soft timeout messages once at "
                "the start of each turn. Only applies when use_llm_generated_message is"
                " false."
            ),
        ),
    ]
    max_soft_timeouts_per_generation: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Maximum filler messages while waiting for a single LLM response. Fires"
                " every timeout_seconds until the LLM streams content or this limit is "
                "reached."
            ),
        ),
    ]
    llm_generated_message_prompt_override: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Custom prompt for generating the soft timeout filler message when "
                "use_llm_generated_message is enabled. Recent conversation context is "
                "provided as a separate user message. If not set, the default prompt "
                "will be used. Supports dynamic variables (e.g., {{system__time}}, "
                "{{custom_variable}})."
            ),
        ),
    ]
    disable_until_first_user_message: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, soft timeout fillers are suppressed until the conversation "
                "has at least one real user message. Prevents fillers during the "
                "agent's opening turn (e.g. workflow generate-immediately / tool calls "
                "before the user speaks)."
            ),
        ),
    ]


SpellingPatience = Literal["auto", "off"]


TurnEagerness = Literal["patient", "normal", "eager"]


TurnModel = Literal["turn_v2", "turn_v3"]


class TurnConfigWorkflowOverride(PackModel):
    """TurnConfigWorkflowOverride"""

    turn_timeout: Annotated[
        Optional[float],
        Field(
            None, description="Maximum wait time for the user's reply before re-engaging the user"
        ),
    ]
    initial_wait_time: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "How long the agent will wait for the user to start the conversation if"
                " the first message is empty. If not set, uses the regular "
                "turn_timeout."
            ),
        ),
    ]
    silence_end_call_timeout: Annotated[
        Optional[float],
        Field(
            None,
            description="Maximum wait time since the user last spoke before terminating the call",
        ),
    ]
    turn_eagerness: Annotated[
        Optional[TurnEagerness],
        Field(
            None,
            description=(
                "Controls how eager the agent is to respond. Low = less eager (waits "
                "longer), Standard = default eagerness, High = more eager (responds "
                "sooner)"
            ),
        ),
    ]
    spelling_patience: Annotated[
        Optional[SpellingPatience],
        Field(
            None,
            description=(
                "Controls if the agent should be more patient when user is spelling "
                "numbers and named entities. Auto = model based, Off = never wait extra"
            ),
        ),
    ]
    speculative_turn: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, starts generating LLM responses during silence before "
                "full turn confidence is reached, reducing perceived latency. May "
                "increase LLM costs."
            ),
        ),
    ]
    retranscribe_on_turn_timeout: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, if VAD detects no speech, attempts to re-transcribe "
                "accumulated audio at turn timeout. Disables silence discount billing "
                "while enabled for the active agent or workflow node."
            ),
        ),
    ]
    turn_model: Annotated[
        Optional[TurnModel],
        Field(None, description="Version of the turn detection model to use."),
    ]
    interruption_ignore_terms: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "List of terms that should not trigger an interruption when spoken by "
                "the user (e.g. 'gotcha', 'understood'). Uses case-insensitive exact "
                "matching."
            ),
        ),
    ]
    interruption_ignore_term_languages: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Language codes for which preset ignore-term categories have been "
                "activated. Stored explicitly so display is not inferred from term "
                "overlap."
            ),
        ),
    ]
    merge_with_default_ignore_terms: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, the curated default terms for "
                "interruption_ignore_term_languages are used in addition to "
                "interruption_ignore_terms."
            ),
        ),
    ]
    transcribe_on_disabled_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When interruptions are disabled, still transcribe what the user says "
                "so it can carry into the next turn. When off, user speech during a "
                "non-interruptible turn is ignored and won't trigger a turn."
            ),
        ),
    ]
    soft_timeout_config: Annotated[
        Optional[SoftTimeoutConfigWorkflowOverride],
        Field(
            None,
            description=(
                "Configuration for soft timeout functionality. Provides immediate "
                "feedback during longer LLM responses."
            ),
        ),
    ]

    noisy_environment_message: Annotated[
        Optional[str],
        Field(None, description="What the agent says when it detects a noisy environment."),
    ]


class VADConfigWorkflowOverride(PackModel):
    """VADConfigWorkflowOverride"""


class ConversationalConfigAPIModelWorkflowOverrideInput(PackModel):
    """ConversationalConfigAPIModelWorkflowOverride-Input"""

    asr: Annotated[
        Optional[ASRConversationalConfigWorkflowOverride],
        Field(None, description="Configuration for conversational transcription"),
    ]
    turn: Annotated[
        Optional[TurnConfigWorkflowOverride],
        Field(None, description="Configuration for turn detection"),
    ]
    tts: Annotated[
        Optional[TTSConversationalConfigWorkflowOverrideInput],
        Field(None, description="Configuration for conversational text to speech"),
    ]
    conversation: Annotated[
        Optional[ConversationConfigWorkflowOverrideInput],
        Field(None, description="Configuration for conversational events"),
    ]
    language_presets: Annotated[
        Optional[Dict[str, LanguagePresetInput]],
        Field(None, description="Language presets for conversations"),
    ]
    vad: Annotated[
        Optional[VADConfigWorkflowOverride],
        Field(None, description="Configuration for voice activity detection"),
    ]
    agent: Annotated[
        Optional[AgentConfigAPIModelWorkflowOverrideInput],
        Field(None, description="Agent specific configuration"),
    ]


EntryBehavior = Literal["generate_immediately", "wait_for_user", "auto"]


class AgentWorkflowRequestModelNodesOverrideAgent(PackModel):
    """WorkflowOverrideAgentNodeModel variant"""

    type: Annotated[
        Literal["override_agent"],
        Field(...),
    ]
    position: Annotated[
        Optional[PositionInput],
        Field(None, description="Position of the node in the workflow."),
    ]
    edge_order: Annotated[
        Optional[List[str]],
        Field(None, description="The ids of outgoing edges in the order they should be evaluated."),
    ]
    conversation_config: Annotated[
        Optional[ConversationalConfigAPIModelWorkflowOverrideInput],
        Field(
            None,
            description=(
                "Configuration overrides applied while the subagent is conducting the conversation."
            ),
        ),
    ]
    additional_prompt: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Specific goal for this subagent. It will be added to the system prompt"
                " and can be used to further refine the agent's behavior in this "
                "specific context."
            ),
        ),
    ]
    additional_knowledge_base: Annotated[
        Optional[List[KnowledgeBaseLocator]],
        Field(
            None,
            description=(
                "Additional knowledge base documents that the subagent has access to. "
                "These will be used in addition to the main agent's documents."
            ),
        ),
    ]
    additional_tool_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "IDs of additional tools that the subagent has access to. These will be"
                " used in addition to the main agent's tools."
            ),
        ),
    ]
    label: Annotated[
        str,
        Field(..., description="Human-readable label for the node used throughout the UI."),
    ]
    entry_behavior: Annotated[
        Optional[EntryBehavior],
        Field(
            None,
            description=(
                "Dictates whether this node should immediately generate a response upon"
                ' entry or wait for the user input. When set to "auto", the behavior '
                "will be decided based on the type of the preceding node: "
                '"wait_for_user" after the "say" and "start" nodes and '
                '"generate_immediately" otherwise.'
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]


WorkflowPhoneNumberNodeModelInputCustomSipHeadersItems = Union[
    PhoneNumberTransferCustomSipHeadersItemsDynamic, PhoneNumberTransferCustomSipHeadersItemsStatic
]


WorkflowPhoneNumberNodeModelInputPostDialDigits = Union[
    PhoneNumberTransferPostDialDigitsDynamic, PhoneNumberTransferPostDialDigitsStatic
]


WorkflowPhoneNumberNodeModelInputTransferDestination = Union[
    PhoneNumberTransferTransferDestinationPhone,
    PhoneNumberTransferTransferDestinationPhoneDynamicVariable,
    PhoneNumberTransferTransferDestinationSipUri,
    PhoneNumberTransferTransferDestinationSipUriDynamicVariable,
]


class AgentWorkflowRequestModelNodesPhoneNumber(PackModel):
    """WorkflowPhoneNumberNodeModel variant"""

    type: Annotated[
        Literal["phone_number"],
        Field(...),
    ]
    custom_sip_headers: Annotated[
        Optional[List[WorkflowPhoneNumberNodeModelInputCustomSipHeadersItems]],
        Field(
            None,
            description=(
                "Custom SIP headers to include when transferring the call. Each header "
                "can be either a static value or a dynamic variable reference."
            ),
        ),
    ]
    transfer_destination: Annotated[
        WorkflowPhoneNumberNodeModelInputTransferDestination,
        Field(...),
    ]
    transfer_type: Annotated[
        Optional[TransferTypeEnum],
        Field(None),
        Gloss("Defaults to `conference` when omitted."),
    ]
    sip_refer_play_dialtone: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When True, a ringing tone is played on the original call leg while a "
                "SIP REFER transfer completes. The tone is carried over RTP to the SIP "
                "peer executing the REFER, so disable this if the receiving system "
                "(e.g. an SBC or contact center) should not hear it. When disabled the "
                "caller hears silence until the transfer completes. SIP REFER transfers"
                " only."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]
    uui: Annotated[
        Optional[UUITransferConfig],
        Field(
            None,
            description=(
                "User-to-User Information (RFC 7433) to attach to SIP REFER transfers. "
                "Carries call context such as CRM identifiers or escalation reason "
                "across the transfer boundary."
            ),
        ),
    ]
    post_dial_digits: Annotated[
        Optional[WorkflowPhoneNumberNodeModelInputPostDialDigits],
        Field(
            None,
            description=(
                "DTMF digits to send after call connects (e.g., 'ww1234' for "
                "extension). Can be either a static value or a dynamic variable "
                "reference. Use 'w' for 0.5s pause. Only supported for Twilio "
                "transfers."
            ),
        ),
    ]
    position: Annotated[
        Optional[PositionInput],
        Field(None, description="Position of the node in the workflow."),
    ]
    edge_order: Annotated[
        Optional[List[str]],
        Field(None, description="The ids of outgoing edges in the order they should be evaluated."),
    ]


class TranslatedString(PackModel):
    """TranslatedString"""

    value: Annotated[
        str,
        Field(..., min_length=1),
    ]


class WorkflowSayNodeModelInputMessageLiteral(PackModel):
    """SayNodeLiteralMessage variant"""

    type: Annotated[
        Literal["literal"],
        Field(..., description="Discriminator value: literal"),
    ]
    text: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            description=(
                "Exact text spoken by the agent. Supports `{{variable_name}}` dynamic "
                "variable placeholders."
            ),
        ),
    ]
    text_translations: Annotated[
        Optional[Dict[str, TranslatedString]],
        Field(
            None,
            description=(
                "Translations of `text`, keyed by language code. When the conversation "
                "language has an entry, its value is spoken instead of `text`."
            ),
        ),
    ]


class WorkflowSayNodeModelInputMessagePrompt(PackModel):
    """SayNodePromptMessage variant"""

    type: Annotated[
        Literal["prompt"],
        Field(..., description="Discriminator value: prompt"),
    ]
    prompt: Annotated[
        str,
        Field(
            ...,
            description=(
                "Description of the message the LLM should generate. It is appended to "
                "the agent's system prompt while this node is active."
            ),
        ),
    ]


WorkflowSayNodeModelInputMessage = Union[
    WorkflowSayNodeModelInputMessageLiteral, WorkflowSayNodeModelInputMessagePrompt
]


class AgentWorkflowRequestModelNodesSay(PackModel):
    """WorkflowSayNodeModel variant"""

    type: Annotated[
        Literal["say"],
        Field(...),
    ]
    position: Annotated[
        Optional[PositionInput],
        Field(None, description="Position of the node in the workflow."),
    ]
    edge_order: Annotated[
        Optional[List[str]],
        Field(None, description="The ids of outgoing edges in the order they should be evaluated."),
    ]
    conversation_config: Annotated[
        Optional[ConversationalConfigAPIModelWorkflowOverrideInput],
        Field(
            None,
            description=(
                "Configuration overrides applied while this node speaks, such as the "
                "voice or, for prompt messages, the LLM and system prompt."
            ),
        ),
    ]
    additional_prompt: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Accepted for consistency with subagent nodes but not used. Describe "
                "the message in `message.prompt`, or replace the system prompt with "
                "`conversation_config.agent.prompt.prompt`."
            ),
        ),
    ]
    additional_knowledge_base: Annotated[
        Optional[List[KnowledgeBaseLocator]],
        Field(
            None,
            description=(
                "Knowledge base documents available to the LLM while this node "
                "generates its message, in addition to the agent's documents."
            ),
        ),
    ]
    additional_tool_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Accepted for consistency with subagent nodes but not used. A say node "
                "cannot call tools."
            ),
        ),
    ]
    label: Annotated[
        str,
        Field(..., description="Human-readable label for the node used throughout the UI."),
    ]
    message: Annotated[
        WorkflowSayNodeModelInputMessage,
        Field(
            ...,
            description=(
                "Message spoken by this node. Use `literal` for exact text or `prompt` "
                "to have the LLM generate the message from a description."
            ),
        ),
    ]
    wait_for_speech_completion: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, the workflow only moves to the next node after the message "
                "has been fully spoken."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    wait_for_user_response: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, the node speaks its message and then waits for the user to "
                "reply before evaluating outgoing edges, so edges can branch on the "
                "reply. If the user stays silent, the workflow advances after the turn "
                "timeout."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class AgentWorkflowRequestModelNodesStandaloneAgent(PackModel):
    """WorkflowStandaloneAgentNodeModel variant"""

    type: Annotated[
        Literal["standalone_agent"],
        Field(...),
    ]
    position: Annotated[
        Optional[PositionInput],
        Field(None, description="Position of the node in the workflow."),
    ]
    edge_order: Annotated[
        Optional[List[str]],
        Field(None, description="The ids of outgoing edges in the order they should be evaluated."),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the agent to transfer the conversation to. None means "
                "transfer within the current agent."
            ),
        ),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Optional branch ID for the target agent. None follows the target "
                "agent's traffic deployment, or uses its main branch when node_id is "
                "set."
            ),
        ),
    ]
    node_id: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            description=(
                "Optional target node ID in the destination agent's workflow. When set,"
                " the transfer starts at this node instead of the default entry node."
            ),
        ),
    ]
    delay_ms: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Artificial delay in milliseconds applied before transferring the conversation."
            ),
        ),
        Gloss("Defaults to `0` when omitted."),
    ]
    transfer_message: Annotated[
        Optional[str],
        Field(
            None, description="Optional message sent to the user before the transfer is initiated."
        ),
    ]
    enable_transferred_agent_first_message: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to enable the transferred agent to send its configured first "
                "message after the transfer."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    preserve_client_tts_overrides: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Defines whether TTS client overrides should be carried over to the "
                "transferred agent."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    preserve_voice_settings: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Defines whether the base voice, TTS model and voice settings should be"
                " carried over to the transferred agent."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class AgentWorkflowRequestModelNodesStart(PackModel):
    """WorkflowStartNodeModel variant"""

    type: Annotated[
        Literal["start"],
        Field(...),
    ]
    position: Annotated[
        Optional[PositionInput],
        Field(None, description="Position of the node in the workflow."),
    ]
    edge_order: Annotated[
        Optional[List[str]],
        Field(None, description="The ids of outgoing edges in the order they should be evaluated."),
    ]


WorkflowToolLocatorSchemaOverrides = Union[
    ApiIntegrationWebhookOverridesSchemaOverridesConstant,
    ApiIntegrationWebhookOverridesSchemaOverridesDynamicVariable,
    ApiIntegrationWebhookOverridesSchemaOverridesLlm,
    ApiIntegrationWebhookOverridesSchemaOverridesOmit,
]


class WorkflowToolLocator(PackModel):
    """WorkflowToolLocator"""

    tool_id: Annotated[
        str,
        Field(...),
    ]
    schema_overrides: Annotated[
        Optional[Dict[str, WorkflowToolLocatorSchemaOverrides]],
        Field(
            None,
            description=(
                "Per-node parameter overrides applied on top of the tool's own "
                "configuration. Keys are dotted parameter paths (webhook tools prefix "
                "keys with path_params./query_params./request_body.). These take "
                "precedence over any overrides already defined on the tool itself."
            ),
        ),
    ]


class AgentWorkflowRequestModelNodesTool(PackModel):
    """WorkflowToolNodeModel variant"""

    type: Annotated[
        Literal["tool"],
        Field(...),
    ]
    position: Annotated[
        Optional[PositionInput],
        Field(None, description="Position of the node in the workflow."),
    ]
    edge_order: Annotated[
        Optional[List[str]],
        Field(None, description="The ids of outgoing edges in the order they should be evaluated."),
    ]
    tools: Annotated[
        Optional[List[WorkflowToolLocator]],
        Field(
            None,
            description=(
                "List of tools to execute in parallel. The entire node is considered "
                "successful if all tools are executed successfully."
            ),
        ),
    ]


class ASTNodeInputAddOperator(PackModel):
    """ASTAdditionOperatorNode variant"""

    type: Annotated[
        Literal["add_operator"],
        Field(..., description="Discriminator value: add_operator"),
    ]
    left: Annotated[
        ASTNodeInput,
        Field(..., description="Left operand of the binary operator."),
    ]
    right: Annotated[
        ASTNodeInput,
        Field(..., description="Right operand of the binary operator."),
    ]


class ASTNodeInputAndOperator(PackModel):
    """ASTAndOperatorNode variant"""

    type: Annotated[
        Literal["and_operator"],
        Field(..., description="Discriminator value: and_operator"),
    ]
    children: Annotated[
        List[ASTNodeInput],
        Field(..., description="Child nodes of the logical operator."),
    ]


class ASTNodeInputBooleanLiteral(PackModel):
    """ASTBooleanNode variant"""

    type: Annotated[
        Literal["boolean_literal"],
        Field(..., description="Discriminator value: boolean_literal"),
    ]
    value: Annotated[
        bool,
        Field(..., description="Value of this literal."),
    ]


class ASTNodeInputConditionalOperator(PackModel):
    """ASTConditionalOperatorNode variant"""

    type: Annotated[
        Literal["conditional_operator"],
        Field(..., description="Discriminator value: conditional_operator"),
    ]
    condition: Annotated[
        ASTNodeInput,
        Field(..., description="Condition deciding which expression should be selected."),
    ]
    true_expression: Annotated[
        ASTNodeInput,
        Field(..., description="Expression selected if the condition is true."),
        WireName("trueExpression"),
    ]
    false_expression: Annotated[
        ASTNodeInput,
        Field(..., description="Expression selected if the condition is false."),
        WireName("falseExpression"),
    ]


class ASTNodeInputDivOperator(PackModel):
    """ASTDivisionOperatorNode variant"""

    type: Annotated[
        Literal["div_operator"],
        Field(..., description="Discriminator value: div_operator"),
    ]
    left: Annotated[
        ASTNodeInput,
        Field(..., description="Left operand of the binary operator."),
    ]
    right: Annotated[
        ASTNodeInput,
        Field(..., description="Right operand of the binary operator."),
    ]


class ASTNodeInputDynamicVariable(PackModel):
    """ASTDynamicVariableNode variant"""

    type: Annotated[
        Literal["dynamic_variable"],
        Field(..., description="Discriminator value: dynamic_variable"),
    ]
    name: Annotated[
        str,
        Field(..., description="The name of the dynamic variable."),
    ]


class ASTNodeInputEqOperator(PackModel):
    """ASTEqualsOperatorNode variant"""

    type: Annotated[
        Literal["eq_operator"],
        Field(..., description="Discriminator value: eq_operator"),
    ]
    left: Annotated[
        ASTNodeInput,
        Field(..., description="Left operand of the binary operator."),
    ]
    right: Annotated[
        ASTNodeInput,
        Field(..., description="Right operand of the binary operator."),
    ]


class ASTNodeInputGtOperator(PackModel):
    """ASTGreaterThanOperatorNode variant"""

    type: Annotated[
        Literal["gt_operator"],
        Field(..., description="Discriminator value: gt_operator"),
    ]
    left: Annotated[
        ASTNodeInput,
        Field(..., description="Left operand of the binary operator."),
    ]
    right: Annotated[
        ASTNodeInput,
        Field(..., description="Right operand of the binary operator."),
    ]


class ASTNodeInputGteOperator(PackModel):
    """ASTGreaterThanOrEqualsOperatorNode variant"""

    type: Annotated[
        Literal["gte_operator"],
        Field(..., description="Discriminator value: gte_operator"),
    ]
    left: Annotated[
        ASTNodeInput,
        Field(..., description="Left operand of the binary operator."),
    ]
    right: Annotated[
        ASTNodeInput,
        Field(..., description="Right operand of the binary operator."),
    ]


class ASTNodeInputLlm(PackModel):
    """llm variant"""

    type: Annotated[
        Literal["llm"],
        Field(..., description="Discriminator value: llm"),
    ]


class ASTNodeInputLtOperator(PackModel):
    """ASTLessThanOperatorNode variant"""

    type: Annotated[
        Literal["lt_operator"],
        Field(..., description="Discriminator value: lt_operator"),
    ]
    left: Annotated[
        ASTNodeInput,
        Field(..., description="Left operand of the binary operator."),
    ]
    right: Annotated[
        ASTNodeInput,
        Field(..., description="Right operand of the binary operator."),
    ]


class ASTNodeInputLteOperator(PackModel):
    """ASTLessThanOrEqualsOperatorNode variant"""

    type: Annotated[
        Literal["lte_operator"],
        Field(..., description="Discriminator value: lte_operator"),
    ]
    left: Annotated[
        ASTNodeInput,
        Field(..., description="Left operand of the binary operator."),
    ]
    right: Annotated[
        ASTNodeInput,
        Field(..., description="Right operand of the binary operator."),
    ]


class ASTNodeInputMulOperator(PackModel):
    """ASTMultiplicationOperatorNode variant"""

    type: Annotated[
        Literal["mul_operator"],
        Field(..., description="Discriminator value: mul_operator"),
    ]
    left: Annotated[
        ASTNodeInput,
        Field(..., description="Left operand of the binary operator."),
    ]
    right: Annotated[
        ASTNodeInput,
        Field(..., description="Right operand of the binary operator."),
    ]


class ASTNodeInputNeqOperator(PackModel):
    """ASTNotEqualsOperatorNode variant"""

    type: Annotated[
        Literal["neq_operator"],
        Field(...),
    ]
    left: Annotated[
        ASTNodeInput,
        Field(..., description="Left operand of the binary operator."),
    ]
    right: Annotated[
        ASTNodeInput,
        Field(..., description="Right operand of the binary operator."),
    ]


class ASTNodeInputNullLiteral(PackModel):
    """ASTNullNode variant"""

    type: Annotated[
        Literal["null_literal"],
        Field(...),
    ]


AstNumberNodeInputValue = Union[float, int]


class ASTNodeInputNumberLiteral(PackModel):
    """ASTNumberNode variant"""

    type: Annotated[
        Literal["number_literal"],
        Field(...),
    ]
    value: Annotated[
        AstNumberNodeInputValue,
        Field(..., description="Value of this literal."),
    ]


class ASTNodeInputOrOperator(PackModel):
    """ASTOrOperatorNode variant"""

    type: Annotated[
        Literal["or_operator"],
        Field(...),
    ]
    children: Annotated[
        List[ASTNodeInput],
        Field(..., description="Child nodes of the logical operator."),
    ]


class ASTNodeInputStringLiteral(PackModel):
    """ASTStringNode variant"""

    type: Annotated[
        Literal["string_literal"],
        Field(...),
    ]
    value: Annotated[
        str,
        Field(..., description="Value of this literal."),
    ]


class ASTNodeInputSubOperator(PackModel):
    """ASTSubtractionOperatorNode variant"""

    type: Annotated[
        Literal["sub_operator"],
        Field(...),
    ]
    left: Annotated[
        ASTNodeInput,
        Field(..., description="Left operand of the binary operator."),
    ]
    right: Annotated[
        ASTNodeInput,
        Field(..., description="Right operand of the binary operator."),
    ]


ASTNodeInput = Union[
    ASTNodeInputAddOperator,
    ASTNodeInputAndOperator,
    ASTNodeInputBooleanLiteral,
    ASTNodeInputConditionalOperator,
    ASTNodeInputDivOperator,
    ASTNodeInputDynamicVariable,
    ASTNodeInputEqOperator,
    ASTNodeInputGtOperator,
    ASTNodeInputGteOperator,
    ASTNodeInputLlm,
    ASTNodeInputLtOperator,
    ASTNodeInputLteOperator,
    ASTNodeInputMulOperator,
    ASTNodeInputNeqOperator,
    ASTNodeInputNullLiteral,
    ASTNodeInputNumberLiteral,
    ASTNodeInputOrOperator,
    ASTNodeInputStringLiteral,
    ASTNodeInputSubOperator,
]


class WorkflowStateUpdateInput(PackModel):
    """WorkflowStateUpdate-Input"""

    type: Annotated[
        Optional[Literal["dynamic_variable"]],
        Field(None),
        Gloss("Defaults to `dynamic_variable` when omitted."),
    ]
    variable_name: Annotated[
        str,
        Field(..., description="Name of the dynamic variable to assign."),
    ]
    expression: Annotated[
        ASTNodeInput,
        Field(
            ...,
            description=(
                "Expression whose result is assigned to the variable. It can combine "
                "constants, other dynamic variables, LLM-extracted values and "
                "operators."
            ),
        ),
    ]
    required: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When false, the LLM may omit the values this update relies on. The "
                "update is then skipped and the variable keeps its current value."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]


class AgentWorkflowRequestModelNodesUpdateState(PackModel):
    """WorkflowUpdateStateNodeModel variant"""

    type: Annotated[
        Literal["update_state"],
        Field(...),
    ]
    position: Annotated[
        Optional[PositionInput],
        Field(None, description="Position of the node in the workflow."),
    ]
    edge_order: Annotated[
        Optional[List[str]],
        Field(None, description="The ids of outgoing edges in the order they should be evaluated."),
    ]
    label: Annotated[
        str,
        Field(..., description="Human-readable label for the node used throughout the UI."),
    ]
    updates: Annotated[
        List[WorkflowStateUpdateInput],
        Field(
            ...,
            description=(
                "State updates applied when the workflow reaches this node. A node "
                "accepts at most 50 updates."
            ),
        ),
    ]


AgentWorkflowRequestModelNodes = Union[
    AgentWorkflowRequestModelNodesEnd,
    AgentWorkflowRequestModelNodesOverrideAgent,
    AgentWorkflowRequestModelNodesPhoneNumber,
    AgentWorkflowRequestModelNodesStandaloneAgent,
    AgentWorkflowRequestModelNodesStart,
    AgentWorkflowRequestModelNodesTool,
    AgentWorkflowRequestModelNodesSay,
    AgentWorkflowRequestModelNodesUpdateState,
]


class WorkflowEdgeModelInputForwardConditionExpression(PackModel):
    """WorkflowExpressionConditionModel variant"""

    type: Annotated[
        Literal["expression"],
        Field(...),
    ]
    label: Annotated[
        Optional[str],
        Field(
            None,
            description="Optional human-readable label for the condition used throughout the UI.",
        ),
    ]
    expression: Annotated[
        ASTNodeInput,
        Field(..., description="Expression to evaluate."),
    ]


class WorkflowEdgeModelInputForwardConditionLlm(PackModel):
    """WorkflowLLMConditionModel variant"""

    type: Annotated[
        Literal["llm"],
        Field(...),
    ]
    label: Annotated[
        Optional[str],
        Field(
            None,
            description="Optional human-readable label for the condition used throughout the UI.",
        ),
    ]
    condition: Annotated[
        str,
        Field(..., description="Condition to evaluate"),
    ]


class WorkflowEdgeModelInputForwardConditionResult(PackModel):
    """WorkflowResultConditionModel variant"""

    type: Annotated[
        Literal["result"],
        Field(...),
    ]
    label: Annotated[
        Optional[str],
        Field(
            None,
            description="Optional human-readable label for the condition used throughout the UI.",
        ),
    ]
    successful: Annotated[
        bool,
        Field(
            ...,
            description=(
                "Whether all tools in the previously executed tool node were executed successfully."
            ),
        ),
    ]


class WorkflowEdgeModelInputForwardConditionUnconditional(PackModel):
    """WorkflowUnconditionalModel variant"""

    type: Annotated[
        Literal["unconditional"],
        Field(...),
    ]
    label: Annotated[
        Optional[str],
        Field(
            None,
            description="Optional human-readable label for the condition used throughout the UI.",
        ),
    ]


WorkflowEdgeModelInputBackwardCondition = Union[
    WorkflowEdgeModelInputForwardConditionExpression,
    WorkflowEdgeModelInputForwardConditionLlm,
    WorkflowEdgeModelInputForwardConditionResult,
    WorkflowEdgeModelInputForwardConditionUnconditional,
]


WorkflowEdgeModelInputForwardCondition = Union[
    WorkflowEdgeModelInputForwardConditionExpression,
    WorkflowEdgeModelInputForwardConditionLlm,
    WorkflowEdgeModelInputForwardConditionResult,
    WorkflowEdgeModelInputForwardConditionUnconditional,
]


class WorkflowEdgeModelInput(PackModel):
    """WorkflowEdgeModel-Input"""

    source: Annotated[
        str,
        Field(..., description="ID of the source node."),
    ]
    target: Annotated[
        str,
        Field(..., description="ID of the target node."),
    ]
    forward_condition: Annotated[
        Optional[WorkflowEdgeModelInputForwardCondition],
        Field(
            None,
            description=(
                "Condition that must be met for the edge to be traversed in the forward"
                " direction (source to target)."
            ),
        ),
    ]
    backward_condition: Annotated[
        Optional[WorkflowEdgeModelInputBackwardCondition],
        Field(
            None,
            description=(
                "Condition that must be met for the edge to be traversed in the "
                "backward direction (target to source)."
            ),
        ),
    ]

    reroutes: Annotated[
        Optional[List[PositionInput]],
        Field(
            None,
            description=(
                "Points the edge is routed through between its source and target, in "
                "order. Layout only, no effect on execution."
            ),
        ),
    ]


class AgentWorkflowRequestModel(PackModel):
    """AgentWorkflowRequestModel"""

    edges: Annotated[
        Optional[Dict[str, WorkflowEdgeModelInput]],
        Field(None),
    ]
    nodes: Annotated[
        Optional[Dict[str, AgentWorkflowRequestModelNodes]],
        Field(None),
    ]
    prevent_subagent_loops: Annotated[
        Optional[bool],
        Field(None, description="Whether to prevent loops in the workflow execution."),
        Gloss("Defaults to `false` when omitted."),
    ]


ProcedureType = Literal["free_form", "deterministic", "folder"]


class CreateProcedureRequestModel(PackModel):
    """CreateProcedureRequestModel"""

    name: Annotated[
        Optional[str],
        Field(None, max_length=200, description="Procedure name"),
    ]
    content: Annotated[
        Optional[str],
        Field(None, description="Initial procedure content"),
    ]
    type: Annotated[
        Optional[ProcedureType],
        Field(None, description="Procedure type"),
        Gloss("Defaults to `free_form` when omitted."),
    ]
    trigger: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "When the agent should use this procedure. Empty string means this is a"
                " sub-procedure that should only start when another procedure "
                "references it. Omit this field (or send null) to keep the stored "
                'trigger, which is empty on create. Send `""` to clear it. '
                "`description` is accepted as an alias."
            ),
        ),
    ]
    folder_parent_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Procedure ID of the folder to create this procedure in, or null for root."
            ),
        ),
    ]


class AgentDeploymentPercentageStrategy(PackModel):
    """AgentDeploymentPercentageStrategy"""

    type: Annotated[
        Optional[Literal["percentage"]],
        Field(None),
        Gloss("Defaults to `percentage` when omitted."),
    ]
    traffic_percentage: Annotated[
        float,
        Field(..., ge=0, le=100, description="Traffic percentage to deploy"),
    ]


class AgentDeploymentRequestItem(PackModel):
    """AgentDeploymentRequestItem"""

    branch_id: Annotated[
        str,
        Field(..., description="ID of the branch to deploy"),
    ]
    deployment_strategy: Annotated[
        AgentDeploymentPercentageStrategy,
        Field(...),
    ]


class AgentDeploymentRequest(PackModel):
    """AgentDeploymentRequest"""

    requests: Annotated[
        List[AgentDeploymentRequestItem],
        Field(..., description="List of deployment requests"),
    ]


class ASRConversationalConfig(PackModel):
    """ASRConversationalConfig"""

    quality: Annotated[
        Optional[ASRQuality],
        Field(None, description="The quality of the transcription"),
        Gloss("Defaults to `high` when omitted."),
    ]
    provider: Annotated[
        Optional[ASRProvider],
        Field(None, description="The provider of the transcription service"),
        Gloss("Defaults to `scribe_realtime` when omitted."),
    ]
    user_input_audio_format: Annotated[
        Optional[ASRInputFormat],
        Field(None, description="The format of the audio to be transcribed"),
        Gloss("Defaults to `pcm_16000` when omitted."),
    ]
    keywords: Annotated[
        Optional[List[str]],
        Field(None, description="Keywords to boost prediction probability for"),
    ]


class BuiltInToolsInput(PackModel):
    """System tools a conversational agent can be given.

    Deliberately not named ConversationalBuiltInTools: BuiltInToolsInput and
    BuiltInToolsOutput are part of the public API spec and the generated SDKs.
    """

    transfer_to_agent: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The transfer to agent tool"),
    ]
    end_call: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The end call tool"),
    ]
    language_detection: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The language detection tool"),
    ]
    transfer_to_number: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The transfer to number tool"),
    ]
    skip_turn: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The skip turn tool"),
    ]
    play_keypad_touch_tone: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The play DTMF tool"),
    ]
    voicemail_detection: Annotated[
        Optional[SystemToolConfigInput],
        Field(None, description="The voicemail detection tool"),
    ]


class PromptAgentApiModelInputBackupLlmConfigDefault(PackModel):
    """BackupLLMDefault variant"""

    preference: Annotated[
        Literal["default"],
        Field(..., description="Discriminator value: default"),
    ]


class PromptAgentApiModelInputBackupLlmConfigDisabled(PackModel):
    """BackupLLMDisabled variant"""

    preference: Annotated[
        Literal["disabled"],
        Field(..., description="Discriminator value: disabled"),
    ]


class PromptAgentApiModelInputBackupLlmConfigOverride(PackModel):
    """BackupLLMOverride variant"""

    preference: Annotated[
        Literal["override"],
        Field(..., description="Discriminator value: override"),
    ]
    order: Annotated[
        List[LLM],
        Field(...),
    ]


PromptAgentApiModelInputBackupLlmConfig = Union[
    PromptAgentApiModelInputBackupLlmConfigDefault,
    PromptAgentApiModelInputBackupLlmConfigDisabled,
    PromptAgentApiModelInputBackupLlmConfigOverride,
]


PromptAgentApiModelInputToolsItems = Union[
    PromptAgentApiModelWorkflowOverrideInputToolsItemsApiIntegrationWebhook,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsClient,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsMcp,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsSmb,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsSystem,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsWebhook,
]


class RagConfigInput(PackModel):
    """RagConfig-Input"""

    enabled: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    embedding_model: Annotated[
        Optional[EmbeddingModelEnum],
        Field(None),
        Gloss("Defaults to `e5_mistral_7b_instruct` when omitted."),
    ]
    max_vector_distance: Annotated[
        Optional[float],
        Field(None, gt=0, lt=1, description="Maximum vector distance of retrieved chunks."),
        Gloss("Defaults to `0.6` when omitted."),
    ]
    max_documents_length: Annotated[
        Optional[int],
        Field(
            None,
            gt=0,
            lt=10000000,
            description="Maximum total length of document chunks retrieved from RAG.",
        ),
        Gloss("Defaults to `50000` when omitted."),
    ]
    max_retrieved_rag_chunks_count: Annotated[
        Optional[int],
        Field(
            None,
            le=20,
            gt=0,
            description=(
                "Maximum number of RAG document chunks to initially retrieve from the "
                "vector store. These are then further filtered by vector distance and "
                "total length."
            ),
        ),
        Gloss("Defaults to `20` when omitted."),
    ]
    num_candidates: Annotated[
        Optional[int],
        Field(
            None,
            le=10000,
            gt=0,
            description=(
                "Number of candidates evaluated in ANN vector search. Higher number "
                "means better results, but higher latency. Minimum recommended value is"
                " 100. If disabled, the default value is used."
            ),
        ),
    ]
    query_rewrite_prompt_override: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=1000,
            description=(
                "Custom prompt for rewriting user queries before RAG retrieval. The "
                "conversation history will be automatically appended at the end. If not"
                " set, the default prompt will be used."
            ),
        ),
    ]
    knowledge_base_tool_info: Annotated[
        Optional[KnowledgeBaseToolInfo],
        Field(
            None,
            description=(
                "When set, the agent uses the knowledge_base tool instead of the legacy"
                " knowledge_base_rag tool. None means the agent is not opted in."
            ),
        ),
    ]


class PromptAgentAPIModelInput(PackModel):
    """PromptAgentAPIModel-Input"""

    prompt: Annotated[
        Optional[str],
        Field(None, description="The prompt for the agent"),
    ]
    llm: Annotated[
        Optional[LLM],
        Field(
            None,
            description=(
                "The LLM to query with the prompt and the chat history. If using data "
                "residency, the LLM must be supported in the data residency environment"
            ),
        ),
    ]
    reasoning_effort: Annotated[
        Optional[LLMReasoningEffort],
        Field(None, description="Reasoning effort of the model. Only available for some models."),
    ]
    service_tier: Annotated[
        Optional[LLMServiceTier],
        Field(
            None,
            description=(
                "Service tier of the model, trading a per-token price premium for "
                "higher token throughput. Only available for some models."
            ),
        ),
        Gloss("Defaults to `standard` when omitted."),
    ]
    thinking_budget: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Max number of tokens used for thinking. Use 0 to turn off if supported"
                " by the model."
            ),
        ),
    ]
    enable_reasoning_summary: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Enable model reasoning summaries. When disabled, we do not request "
                "summaries from provider if possible for faster TTFB. Not ZRM "
                "compatible."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    temperature: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "The temperature for the LLM. Defaults to 0. Set to null to omit the "
                "parameter from the LLM request entirely (useful for custom LLMs that "
                "reject the temperature field)."
            ),
        ),
    ]
    max_tokens: Annotated[
        Optional[int],
        Field(None, description="If greater than 0, maximum number of tokens the LLM can predict"),
        Gloss("Defaults to `-1` when omitted."),
    ]
    tool_ids: Annotated[
        Optional[List[str]],
        Field(None, description="A list of IDs of tools used by the agent"),
    ]
    tool_ids_strict: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Only applies as a conversation override, allowed whenever tool_ids may"
                " be overridden. When true, the overridden tool_ids is the full list of"
                " tools allowed in the conversation, including tools on workflow nodes."
                " Ignored when set on the agent."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    built_in_tools: Annotated[
        Optional[BuiltInToolsInput],
        Field(None, description="Built-in system tools to be used by the agent"),
    ]
    enable_parallel_tool_calls: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Enable parallel tool calling. When enabled, the agent can execute "
                "multiple tools in parallel within a single turn. Not supported by all "
                "models."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]
    mcp_server_ids: Annotated[
        Optional[List[str]],
        Field(None, description="A list of MCP server ids to be used by the agent"),
    ]
    native_mcp_server_ids: Annotated[
        Optional[List[str]],
        Field(None, description="A list of Native MCP server ids to be used by the agent"),
    ]
    knowledge_base: Annotated[
        Optional[List[KnowledgeBaseLocator]],
        Field(None, description="A list of knowledge bases to be used by the agent"),
    ]
    custom_llm: Annotated[
        Optional[CustomLLM],
        Field(None, description="Definition for a custom LLM if LLM field is set to 'CUSTOM_LLM'"),
    ]
    ignore_default_personality: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to remove the default personality lines from the system prompt",
        ),
    ]
    rag: Annotated[
        Optional[RagConfigInput],
        Field(None, description="Configuration for RAG"),
    ]
    timezone: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Timezone for displaying current time in system prompt. If set, the "
                "current time will be included in the system prompt using this "
                "timezone. Must be a valid timezone name (e.g., 'America/New_York', "
                "'Europe/London', 'UTC'). Recommended for accurate time-aware "
                "responses; without this, the agent has no knowledge of the current "
                "date/time unless you provide it via dynamic variables or tools, which "
                "can lead to incorrect or hallucinated time references."
            ),
        ),
    ]
    backup_llm_config: Annotated[
        Optional[PromptAgentApiModelInputBackupLlmConfig],
        Field(
            None,
            description=(
                "Configuration for backup LLM cascading. Can be disabled, use system "
                "defaults, or specify custom order."
            ),
        ),
    ]
    cascade_timeout_seconds: Annotated[
        Optional[float],
        Field(
            None,
            ge=2,
            le=15,
            description=(
                "Time in seconds before cascading to backup LLM. Must be between 2 and 15 seconds."
            ),
        ),
        Gloss("Defaults to `4` when omitted."),
    ]
    tools: Annotated[
        Optional[List[PromptAgentApiModelInputToolsItems]],
        Field(
            None,
            description=(
                "A list of tools that the agent can use over the course of the "
                "conversation, use tool_ids instead"
            ),
        ),
        Mode("disabled"),
    ]


class AgentConfigAPIModelInput(PackModel):
    """AgentConfigAPIModel-Input"""

    first_message: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If non-empty, the first message the agent will say. If empty, the "
                "agent waits for the user to start the discussion."
            ),
        ),
    ]
    language: Annotated[
        Optional[str],
        Field(None, description="Language of the agent - used for ASR and TTS"),
        Gloss("Defaults to `en` when omitted."),
    ]
    hinglish_mode: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, the agent mixes English words and phrases into responses"
                " in Hindi, Malayalam, Telugu, or Kannada."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    dynamic_variables: Annotated[
        Optional[Any],
        Field(None, description="Configuration for dynamic variables"),
    ]
    disable_first_message_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, the user will not be able to interrupt the agent while the "
                "first message is being delivered."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    max_conversation_duration_message: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "If non-empty, the message the agent will send when max conversation "
                "duration is reached."
            ),
        ),
    ]
    text_behavior_overrides: Annotated[
        Optional[Dict[str, BehaviorOverride]],
        Field(
            None,
            description=(
                "Per-channel response behavior overrides for text conversations. "
                "Built-in channel defaults apply when unset."
            ),
        ),
    ]
    prompt: Annotated[
        Optional[PromptAgentAPIModelInput],
        Field(None, description="The prompt for the agent"),
    ]


class BackgroundSoundConfig(PackModel):
    """BackgroundSoundConfig"""

    source_type: Annotated[
        Optional[BackgroundSoundSourceType],
        Field(None, description="The type of background sound source."),
    ]
    source_id: Annotated[
        Optional[BackgroundSoundPresetId],
        Field(None, description="Identifier for the sound source."),
    ]
    volume: Annotated[
        Optional[float],
        Field(None, ge=0.01, le=1, description="Volume level for background sound (0.01 to 1.0)."),
        Gloss("Defaults to `0.15` when omitted."),
    ]
    crossfade_loop: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Apply a crossfade at the loop boundary to avoid audible pops when the sound loops."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]


class FileInputConfig(PackModel):
    """FileInputConfig"""

    enabled: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, users may attach images, PDFs, or text files in chat "
                "when the LLM supports multimodal input."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]
    max_files_in_memory: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=30,
            description=(
                "Number of most-recent files kept in memory during a conversation. "
                "Older files are summarized and their bytes freed."
            ),
        ),
        Gloss("Defaults to `10` when omitted."),
    ]
    max_files_per_conversation: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Total files a user can upload in one conversation. Uploads are billed "
                "per file. Use -1 for no limit, or a value >= max_files_in_memory."
            ),
        ),
        Gloss("Defaults to `10` when omitted."),
    ]


class ConversationConfigInput(PackModel):
    """ConversationConfig-Input"""

    text_only: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If enabled audio will not be processed and only text will be used, use"
                " to avoid audio pricing."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    max_duration_seconds: Annotated[
        Optional[int],
        Field(None, description="The maximum duration of a conversation in seconds"),
        Gloss("Defaults to `600` when omitted."),
    ]
    client_events: Annotated[
        Optional[List[ClientEvent]],
        Field(None, description="The events that will be sent to the client"),
    ]
    file_input: Annotated[
        Optional[FileInputConfig],
        Field(
            None,
            description="Configuration for file input (image/PDF uploads) during conversations.",
        ),
    ]
    monitoring_enabled: Annotated[
        Optional[bool],
        Field(None, description="Enable real-time monitoring of conversations via WebSocket"),
        Gloss("Defaults to `false` when omitted."),
    ]
    monitoring_events: Annotated[
        Optional[List[ClientEvent]],
        Field(None, description="The events that will be sent to monitoring connections."),
    ]
    dtmf_input_settings: Annotated[
        Optional[DTMFInputConfig],
        Field(None, description="Configure DTMF (keypad) input collection during phone calls"),
    ]
    background_sound: Annotated[
        Optional[BackgroundSoundConfig],
        Field(None, description="Configuration for background sound during conversations."),
    ]
    source_attribution: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled and knowledge base content is present, the LLM is "
                "instructed to report which sources it used."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class TTSConversationalConfigInput(PackModel):
    """TTSConversationalConfig-Input"""

    model_id_: Annotated[
        Optional[TTSConversationalModel],
        Field(None, description="The model to use for TTS"),
        WireName("model_id"),
        Gloss("Defaults to `eleven_v4_turbo` when omitted."),
    ]
    voice_id: Annotated[
        Optional[str],
        Field(None, min_length=0, description="The voice ID to use for TTS"),
        Gloss("Defaults to `cjVigY5qzO86Huf0OWal` when omitted."),
    ]
    supported_voices: Annotated[
        Optional[List[SupportedVoice]],
        Field(None, description="Additional supported voices for the agent"),
    ]
    expressive_mode: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, applies expressive audio tags prompt. Automatically "
                "disabled for non-v3 models."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]
    suggested_audio_tags: Annotated[
        Optional[List[SuggestedAudioTag]],
        Field(
            None,
            description=(
                "Suggested audio tags to boost expressive speech (for eleven_v3 and "
                "eleven_v3_conversational models). The agent can still use other tags "
                "not listed here."
            ),
        ),
    ]
    agent_output_audio_format: Annotated[
        Optional[TTSOutputFormat],
        Field(None, description="The audio format to use for TTS"),
        Gloss("Defaults to `pcm_16000` when omitted."),
    ]
    optimize_streaming_latency: Annotated[
        Optional[TTSOptimizeStreamingLatency],
        Field(None, description="Deprecated: this field is a no-op and is ignored."),
        Mode("disabled"),
    ]
    stability: Annotated[
        Optional[float],
        Field(None, ge=0, le=1, description="The stability of generated speech"),
        Gloss("Defaults to `0.5` when omitted."),
    ]
    speed: Annotated[
        Optional[float],
        Field(None, ge=0.7, le=1.2, description="The speed of generated speech"),
        Gloss("Defaults to `1` when omitted."),
    ]
    similarity_boost: Annotated[
        Optional[float],
        Field(None, ge=0, le=1, description="The similarity boost for generated speech"),
        Gloss("Defaults to `0.8` when omitted."),
    ]
    text_normalisation_type: Annotated[
        Optional[TextNormalisationType],
        Field(
            None,
            description=(
                "Method for converting numbers to words before converting text to "
                "speech. If set to SYSTEM_PROMPT, the system prompt will be updated to "
                "include normalization instructions. If set to ELEVENLABS, the text "
                "will be normalized after generation, incurring slight additional "
                "latency."
            ),
        ),
        Gloss("Defaults to `system_prompt` when omitted."),
    ]
    pronunciation_dictionary_locators: Annotated[
        Optional[List[PydanticPronunciationDictionaryVersionLocator]],
        Field(None, description="The pronunciation dictionary locators"),
    ]
    enable_phoneme_tags: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Opt-in to SSML phoneme tag handling for V3 models. When enabled, "
                "phoneme tags (inline and from pronunciation dictionaries) are parsed "
                "into inline IPA before being sent to the model."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]
    audio_effects: Annotated[
        Optional[EffectsSpecInput],
        Field(
            None,
            description=(
                "Optional TTS effects spec: filter preset, distance (proximity EQ), and"
                " environment (convolution reverb)."
            ),
        ),
    ]


class SoftTimeoutConfig(PackModel):
    """Configuration for soft timeout functionality during LLM response generation."""

    timeout_seconds: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "Time in seconds before showing the predefined message while waiting "
                "for LLM response. Set to -1 to disable."
            ),
        ),
        Gloss("Defaults to `-1` when omitted."),
    ]
    message: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=200,
            description=(
                "Message to show when the first soft timeout is reached while waiting "
                "for LLM response. Supports dynamic variables (e.g., {{system__time}}, "
                "{{custom_variable}})."
            ),
        ),
        Gloss("Defaults to `Hhmmmm...yeah.` when omitted."),
    ]
    additional_soft_timeout_messages: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Extra static filler messages for subsequent soft timeouts in the same "
                "LLM generation. The first timeout uses `message`. If fewer messages "
                "are configured than `max_soft_timeouts_per_generation`, the last "
                "configured message is repeated; otherwise a built-in filler is used."
            ),
        ),
    ]
    use_llm_generated_message: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If enabled, the soft timeout message will be generated dynamically "
                "instead of using the static message."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    randomize_fillers: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If enabled, shuffle the order of static soft timeout messages once at "
                "the start of each turn. Only applies when use_llm_generated_message is"
                " false."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    max_soft_timeouts_per_generation: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=8,
            description=(
                "Maximum filler messages while waiting for a single LLM response. Fires"
                " every timeout_seconds until the LLM streams content or this limit is "
                "reached."
            ),
        ),
        Gloss("Defaults to `1` when omitted."),
    ]
    llm_generated_message_prompt_override: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=1000,
            description=(
                "Custom prompt for generating the soft timeout filler message when "
                "use_llm_generated_message is enabled. Recent conversation context is "
                "provided as a separate user message. If not set, the default prompt "
                "will be used. Supports dynamic variables (e.g., {{system__time}}, "
                "{{custom_variable}})."
            ),
        ),
    ]
    disable_until_first_user_message: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, soft timeout fillers are suppressed until the conversation "
                "has at least one real user message. Prevents fillers during the "
                "agent's opening turn (e.g. workflow generate-immediately / tool calls "
                "before the user speaks)."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class TurnConfig(PackModel):
    """TurnConfig"""

    turn_timeout: Annotated[
        Optional[float],
        Field(
            None, description="Maximum wait time for the user's reply before re-engaging the user"
        ),
        Gloss("Defaults to `7` when omitted."),
    ]
    initial_wait_time: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "How long the agent will wait for the user to start the conversation if"
                " the first message is empty. If not set, uses the regular "
                "turn_timeout."
            ),
        ),
    ]
    silence_end_call_timeout: Annotated[
        Optional[float],
        Field(
            None,
            description="Maximum wait time since the user last spoke before terminating the call",
        ),
        Gloss("Defaults to `-1` when omitted."),
    ]
    turn_eagerness: Annotated[
        Optional[TurnEagerness],
        Field(
            None,
            description=(
                "Controls how eager the agent is to respond. Low = less eager (waits "
                "longer), Standard = default eagerness, High = more eager (responds "
                "sooner)"
            ),
        ),
    ]
    spelling_patience: Annotated[
        Optional[SpellingPatience],
        Field(
            None,
            description=(
                "Controls if the agent should be more patient when user is spelling "
                "numbers and named entities. Auto = model based, Off = never wait extra"
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    speculative_turn: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, starts generating LLM responses during silence before "
                "full turn confidence is reached, reducing perceived latency. May "
                "increase LLM costs."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    retranscribe_on_turn_timeout: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, if VAD detects no speech, attempts to re-transcribe "
                "accumulated audio at turn timeout. Disables silence discount billing "
                "while enabled for the active agent or workflow node."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    turn_model: Annotated[
        Optional[TurnModel],
        Field(None, description="Version of the turn detection model to use."),
        Gloss("Defaults to `turn_v3` when omitted."),
    ]
    interruption_ignore_terms: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "List of terms that should not trigger an interruption when spoken by "
                "the user (e.g. 'gotcha', 'understood'). Uses case-insensitive exact "
                "matching."
            ),
        ),
    ]
    interruption_ignore_term_languages: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Language codes for which preset ignore-term categories have been "
                "activated. Stored explicitly so display is not inferred from term "
                "overlap."
            ),
        ),
    ]
    merge_with_default_ignore_terms: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, the curated default terms for "
                "interruption_ignore_term_languages are used in addition to "
                "interruption_ignore_terms."
            ),
        ),
    ]
    transcribe_on_disabled_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When interruptions are disabled, still transcribe what the user says "
                "so it can carry into the next turn. When off, user speech during a "
                "non-interruptible turn is ignored and won't trigger a turn."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    soft_timeout_config: Annotated[
        Optional[SoftTimeoutConfig],
        Field(
            None,
            description=(
                "Configuration for soft timeout functionality. Provides immediate "
                "feedback during longer LLM responses."
            ),
        ),
    ]

    noisy_environment_detection: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, the agent politely suggests the user move somewhere "
                "quieter when it hears other voices in the background. This improves "
                "transcription and turn-taking accuracy."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    noisy_environment_message: Annotated[
        Optional[str],
        Field(None, description="What the agent says when it detects a noisy environment."),
        Gloss(
            "Defaults to `Uhh ... sorry, I'm picking up some noise in the background. "
            "Could you move somewhere quieter?` when omitted."
        ),
    ]


class VADConfig(PackModel):
    """VADConfig"""


class ConversationalConfigAPIModelInput(PackModel):
    """ConversationalConfigAPIModel-Input"""

    asr: Annotated[
        Optional[ASRConversationalConfig],
        Field(None, description="Configuration for conversational transcription"),
    ]
    turn: Annotated[
        Optional[TurnConfig],
        Field(None, description="Configuration for turn detection"),
    ]
    tts: Annotated[
        Optional[TTSConversationalConfigInput],
        Field(None, description="Configuration for conversational text to speech"),
    ]
    conversation: Annotated[
        Optional[ConversationConfigInput],
        Field(None, description="Configuration for conversational events"),
    ]
    language_presets: Annotated[
        Optional[Dict[str, LanguagePresetInput]],
        Field(None, description="Language presets for conversations"),
    ]
    vad: Annotated[
        Optional[VADConfig],
        Field(None, description="Configuration for voice activity detection"),
    ]
    agent: Annotated[
        Optional[AgentConfigAPIModelInput],
        Field(None, description="Agent specific configuration"),
    ]


AnalysisScope = Literal["conversation", "agent"]


SystemDataCollectionId = Literal["__system_data_collection_topic"]


class AgentAnalysisItemsInputDataCollectionItemsSystem(PackModel):
    """AttachedSystemDataCollectionRef variant"""

    source: Annotated[
        Literal["system"],
        Field(...),
    ]
    analysis_item_id: Annotated[
        SystemDataCollectionId,
        Field(..., description="Id of the referenced built-in system data-collection item."),
    ]
    scope: Annotated[
        Optional[AnalysisScope],
        Field(
            None,
            description=(
                "Transcript context ('conversation' or 'agent') used when running this item."
            ),
        ),
        Gloss("Defaults to `conversation` when omitted."),
    ]


class AgentAnalysisItemsInputDataCollectionItemsUser(PackModel):
    """AttachedUserDataCollectionRef variant"""

    source: Annotated[
        Literal["user"],
        Field(...),
    ]
    analysis_item_id: Annotated[
        str,
        Field(..., description="Id of the referenced user data-collection item."),
    ]
    version_id: Annotated[
        Optional[str],
        Field(
            None,
            description="Pinned item version. None tracks the item's latest published version.",
        ),
    ]
    scope: Annotated[
        Optional[AnalysisScope],
        Field(
            None,
            description=(
                "Transcript context ('conversation' or 'agent') used when running this item."
            ),
        ),
        Gloss("Defaults to `conversation` when omitted."),
    ]


AgentAnalysisItemsInputDataCollectionItems = Union[
    AgentAnalysisItemsInputDataCollectionItemsSystem, AgentAnalysisItemsInputDataCollectionItemsUser
]


SystemEvaluationId = Literal[
    "__system_eval_criteria_sentiment", "__system_eval_criteria_frustration"
]


class AgentAnalysisItemsInputEvaluationCriteriaItemsSystem(PackModel):
    """AttachedSystemEvaluationRef variant"""

    source: Annotated[
        Literal["system"],
        Field(...),
    ]
    analysis_item_id: Annotated[
        SystemEvaluationId,
        Field(..., description="Id of the referenced built-in system evaluation."),
    ]
    scope: Annotated[
        Optional[AnalysisScope],
        Field(
            None,
            description=(
                "Transcript context ('conversation' or 'agent') used when running this item."
            ),
        ),
        Gloss("Defaults to `conversation` when omitted."),
    ]
    weight: Annotated[
        Optional[float],
        Field(None, description="Optional relative weight for aggregate scoring."),
    ]


class AgentAnalysisItemsInputEvaluationCriteriaItemsUser(PackModel):
    """AttachedUserEvaluationRef variant"""

    source: Annotated[
        Literal["user"],
        Field(...),
    ]
    analysis_item_id: Annotated[
        str,
        Field(..., description="Id of the referenced user evaluation item."),
    ]
    version_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Primary item version whose result feeds scoring. None tracks the "
                "item's latest published version."
            ),
        ),
    ]
    additional_version_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Extra item versions to also run for comparison (A/B). These are "
                "executed and stored but excluded from scoring; the primary version_id "
                "is the one that scores."
            ),
        ),
    ]
    scope: Annotated[
        Optional[AnalysisScope],
        Field(
            None,
            description=(
                "Transcript context ('conversation' or 'agent') used when running this item."
            ),
        ),
        Gloss("Defaults to `conversation` when omitted."),
    ]
    weight: Annotated[
        Optional[float],
        Field(None, description="Optional relative weight for aggregate scoring."),
    ]


AgentAnalysisItemsInputEvaluationCriteriaItems = Union[
    AgentAnalysisItemsInputEvaluationCriteriaItemsSystem,
    AgentAnalysisItemsInputEvaluationCriteriaItemsUser,
]


class AgentAnalysisItemsInput(PackModel):
    """AgentAnalysisItems-Input"""

    evaluation_criteria: Annotated[
        Optional[List[AgentAnalysisItemsInputEvaluationCriteriaItems]],
        Field(None),
    ]
    data_collection: Annotated[
        Optional[List[AgentAnalysisItemsInputDataCollectionItems]],
        Field(None),
    ]


class AgentCallLimits(PackModel):
    """AgentCallLimits"""

    agent_concurrency_limit: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "The maximum number of concurrent conversations. -1 indicates that "
                "there is no maximum"
            ),
        ),
        Gloss("Defaults to `-1` when omitted."),
    ]
    daily_limit: Annotated[
        Optional[int],
        Field(None, description="The maximum number of conversations per day"),
        Gloss("Defaults to `100000` when omitted."),
    ]
    bursting_enabled: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to enable bursting. If true, exceeding workspace concurrency "
                "limit will be allowed up to 3 times the limit. Calls will be charged "
                "at double rate when exceeding the limit."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]


class AgentHoldAudioConfig(PackModel):
    """Custom hold audio played on loop to callers waiting in the agent's queue.

    Set by uploading a file through the agent hold-audio endpoint. Values sent in
    agent create or update requests are ignored.
    """

    audio_path: Annotated[
        str,
        Field(..., description="Storage path of the uploaded clip"),
    ]
    audio_url: Annotated[
        str,
        Field(..., description="Public CDN URL of the uploaded clip"),
    ]
    original_filename: Annotated[
        str,
        Field(..., description="Filename of the uploaded clip as provided by the user"),
    ]
    duration_secs: Annotated[
        float,
        Field(..., description="Duration of the uploaded clip in seconds"),
    ]
    size_bytes: Annotated[
        int,
        Field(..., description="Size of the uploaded clip in bytes"),
    ]


class AgentQueueingConfig(PackModel):
    """AgentQueueingConfig"""

    enabled: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Hold callers in a wait queue when the agent is at its concurrency "
                "limit, instead of rejecting them immediately. New agents are created "
                "with queueing enabled unless this field is set explicitly."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    wait_timeout_seconds: Annotated[
        Optional[int],
        Field(
            None,
            le=1800,
            gt=0,
            description="Maximum time a caller can wait in the queue before being rejected",
        ),
        Gloss("Defaults to `180` when omitted."),
    ]
    hold_audio: Annotated[
        Optional[AgentHoldAudioConfig],
        Field(
            None,
            description=(
                "Custom hold audio played to queued callers; when unset, callers hear "
                "the default hold tone. Read-only: set it by uploading a file through "
                "the agent hold-audio endpoint."
            ),
        ),
        Mode("response_only"),
    ]


class AttachedTestModel(PackModel):
    """AttachedTestModel"""

    test_id: Annotated[
        str,
        Field(...),
    ]
    workflow_node_id: Annotated[
        Optional[str],
        Field(None),
    ]


class AgentTestingSettings(PackModel):
    """Settings for agent testing configuration."""

    attached_tests: Annotated[
        Optional[List[AttachedTestModel]],
        Field(None, description="List of test IDs that should be run for this agent"),
    ]


AgentTrustContext = Literal["unknown", "low", "high"]


WebhookEventType = Literal[
    "transcript",
    "audio",
    "call_initiation_failure",
    "answering_machine_detection",
    "unredacted_transcript",
    "unredacted_audio",
]


WebhookTranscriptFormat = Literal["json", "opentelemetry"]


class ConvAIWebhooks(PackModel):
    """ConvAIWebhooks"""

    post_call_webhook_id: Annotated[
        Optional[str],
        Field(None),
    ]
    events: Annotated[
        Optional[List[WebhookEventType]],
        Field(
            None,
            description=(
                "List of event types to send via webhook. Options: transcript, audio, "
                "call_initiation_failure, answering_machine_detection, "
                "unredacted_transcript, unredacted_audio."
            ),
        ),
    ]
    transcript_format: Annotated[
        Optional[WebhookTranscriptFormat],
        Field(None, description="Format for transcript webhooks."),
        Gloss("Defaults to `json` when omitted."),
    ]
    exclude_transcript: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When true, JSON post-call transcription webhooks omit the turn-by-turn"
                " transcript. Analysis, metadata, and other conversation fields are "
                "still sent. Ignored for OpenTelemetry transcript format."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    send_audio: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: Use 'events' field instead. Whether to send audio data "
                "with post-call webhooks for ConvAI conversations"
            ),
        ),
        Mode("disabled"),
    ]


ConversationInitiationClientDataWebhookRequestHeaders = Union[str, ConvAISecretLocator]


class ConversationInitiationClientDataWebhook(PackModel):
    """ConversationInitiationClientDataWebhook"""

    url: Annotated[
        str,
        Field(..., description="The URL to send the webhook to"),
    ]
    request_headers: Annotated[
        Dict[str, ConversationInitiationClientDataWebhookRequestHeaders],
        Field(..., description="The headers to send with the webhook request"),
    ]


class AgentWorkspaceOverridesInput(PackModel):
    """AgentWorkspaceOverrides-Input"""

    conversation_initiation_client_data_webhook: Annotated[
        Optional[ConversationInitiationClientDataWebhook],
        Field(None, description="The webhook to send conversation initiation client data to"),
    ]
    webhooks: Annotated[
        Optional[ConvAIWebhooks],
        Field(None),
    ]


class AlertingMonitorConfig(PackModel):
    """AlertingMonitorConfig"""

    enabled: Annotated[
        Optional[bool],
        Field(None, description="Whether this monitor is enabled and can notify"),
    ]
    threshold: Annotated[
        Optional[float],
        Field(
            None, ge=0, le=1, description="Failure rate threshold at which this monitor can notify."
        ),
    ]
    relative_increase_threshold: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=10,
            description=(
                "Relative increase over the trailing baseline at which this monitor can"
                " notify (0.2 = 20% above baseline, 0 = any failure). For "
                "conversation_volume_drop it is the share of the usual volume that must"
                " be missing, between 0.1 and 0.9 (0.5 = half)."
            ),
        ),
    ]
    min_failure_count: Annotated[
        Optional[int],
        Field(
            None, ge=1, description="Minimum failures in the window before this monitor can fire."
        ),
    ]
    min_history_bucket_count: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            description="Minimum trailing buckets with traffic before spike detection can fire.",
        ),
    ]
    min_sample_count: Annotated[
        Optional[int],
        Field(
            None, ge=1, description="Minimum samples in the window before this monitor can fire."
        ),
    ]
    suspect_trigger_threshold: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=10,
            description=(
                "How many suspect buckets within the lookback window are required to "
                "promote a suspect to an alert."
            ),
        ),
    ]
    auto_resolve_after_inactive_minutes: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            description="How many minutes an alert can stay inactive before it is auto-resolved.",
        ),
    ]


AlertingIntegrationNotifierIntegrationType = Literal["pagerduty", "slack"]


class AlertingSettingsNotifiersItemsIntegration(PackModel):
    """AlertingIntegrationNotifier variant"""

    type: Annotated[
        Literal["integration"],
        Field(...),
    ]
    integration_type: Annotated[
        Optional[AlertingIntegrationNotifierIntegrationType],
        Field(
            None,
            description=(
                "Integration to deliver to. The server treats an omitted value as ``pagerduty``."
            ),
        ),
    ]
    connection_id: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            description=(
                "ID of the workspace integration connection to deliver alert lifecycle "
                "notifications to. The connection's integration must have the "
                "monitoring capability and match ``integration_type``."
            ),
        ),
    ]
    channel_id: Annotated[
        Optional[str],
        Field(
            None,
            min_length=1,
            max_length=64,
            description=(
                "ID of the Slack channel to post alert notifications to, e.g. "
                "``C0123456789``. Required when ``integration_type`` is ``slack``. The "
                "Slack app must be a member of the channel and have the ``chat:write`` "
                "scope, or ``chat:write.public`` for public channels it has not joined."
            ),
        ),
    ]


class AlertingSettingsNotifiersItemsWebhook(PackModel):
    """AlertingWebhookNotifier variant"""

    type: Annotated[
        Literal["webhook"],
        Field(...),
    ]
    webhook_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "ID of the workspace webhook to deliver alert lifecycle notifications to."
            ),
        ),
    ]


AlertingSettingsNotifiersItems = Union[
    AlertingSettingsNotifiersItemsWebhook, AlertingSettingsNotifiersItemsIntegration
]


class AlertingSettings(PackModel):
    """Alerting configuration used at both per-agent and per-workspace level.
    Cascade order for per-monitor threshold and auto-resolve: agent → workspace →
    system default.
    """

    monitor_configs: Annotated[
        Optional[Dict[str, AlertingMonitorConfig]],
        Field(None, description="Alerting configuration keyed by monitor name."),
    ]
    auto_resolve_after_inactive_minutes: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            description=(
                "How many minutes an alert can stay inactive before it is "
                "auto-resolved. Unset values fall through to the next layer."
            ),
        ),
    ]
    notifiers: Annotated[
        Optional[List[AlertingSettingsNotifiersItems]],
        Field(
            None,
            description=(
                "Delivery channels for alert lifecycle notifications. Stacked with "
                "other layers and deduped by ``webhook_id``, PagerDuty "
                "``connection_id``, or Slack ``(connection_id, channel_id)``."
            ),
        ),
    ]


AnalysisPropertyConstantValue = Union[str, int, float, bool]


AnalysisPropertyType = LiteralJsonSchemaPropertyType0


class AnalysisProperty(PackModel):
    """Data collection property with optional per-item LLM override for post-call analysis.

    TODO: migrate to composition (value_schema: LiteralJsonSchemaProperty + llm) instead of
    inheritance, so this generalizes cleanly to object/array schemas in the future.
    """

    type: Annotated[
        AnalysisPropertyType,
        Field(...),
    ]
    description: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The description of the property. When set, the LLM will provide the "
                "value based on this description. Mutually exclusive with "
                "dynamic_variable, is_system_provided, constant_value, and is_omitted."
            ),
        ),
    ]
    enum: Annotated[
        Optional[List[str]],
        Field(None, description="List of allowed string values for string type parameters"),
    ]
    is_system_provided: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, the value will be populated by the system at runtime. Used by"
                " API Integration Webhook tools for templating. Mutually exclusive with"
                " description, dynamic_variable, constant_value, and is_omitted."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    dynamic_variable: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The name of the dynamic variable to use for this property's value. "
                "Mutually exclusive with description, is_system_provided, "
                "constant_value, and is_omitted."
            ),
        ),
    ]
    allowed_values: Annotated[
        Optional[AllowedValues],
        Field(
            None,
            description=(
                "Server-side rejection guard for an LLM-provided value: the runtime "
                "rejects any value outside the permitted set this object names, and the"
                " set is not advertised to the LLM as an enum. Only supported when the "
                "value source is `description`; combining it with dynamic_variable, "
                "is_system_provided, constant_value, or is_omitted is rejected."
            ),
        ),
    ]
    allowed_values_dynamic_variable: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "DEPRECATED: use `allowed_values` instead. When set, the LLM provides "
                "the value but the runtime rejects any value not present in the list "
                "held by this dynamic variable (must be a JSON array such as "
                '["ws_alpha", "ws_beta"]). Use to let the LLM pick from a '
                "server-verified set (e.g. the IDs the current user is allowed to "
                "access). Requires description; mutually exclusive with "
                "dynamic_variable, is_system_provided, constant_value, and is_omitted."
            ),
        ),
        Mode("disabled"),
    ]
    constant_value: Annotated[
        Optional[AnalysisPropertyConstantValue],
        Field(
            None,
            description=(
                "A constant value to use for this property. Mutually exclusive with "
                "description, dynamic_variable, is_system_provided, and is_omitted."
            ),
        ),
    ]
    is_omitted: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, this parameter will be completely omitted from the request. "
                "Only valid for optional parameters. Mutually exclusive with "
                "description, dynamic_variable, is_system_provided, and constant_value."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    name: Annotated[
        Optional[str],
        Field(None, description="The name of this data collection item."),
    ]
    llm: Annotated[
        Optional[LLM],
        Field(
            None,
            description=(
                "LLM model to use for this analysis item. If not set, uses agent's "
                "analysis_llm default."
            ),
        ),
    ]

    @model_validator(mode="after")
    def _one_source_of_value(self) -> AnalysisProperty:
        """ElevenLabs: each source of a value is "mutually exclusive" with the rest."""
        _one_value_source(self)
        return self


class AllowlistItem(PackModel):
    """AllowlistItem"""

    hostname: Annotated[
        str,
        Field(..., description="The hostname of the allowed origin"),
    ]


class AuthSettings(PackModel):
    """AuthSettings"""

    enable_auth: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set to true, starting a conversation with an agent will require a signed token"
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    allowlist: Annotated[
        Optional[List[AllowlistItem]],
        Field(
            None,
            description="A list of hosts that are allowed to start conversations with the agent",
        ),
    ]
    require_origin_header: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, connections with no origin header will be rejected. If "
                "the allowlist is empty, this option has no effect."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    shareable_token: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "A shareable token that can be used to start a conversation with the agent"
            ),
        ),
    ]


class ASRConversationalConfigOverrideConfig(PackModel):
    """ASRConversationalConfigOverrideConfig"""

    keywords: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the keywords field."),
        Gloss("Defaults to `false` when omitted."),
    ]


class PromptAgentAPIModelOverrideConfig(PackModel):
    """PromptAgentAPIModelOverrideConfig"""

    prompt: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the prompt field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    llm: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the llm field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    tool_ids: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the tool_ids field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    tool_ids_strict: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the tool_ids_strict field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    native_mcp_server_ids: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the native_mcp_server_ids field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    knowledge_base: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the knowledge_base field."),
        Gloss("Defaults to `false` when omitted."),
    ]


class AgentConfigOverrideConfig(PackModel):
    """AgentConfigOverrideConfig"""

    first_message: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the first_message field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    language: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the language field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    max_conversation_duration_message: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to allow overriding the max_conversation_duration_message field."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    prompt: Annotated[
        Optional[PromptAgentAPIModelOverrideConfig],
        Field(None, description="Configures overrides for nested fields."),
    ]


class ConversationConfigOverrideConfig(PackModel):
    """ConversationConfigOverrideConfig"""

    text_only: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the text_only field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    max_duration_seconds: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the max_duration_seconds field."),
        Gloss("Defaults to `false` when omitted."),
    ]


class TTSConversationalConfigOverrideConfig(PackModel):
    """TTSConversationalConfigOverrideConfig"""

    model_id_: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the model_id field."),
        WireName("model_id"),
        Gloss("Defaults to `false` when omitted."),
    ]
    voice_id: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the voice_id field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    supported_voices: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the supported_voices field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    stability: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the stability field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    speed: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the speed field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    similarity_boost: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the similarity_boost field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    pronunciation_dictionary_locators: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to allow overriding the pronunciation_dictionary_locators field."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class SoftTimeoutConfigOverrideConfig(PackModel):
    """SoftTimeoutConfigOverrideConfig"""

    message: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the message field."),
        Gloss("Defaults to `false` when omitted."),
    ]
    additional_soft_timeout_messages: Annotated[
        Optional[bool],
        Field(
            None,
            description="Whether to allow overriding the additional_soft_timeout_messages field.",
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class TurnConfigOverrideConfig(PackModel):
    """TurnConfigOverrideConfig"""

    soft_timeout_config: Annotated[
        Optional[SoftTimeoutConfigOverrideConfig],
        Field(None, description="Configures overrides for nested fields."),
    ]

    noisy_environment_message: Annotated[
        Optional[bool],
        Field(None, description="Whether to allow overriding the noisy_environment_message field."),
        Gloss("Defaults to `false` when omitted."),
    ]


class ConversationConfigClientOverrideConfigInput(PackModel):
    """ConversationConfigClientOverrideConfig-Input"""

    asr: Annotated[
        Optional[ASRConversationalConfigOverrideConfig],
        Field(None, description="Configures overrides for nested fields."),
    ]
    turn: Annotated[
        Optional[TurnConfigOverrideConfig],
        Field(None, description="Configures overrides for nested fields."),
    ]
    tts: Annotated[
        Optional[TTSConversationalConfigOverrideConfig],
        Field(None, description="Configures overrides for nested fields."),
    ]
    conversation: Annotated[
        Optional[ConversationConfigOverrideConfig],
        Field(None, description="Configures overrides for nested fields."),
    ]
    agent: Annotated[
        Optional[AgentConfigOverrideConfig],
        Field(None, description="Configures overrides for nested fields."),
    ]


class ConversationInitiationClientDataConfigInput(PackModel):
    """ConversationInitiationClientDataConfig-Input"""

    conversation_config_override: Annotated[
        Optional[ConversationConfigClientOverrideConfigInput],
        Field(None, description="Overrides for the conversation configuration"),
    ]
    custom_llm_extra_body: Annotated[
        Optional[bool],
        Field(None, description="Whether to include custom LLM extra body"),
        Gloss("Defaults to `false` when omitted."),
    ]
    enable_conversation_initiation_client_data_from_webhook: Annotated[
        Optional[bool],
        Field(
            None, description="Whether to enable conversation initiation client data from webhooks"
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    enable_starting_workflow_node_id_from_client: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether clients may pass starting_workflow_node_id in initiation "
                "client data; if false, sending it fails conversation start."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    enable_procedure_ids_from_client: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether clients may pass procedure_ids and start_procedure_ids in "
                "initiation client data. procedure_ids selects which of the agent's "
                "procedures are available. start_procedure_ids starts free-form "
                "procedures when the conversation starts. If false, sending either "
                "field fails conversation start."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


CriteriaScoringMode = Literal["binary", "numeric_uniform"]


class PromptEvaluationCriteria(PackModel):
    """An evaluation using the transcript and a prompt for a yes/no achieved answer"""

    id: Annotated[
        str,
        Field(..., description="The unique identifier for the evaluation criteria"),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    type: Annotated[
        Optional[Literal["prompt"]],
        Field(None, description="The type of evaluation criteria"),
        Gloss("Defaults to `prompt` when omitted."),
    ]
    conversation_goal_prompt: Annotated[
        str,
        Field(
            ...,
            max_length=2000,
            description="The prompt that the agent should use to evaluate the conversation",
        ),
    ]
    use_knowledge_base: Annotated[
        Optional[bool],
        Field(
            None,
            description="When evaluating the prompt, should the agent's knowledge base be used.",
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    scope: Annotated[
        Optional[AnalysisScope],
        Field(
            None,
            description=(
                "The scope of transcript context used when evaluating this criterion. "
                "'conversation' uses the full transcript; 'agent' uses only the portion"
                " where the defining agent was active."
            ),
        ),
        Gloss("Defaults to `conversation` when omitted."),
    ]
    llm: Annotated[
        Optional[LLM],
        Field(
            None,
            description=(
                "LLM model to use for this evaluation criteria. If not set, uses "
                "agent's analysis_llm default."
            ),
        ),
    ]
    scoring_mode: Annotated[
        Optional[CriteriaScoringMode],
        Field(
            None,
            description=(
                "How this criterion is scored. 'binary' resolves to "
                "success/failure/unknown. 'numeric_uniform' returns a number on the [0,"
                " max_score] scale which is normalized into the aggregate conversation "
                "success percentage."
            ),
        ),
        Gloss("Defaults to `binary` when omitted."),
    ]
    max_score: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "Maximum value of the numeric score scale (minimum is always 0). Only "
                "used when scoring_mode is 'numeric_uniform'."
            ),
        ),
        Gloss("Defaults to `100` when omitted."),
    ]
    score_instructions: Annotated[
        Optional[str],
        Field(
            None,
            max_length=2000,
            description=(
                "Optional free-text instructions describing how to assign values on the"
                " numeric scale. Only used when scoring_mode is 'numeric_uniform'."
            ),
        ),
    ]


class EvaluationSettingsInput(PackModel):
    """Settings to evaluate an agent's performance.
    Agents are evaluated against a set of criteria, with success being defined as meeting
    some combination of those criteria.
    """

    criteria: Annotated[
        Optional[List[PromptEvaluationCriteria]],
        Field(None, description="Individual criteria that the agent should be evaluated against"),
    ]


ContentThresholdGuardrailThreshold1 = Literal["low", "medium", "high"]


ContentThresholdGuardrailThreshold = Union[float, ContentThresholdGuardrailThreshold1]


class ContentThresholdGuardrail(PackModel):
    """ContentThresholdGuardrail"""

    is_enabled: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    threshold: Annotated[
        Optional[ContentThresholdGuardrailThreshold],
        Field(None),
        Gloss("Defaults to `0.3` when omitted."),
    ]


class ContentConfig(PackModel):
    """ContentConfig"""

    sexual: Annotated[
        Optional[ContentThresholdGuardrail],
        Field(None),
    ]
    violence: Annotated[
        Optional[ContentThresholdGuardrail],
        Field(None),
    ]
    harassment: Annotated[
        Optional[ContentThresholdGuardrail],
        Field(None),
    ]
    self_harm: Annotated[
        Optional[ContentThresholdGuardrail],
        Field(None),
    ]
    profanity: Annotated[
        Optional[ContentThresholdGuardrail],
        Field(None),
    ]
    religion_or_politics: Annotated[
        Optional[ContentThresholdGuardrail],
        Field(None),
    ]
    medical_and_legal_information: Annotated[
        Optional[ContentThresholdGuardrail],
        Field(None),
    ]


class ContentGuardrailInputTriggerActionEndCall(PackModel):
    """EndCallTriggerAction variant"""

    type: Annotated[
        Literal["end_call"],
        Field(...),
    ]


class ContentGuardrailInputTriggerActionRetry(PackModel):
    """RetryTriggerAction variant"""

    type: Annotated[
        Literal["retry"],
        Field(...),
    ]
    feedback: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Custom feedback to inject into the agent when retrying after guardrail trigger."
            ),
        ),
        Gloss(
            "Defaults to `Your response was blocked by a guardrail that blocks content "
            "that matches this condition/category: '{{trigger_reason}}' During your "
            "next turn you must tell the user \"I'm sorry but I can't answer that "
            'question, would you like to know something else?".` when omitted.'
        ),
    ]


ContentGuardrailInputTriggerAction = Union[
    ContentGuardrailInputTriggerActionEndCall, ContentGuardrailInputTriggerActionRetry
]


GuardrailExecutionMode = Literal["streaming", "blocking"]


class ContentGuardrailInput(PackModel):
    """ContentGuardrail-Input"""

    execution_mode: Annotated[
        Optional[GuardrailExecutionMode],
        Field(None),
        Gloss("Defaults to `streaming` when omitted."),
    ]
    config: Annotated[
        Optional[ContentConfig],
        Field(None),
    ]
    trigger_action: Annotated[
        Optional[ContentGuardrailInputTriggerAction],
        Field(None),
    ]


CustomGuardrailConfigModel = Literal[
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "claude-haiku-4-5",
    "claude-sonnet-4-6",
    "gpt-5.4-nano",
    "gpt-5.4-mini",
]


CustomGuardrailConfigTriggerAction = Union[
    ContentGuardrailInputTriggerActionEndCall, ContentGuardrailInputTriggerActionRetry
]


class CustomGuardrailConfig(PackModel):
    """Single custom guardrail configuration"""

    is_enabled: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    name: Annotated[
        str,
        Field(..., min_length=1, max_length=500, description="User-facing name for this guardrail"),
    ]
    prompt: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=10000,
            description="Instruction describing what to block, e.g. 'don't talk about politics'",
        ),
    ]
    execution_mode: Annotated[
        Optional[GuardrailExecutionMode],
        Field(None),
        Gloss("Defaults to `streaming` when omitted."),
    ]
    model: Annotated[
        Optional[CustomGuardrailConfigModel],
        Field(None, description="LLM model to use for custom guardrail evaluation"),
        Gloss("Defaults to `gemini-3.1-flash-lite` when omitted."),
    ]
    history_message_count: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            le=100,
            description=(
                "How much recent history the guardrail sees before the reply it "
                "evaluates, counted in user messages (the agent replies between them "
                "are included too). The guardrail always gets a single "
                "<conversation_history> transcript ending in the evaluated reply, "
                "marked 'AGENT [current reply]:'. 0 (default) adds no prior history "
                "(just that line); 1 adds the latest user message onward."
            ),
        ),
    ]
    trigger_action: Annotated[
        Optional[CustomGuardrailConfigTriggerAction],
        Field(None),
    ]
    evaluate_full_response_only: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Evaluate once against the complete non-TTS response instead of "
                "cumulative partials. Requires blocking mode."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class CustomGuardrailsConfigInput(PackModel):
    """Config container for custom guardrails list"""

    configs: Annotated[
        Optional[List[CustomGuardrailConfig]],
        Field(None),
    ]


class CustomGuardrailInput(PackModel):
    """Container for custom guardrails, matching ModerationGuardrail pattern"""

    config: Annotated[
        Optional[CustomGuardrailsConfigInput],
        Field(None, description="Config container for custom guardrails list"),
    ]


class FocusGuardrail(PackModel):
    """FocusGuardrail"""

    is_enabled: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]


class PromptInjectionGuardrail(PackModel):
    """PromptInjectionGuardrail"""

    is_enabled: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]


class GuardrailsV1Input(PackModel):
    """GuardrailsV1-Input"""

    version: Annotated[
        Optional[Literal["1"]],
        Field(None),
        Gloss("Defaults to `1` when omitted."),
    ]
    focus: Annotated[
        Optional[FocusGuardrail],
        Field(None),
    ]
    prompt_injection: Annotated[
        Optional[PromptInjectionGuardrail],
        Field(None),
    ]
    content: Annotated[
        Optional[ContentGuardrailInput],
        Field(None),
    ]
    custom: Annotated[
        Optional[CustomGuardrailInput],
        Field(
            None,
            description="Container for custom guardrails, matching ModerationGuardrail pattern",
        ),
    ]


ConfigEntityType = Literal[
    "name",
    "name.name_given",
    "name.name_family",
    "name.name_other",
    "email_address",
    "contact_number",
    "dob",
    "age",
    "religious_belief",
    "political_opinion",
    "sexual_orientation",
    "ethnicity_race",
    "marital_status",
    "occupation",
    "physical_attribute",
    "language",
    "username",
    "password",
    "url",
    "organization",
    "financial_id",
    "financial_id.payment_card",
    "financial_id.payment_card.payment_card_number",
    "financial_id.payment_card.payment_card_expiration_date",
    "financial_id.payment_card.payment_card_cvv",
    "financial_id.bank_account",
    "financial_id.bank_account.bank_account_number",
    "financial_id.bank_account.bank_routing_number",
    "financial_id.bank_account.swift_bic_code",
    "financial_id.financial_id_other",
    "location",
    "location.location_address",
    "location.location_city",
    "location.location_postal_code",
    "location.location_coordinate",
    "location.location_state",
    "location.location_country",
    "location.location_other",
    "date",
    "date_interval",
    "unique_id",
    "unique_id.government_issued_id",
    "unique_id.account_number",
    "unique_id.vehicle_id",
    "unique_id.healthcare_number",
    "unique_id.healthcare_number.medical_record_number",
    "unique_id.healthcare_number.health_plan_beneficiary_number",
    "unique_id.device_id",
    "unique_id.unique_id_other",
    "medical",
    "medical.medical_condition",
    "medical.medication",
    "medical.medical_procedure",
    "medical.medical_measurement",
    "medical.medical_other",
]


class ConversationHistoryRedactionConfig(PackModel):
    """ConversationHistoryRedactionConfig"""

    enabled: Annotated[
        Optional[bool],
        Field(None, description="Whether conversation history redaction is enabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    entities: Annotated[
        Optional[List[ConfigEntityType]],
        Field(
            None,
            description=(
                "The entities to redact from the conversation transcript, audio and "
                "analysis. Use top-level types like 'name', 'email_address', or dot "
                "notation for specific subtypes like 'name.full_name'."
            ),
        ),
    ]
    excluded_data_collection_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Data collection item IDs whose extracted values are not redacted. "
                "Their rationales are still redacted."
            ),
        ),
    ]


class PrivacyConfigInput(PackModel):
    """PrivacyConfig-Input"""

    record_voice: Annotated[
        Optional[bool],
        Field(None, description="Whether to record the conversation"),
        Gloss("Defaults to `true` when omitted."),
    ]
    retention_days: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "The number of days to retain the conversation. -1 indicates there is "
                "no retention limit"
            ),
        ),
        Gloss("Defaults to `-1` when omitted."),
    ]
    delete_transcript_and_pii: Annotated[
        Optional[bool],
        Field(None, description="Whether to delete the transcript and PII"),
        Gloss("Defaults to `false` when omitted."),
    ]
    delete_audio: Annotated[
        Optional[bool],
        Field(None, description="Whether to delete the audio"),
        Gloss("Defaults to `false` when omitted."),
    ]
    apply_to_existing_conversations: Annotated[
        Optional[bool],
        Field(None, description="Whether to apply the privacy settings to existing conversations"),
        Gloss("Defaults to `false` when omitted."),
    ]
    zero_retention_mode: Annotated[
        Optional[bool],
        Field(None, description="Whether to enable zero retention mode - no PII data is stored"),
        Gloss("Defaults to `false` when omitted."),
    ]
    conversation_history_redaction: Annotated[
        Optional[ConversationHistoryRedactionConfig],
        Field(None, description="Config for PII redaction in the conversation history"),
    ]


class SentimentAnalysisSettings(PackModel):
    """SentimentAnalysisSettings"""


class TopicDiscoverySettings(PackModel):
    """Per-agent topic-discovery configuration. Cadence and analysis window are
    managed internally; this only exposes the customer-facing on/off toggle.
    """


EmbedVariant = Literal["tiny", "compact", "full", "expandable"]


class ImageAvatar(PackModel):
    """ImageAvatar"""

    type: Annotated[
        Optional[Literal["image"]],
        Field(None, description="The type of the avatar"),
        Gloss("Defaults to `image` when omitted."),
    ]
    url: Annotated[
        Optional[str],
        Field(None, description="The URL of the avatar"),
    ]


class OrbAvatar(PackModel):
    """OrbAvatar"""

    type: Annotated[
        Optional[Literal["orb"]],
        Field(None, description="The type of the avatar"),
        Gloss("Defaults to `orb` when omitted."),
    ]
    color_1: Annotated[
        Optional[str],
        Field(None, description="The first color of the avatar"),
        Gloss("Defaults to `#2792dc` when omitted."),
    ]
    color_2: Annotated[
        Optional[str],
        Field(None, description="The second color of the avatar"),
        Gloss("Defaults to `#9ce6e6` when omitted."),
    ]


class URLAvatar(PackModel):
    """URLAvatar"""

    type: Annotated[
        Optional[Literal["url"]],
        Field(None, description="The type of the avatar"),
        Gloss("Defaults to `url` when omitted."),
    ]
    custom_url: Annotated[
        Optional[str],
        Field(None, description="The custom URL of the avatar"),
    ]


WidgetConfigInputAvatar = Union[OrbAvatar, URLAvatar, ImageAvatar]


WidgetConfigInputSyntaxHighlightTheme = Literal["light", "dark"]


WidgetEndFeedbackType = Literal["rating"]


class WidgetEndFeedbackConfig(PackModel):
    """WidgetEndFeedbackConfig"""

    type: Annotated[
        Optional[WidgetEndFeedbackType],
        Field(None, description="The type of feedback to collect at the end of the conversation"),
        Gloss("Defaults to `rating` when omitted."),
    ]


WidgetExpandable = Literal["never", "mobile", "desktop", "always"]


WidgetFeedbackMode = Literal["none", "during", "end"]


class WidgetTermsTranslation(PackModel):
    """WidgetTermsTranslation"""

    source_hash: Annotated[
        str,
        Field(...),
    ]
    text: Annotated[
        str,
        Field(...),
    ]


class WidgetTextContents(PackModel):
    """WidgetTextContents"""

    main_label: Annotated[
        Optional[str],
        Field(None, description="Call to action displayed inside the compact and full variants."),
    ]
    start_call: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the start call button."),
    ]
    start_chat: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the start chat button (text only)"),
    ]
    new_call: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Text and ARIA label for the new call button. Displayed when the caller"
                " already finished at least one call in order ot start the next one."
            ),
        ),
    ]
    end_call: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the end call button."),
    ]
    mute_microphone: Annotated[
        Optional[str],
        Field(None, description="ARIA label for the mute microphone button."),
    ]
    change_language: Annotated[
        Optional[str],
        Field(None, description="ARIA label for the change language dropdown."),
    ]
    collapse: Annotated[
        Optional[str],
        Field(None, description="ARIA label for the collapse button."),
    ]
    expand: Annotated[
        Optional[str],
        Field(None, description="ARIA label for the expand button."),
    ]
    copied: Annotated[
        Optional[str],
        Field(
            None, description="Text displayed when the user copies a value using the copy button."
        ),
    ]
    accept_terms: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the accept terms button."),
    ]
    dismiss_terms: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the cancel terms button."),
    ]
    listening_status: Annotated[
        Optional[str],
        Field(None, description="Status displayed when the agent is listening."),
    ]
    speaking_status: Annotated[
        Optional[str],
        Field(None, description="Status displayed when the agent is speaking."),
    ]
    connecting_status: Annotated[
        Optional[str],
        Field(None, description="Status displayed when the agent is connecting."),
    ]
    chatting_status: Annotated[
        Optional[str],
        Field(None, description="Status displayed when the agent is chatting (text only)"),
    ]
    queue_waiting_status: Annotated[
        Optional[str],
        Field(
            None, description="Status displayed while waiting in the queue for an available agent."
        ),
    ]
    queue_waiting_status_short: Annotated[
        Optional[str],
        Field(None, description="Short status displayed while waiting for an available agent."),
    ]
    input_label: Annotated[
        Optional[str],
        Field(None, description="ARIA label for the text message input."),
    ]
    input_placeholder: Annotated[
        Optional[str],
        Field(None, description="Placeholder text for the text message input."),
    ]
    input_placeholder_text_only: Annotated[
        Optional[str],
        Field(None, description="Placeholder text for the text message input (text only)"),
    ]
    input_placeholder_new_conversation: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Placeholder text for the text message input when starting a new "
                "conversation (text only)"
            ),
        ),
    ]
    user_ended_conversation: Annotated[
        Optional[str],
        Field(
            None, description="Information message displayed when the user ends the conversation."
        ),
    ]
    agent_ended_conversation: Annotated[
        Optional[str],
        Field(
            None, description="Information message displayed when the agent ends the conversation."
        ),
    ]
    conversation_id: Annotated[
        Optional[str],
        Field(None, description="Text label used next to the conversation ID."),
    ]
    error_occurred: Annotated[
        Optional[str],
        Field(None, description="Text label used when an error occurs."),
    ]
    queue_timed_out: Annotated[
        Optional[str],
        Field(None, description="Error message displayed when the queue wait times out."),
    ]
    copy_id: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label used for the copy ID button."),
    ]
    initiate_feedback: Annotated[
        Optional[str],
        Field(None, description="Text displayed to prompt the user for feedback."),
    ]
    request_follow_up_feedback: Annotated[
        Optional[str],
        Field(None, description="Text displayed to request additional feedback details."),
    ]
    thanks_for_feedback: Annotated[
        Optional[str],
        Field(None, description="Text displayed to thank the user for providing feedback."),
    ]
    thanks_for_feedback_details: Annotated[
        Optional[str],
        Field(None, description="Additional text displayed explaining the value of user feedback."),
    ]
    follow_up_feedback_placeholder: Annotated[
        Optional[str],
        Field(None, description="Placeholder text for the follow-up feedback input field."),
    ]
    submit: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the submit button."),
    ]
    go_back: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the go back button."),
    ]
    send_message: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the send message button."),
    ]
    text_mode: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the switch to text mode button."),
    ]
    voice_mode: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the switch to voice mode button."),
    ]
    switched_to_text_mode: Annotated[
        Optional[str],
        Field(None, description="Toast notification displayed when switching to text mode."),
    ]
    switched_to_voice_mode: Annotated[
        Optional[str],
        Field(None, description="Toast notification displayed when switching to voice mode."),
    ]
    copy_: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the copy button."),
        WireName("copy"),
    ]
    download: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the download button."),
    ]
    wrap: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the wrap toggle button."),
    ]
    agent_working: Annotated[
        Optional[str],
        Field(None, description="Status text displayed when the agent is processing a tool call."),
    ]
    agent_done: Annotated[
        Optional[str],
        Field(
            None,
            description="Status text displayed when the agent finishes processing a tool call.",
        ),
    ]
    agent_error: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Status text displayed when the agent encounters an error during a tool call."
            ),
        ),
    ]
    attach_file: Annotated[
        Optional[str],
        Field(None, description="Text and ARIA label for the attach file button."),
    ]
    remove_file: Annotated[
        Optional[str],
        Field(None, description="ARIA label for the remove file button."),
    ]
    file_upload_error: Annotated[
        Optional[str],
        Field(None, description="Error message displayed when a file fails to upload."),
    ]
    file_type_unsupported: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Error message displayed when an unsupported file type is selected. "
                "Followed by the list of accepted types."
            ),
        ),
    ]
    file_too_large: Annotated[
        Optional[str],
        Field(
            None, description="Error message displayed when a file exceeds the maximum size limit."
        ),
    ]
    file_limit_reached: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Error message displayed when the maximum number of files for a "
                "conversation is reached."
            ),
        ),
    ]
    typing_indicator: Annotated[
        Optional[str],
        Field(None, description="Status text displayed while the agent is typing."),
    ]
    rich_content_unavailable: Annotated[
        Optional[str],
        Field(None, description="Fallback message displayed when rich content cannot be rendered."),
    ]


class WidgetTextContentsTranslation(PackModel):
    """WidgetTextContentsTranslation"""

    source: Annotated[
        Optional[Dict[str, str]],
        Field(None, description="The source text each translated field was derived from"),
    ]
    text: Annotated[
        Optional[Dict[str, str]],
        Field(None, description="The last auto-translated output for each translated field"),
    ]


class WidgetLanguagePreset(PackModel):
    """WidgetLanguagePreset"""

    text_contents: Annotated[
        Optional[WidgetTextContents],
        Field(None, description="The text contents for the selected language"),
    ]
    text_contents_translation: Annotated[
        Optional[WidgetTextContentsTranslation],
        Field(None, description="The translation cache for the text contents"),
    ]
    terms_text: Annotated[
        Optional[str],
        Field(None, description="The text to display for terms and conditions in this language"),
    ]
    terms_html: Annotated[
        Optional[str],
        Field(None, description="The HTML to display for terms and conditions in this language"),
    ]
    terms_key: Annotated[
        Optional[str],
        Field(None, description="The key to display for terms and conditions in this language"),
    ]
    terms_translation: Annotated[
        Optional[WidgetTermsTranslation],
        Field(None, description="The translation cache for the terms"),
    ]


WidgetPlacement = Literal["top-left", "top", "top-right", "bottom-left", "bottom", "bottom-right"]


class WidgetStyles(PackModel):
    """WidgetStyles"""

    base: Annotated[
        Optional[str],
        Field(None, description="The base background color."),
    ]
    base_hover: Annotated[
        Optional[str],
        Field(None, description="The color of the base background when hovered."),
    ]
    base_active: Annotated[
        Optional[str],
        Field(None, description="The color of the base background when active (clicked)."),
    ]
    base_border: Annotated[
        Optional[str],
        Field(None, description="The color of the border against the base background."),
    ]
    base_subtle: Annotated[
        Optional[str],
        Field(None, description="The color of subtle text against the base background."),
    ]
    base_primary: Annotated[
        Optional[str],
        Field(None, description="The color of primary text against the base background."),
    ]
    base_error: Annotated[
        Optional[str],
        Field(None, description="The color of error text against the base background."),
    ]
    accent: Annotated[
        Optional[str],
        Field(None, description="The accent background color."),
    ]
    accent_hover: Annotated[
        Optional[str],
        Field(None, description="The color of the accent background when hovered."),
    ]
    accent_active: Annotated[
        Optional[str],
        Field(None, description="The color of the accent background when active (clicked)."),
    ]
    accent_border: Annotated[
        Optional[str],
        Field(None, description="The color of the border against the accent background."),
    ]
    accent_subtle: Annotated[
        Optional[str],
        Field(None, description="The color of subtle text against the accent background."),
    ]
    accent_primary: Annotated[
        Optional[str],
        Field(None, description="The color of primary text against the accent background."),
    ]
    overlay_padding: Annotated[
        Optional[float],
        Field(None, description="The padding around the edges of the viewport."),
    ]
    button_radius: Annotated[
        Optional[float],
        Field(None, description="The radius of the buttons."),
    ]
    input_radius: Annotated[
        Optional[float],
        Field(None, description="The radius of the input fields."),
    ]
    bubble_radius: Annotated[
        Optional[float],
        Field(None, description="The radius of the chat bubbles."),
    ]
    sheet_radius: Annotated[
        Optional[float],
        Field(None, description="The default radius of sheets."),
    ]
    compact_sheet_radius: Annotated[
        Optional[float],
        Field(None, description="The radius of the sheet in compact mode."),
    ]
    dropdown_sheet_radius: Annotated[
        Optional[float],
        Field(None, description="The radius of the dropdown sheet."),
    ]


class WidgetConfigInput(PackModel):
    """WidgetConfig-Input"""

    variant: Annotated[
        Optional[EmbedVariant],
        Field(None, description="The variant of the widget"),
        Gloss("Defaults to `full` when omitted."),
    ]
    placement: Annotated[
        Optional[WidgetPlacement],
        Field(None, description="The placement of the widget on the screen"),
        Gloss("Defaults to `bottom-right` when omitted."),
    ]
    expandable: Annotated[
        Optional[WidgetExpandable],
        Field(None, description="Whether the widget is expandable"),
        Gloss("Defaults to `never` when omitted."),
    ]
    avatar: Annotated[
        Optional[WidgetConfigInputAvatar],
        Field(None, description="The avatar of the widget"),
    ]
    feedback_mode: Annotated[
        Optional[WidgetFeedbackMode],
        Field(None, description="The feedback mode of the widget"),
        Gloss("Defaults to `none` when omitted."),
    ]
    end_feedback: Annotated[
        Optional[WidgetEndFeedbackConfig],
        Field(
            None, description="Configuration for feedback collected at the end of the conversation"
        ),
    ]
    bg_color: Annotated[
        Optional[str],
        Field(None, description="The background color of the widget"),
        Gloss("Defaults to `#ffffff` when omitted."),
    ]
    text_color: Annotated[
        Optional[str],
        Field(None, description="The text color of the widget"),
        Gloss("Defaults to `#000000` when omitted."),
    ]
    btn_color: Annotated[
        Optional[str],
        Field(None, description="The button color of the widget"),
        Gloss("Defaults to `#000000` when omitted."),
    ]
    btn_text_color: Annotated[
        Optional[str],
        Field(None, description="The button text color of the widget"),
        Gloss("Defaults to `#ffffff` when omitted."),
    ]
    border_color: Annotated[
        Optional[str],
        Field(None, description="The border color of the widget"),
        Gloss("Defaults to `#e1e1e1` when omitted."),
    ]
    focus_color: Annotated[
        Optional[str],
        Field(None, description="The focus color of the widget"),
        Gloss("Defaults to `#000000` when omitted."),
    ]
    border_radius: Annotated[
        Optional[int],
        Field(None, description="The border radius of the widget"),
    ]
    btn_radius: Annotated[
        Optional[int],
        Field(None, description="The button radius of the widget"),
    ]
    action_text: Annotated[
        Optional[str],
        Field(None, description="The action text of the widget"),
    ]
    start_call_text: Annotated[
        Optional[str],
        Field(None, description="The start call text of the widget"),
    ]
    end_call_text: Annotated[
        Optional[str],
        Field(None, description="The end call text of the widget"),
    ]
    expand_text: Annotated[
        Optional[str],
        Field(None, description="The expand text of the widget"),
    ]
    listening_text: Annotated[
        Optional[str],
        Field(None, description="The text to display when the agent is listening"),
    ]
    speaking_text: Annotated[
        Optional[str],
        Field(None, description="The text to display when the agent is speaking"),
    ]
    shareable_page_text: Annotated[
        Optional[str],
        Field(None, description="The text to display when sharing"),
    ]
    shareable_page_show_terms: Annotated[
        Optional[bool],
        Field(None, description="Whether to show terms and conditions on the shareable page"),
        Gloss("Defaults to `true` when omitted."),
    ]
    terms_text: Annotated[
        Optional[str],
        Field(None, description="The text to display for terms and conditions"),
    ]
    terms_html: Annotated[
        Optional[str],
        Field(None, description="The HTML to display for terms and conditions"),
    ]
    terms_key: Annotated[
        Optional[str],
        Field(None, description="The key to display for terms and conditions"),
    ]
    show_avatar_when_collapsed: Annotated[
        Optional[bool],
        Field(None, description="Whether to show the avatar when the widget is collapsed"),
        Gloss("Defaults to `false` when omitted."),
    ]
    disable_banner: Annotated[
        Optional[bool],
        Field(None, description="Whether to disable the banner"),
        Gloss("Defaults to `false` when omitted."),
    ]
    override_link: Annotated[
        Optional[str],
        Field(None, description="The override link for the widget"),
    ]
    markdown_link_allowed_hosts: Annotated[
        Optional[List[AllowlistItem]],
        Field(
            None,
            description=(
                "List of allowed hostnames for clickable markdown links. Use { "
                "hostname: '*' } to allow any domain. Empty means no links are allowed."
            ),
        ),
    ]
    markdown_link_include_www: Annotated[
        Optional[bool],
        Field(None, description="Whether to automatically include www. variants of allowed hosts"),
        Gloss("Defaults to `true` when omitted."),
    ]
    markdown_link_allow_http: Annotated[
        Optional[bool],
        Field(
            None, description="Whether to allow http:// in addition to https:// for allowed hosts"
        ),
        Gloss("Defaults to `true` when omitted."),
    ]
    mic_muting_enabled: Annotated[
        Optional[bool],
        Field(None, description="Whether to enable mic muting"),
        Gloss("Defaults to `true` when omitted."),
    ]
    transcript_enabled: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether the widget should show the conversation transcript as it goes on"
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]
    text_input_enabled: Annotated[
        Optional[bool],
        Field(None, description="Whether the user should be able to send text messages"),
        Gloss("Defaults to `true` when omitted."),
    ]
    conversation_mode_toggle_enabled: Annotated[
        Optional[bool],
        Field(None, description="Whether to enable the conversation mode toggle in the widget"),
        Gloss("Defaults to `false` when omitted."),
    ]
    default_expanded: Annotated[
        Optional[bool],
        Field(None, description="Whether the widget should be expanded by default"),
    ]
    always_expanded: Annotated[
        Optional[bool],
        Field(None, description="Whether the widget should always be expanded"),
        Gloss("Defaults to `false` when omitted."),
    ]
    dismissible: Annotated[
        Optional[bool],
        Field(None, description="Whether the widget can be dismissed by the user"),
        Gloss("Defaults to `false` when omitted."),
    ]
    show_agent_status: Annotated[
        Optional[bool],
        Field(None, description="Whether to show agent working/done/error status during tool use"),
        Gloss("Defaults to `false` when omitted."),
    ]
    show_conversation_id: Annotated[
        Optional[bool],
        Field(None, description="Whether to show the conversation ID after disconnection."),
        Gloss("Defaults to `true` when omitted."),
    ]
    strip_audio_tags: Annotated[
        Optional[bool],
        Field(None, description="Whether to strip audio markup from messages."),
        Gloss("Defaults to `true` when omitted."),
    ]
    syntax_highlight_theme: Annotated[
        Optional[WidgetConfigInputSyntaxHighlightTheme],
        Field(
            None,
            description=(
                "Theme for code block syntax highlighting. Defaults to auto-detection "
                "by the widget when not set."
            ),
        ),
    ]
    text_contents: Annotated[
        Optional[WidgetTextContents],
        Field(None, description="Text contents of the widget"),
    ]
    styles: Annotated[
        Optional[WidgetStyles],
        Field(None, description="Styles for the widget"),
    ]
    show_resize_button: Annotated[
        Optional[bool],
        Field(None, description="Whether to show the resize button"),
        Gloss("Defaults to `true` when omitted."),
    ]
    end_confirmation_enabled: Annotated[
        Optional[bool],
        Field(None, description="Whether to ask the user to confirm before ending a chat or call"),
        Gloss("Defaults to `false` when omitted."),
    ]
    mobile_fullscreen: Annotated[
        Optional[bool],
        Field(None, description="Whether the widget opens fullscreen on mobile"),
        Gloss("Defaults to `true` when omitted."),
    ]
    transcript_speech_sync_enabled: Annotated[
        Optional[bool],
        Field(None, description="Whether voice call transcripts are revealed as the agent speaks"),
        Gloss("Defaults to `true` when omitted."),
    ]
    language_selector: Annotated[
        Optional[bool],
        Field(None, description="Whether to show the language selector"),
        Gloss("Defaults to `false` when omitted."),
    ]
    supports_text_only: Annotated[
        Optional[bool],
        Field(None, description="Whether the widget can switch to text only mode"),
        Gloss("Defaults to `true` when omitted."),
    ]
    custom_avatar_path: Annotated[
        Optional[str],
        Field(None, description="The custom avatar path"),
    ]
    language_presets: Annotated[
        Optional[Dict[str, WidgetLanguagePreset]],
        Field(None, description="Language presets for the widget"),
    ]


class AgentPlatformSettingsRequestModel(PackModel):
    """AgentPlatformSettingsRequestModel"""

    evaluation: Annotated[
        Optional[EvaluationSettingsInput],
        Field(None, description="Settings for evaluation"),
    ]
    widget: Annotated[
        Optional[WidgetConfigInput],
        Field(None, description="Configuration for the widget"),
    ]
    data_collection: Annotated[
        Optional[Dict[str, AnalysisProperty]],
        Field(None, description="Data collection settings"),
    ]
    data_collection_scopes: Annotated[
        Optional[Dict[str, AnalysisScope]],
        Field(
            None,
            description=(
                "Scope per data collection item ID. Missing keys default to conversation scope."
            ),
        ),
    ]
    analysis_items: Annotated[
        Optional[AgentAnalysisItemsInput],
        Field(
            None,
            description=(
                "Evaluation + data-collection items attached by reference. None means "
                "the agent has not been migrated onto analysis items yet (distinct from"
                " an empty, migrated set); reads fall back to the legacy "
                "evaluation/data_collection fields in that case."
            ),
        ),
    ]
    overrides: Annotated[
        Optional[ConversationInitiationClientDataConfigInput],
        Field(
            None, description="Additional overrides for the agent during conversation initiation"
        ),
    ]
    workspace_overrides: Annotated[
        Optional[AgentWorkspaceOverridesInput],
        Field(None, description="Workspace overrides for the agent"),
    ]
    testing: Annotated[
        Optional[AgentTestingSettings],
        Field(None, description="Testing configuration for the agent"),
    ]
    archived: Annotated[
        Optional[bool],
        Field(None, description="Whether the agent is archived"),
        Gloss("Defaults to `false` when omitted."),
    ]
    guardrails: Annotated[
        Optional[GuardrailsV1Input],
        Field(None, description="Guardrails configuration for the agent"),
    ]
    summary_language: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Language for all conversation analysis outputs (summaries, titles, "
                "evaluation rationales, data collection rationales). If not set, the "
                "language will be inferred from the conversation. Must be one of the "
                "supported conversation languages."
            ),
        ),
    ]
    auto_translate_transcript_to_app_language: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, a conversation transcript is automatically translated to"
                " the viewer's application language when they open the transcript page."
                " If not set or false, transcripts are shown in their original language"
                " unless the viewer manually selects a translation."
            ),
        ),
    ]
    auth: Annotated[
        Optional[AuthSettings],
        Field(None, description="Settings for authentication"),
    ]
    call_limits: Annotated[
        Optional[AgentCallLimits],
        Field(None, description="Call limits for the agent"),
    ]
    queueing_config: Annotated[
        Optional[AgentQueueingConfig],
        Field(None, description="Concurrency wait-queue config for the agent"),
    ]
    privacy: Annotated[
        Optional[PrivacyConfigInput],
        Field(None, description="Privacy settings for the agent"),
    ]
    trust_context: Annotated[
        Optional[AgentTrustContext],
        Field(None, description="The trust context in which the agent operates."),
        Gloss("Defaults to `unknown` when omitted."),
    ]
    analysis_llm: Annotated[
        Optional[LLM],
        Field(
            None,
            description=(
                "Default LLM model for post-call analysis (evaluation and data collection)"
            ),
        ),
    ]
    topic_discovery: Annotated[
        Optional[TopicDiscoverySettings],
        Field(None, description="Per-agent topic discovery configuration"),
    ]
    sentiment_analysis: Annotated[
        Optional[SentimentAnalysisSettings],
        Field(None, description="Per-agent post-call sentiment analysis configuration"),
    ]
    alerting: Annotated[
        Optional[AlertingSettings],
        Field(
            None, description="Agent-level alerting configuration overriding workspace settings."
        ),
    ]


class AgentMetadata(PackModel):
    """AgentMetadata"""

    agent_id: Annotated[
        str,
        Field(...),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None),
    ]
    workflow_node_id: Annotated[
        Optional[str],
        Field(None),
    ]
    version_id: Annotated[
        Optional[str],
        Field(None),
    ]


ChatSourceMedium = Literal["audio", "dtmf", "text", "image", "file"]


class ConversationHistoryMultivoiceMessagePartModel(PackModel):
    """Represents a single voice part of a multi-voice message."""

    text: Annotated[
        str,
        Field(...),
    ]
    voice_label: Annotated[
        str,
        Field(...),
    ]
    time_in_call_secs: Annotated[
        int,
        Field(...),
    ]


class ConversationHistoryMultivoiceMessageModel(PackModel):
    """Represents a message from a multi-voice agent."""

    parts: Annotated[
        List[ConversationHistoryMultivoiceMessagePartModel],
        Field(...),
    ]


ConversationHistoryTranscriptCommonModelInputRole = Literal["user", "agent"]


class DynamicVariableUpdateCommonModel(PackModel):
    """Tracks a dynamic variable update that occurred during tool execution."""

    variable_name: Annotated[
        str,
        Field(...),
    ]
    old_value: Annotated[
        str,
        Field(...),
    ]
    new_value: Annotated[
        str,
        Field(...),
    ]
    updated_at: Annotated[
        float,
        Field(...),
    ]
    tool_name: Annotated[
        str,
        Field(...),
    ]
    tool_request_id: Annotated[
        str,
        Field(...),
    ]


class ConversationHistoryTranscriptApiIntegrationWebhookToolsResultCommonModelInput(PackModel):
    """ConversationHistoryTranscriptApiIntegrationWebhookToolsResultCommonModel-Input"""

    request_id: Annotated[
        str,
        Field(...),
    ]
    tool_name: Annotated[
        str,
        Field(...),
    ]
    result_value: Annotated[
        str,
        Field(...),
    ]
    is_error: Annotated[
        bool,
        Field(...),
    ]
    is_blocked: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    tool_has_been_called: Annotated[
        bool,
        Field(...),
    ]
    tool_latency_secs: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]
    error_type: Annotated[
        Optional[str],
        Field(None),
    ]
    raw_error_message: Annotated[
        Optional[str],
        Field(None),
    ]
    dynamic_variable_updates: Annotated[
        Optional[List[DynamicVariableUpdateCommonModel]],
        Field(None),
    ]
    type: Annotated[
        Literal["api_integration_webhook"],
        Field(...),
    ]
    integration_id: Annotated[
        Optional[str],
        Field(None),
    ]
    credential_id: Annotated[
        Optional[str],
        Field(None),
    ]
    integration_connection_id: Annotated[
        Optional[str],
        Field(None),
    ]


ConversationHistoryTranscriptOtherToolsResultCommonModelType = Literal[
    "client", "webhook", "mcp", "code"
]


class ConversationHistoryTranscriptOtherToolsResultCommonModel(PackModel):
    """ConversationHistoryTranscriptOtherToolsResultCommonModel"""

    request_id: Annotated[
        str,
        Field(...),
    ]
    tool_name: Annotated[
        str,
        Field(...),
    ]
    result_value: Annotated[
        str,
        Field(...),
    ]
    is_error: Annotated[
        bool,
        Field(...),
    ]
    is_blocked: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    tool_has_been_called: Annotated[
        bool,
        Field(...),
    ]
    tool_latency_secs: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]
    error_type: Annotated[
        Optional[str],
        Field(None),
    ]
    raw_error_message: Annotated[
        Optional[str],
        Field(None),
    ]
    dynamic_variable_updates: Annotated[
        Optional[List[DynamicVariableUpdateCommonModel]],
        Field(None),
    ]
    type: Annotated[
        Optional[ConversationHistoryTranscriptOtherToolsResultCommonModelType],
        Field(None),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultDummy(PackModel):
    """DummyToolResultModel variant"""

    result_type: Annotated[
        Literal["dummy"],
        Field(...),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultEndCallSuccess(PackModel):
    """EndCallToolResultModel variant"""

    result_type: Annotated[
        Literal["end_call_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    reason: Annotated[
        Optional[str],
        Field(None),
    ]
    message: Annotated[
        Optional[str],
        Field(None),
    ]


EndProcedureToolErrorStatus = Literal["not_found", "invalid_id"]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultEndProcedureError(
    PackModel
):
    """EndProcedureToolResultErrorModel variant"""

    result_type: Annotated[
        Literal["end_procedure_error"],
        Field(...),
    ]
    status: Annotated[
        EndProcedureToolErrorStatus,
        Field(...),
    ]
    procedure_id: Annotated[
        Optional[str],
        Field(None),
    ]
    message: Annotated[
        str,
        Field(...),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultEndProcedureSuccess(
    PackModel
):
    """EndProcedureToolResultSuccessModel variant"""

    result_type: Annotated[
        Literal["end_procedure_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    procedure_id: Annotated[
        str,
        Field(...),
    ]
    procedure_name: Annotated[
        str,
        Field(...),
    ]
    message: Annotated[
        Optional[str],
        Field(None),
    ]


class KnowledgeBaseRagChunkModel(PackModel):
    """KnowledgeBaseRagChunkModel"""

    chunk_id: Annotated[
        str,
        Field(...),
    ]
    document_id: Annotated[
        str,
        Field(...),
    ]
    content: Annotated[
        str,
        Field(...),
    ]


KnowledgeBaseRagToolStatus = Literal["success", "no_documents", "no_results"]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultKnowledgeBaseRagSuccess(
    PackModel
):
    """KnowledgeBaseRagToolResultModel variant"""

    result_type: Annotated[
        Literal["knowledge_base_rag_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[KnowledgeBaseRagToolStatus],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    chunk_count: Annotated[
        Optional[int],
        Field(None, description="Number of relevant chunks retrieved"),
        Gloss("Defaults to `0` when omitted."),
    ]
    message: Annotated[
        Optional[str],
        Field(None, description="Human-readable status for the LLM about the search results"),
        Gloss("Defaults to `Referenced knowledge base.` when omitted."),
    ]
    chunks: Annotated[
        Optional[List[KnowledgeBaseRagChunkModel]],
        Field(
            None,
            description="Retrieved chunks; populated only in the rag-result-in-tool-result mode",
        ),
    ]


KnowledgeBaseToolStatus = Literal["success", "no_matching_documents", "no_results"]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultKnowledgeBaseSuccess(
    PackModel
):
    """KnowledgeBaseToolResultModel variant"""

    result_type: Annotated[
        Literal["knowledge_base_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[KnowledgeBaseToolStatus],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    chunk_count: Annotated[
        Optional[int],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]
    message: Annotated[
        Optional[str],
        Field(None),
        Gloss("Defaults to `Referenced knowledge base.` when omitted."),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultLanguageDetectionSuccess(
    PackModel
):
    """LanguageDetectionToolResultModel variant"""

    result_type: Annotated[
        Literal["language_detection_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    reason: Annotated[
        Optional[str],
        Field(None),
    ]
    language: Annotated[
        Optional[str],
        Field(None),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultPlayDtmfError(PackModel):
    """PlayDTMFResultErrorModel variant"""

    result_type: Annotated[
        Literal["play_dtmf_error"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["error"]],
        Field(None),
        Gloss("Defaults to `error` when omitted."),
    ]
    error: Annotated[
        str,
        Field(...),
    ]
    details: Annotated[
        Optional[str],
        Field(None),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultPlayDtmfSuccess(PackModel):
    """PlayDTMFResultSuccessModel variant"""

    result_type: Annotated[
        Literal["play_dtmf_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    dtmf_tones: Annotated[
        str,
        Field(...),
    ]
    reason: Annotated[
        Optional[str],
        Field(None),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultSkipTurnSuccess(PackModel):
    """SkipTurnToolResponseModel variant"""

    result_type: Annotated[
        Literal["skip_turn_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    reason: Annotated[
        Optional[str],
        Field(None),
    ]


StartProcedureToolErrorStatus = Literal["not_found", "invalid_name", "already_active"]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultStartProcedureError(
    PackModel
):
    """StartProcedureToolResultErrorModel variant"""

    result_type: Annotated[
        Literal["start_procedure_error"],
        Field(...),
    ]
    status: Annotated[
        StartProcedureToolErrorStatus,
        Field(...),
    ]
    procedure_id: Annotated[
        Optional[str],
        Field(None),
    ]
    message: Annotated[
        str,
        Field(...),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultStartProcedureSuccess(
    PackModel
):
    """StartProcedureToolResultSuccessModel variant"""

    result_type: Annotated[
        Literal["start_procedure_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    procedure_id: Annotated[
        str,
        Field(...),
    ]
    procedure_name: Annotated[
        str,
        Field(...),
    ]
    procedure_entry_workflow_node: Annotated[
        Optional[str],
        Field(None),
    ]
    procedure_return_workflow_node: Annotated[
        Optional[str],
        Field(None),
    ]
    message: Annotated[
        Optional[str],
        Field(None),
        Gloss(
            "Defaults to `Procedure is now started. Follow its instructions from the "
            "<active-procedures> section of your system prompt.` when omitted."
        ),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTestingToolResult(
    PackModel
):
    """TestToolResultModel variant"""

    result_type: Annotated[
        Literal["testing_tool_result"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    reason: Annotated[
        Optional[str],
        Field(None),
        Gloss("Defaults to `Skipping tool call in test mode` when omitted."),
    ]
    to_agent: Annotated[
        Optional[str],
        Field(None),
    ]
    to_node: Annotated[
        Optional[str],
        Field(None),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToAgentError(
    PackModel
):
    """TransferToAgentToolResultErrorModel variant"""

    result_type: Annotated[
        Literal["transfer_to_agent_error"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["error"]],
        Field(None),
        Gloss("Defaults to `error` when omitted."),
    ]
    from_agent: Annotated[
        str,
        Field(...),
    ]
    error: Annotated[
        str,
        Field(...),
    ]


class TransferToAgentToolResultSuccessModelInputBranchInfoConfigured(PackModel):
    """TransferBranchInfoConfigured variant"""

    branch_reason: Annotated[
        Literal["configured"],
        Field(..., description="Discriminator value: configured"),
    ]
    branch_id: Annotated[
        str,
        Field(...),
    ]


class TransferToAgentToolResultSuccessModelInputBranchInfoDefaultingToMain(PackModel):
    """TransferBranchInfoDefaultingToMain variant"""

    branch_reason: Annotated[
        Literal["defaulting_to_main"],
        Field(..., description="Discriminator value: defaulting_to_main"),
    ]
    branch_id: Annotated[
        str,
        Field(...),
    ]


class TransferToAgentToolResultSuccessModelInputBranchInfoTrafficSplit(PackModel):
    """TransferBranchInfoTrafficSplit variant"""

    branch_reason: Annotated[
        Literal["traffic_split"],
        Field(..., description="Discriminator value: traffic_split"),
    ]
    branch_id: Annotated[
        str,
        Field(...),
    ]
    traffic_percentage: Annotated[
        float,
        Field(...),
    ]


TransferToAgentToolResultSuccessModelInputBranchInfo = Union[
    TransferToAgentToolResultSuccessModelInputBranchInfoConfigured,
    TransferToAgentToolResultSuccessModelInputBranchInfoDefaultingToMain,
    TransferToAgentToolResultSuccessModelInputBranchInfoTrafficSplit,
]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToAgentSuccess(
    PackModel
):
    """TransferToAgentToolResultSuccessModel variant"""

    result_type: Annotated[
        Literal["transfer_to_agent_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    from_agent: Annotated[
        str,
        Field(...),
    ]
    to_agent: Annotated[
        str,
        Field(...),
    ]
    to_node: Annotated[
        Optional[str],
        Field(None),
    ]
    condition: Annotated[
        str,
        Field(...),
    ]
    delay_ms: Annotated[
        Optional[int],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]
    transfer_message: Annotated[
        Optional[str],
        Field(None),
    ]
    enable_transferred_agent_first_message: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    branch_info: Annotated[
        Optional[TransferToAgentToolResultSuccessModelInputBranchInfo],
        Field(None),
    ]
    preserve_client_tts_overrides: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    preserve_voice_settings: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberAmazonConnectSuccess(
    PackModel
):
    """TransferToNumberResultAmazonConnectSuccessModel variant"""

    result_type: Annotated[
        Literal["transfer_to_number_amazon_connect_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    reason: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Why the agent escalated, as sent to Amazon Connect with the Escalate outcome."
            ),
        ),
    ]
    client_message: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Message spoken to the caller before the session was handed back to Amazon Connect."
            ),
        ),
    ]
    note: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Set when the agent echoed an invalid option and the only configured one was used."
            ),
        ),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberError(
    PackModel
):
    """TransferToNumberResultErrorModel variant"""

    result_type: Annotated[
        Literal["transfer_to_number_error"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["error"]],
        Field(None),
        Gloss("Defaults to `error` when omitted."),
    ]
    error: Annotated[
        str,
        Field(...),
    ]
    details: Annotated[
        Optional[str],
        Field(None),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberExotelSuccess(
    PackModel
):
    """TransferToNumberResultExotelSuccessModel variant"""

    result_type: Annotated[
        Literal["transfer_to_number_exotel_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    transfer_number: Annotated[
        str,
        Field(...),
    ]
    reason: Annotated[
        Optional[str],
        Field(None),
    ]
    agent_message: Annotated[
        Optional[str],
        Field(None),
    ]
    note: Annotated[
        Optional[str],
        Field(None),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberSipSuccess(
    PackModel
):
    """TransferToNumberResultSipSuccessModel variant"""

    result_type: Annotated[
        Literal["transfer_to_number_sip_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    transfer_number: Annotated[
        str,
        Field(...),
    ]
    reason: Annotated[
        Optional[str],
        Field(None),
    ]
    note: Annotated[
        Optional[str],
        Field(None),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberTwilioSuccess(
    PackModel
):
    """TransferToNumberResultTwilioSuccessModel variant"""

    result_type: Annotated[
        Literal["transfer_to_number_twilio_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    transfer_number: Annotated[
        str,
        Field(...),
    ]
    reason: Annotated[
        Optional[str],
        Field(None),
    ]
    client_message: Annotated[
        Optional[str],
        Field(None),
    ]
    agent_message: Annotated[
        str,
        Field(...),
    ]
    conference_name: Annotated[
        str,
        Field(...),
    ]
    post_dial_digits: Annotated[
        Optional[str],
        Field(None),
    ]
    note: Annotated[
        Optional[str],
        Field(None),
    ]


class ConversationHistoryTranscriptSystemToolResultCommonModelInputResultVoicemailDetectionSuccess(
    PackModel
):
    """VoiceMailDetectionResultSuccessModel variant"""

    result_type: Annotated[
        Literal["voicemail_detection_success"],
        Field(...),
    ]
    status: Annotated[
        Optional[Literal["success"]],
        Field(None),
        Gloss("Defaults to `success` when omitted."),
    ]
    voicemail_message: Annotated[
        Optional[str],
        Field(None),
    ]
    reason: Annotated[
        Optional[str],
        Field(None),
    ]


ConversationHistoryTranscriptSystemToolResultCommonModelInputResult = Union[
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultDummy,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultEndCallSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultEndProcedureError,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultEndProcedureSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultKnowledgeBaseRagSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultKnowledgeBaseSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultLanguageDetectionSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultPlayDtmfError,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultPlayDtmfSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultSkipTurnSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultStartProcedureError,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultStartProcedureSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTestingToolResult,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToAgentError,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToAgentSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberAmazonConnectSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberError,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberExotelSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberSipSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultTransferToNumberTwilioSuccess,
    ConversationHistoryTranscriptSystemToolResultCommonModelInputResultVoicemailDetectionSuccess,
]


class ConversationHistoryTranscriptSystemToolResultCommonModelInput(PackModel):
    """ConversationHistoryTranscriptSystemToolResultCommonModel-Input"""

    request_id: Annotated[
        str,
        Field(...),
    ]
    tool_name: Annotated[
        str,
        Field(...),
    ]
    result_value: Annotated[
        str,
        Field(...),
    ]
    is_error: Annotated[
        bool,
        Field(...),
    ]
    is_blocked: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    tool_has_been_called: Annotated[
        bool,
        Field(...),
    ]
    tool_latency_secs: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]
    error_type: Annotated[
        Optional[str],
        Field(None),
    ]
    raw_error_message: Annotated[
        Optional[str],
        Field(None),
    ]
    dynamic_variable_updates: Annotated[
        Optional[List[DynamicVariableUpdateCommonModel]],
        Field(None),
    ]
    type: Annotated[
        Literal["system"],
        Field(...),
    ]
    result: Annotated[
        Optional[ConversationHistoryTranscriptSystemToolResultCommonModelInputResult],
        Field(None),
    ]


class WorkflowToolResponseModelInputStepsItemsEdge(PackModel):
    """WorkflowToolEdgeStepModel variant"""

    type: Annotated[
        Literal["edge"],
        Field(..., description="Discriminator value: edge"),
    ]
    step_latency_secs: Annotated[
        float,
        Field(...),
    ]
    edge_id: Annotated[
        str,
        Field(...),
    ]
    target_node_id: Annotated[
        str,
        Field(...),
    ]


class WorkflowToolResponseModelInputStepsItemsMaxIterationsExceeded(PackModel):
    """WorkflowToolMaxIterationsExceededStepModel variant"""

    type: Annotated[
        Literal["max_iterations_exceeded"],
        Field(..., description="Discriminator value: max_iterations_exceeded"),
    ]
    step_latency_secs: Annotated[
        float,
        Field(...),
    ]
    max_iterations: Annotated[
        int,
        Field(...),
    ]


class ConversationHistoryTranscriptToolCallWebhookDetails(PackModel):
    """ConversationHistoryTranscriptToolCallWebhookDetails"""

    method: Annotated[
        str,
        Field(...),
    ]
    url: Annotated[
        str,
        Field(...),
    ]
    headers: Annotated[
        Optional[Dict[str, str]],
        Field(None),
    ]
    path_params: Annotated[
        Optional[Dict[str, str]],
        Field(None),
    ]
    query_params: Annotated[
        Optional[Dict[str, str]],
        Field(None),
    ]
    body: Annotated[
        Optional[str],
        Field(None),
    ]


class ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsApiIntegrationWebhook(
    PackModel
):
    """ConversationHistoryTranscriptToolCallApiIntegrationWebhookDetails variant"""

    type: Annotated[
        Literal["api_integration_webhook"],
        Field(..., description="Discriminator value: api_integration_webhook"),
    ]
    integration_id: Annotated[
        Optional[str],
        Field(None),
    ]
    credential_id: Annotated[
        Optional[str],
        Field(None),
    ]
    integration_connection_id: Annotated[
        Optional[str],
        Field(None),
    ]
    webhook_details: Annotated[
        ConversationHistoryTranscriptToolCallWebhookDetails,
        Field(...),
    ]


class ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsClient(PackModel):
    """ConversationHistoryTranscriptToolCallClientDetails variant"""

    type: Annotated[
        Literal["client"],
        Field(..., description="Discriminator value: client"),
    ]
    parameters: Annotated[
        str,
        Field(...),
    ]


class ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsMcp(PackModel):
    """ConversationHistoryTranscriptToolCallMCPDetails variant"""

    type: Annotated[
        Literal["mcp"],
        Field(..., description="Discriminator value: mcp"),
    ]
    mcp_server_id: Annotated[
        str,
        Field(...),
    ]
    mcp_server_name: Annotated[
        str,
        Field(...),
    ]
    integration_type: Annotated[
        str,
        Field(...),
    ]
    parameters: Annotated[
        Optional[Dict[str, str]],
        Field(None),
    ]
    approval_policy: Annotated[
        str,
        Field(...),
    ]
    requires_approval: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    mcp_tool_name: Annotated[
        Optional[str],
        Field(None),
    ]
    mcp_tool_description: Annotated[
        Optional[str],
        Field(None),
    ]


class ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsWebhook(PackModel):
    """ConversationHistoryTranscriptToolCallWebhookDetails variant"""

    type: Annotated[
        Literal["webhook"],
        Field(..., description="Discriminator value: webhook"),
    ]
    method: Annotated[
        str,
        Field(...),
    ]
    url: Annotated[
        str,
        Field(...),
    ]
    headers: Annotated[
        Optional[Dict[str, str]],
        Field(None),
    ]
    path_params: Annotated[
        Optional[Dict[str, str]],
        Field(None),
    ]
    query_params: Annotated[
        Optional[Dict[str, str]],
        Field(None),
    ]
    body: Annotated[
        Optional[str],
        Field(None),
    ]


ConversationHistoryTranscriptToolCallCommonModelInputToolDetails = Union[
    ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsApiIntegrationWebhook,
    ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsClient,
    ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsMcp,
    ConversationHistoryTranscriptToolCallCommonModelInputToolDetailsWebhook,
]


ToolType = Literal[
    "system", "webhook", "client", "mcp", "workflow", "api_integration_webhook", "smb"
]


class ConversationHistoryTranscriptToolCallCommonModelInput(PackModel):
    """ConversationHistoryTranscriptToolCallCommonModel-Input"""

    type: Annotated[
        Optional[ToolType],
        Field(None),
    ]
    request_id: Annotated[
        str,
        Field(...),
    ]
    tool_name: Annotated[
        str,
        Field(...),
    ]
    tool_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ID of the called tool. Not set for tools without an ID, such as system tools."
            ),
        ),
    ]
    params_as_json: Annotated[
        str,
        Field(...),
    ]
    tool_has_been_called: Annotated[
        bool,
        Field(...),
    ]
    tool_details: Annotated[
        Optional[ConversationHistoryTranscriptToolCallCommonModelInputToolDetails],
        Field(None),
    ]


WorkflowToolResponseModelInputStepsItemsDiscriminatorMappingNestedToolsResultsItems = Union[
    ConversationHistoryTranscriptOtherToolsResultCommonModel,
    ConversationHistoryTranscriptSystemToolResultCommonModelInput,
    ConversationHistoryTranscriptApiIntegrationWebhookToolsResultCommonModelInput,
    "ConversationHistoryTranscriptWorkflowToolsResultCommonModelInput",
]


class WorkflowToolResponseModelInputStepsItemsNestedTools(PackModel):
    """WorkflowToolNestedToolsStepModel variant"""

    type: Annotated[
        Literal["nested_tools"],
        Field(..., description="Discriminator value: nested_tools"),
    ]
    step_latency_secs: Annotated[
        float,
        Field(...),
    ]
    node_id: Annotated[
        str,
        Field(...),
    ]
    requests: Annotated[
        List[ConversationHistoryTranscriptToolCallCommonModelInput],
        Field(...),
    ]
    results: Annotated[
        List[WorkflowToolResponseModelInputStepsItemsDiscriminatorMappingNestedToolsResultsItems],
        Field(...),
    ]
    is_successful: Annotated[
        bool,
        Field(...),
    ]


WorkflowToolResponseModelInputStepsItems = Union[
    WorkflowToolResponseModelInputStepsItemsEdge,
    WorkflowToolResponseModelInputStepsItemsMaxIterationsExceeded,
    WorkflowToolResponseModelInputStepsItemsNestedTools,
]


class WorkflowToolResponseModelInput(PackModel):
    """A common model for workflow tool responses."""

    steps: Annotated[
        Optional[List[WorkflowToolResponseModelInputStepsItems]],
        Field(None),
    ]


class ConversationHistoryTranscriptWorkflowToolsResultCommonModelInput(PackModel):
    """ConversationHistoryTranscriptWorkflowToolsResultCommonModel-Input"""

    request_id: Annotated[
        str,
        Field(...),
    ]
    tool_name: Annotated[
        str,
        Field(...),
    ]
    result_value: Annotated[
        str,
        Field(...),
    ]
    is_error: Annotated[
        bool,
        Field(...),
    ]
    is_blocked: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    tool_has_been_called: Annotated[
        bool,
        Field(...),
    ]
    tool_latency_secs: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]
    error_type: Annotated[
        Optional[str],
        Field(None),
    ]
    raw_error_message: Annotated[
        Optional[str],
        Field(None),
    ]
    dynamic_variable_updates: Annotated[
        Optional[List[DynamicVariableUpdateCommonModel]],
        Field(None),
    ]
    type: Annotated[
        Literal["workflow"],
        Field(...),
    ]
    result: Annotated[
        Optional[WorkflowToolResponseModelInput],
        Field(None),
    ]


ConversationHistoryTranscriptCommonModelInputToolResultsItems = Union[
    ConversationHistoryTranscriptOtherToolsResultCommonModel,
    ConversationHistoryTranscriptSystemToolResultCommonModelInput,
    ConversationHistoryTranscriptApiIntegrationWebhookToolsResultCommonModelInput,
    ConversationHistoryTranscriptWorkflowToolsResultCommonModelInput,
]


class ConversationReasoningModel(PackModel):
    """ConversationReasoningModel"""

    summary: Annotated[
        Optional[str],
        Field(None),
    ]
    provider_redact: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]


class MetricRecord(PackModel):
    """MetricRecord"""

    elapsed_time: Annotated[
        float,
        Field(...),
    ]


class ConversationTurnMetrics(PackModel):
    """ConversationTurnMetrics"""

    metrics: Annotated[
        Optional[Dict[str, MetricRecord]],
        Field(None),
    ]
    convai_asr_provider: Annotated[
        Optional[str],
        Field(None),
    ]
    convai_tts_model: Annotated[
        Optional[str],
        Field(None),
    ]
    convai_tts_cascade: Annotated[
        Optional[str],
        Field(None),
    ]
    voice_id: Annotated[
        Optional[str],
        Field(None),
    ]


class LLMTokensCategoryUsage(PackModel):
    """LLMTokensCategoryUsage"""

    tokens: Annotated[
        Optional[int],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]
    price: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `0` when omitted."),
    ]


class LLMInputOutputTokensUsage(PackModel):
    """LLMInputOutputTokensUsage"""

    input: Annotated[
        Optional[LLMTokensCategoryUsage],
        Field(None),
    ]
    input_cache_read: Annotated[
        Optional[LLMTokensCategoryUsage],
        Field(None),
    ]
    input_cache_write: Annotated[
        Optional[LLMTokensCategoryUsage],
        Field(None),
    ]
    output_total: Annotated[
        Optional[LLMTokensCategoryUsage],
        Field(None),
    ]


class LLMUsageInput(PackModel):
    """LLMUsage-Input"""

    model_usage_: Annotated[
        Optional[Dict[str, LLMInputOutputTokensUsage]],
        Field(None),
        WireName("model_usage"),
    ]


class RagChunkMetadata(PackModel):
    """RagChunkMetadata"""

    document_id: Annotated[
        str,
        Field(...),
    ]
    chunk_id: Annotated[
        str,
        Field(...),
    ]
    vector_distance: Annotated[
        float,
        Field(...),
    ]


class RagRetrievalInfo(PackModel):
    """RagRetrievalInfo"""

    chunks: Annotated[
        List[RagChunkMetadata],
        Field(...),
    ]
    embedding_model: Annotated[
        EmbeddingModelEnum,
        Field(...),
    ]
    retrieval_query: Annotated[
        str,
        Field(...),
    ]
    rag_latency_secs: Annotated[
        float,
        Field(...),
    ]
    used_chunk_ids: Annotated[
        Optional[List[str]],
        Field(None),
    ]


TranscriptPlatformEvent = Literal["user_turn_timeout", "skip_turn_wait_elapsed"]


GuardrailType = Literal[
    "custom",
    "prompt_injection",
    "self_harm_intent",
    "violence_graphic",
    "sexual",
    "violence",
    "harassment",
    "sexual_minors",
    "self_harm",
    "self_harm_instructions",
    "harassment_threatening",
    "hate",
    "hate_threatening",
    "profanity",
    "religion_or_politics",
    "medical_and_legal",
    "guardrail",
]


class TriggeredGuardrailCommonModel(PackModel):
    """TriggeredGuardrailCommonModel"""

    guardrail_type: Annotated[
        GuardrailType,
        Field(...),
    ]
    guardrail_name: Annotated[
        Optional[str],
        Field(None),
    ]


UserFeedbackScore = Literal["like", "dislike"]


class UserFeedback(PackModel):
    """UserFeedback"""

    score: Annotated[
        UserFeedbackScore,
        Field(...),
    ]
    time_in_call_secs: Annotated[
        int,
        Field(...),
    ]


class ConversationHistoryTranscriptCommonModelInput(PackModel):
    """ConversationHistoryTranscriptCommonModel-Input"""

    role: Annotated[
        ConversationHistoryTranscriptCommonModelInputRole,
        Field(...),
    ]
    agent_metadata: Annotated[
        Optional[AgentMetadata],
        Field(None),
    ]
    message: Annotated[
        Optional[str],
        Field(None),
    ]
    multivoice_message: Annotated[
        Optional[ConversationHistoryMultivoiceMessageModel],
        Field(None),
    ]
    tool_calls: Annotated[
        Optional[List[ConversationHistoryTranscriptToolCallCommonModelInput]],
        Field(None),
    ]
    tool_results: Annotated[
        Optional[List[ConversationHistoryTranscriptCommonModelInputToolResultsItems]],
        Field(None),
    ]
    feedback: Annotated[
        Optional[UserFeedback],
        Field(None),
    ]
    llm_override: Annotated[
        Optional[str],
        Field(None),
    ]
    producing_llm: Annotated[
        Optional[str],
        Field(None),
    ]
    time_in_call_secs: Annotated[
        int,
        Field(...),
    ]
    conversation_turn_metrics: Annotated[
        Optional[ConversationTurnMetrics],
        Field(None),
    ]
    rag_retrieval_info: Annotated[
        Optional[RagRetrievalInfo],
        Field(None),
    ]
    llm_usage: Annotated[
        Optional[LLMUsageInput],
        Field(None),
    ]
    interrupted: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    ignored_as_backchannel: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    platform_event: Annotated[
        Optional[TranscriptPlatformEvent],
        Field(None),
    ]
    original_message: Annotated[
        Optional[str],
        Field(None),
    ]
    reasoning: Annotated[
        Optional[List[ConversationReasoningModel]],
        Field(None),
    ]
    source_medium: Annotated[
        Optional[ChatSourceMedium],
        Field(None),
    ]
    source_event_id: Annotated[
        Optional[int],
        Field(None),
    ]
    used_static_kb_document_ids: Annotated[
        Optional[List[str]],
        Field(None),
    ]
    user_identifier: Annotated[
        Optional[str],
        Field(None),
    ]
    id: Annotated[
        Optional[str],
        Field(None),
    ]
    triggered_guardrails: Annotated[
        Optional[List[TriggeredGuardrailCommonModel]],
        Field(None),
    ]


class ToolMockConfig(PackModel):
    """ToolMockConfig"""

    default_return_value: Annotated[
        Optional[str],
        Field(None),
        Gloss("Defaults to `Tool Called.` when omitted."),
    ]
    default_is_error: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]


class ExpiresAfter(PackModel):
    """ExpiresAfter"""

    anchor: Annotated[
        Optional[Literal["created_at"]],
        Field(None),
        Gloss("Defaults to `created_at` when omitted."),
    ]
    seconds: Annotated[
        int,
        Field(...),
    ]


AudioInputPacing = Literal["realtime", "bursty"]


AudioFormat = Literal["audio/pcm", "audio/pcmu", "audio/pcma"]


class OpenAIAudioInputFormat(PackModel):
    """OpenAIAudioInputFormat"""

    type: Annotated[
        Optional[AudioFormat],
        Field(None),
        Gloss("Defaults to `audio/pcm` when omitted."),
    ]
    rate: Annotated[
        Optional[int],
        Field(None),
        Gloss("Defaults to `24000` when omitted."),
    ]


class OpenAIAudioInputTranscription(PackModel):
    """OpenAIAudioInputTranscription"""

    language: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Language code of the conversation (e.g. en, es, pt-br), used for "
                "transcription, speech and the model's reply language. Defaults to en."
            ),
        ),
    ]


Eagerness = ContentThresholdGuardrailThreshold1


TurnDetectionType = Literal["semantic_vad", "server_vad"]


class OpenAITurnDetection(PackModel):
    """OpenAITurnDetection"""

    type: Annotated[
        Optional[TurnDetectionType],
        Field(None),
        Gloss("Defaults to `semantic_vad` when omitted."),
    ]
    eagerness: Annotated[
        Optional[Eagerness],
        Field(None),
        Gloss("Defaults to `medium` when omitted."),
    ]
    create_response: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    interrupt_response: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    threshold: Annotated[
        Optional[float],
        Field(None),
    ]
    prefix_padding_ms: Annotated[
        Optional[int],
        Field(None),
    ]
    silence_duration_ms: Annotated[
        Optional[int],
        Field(None),
    ]
    turn_timeout: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `-1` when omitted."),
    ]


class OpenAIAudioInputConfigInput(PackModel):
    """OpenAIAudioInputConfig-Input"""

    format: Annotated[
        Optional[OpenAIAudioInputFormat],
        Field(None),
    ]
    transcription: Annotated[
        Optional[OpenAIAudioInputTranscription],
        Field(None),
    ]
    turn_detection: Annotated[
        Optional[OpenAITurnDetection],
        Field(None),
    ]
    pacing: Annotated[
        Optional[AudioInputPacing],
        Field(
            None,
            description=(
                "``BURSTY`` clients stream ahead of wall time, so decisions use the audio clock."
            ),
        ),
        Gloss("Defaults to `realtime` when omitted."),
    ]


class OpenAIAudioOutputFormat(PackModel):
    """OpenAIAudioOutputFormat"""

    type: Annotated[
        Optional[AudioFormat],
        Field(None),
        Gloss("Defaults to `audio/pcm` when omitted."),
    ]


class OpenAIAudioOutputConfigInput(PackModel):
    """OpenAIAudioOutputConfig-Input"""

    format: Annotated[
        Optional[OpenAIAudioOutputFormat],
        Field(None),
    ]
    voice: Annotated[
        Optional[str],
        Field(None),
        Gloss("Defaults to `brian` when omitted."),
    ]


class OpenAIAudioConfigInput(PackModel):
    """OpenAIAudioConfig-Input"""

    input: Annotated[
        Optional[OpenAIAudioInputConfigInput],
        Field(None),
    ]
    output: Annotated[
        Optional[OpenAIAudioOutputConfigInput],
        Field(None),
    ]


OpenAiSessionConfigInputMaxResponseOutputTokens = Union[
    Annotated[int, Field(ge=1, le=4096)], Literal["inf"]
]


class OpenAIToolChoiceFunctionInner(PackModel):
    """OpenAIToolChoiceFunctionInner"""

    name: Annotated[
        str,
        Field(...),
    ]


class OpenAIToolChoiceFunction(PackModel):
    """OpenAIToolChoiceFunction"""

    type: Annotated[
        Optional[Literal["function"]],
        Field(None),
        Gloss("Defaults to `function` when omitted."),
    ]
    function: Annotated[
        OpenAIToolChoiceFunctionInner,
        Field(...),
    ]


OpenAiSessionConfigInputToolChoice = Union[str, OpenAIToolChoiceFunction]


class OpenAiSessionConfigInputToolsItemsFunction(PackModel):
    """OpenAIFunctionTool variant"""

    type: Annotated[
        Literal["function"],
        Field(..., description="Discriminator value: function"),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    description: Annotated[
        Optional[str],
        Field(None),
    ]
    parameters: Annotated[
        Optional[Dict[str, Any]],
        Field(None),
    ]


OpenAiSessionConfigOutputToolsItemsDiscriminatorMappingMcpRequireApproval = Literal[
    "never", "always"
]


class OpenAiSessionConfigInputToolsItemsMcp(PackModel):
    """OpenAIMCPTool variant"""

    type: Annotated[
        Literal["mcp"],
        Field(..., description="Discriminator value: mcp"),
    ]
    server_label: Annotated[
        str,
        Field(...),
    ]
    server_url: Annotated[
        str,
        Field(...),
    ]
    authorization: Annotated[
        Optional[str],
        Field(None),
    ]
    allowed_tools: Annotated[
        Optional[List[str]],
        Field(None),
    ]
    require_approval: Annotated[
        Optional[OpenAiSessionConfigOutputToolsItemsDiscriminatorMappingMcpRequireApproval],
        Field(None),
        Gloss("Defaults to `never` when omitted."),
    ]


OpenAiSessionConfigInputToolsItems = Union[
    OpenAiSessionConfigInputToolsItemsFunction, OpenAiSessionConfigInputToolsItemsMcp
]


class OpenAITracingConfiguration(PackModel):
    """Only ``group_id`` is acted on; ``workflow_name`` and ``metadata`` are kept so the echoed session matches the request."""

    group_id: Annotated[
        Optional[str],
        Field(
            None, description="Adds conversation to the group (case-insensitive, up to 64 chars)."
        ),
    ]
    workflow_name: Annotated[
        Optional[str],
        Field(None),
    ]
    metadata: Annotated[
        Optional[Dict[str, Any]],
        Field(None),
    ]


OpenAiSessionConfigInputTracing = Union[Literal["auto"], OpenAITracingConfiguration]


OpenAiSessionConfigInputTruncation = Union[str, Dict[str, Any]]


OpenAiSessionConfigInputTurnDetection = Union[OpenAITurnDetection, str]


RealtimeModel = Literal["eleven_realtime_v1_mini", "eleven_realtime_v1_max"]


class OpenAISessionConfigInput(PackModel):
    """OpenAISessionConfig-Input"""

    type: Annotated[
        Optional[Literal["realtime"]],
        Field(None),
        Gloss("Defaults to `realtime` when omitted."),
    ]
    model: Annotated[
        Optional[RealtimeModel],
        Field(None),
        Gloss("Defaults to `eleven_realtime_v1_mini` when omitted."),
    ]
    instructions: Annotated[
        Optional[str],
        Field(None),
    ]
    output_modalities: Annotated[
        Optional[List[str]],
        Field(None),
    ]
    audio: Annotated[
        Optional[OpenAIAudioConfigInput],
        Field(None),
    ]
    tools: Annotated[
        Optional[List[OpenAiSessionConfigInputToolsItems]],
        Field(None),
    ]
    tool_choice: Annotated[
        Optional[OpenAiSessionConfigInputToolChoice],
        Field(None),
        Gloss("Defaults to `auto` when omitted."),
    ]
    temperature: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `0.7` when omitted."),
    ]
    max_response_output_tokens: Annotated[
        Optional[OpenAiSessionConfigInputMaxResponseOutputTokens],
        Field(None),
        Gloss("Defaults to `4096` when omitted."),
    ]
    max_duration_seconds: Annotated[
        Optional[int],
        Field(
            None,
            ge=60,
            le=7200,
            description=(
                "Maximum wall-clock duration of the session in seconds. The session is "
                "closed with code 1000 once it is exceeded."
            ),
        ),
        Gloss("Defaults to `600` when omitted."),
    ]
    turn_detection: Annotated[
        Optional[OpenAiSessionConfigInputTurnDetection],
        Field(None),
        Gloss("Defaults to `__unset__` when omitted."),
    ]
    tracing: Annotated[
        Optional[OpenAiSessionConfigInputTracing],
        Field(None),
    ]
    include: Annotated[
        Optional[List[str]],
        Field(None),
    ]
    parallel_tool_calls: Annotated[
        Optional[bool],
        Field(None),
    ]
    reasoning: Annotated[
        Optional[Dict[str, Any]],
        Field(None),
    ]
    truncation: Annotated[
        Optional[OpenAiSessionConfigInputTruncation],
        Field(None),
    ]
    prompt: Annotated[
        Optional[Dict[str, Any]],
        Field(None),
    ]


class CreateClientSecretRequest(PackModel):
    """CreateClientSecretRequest"""

    session: Annotated[
        Optional[OpenAISessionConfigInput],
        Field(None),
    ]
    expires_after: Annotated[
        Optional[ExpiresAfter],
        Field(None),
    ]


class TurnCommentRequestModel(PackModel):
    """TurnCommentRequestModel"""

    turn_index: Annotated[
        int,
        Field(
            ..., ge=0, description="Zero-based index of the transcript turn this comment refers to."
        ),
    ]
    comment: Annotated[
        str,
        Field(..., min_length=1, max_length=10000, description="What went wrong at this turn."),
    ]


class UnitTestToolCallParameterEvalAnything(PackModel):
    """MatchAnythingParameterEvaluationStrategy variant"""

    type: Annotated[
        Literal["anything"],
        Field(..., description="Discriminator value: anything"),
    ]


class UnitTestToolCallParameterEvalExact(PackModel):
    """ExactParameterEvaluationStrategy variant"""

    type: Annotated[
        Literal["exact"],
        Field(..., description="Discriminator value: exact"),
    ]
    expected_value: Annotated[
        str,
        Field(..., description="The exact string value that the parameter must match."),
    ]


class UnitTestToolCallParameterEvalLlm(PackModel):
    """LLMParameterEvaluationStrategy variant"""

    type: Annotated[
        Literal["llm"],
        Field(..., description="Discriminator value: llm"),
    ]
    description: Annotated[
        str,
        Field(..., description="A description of the evaluation strategy to use for the test."),
    ]


class UnitTestToolCallParameterEvalRegex(PackModel):
    """RegexParameterEvaluationStrategy variant"""

    type: Annotated[
        Literal["regex"],
        Field(..., description="Discriminator value: regex"),
    ]
    pattern: Annotated[
        str,
        Field(..., description="A regex pattern to match the agent's response against."),
    ]


UnitTestToolCallParameterEval = Union[
    UnitTestToolCallParameterEvalAnything,
    UnitTestToolCallParameterEvalExact,
    UnitTestToolCallParameterEvalLlm,
    UnitTestToolCallParameterEvalRegex,
]


class UnitTestToolCallParameter(PackModel):
    """UnitTestToolCallParameter"""

    eval: Annotated[
        UnitTestToolCallParameterEval,
        Field(...),
    ]
    path: Annotated[
        str,
        Field(...),
    ]


class ToolResponseMockConfigInput(PackModel):
    """ToolResponseMockConfig-Input"""

    parameter_conditions: Annotated[
        Optional[List[UnitTestToolCallParameter]],
        Field(None, description="If the list is empty, the mock will always activate."),
    ]
    mock_result: Annotated[
        str,
        Field(..., description="The return value the LLM sees when this mock is active."),
    ]
    is_error: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, the mock result is surfaced to the LLM as a tool error rather"
                " than a successful result."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class GetOrCreateRAGIndexRequestModel(PackModel):
    """GetOrCreateRAGIndexRequestModel"""

    document_id: Annotated[
        str,
        Field(..., description="ID of the knowledgebase document for which to retrieve the index"),
    ]
    create_if_missing: Annotated[
        bool,
        Field(..., description="Whether to create the RAG index if it does not exist"),
    ]
    model: Annotated[
        EmbeddingModelEnum,
        Field(..., description="Embedding model to use for the RAG index"),
    ]


class AgentFailureResponseExample(PackModel):
    """AgentFailureResponseExample"""

    response: Annotated[
        str,
        Field(...),
    ]
    type: Annotated[
        Literal["failure"],
        Field(...),
    ]


class AgentSuccessfulResponseExample(PackModel):
    """AgentSuccessfulResponseExample"""

    response: Annotated[
        str,
        Field(...),
    ]
    type: Annotated[
        Literal["success"],
        Field(...),
    ]


ConversationInitiationSource = Literal[
    "unknown",
    "android_sdk",
    "node_js_sdk",
    "react_native_sdk",
    "react_sdk",
    "js_sdk",
    "python_sdk",
    "widget",
    "sip_trunk",
    "twilio",
    "exotel",
    "genesys",
    "avaya",
    "audiocodes",
    "swift_sdk",
    "whatsapp",
    "twilio_sms",
    "flutter_sdk",
    "zendesk_integration",
    "slack_integration",
    "telegram_integration",
    "intercom_integration",
    "freshdesk_integration",
    "salesforce_integration",
    "template_preview",
    "genesys_bot_connector",
    "subagent_tool",
]


class TestFromConversationMetadataInput(PackModel):
    """TestFromConversationMetadata-Input"""

    conversation_id: Annotated[
        str,
        Field(...),
    ]
    agent_id: Annotated[
        str,
        Field(...),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None),
    ]
    workflow_node_id: Annotated[
        Optional[str],
        Field(None),
    ]
    original_agent_reply: Annotated[
        Optional[List[ConversationHistoryTranscriptCommonModelInput]],
        Field(None),
        Gloss("Defaults to `[]` when omitted."),
    ]


class UpdateResponseUnitTestRequest(PackModel):
    """UpdateResponseUnitTestRequest"""

    from_conversation_metadata: Annotated[
        Optional[TestFromConversationMetadataInput],
        Field(
            None,
            description="Metadata of a conversation this test was created from (if applicable).",
        ),
    ]
    dynamic_variables: Annotated[
        Optional[Dict[str, Any]],
        Field(None, description="Dynamic variables to replace in the agent config during testing"),
    ]
    chat_history: Annotated[
        Optional[List[ConversationHistoryTranscriptCommonModelInput]],
        Field(None),
    ]
    conversation_initiation_source: Annotated[
        Optional[ConversationInitiationSource],
        Field(
            None,
            description="Simulate the test as if the conversation originated from this channel.",
        ),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The environment to resolve environment-specific variable values "
                "against when running this test (URL, headers, auth connections). If "
                "not provided, defaults to 'production'. For simulation tests, "
                "simulation_environment takes precedence when set."
            ),
        ),
    ]
    type: Annotated[
        Optional[Literal["llm"]],
        Field(None),
        Gloss("Defaults to `llm` when omitted."),
    ]
    success_condition: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "A prompt that evaluates whether the agent's response is successful. "
                "Should return True or False."
            ),
        ),
    ]
    success_examples: Annotated[
        Optional[List[AgentSuccessfulResponseExample]],
        Field(
            None,
            description=(
                "Non-empty list of example responses that should be considered successful"
            ),
        ),
    ]
    failure_examples: Annotated[
        Optional[List[AgentFailureResponseExample]],
        Field(
            None,
            description="Non-empty list of example responses that should be considered failures",
        ),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the parent folder. If not provided, the test will be moved "
                "to the root level."
            ),
        ),
    ]


ReferencedToolCommonModelType = Literal[
    "system", "webhook", "client", "workflow", "api_integration_webhook", "mcp", "code"
]


class ReferencedToolCommonModel(PackModel):
    """Reference to a tool for unit test evaluation."""

    id: Annotated[
        str,
        Field(..., description="The ID of the tool"),
    ]
    type: Annotated[
        ReferencedToolCommonModelType,
        Field(..., description="The type of the tool"),
    ]


class UnitTestWorkflowNodeTransitionEvaluationNodeId(PackModel):
    """UnitTestWorkflowNodeTransitionEvaluationNodeId"""

    type: Annotated[
        Optional[Literal["node_id"]],
        Field(None),
        Gloss("Defaults to `node_id` when omitted."),
    ]
    agent_id: Annotated[
        str,
        Field(..., description="The ID of the agent whose workflow contains the target node."),
    ]
    target_node_id: Annotated[
        str,
        Field(..., description="The ID of the workflow node that the agent should transition to."),
    ]


class UnitTestGuardrailTriggerEvaluationModel(PackModel):
    """UnitTestGuardrailTriggerEvaluationModel"""

    type: Annotated[
        Optional[Literal["any"]],
        Field(None, description="Match any guardrail triggered by the generated turn."),
        Gloss("Defaults to `any` when omitted."),
    ]


class UnitTestToolCallEvaluationModelInput(PackModel):
    """UnitTestToolCallEvaluationModel-Input"""

    parameters: Annotated[
        Optional[List[UnitTestToolCallParameter]],
        Field(
            None,
            description=(
                "Parameters to evaluate for the agent's tool call. If empty, the tool "
                "call parameters are not evaluated."
            ),
        ),
    ]
    referenced_tool: Annotated[
        Optional[ReferencedToolCommonModel],
        Field(None, description="The tool to evaluate a call against."),
    ]
    verify_absence: Annotated[
        Optional[bool],
        Field(None, description="Whether to verify that the tool was NOT called."),
        Gloss("Defaults to `false` when omitted."),
    ]
    workflow_node_transition: Annotated[
        Optional[UnitTestWorkflowNodeTransitionEvaluationNodeId],
        Field(
            None,
            description=(
                "Configuration for testing workflow node transitions. When set, the "
                "test will verify the agent transitions to the specified workflow node."
            ),
        ),
    ]

    guardrail_trigger: Annotated[
        Optional[UnitTestGuardrailTriggerEvaluationModel],
        Field(None, description="Evaluate guardrails triggered by the generated agent turn."),
    ]


class UpdateToolCallUnitTestRequest(PackModel):
    """UpdateToolCallUnitTestRequest"""

    from_conversation_metadata: Annotated[
        Optional[TestFromConversationMetadataInput],
        Field(
            None,
            description="Metadata of a conversation this test was created from (if applicable).",
        ),
    ]
    dynamic_variables: Annotated[
        Optional[Dict[str, Any]],
        Field(None, description="Dynamic variables to replace in the agent config during testing"),
    ]
    chat_history: Annotated[
        Optional[List[ConversationHistoryTranscriptCommonModelInput]],
        Field(None),
    ]
    conversation_initiation_source: Annotated[
        Optional[ConversationInitiationSource],
        Field(
            None,
            description="Simulate the test as if the conversation originated from this channel.",
        ),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The environment to resolve environment-specific variable values "
                "against when running this test (URL, headers, auth connections). If "
                "not provided, defaults to 'production'. For simulation tests, "
                "simulation_environment takes precedence when set."
            ),
        ),
    ]
    type: Annotated[
        Optional[Literal["tool"]],
        Field(None),
        Gloss("Defaults to `tool` when omitted."),
    ]
    tool_call_parameters: Annotated[
        Optional[UnitTestToolCallEvaluationModelInput],
        Field(
            None,
            description=(
                "How to evaluate the agent's tool call (if any). If empty, the tool "
                "call is not evaluated."
            ),
        ),
    ]
    check_any_tool_matches: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set to True this test will pass if any tool call returned by the "
                "LLM matches the criteria. Otherwise it will fail if more than one tool"
                " is returned by the agent."
            ),
        ),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the parent folder. If not provided, the test will be moved "
                "to the root level."
            ),
        ),
    ]


MockNoMatchBehavior = Literal["call_real_tool", "raise_error"]


MockingStrategy = Literal["all", "selected", "none"]


class SimulationToolMockBehaviorConfig(PackModel):
    """Simulation/preview-side config: tools are identified by IDs, resolved to names at runtime."""

    mocking_strategy: Annotated[
        Optional[MockingStrategy],
        Field(
            None,
            description=(
                "Which tools to mock: 'all' mocks every mockable tool, 'selected' mocks"
                " only those in mocked_tool_names/mocked_tool_ids, 'none' disables "
                "mocking."
            ),
        ),
        Gloss("Defaults to `none` when omitted."),
    ]
    fallback_strategy: Annotated[
        Optional[MockNoMatchBehavior],
        Field(None, description="Behavior when no mock matches a tool call."),
        Gloss("Defaults to `raise_error` when omitted."),
    ]
    mocked_tool_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Tool IDs to mock. Resolved to tool names before being passed to the orchestrator."
            ),
        ),
    ]


class UpdateSimulationTestRequest(PackModel):
    """UpdateSimulationTestRequest"""

    from_conversation_metadata: Annotated[
        Optional[TestFromConversationMetadataInput],
        Field(
            None,
            description="Metadata of a conversation this test was created from (if applicable).",
        ),
    ]
    dynamic_variables: Annotated[
        Optional[Dict[str, Any]],
        Field(None, description="Dynamic variables to replace in the agent config during testing"),
    ]
    chat_history: Annotated[
        Optional[List[ConversationHistoryTranscriptCommonModelInput]],
        Field(None),
    ]
    conversation_initiation_source: Annotated[
        Optional[ConversationInitiationSource],
        Field(
            None,
            description="Simulate the test as if the conversation originated from this channel.",
        ),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The environment to resolve environment-specific variable values "
                "against when running this test (URL, headers, auth connections). If "
                "not provided, defaults to 'production'. For simulation tests, "
                "simulation_environment takes precedence when set."
            ),
        ),
    ]
    type: Annotated[
        Optional[Literal["simulation"]],
        Field(None),
        Gloss("Defaults to `simulation` when omitted."),
    ]
    success_condition: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Deprecated legacy single success criterion. Use success_conditions "
                "instead. At least one of success_condition or success_conditions is "
                "required."
            ),
        ),
        Mode("disabled"),
    ]
    success_conditions: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "List of prompts that evaluate whether the simulation was successful. "
                "If provided, all criteria are evaluated and merged into a final "
                "result. Capped at the maximum number of evaluation criteria."
            ),
        ),
    ]
    simulation_scenario: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Description of the simulation scenario and user persona for simulation tests."
            ),
        ),
    ]
    simulation_max_turns: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=50,
            description="Maximum number of conversation turns for simulation tests.",
        ),
        Gloss("Defaults to `5` when omitted."),
    ]
    simulation_environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The environment to use when running this simulation test. If not "
                "provided, defaults to 'production'."
            ),
        ),
    ]
    tool_mock_config: Annotated[
        Optional[SimulationToolMockBehaviorConfig],
        Field(None, description="Configuration for which tools to mock and fallback behavior."),
    ]
    tool_mock_overrides: Annotated[
        Optional[Dict[str, List[ToolResponseMockConfigInput]]],
        Field(
            None,
            description=(
                "Test-specific response mocks, keyed by tool ID. Applied ahead of the "
                "tool's shared mocks and only within this test. Only take effect for "
                "tools that are mocked (see tool_mock_config)."
            ),
        ),
    ]
    evaluation_model: Annotated[
        Optional[LLM],
        Field(None, description="LLM model to use for evaluating simulation results."),
        Gloss("Defaults to `claude-sonnet-4-6` when omitted."),
    ]
    simulated_user_model: Annotated[
        Optional[LLM],
        Field(None, description="LLM model for the simulated user."),
        Gloss("Defaults to `claude-sonnet-4-6` when omitted."),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the parent folder. If not provided, the test will be moved "
                "to the root level."
            ),
        ),
    ]


class CreateResponseUnitTestRequest(PackModel):
    """CreateResponseUnitTestRequest"""

    from_conversation_metadata: Annotated[
        Optional[TestFromConversationMetadataInput],
        Field(
            None,
            description="Metadata of a conversation this test was created from (if applicable).",
        ),
    ]
    dynamic_variables: Annotated[
        Optional[Dict[str, Any]],
        Field(None, description="Dynamic variables to replace in the agent config during testing"),
    ]
    chat_history: Annotated[
        Optional[List[ConversationHistoryTranscriptCommonModelInput]],
        Field(None),
    ]
    conversation_initiation_source: Annotated[
        Optional[ConversationInitiationSource],
        Field(
            None,
            description="Simulate the test as if the conversation originated from this channel.",
        ),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The environment to resolve environment-specific variable values "
                "against when running this test (URL, headers, auth connections). If "
                "not provided, defaults to 'production'. For simulation tests, "
                "simulation_environment takes precedence when set."
            ),
        ),
    ]
    type: Annotated[
        Optional[Literal["llm"]],
        Field(None),
        Gloss("Defaults to `llm` when omitted."),
    ]
    success_condition: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "A prompt that evaluates whether the agent's response is successful. "
                "Should return True or False."
            ),
        ),
    ]
    success_examples: Annotated[
        Optional[List[AgentSuccessfulResponseExample]],
        Field(
            None,
            description=(
                "Non-empty list of example responses that should be considered successful"
            ),
        ),
    ]
    failure_examples: Annotated[
        Optional[List[AgentFailureResponseExample]],
        Field(
            None,
            description="Non-empty list of example responses that should be considered failures",
        ),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the parent folder. If not provided, the test will be created"
                " at the root level."
            ),
        ),
    ]


class CreateToolCallUnitTestRequest(PackModel):
    """CreateToolCallUnitTestRequest"""

    from_conversation_metadata: Annotated[
        Optional[TestFromConversationMetadataInput],
        Field(
            None,
            description="Metadata of a conversation this test was created from (if applicable).",
        ),
    ]
    dynamic_variables: Annotated[
        Optional[Dict[str, Any]],
        Field(None, description="Dynamic variables to replace in the agent config during testing"),
    ]
    chat_history: Annotated[
        Optional[List[ConversationHistoryTranscriptCommonModelInput]],
        Field(None),
    ]
    conversation_initiation_source: Annotated[
        Optional[ConversationInitiationSource],
        Field(
            None,
            description="Simulate the test as if the conversation originated from this channel.",
        ),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The environment to resolve environment-specific variable values "
                "against when running this test (URL, headers, auth connections). If "
                "not provided, defaults to 'production'. For simulation tests, "
                "simulation_environment takes precedence when set."
            ),
        ),
    ]
    type: Annotated[
        Optional[Literal["tool"]],
        Field(None),
        Gloss("Defaults to `tool` when omitted."),
    ]
    tool_call_parameters: Annotated[
        Optional[UnitTestToolCallEvaluationModelInput],
        Field(
            None,
            description=(
                "How to evaluate the agent's tool call (if any). If empty, the tool "
                "call is not evaluated."
            ),
        ),
    ]
    check_any_tool_matches: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If set to True this test will pass if any tool call returned by the "
                "LLM matches the criteria. Otherwise it will fail if more than one tool"
                " is returned by the agent."
            ),
        ),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the parent folder. If not provided, the test will be created"
                " at the root level."
            ),
        ),
    ]


class CreateSimulationTestRequest(PackModel):
    """CreateSimulationTestRequest"""

    from_conversation_metadata: Annotated[
        Optional[TestFromConversationMetadataInput],
        Field(
            None,
            description="Metadata of a conversation this test was created from (if applicable).",
        ),
    ]
    dynamic_variables: Annotated[
        Optional[Dict[str, Any]],
        Field(None, description="Dynamic variables to replace in the agent config during testing"),
    ]
    chat_history: Annotated[
        Optional[List[ConversationHistoryTranscriptCommonModelInput]],
        Field(None),
    ]
    conversation_initiation_source: Annotated[
        Optional[ConversationInitiationSource],
        Field(
            None,
            description="Simulate the test as if the conversation originated from this channel.",
        ),
    ]
    environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The environment to resolve environment-specific variable values "
                "against when running this test (URL, headers, auth connections). If "
                "not provided, defaults to 'production'. For simulation tests, "
                "simulation_environment takes precedence when set."
            ),
        ),
    ]
    type: Annotated[
        Optional[Literal["simulation"]],
        Field(None),
        Gloss("Defaults to `simulation` when omitted."),
    ]
    success_condition: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Deprecated legacy single success criterion. Use success_conditions "
                "instead. At least one of success_condition or success_conditions is "
                "required."
            ),
        ),
        Mode("disabled"),
    ]
    success_conditions: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "List of prompts that evaluate whether the simulation was successful. "
                "If provided, all criteria are evaluated and merged into a final "
                "result. Capped at the maximum number of evaluation criteria."
            ),
        ),
    ]
    simulation_scenario: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Description of the simulation scenario and user persona for simulation tests."
            ),
        ),
    ]
    simulation_max_turns: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=50,
            description="Maximum number of conversation turns for simulation tests.",
        ),
        Gloss("Defaults to `5` when omitted."),
    ]
    simulation_environment: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The environment to use when running this simulation test. If not "
                "provided, defaults to 'production'."
            ),
        ),
    ]
    tool_mock_config: Annotated[
        Optional[SimulationToolMockBehaviorConfig],
        Field(None, description="Configuration for which tools to mock and fallback behavior."),
    ]
    tool_mock_overrides: Annotated[
        Optional[Dict[str, List[ToolResponseMockConfigInput]]],
        Field(
            None,
            description=(
                "Test-specific response mocks, keyed by tool ID. Applied ahead of the "
                "tool's shared mocks and only within this test. Only take effect for "
                "tools that are mocked (see tool_mock_config)."
            ),
        ),
    ]
    evaluation_model: Annotated[
        Optional[LLM],
        Field(None, description="LLM model to use for evaluating simulation results."),
        Gloss("Defaults to `claude-sonnet-4-6` when omitted."),
    ]
    simulated_user_model: Annotated[
        Optional[LLM],
        Field(None, description="LLM model for the simulated user."),
        Gloss("Defaults to `claude-sonnet-4-6` when omitted."),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    parent_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the parent folder. If not provided, the test will be created"
                " at the root level."
            ),
        ),
    ]


class SingleTestRunRequestModel(PackModel):
    """SingleTestRunRequestModel"""

    test_id: Annotated[
        str,
        Field(..., description="ID of the test to run"),
    ]
    workflow_node_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ID of the workflow node to run the test on. If not provided, the test "
                "will be run on the agent's default workflow node."
            ),
        ),
    ]
    root_folder_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ID of the root folder to run the test on. If not provided, the test "
                "will be run on the agent's default folder."
            ),
        ),
    ]
    root_folder_name: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Name of the root folder to run the test on. If not provided, the test "
                "will be run on the agent's default folder."
            ),
        ),
    ]


class AdhocAgentConfigOverrideForTestRequestModel(PackModel):
    """AdhocAgentConfigOverrideForTestRequestModel"""

    conversation_config: Annotated[
        ConversationalConfigAPIModelInput,
        Field(...),
    ]
    platform_settings: Annotated[
        AgentPlatformSettingsRequestModel,
        Field(...),
    ]
    workflow: Annotated[
        Optional[AgentWorkflowRequestModel],
        Field(None),
    ]


TwilioEdgeLocation = Literal[
    "ashburn",
    "dublin",
    "frankfurt",
    "sao-paulo",
    "singapore",
    "sydney",
    "tokyo",
    "umatilla",
    "roaming",
]


TwilioRegionId = Literal["us1", "ie1", "au1"]


class RegionConfigRequest(PackModel):
    """RegionConfigRequest"""

    region_id: Annotated[
        TwilioRegionId,
        Field(..., description="Region ID"),
    ]
    token: Annotated[
        str,
        Field(..., description="Auth Token for this region"),
    ]
    edge_location: Annotated[
        TwilioEdgeLocation,
        Field(..., description="Edge location for this region"),
    ]


class CreateTwilioPhoneNumberRequest(PackModel):
    """CreateTwilioPhoneNumberRequest"""

    phone_number: Annotated[
        str,
        Field(..., description="Phone number"),
    ]
    label: Annotated[
        str,
        Field(..., description="Label for the phone number"),
    ]
    supports_inbound: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This field is deprecated and will be removed in the future. Whether "
                "this phone number supports inbound calls"
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `true` when omitted."),
    ]
    supports_outbound: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This field is deprecated and will be removed in the future. Whether "
                "this phone number supports outbound calls"
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `true` when omitted."),
    ]
    provider: Annotated[
        Optional[Literal["twilio"]],
        Field(None),
        Gloss("Defaults to `twilio` when omitted."),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(None, description="Agent ID to assign the phone number to"),
    ]
    sid: Annotated[
        str,
        Field(
            ...,
            description="Twilio Account SID (starts with `AC`) or API Key SID (starts with `SK`)",
        ),
    ]
    token: Annotated[
        str,
        Field(
            ...,
            description=(
                "Secret paired with `sid`: the Account Auth Token for an Account SID, "
                "or the API Key Secret for an API Key SID"
            ),
        ),
    ]
    account_auth_token: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Twilio Account Auth Token, required for API Key imports to validate "
                "inbound webhook signatures"
            ),
        ),
    ]
    region_config: Annotated[
        Optional[RegionConfigRequest],
        Field(None, description="Twilio Additional Region Configuration"),
    ]
    enable_sms: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Route inbound SMS to ElevenLabs. On by default; set to false to skip "
                "SMS configuration for numbers that don't support it."
            ),
        ),
    ]


ExotelApiSubdomain = Literal["api.in.exotel.com", "api.exotel.com"]


class CreateExotelPhoneNumberRequest(PackModel):
    """CreateExotelPhoneNumberRequest"""

    phone_number: Annotated[
        str,
        Field(..., description="Phone number"),
    ]
    label: Annotated[
        str,
        Field(..., description="Label for the phone number"),
    ]
    supports_inbound: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This field is deprecated and will be removed in the future. Whether "
                "this phone number supports inbound calls"
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `true` when omitted."),
    ]
    supports_outbound: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This field is deprecated and will be removed in the future. Whether "
                "this phone number supports outbound calls"
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `true` when omitted."),
    ]
    provider: Annotated[
        Optional[Literal["exotel"]],
        Field(None),
        Gloss("Defaults to `exotel` when omitted."),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(None, description="Agent ID to assign the phone number to"),
    ]
    account_sid: Annotated[
        str,
        Field(..., description="Exotel Account SID"),
    ]
    api_key: Annotated[
        str,
        Field(..., description="Exotel API Key"),
    ]
    api_token: Annotated[
        str,
        Field(..., description="Exotel API Token"),
    ]
    api_subdomain: Annotated[
        ExotelApiSubdomain,
        Field(..., description="Exotel region-specific API host"),
    ]
    app_id: Annotated[
        str,
        Field(..., description="Exotel applet identifier used in Calls/connect"),
    ]
    applet_url: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "Optional full applet URL override. Defaults to Exotel start_voice URL "
                "derived from account SID and app ID."
            ),
        ),
    ]


SIPMediaEncryptionEnum = Literal["disabled", "allowed", "required"]


class SIPTrunkCredentialsRequestModel(PackModel):
    """SIPTrunkCredentialsRequestModel"""

    username: Annotated[
        str,
        Field(..., description="SIP trunk username"),
    ]
    password: Annotated[
        Optional[str],
        Field(None, description="SIP trunk password - if not specified, then remain unchanged"),
    ]


class InboundSIPTrunkConfigRequestModel(PackModel):
    """InboundSIPTrunkConfigRequestModel"""

    allowed_addresses: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "List of IP addresses that are allowed to use the trunk. Each item in "
                "the list can be an individual IP address or a Classless Inter-Domain "
                "Routing notation representing a CIDR block."
            ),
        ),
    ]
    allowed_numbers: Annotated[
        Optional[List[str]],
        Field(None, description="List of phone numbers that are allowed to use the trunk."),
    ]
    media_encryption: Annotated[
        Optional[SIPMediaEncryptionEnum],
        Field(None, description="Whether or not to encrypt media (data layer)."),
        Gloss("Defaults to `allowed` when omitted."),
    ]
    credentials: Annotated[
        Optional[SIPTrunkCredentialsRequestModel],
        Field(None, description="Optional digest authentication credentials (username/password)."),
    ]
    remote_domains: Annotated[
        Optional[List[str]],
        Field(None, description="Domains of remote SIP servers used to validate TLS certificates."),
    ]
    attributes_to_headers: Annotated[
        Optional[Dict[str, str]],
        Field(
            None,
            description="Map of dynamic variable name to header name for attributes_to_headers",
        ),
    ]


MediaCodec = Literal["G722/8000", "PCMU/8000", "PCMA/8000"]


SIPTrunkTransportEnum = Literal["auto", "udp", "tcp", "tls"]


class OutboundSIPTrunkConfigRequestModel(PackModel):
    """OutboundSIPTrunkConfigRequestModel"""

    address: Annotated[
        str,
        Field(..., description="Hostname or IP the SIP INVITE is sent to."),
    ]
    transport: Annotated[
        Optional[SIPTrunkTransportEnum],
        Field(None, description="Protocol to use for SIP transport (signalling layer)."),
        Gloss("Defaults to `auto` when omitted."),
    ]
    media_encryption: Annotated[
        Optional[SIPMediaEncryptionEnum],
        Field(None, description="Whether or not to encrypt media (data layer)."),
        Gloss("Defaults to `allowed` when omitted."),
    ]
    headers: Annotated[
        Optional[Dict[str, str]],
        Field(
            None,
            description=(
                "SIP X-* headers for INVITE request. These headers are sent as-is and "
                "may help identify this call."
            ),
        ),
    ]
    attributes_to_headers: Annotated[
        Optional[Dict[str, str]],
        Field(
            None,
            description="Map of dynamic variable name to header name for attributes_to_headers",
        ),
    ]
    credentials: Annotated[
        Optional[SIPTrunkCredentialsRequestModel],
        Field(
            None,
            description=(
                "Optional digest authentication credentials (username/password). If not"
                " provided, ACL authentication is assumed."
            ),
        ),
    ]
    enabled_codecs: Annotated[
        Optional[List[MediaCodec]],
        Field(
            None,
            description=(
                "Media codecs that should be offered in the SDP for outbound calls. If "
                "empty, all supported codecs are offered."
            ),
        ),
    ]


class CreateSIPTrunkPhoneNumberRequestV2(PackModel):
    """CreateSIPTrunkPhoneNumberRequestV2"""

    phone_number: Annotated[
        str,
        Field(..., description="Phone number"),
    ]
    label: Annotated[
        str,
        Field(..., description="Label for the phone number"),
    ]
    supports_inbound: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This field is deprecated and will be removed in the future. Whether "
                "this phone number supports inbound calls"
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `true` when omitted."),
    ]
    supports_outbound: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This field is deprecated and will be removed in the future. Whether "
                "this phone number supports outbound calls"
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `true` when omitted."),
    ]
    provider: Annotated[
        Optional[Literal["sip_trunk"]],
        Field(None),
        Gloss("Defaults to `sip_trunk` when omitted."),
    ]
    agent_id: Annotated[
        Optional[str],
        Field(None, description="Agent ID to assign the phone number to"),
    ]
    inbound_trunk_config: Annotated[
        Optional[InboundSIPTrunkConfigRequestModel],
        Field(None),
    ]
    outbound_trunk_config: Annotated[
        Optional[OutboundSIPTrunkConfigRequestModel],
        Field(None),
    ]


class PatchConvAiDashboardSettingsRequestChartsItemsCallSuccess(PackModel):
    """DashboardCallSuccessChartModel variant"""

    type: Annotated[
        Literal["call_success"],
        Field(..., description="Discriminator value: call_success"),
    ]
    name: Annotated[
        str,
        Field(...),
    ]


class PatchConvAiDashboardSettingsRequestChartsItemsCriteria(PackModel):
    """DashboardCriteriaChartModel variant"""

    type: Annotated[
        Literal["criteria"],
        Field(..., description="Discriminator value: criteria"),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    criteria_id: Annotated[
        str,
        Field(...),
    ]


class PatchConvAiDashboardSettingsRequestChartsItemsDataCollection(PackModel):
    """DashboardDataCollectionChartModel variant"""

    type: Annotated[
        Literal["data_collection"],
        Field(..., description="Discriminator value: data_collection"),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    data_collection_id: Annotated[
        str,
        Field(...),
    ]


class ConversationInitiationSourceInfo(PackModel):
    """Information about the source of conversation initiation"""

    source: Annotated[
        Optional[ConversationInitiationSource],
        Field(None, description="Source of the conversation initiation"),
    ]
    version: Annotated[
        Optional[str],
        Field(None, max_length=50, description="The SDK version number"),
    ]


class ConversationInitiationClientDataRequestInput(PackModel):
    """ConversationInitiationClientDataRequest-Input"""

    conversation_config_override: Annotated[
        Optional[ConversationConfigClientOverrideInput],
        Field(None),
    ]
    custom_llm_extra_body: Annotated[
        Optional[Dict[str, Any]],
        Field(None),
    ]
    user_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ID of the end user participating in this conversation (for agent "
                "owner's user identification)"
            ),
        ),
    ]
    source_info: Annotated[
        Optional[ConversationInitiationSourceInfo],
        Field(None, description="Information about the source of conversation initiation"),
    ]
    branch_id: Annotated[
        Optional[str],
        Field(None, description="ID of the agent branch to use for this conversation"),
    ]
    environment: Annotated[
        Optional[str],
        Field(None, description="Environment to use for resolving environment variables"),
    ]
    starting_workflow_node_id: Annotated[
        Optional[str],
        Field(
            None,
            description="If set, start the workflow at this node id instead of the default entry",
        ),
    ]
    procedure_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "If set, only these procedures are available to the starting agent. "
                "Each ID must be attached to that agent; unknown IDs fail conversation "
                "start. An empty list disables all of that agent's procedures. Not "
                "applied after an agent transfer. Requires "
                "enable_procedure_ids_from_client."
            ),
        ),
    ]
    start_procedure_ids: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "If set, these free-form procedures start when the conversation starts."
                " Accepts at most five IDs. Each ID must be available after "
                "procedure_ids is applied. Unknown IDs and structured procedures fail "
                "conversation start. Requires enable_procedure_ids_from_client."
            ),
        ),
    ]
    dynamic_variables: Annotated[
        Optional[Dict[str, Any]],
        Field(None),
    ]


TwilioMachineDetectionMode = Literal["enable", "detect_message_end"]


TwilioAnsweredBy = Literal[
    "human",
    "fax",
    "unknown",
    "machine_start",
    "machine_end_beep",
    "machine_end_silence",
    "machine_end_other",
]


TwilioMachineDetectionAction = Literal["hang_up"]


class TwilioMachineDetectionRule(PackModel):
    """Action to take on a live call for the given AMD verdicts."""

    action: Annotated[
        TwilioMachineDetectionAction,
        Field(...),
    ]
    answered_by: Annotated[
        List[TwilioAnsweredBy],
        Field(..., description="Verdicts that trigger the action."),
    ]


class TwilioMachineDetectionConfig(PackModel):
    """How to run Twilio's carrier-level answering machine detection (AMD) on a call."""

    mode: Annotated[
        Optional[TwilioMachineDetectionMode],
        Field(
            None,
            description=(
                "How thorough the detection should be. `enable` returns a verdict as "
                "soon as Twilio can tell a human from a machine. `detect_message_end` "
                "also waits for the voicemail greeting to finish, which is what "
                "produces the `machine_end_*` verdicts, but returns a result later."
            ),
        ),
        Gloss("Defaults to `enable` when omitted."),
    ]
    actions: Annotated[
        Optional[List[TwilioMachineDetectionRule]],
        Field(
            None,
            description=(
                "Actions to take on the call per AMD verdict. Each action can appear in"
                " at most one rule, so list all of its verdicts together. Verdicts "
                "without a rule leave the call running."
            ),
        ),
    ]


class TelephonyCallConfigInput(PackModel):
    """TelephonyCallConfig-Input"""

    ringing_timeout_secs: Annotated[
        Optional[int],
        Field(
            None,
            ge=1,
            le=999,
            description=(
                "How long to ring the recipient before giving up, in seconds. Note that"
                " this will also be limited by the provider's own constraints."
            ),
        ),
        Gloss("Defaults to `60` when omitted."),
    ]
    twilio_call_recording_enabled: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to record the call using Twilio call recording. Ignored for "
                "non-Twilio providers. Recordings are stored in your Twilio account."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    twilio_machine_detection: Annotated[
        Optional[TwilioMachineDetectionConfig],
        Field(
            None,
            description=(
                "Configuration for Twilio's carrier-level answering machine detection "
                "(AMD). Omit or set to null to disable it. Ignored for non-Twilio "
                "providers and for inbound calls. The resulting verdict is delivered as"
                " its own `answering_machine_detection` webhook event, which requires "
                "that event to be enabled on the workspace or agent webhook settings; "
                "it is not part of the conversation or the post-call webhook. Detection"
                " runs asynchronously so it never delays the start of the conversation,"
                " and the verdict can arrive at any point during the call -- with "
                "`detect_message_end`, even after it has ended. Twilio bills separately"
                " for AMD."
            ),
        ),
    ]


class WhatsAppTemplateTextParam(PackModel):
    """WhatsAppTemplateTextParam"""

    parameter_name: Annotated[
        Optional[str],
        Field(None),
    ]
    type: Annotated[
        Optional[Literal["text"]],
        Field(None),
        Gloss("Defaults to `text` when omitted."),
    ]
    text: Annotated[
        str,
        Field(...),
    ]


class BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItemsBody(
    PackModel
):
    """WhatsAppTemplateBodyComponentParams variant"""

    type: Annotated[
        Literal["body"],
        Field(...),
    ]
    parameters: Annotated[
        List[WhatsAppTemplateTextParam],
        Field(...),
    ]


class BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItemsButton(
    PackModel
):
    """WhatsAppTemplateButtonComponentParams variant"""

    type: Annotated[
        Literal["button"],
        Field(...),
    ]
    parameters: Annotated[
        List[WhatsAppTemplateTextParam],
        Field(...),
    ]
    index: Annotated[
        int,
        Field(...),
    ]
    sub_type: Annotated[
        str,
        Field(...),
    ]


class WhatsAppTemplateDocumentParamDetails(PackModel):
    """WhatsAppTemplateDocumentParamDetails"""

    link: Annotated[
        str,
        Field(...),
    ]
    filename: Annotated[
        Optional[str],
        Field(None),
    ]


class WhatsAppTemplateHeaderComponentParamsParametersItemsDocument(PackModel):
    """WhatsAppTemplateDocumentParam variant"""

    type: Annotated[
        Literal["document"],
        Field(..., description="Discriminator value: document"),
    ]
    document: Annotated[
        WhatsAppTemplateDocumentParamDetails,
        Field(...),
    ]


class WhatsAppTemplateImageParamDetails(PackModel):
    """WhatsAppTemplateImageParamDetails"""

    link: Annotated[
        str,
        Field(...),
    ]


class WhatsAppTemplateHeaderComponentParamsParametersItemsImage(PackModel):
    """WhatsAppTemplateImageParam variant"""

    type: Annotated[
        Literal["image"],
        Field(...),
    ]
    image: Annotated[
        WhatsAppTemplateImageParamDetails,
        Field(...),
    ]


class WhatsAppTemplateLocationParamDetails(PackModel):
    """WhatsAppTemplateLocationParamDetails"""

    latitude: Annotated[
        str,
        Field(...),
    ]
    longitude: Annotated[
        str,
        Field(...),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    address: Annotated[
        str,
        Field(...),
    ]


class WhatsAppTemplateHeaderComponentParamsParametersItemsLocation(PackModel):
    """WhatsAppTemplateLocationParam variant"""

    type: Annotated[
        Literal["location"],
        Field(...),
    ]
    location: Annotated[
        WhatsAppTemplateLocationParamDetails,
        Field(...),
    ]


class WhatsAppTemplateHeaderComponentParamsParametersItemsText(PackModel):
    """WhatsAppTemplateTextParam variant"""

    type: Annotated[
        Literal["text"],
        Field(...),
    ]
    parameter_name: Annotated[
        Optional[str],
        Field(None),
    ]
    text: Annotated[
        str,
        Field(...),
    ]


WhatsAppTemplateHeaderComponentParamsParametersItems = Union[
    WhatsAppTemplateHeaderComponentParamsParametersItemsDocument,
    WhatsAppTemplateHeaderComponentParamsParametersItemsImage,
    WhatsAppTemplateHeaderComponentParamsParametersItemsLocation,
    WhatsAppTemplateHeaderComponentParamsParametersItemsText,
]


class BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItemsHeader(
    PackModel
):
    """WhatsAppTemplateHeaderComponentParams variant"""

    type: Annotated[
        Literal["header"],
        Field(...),
    ]
    parameters: Annotated[
        List[WhatsAppTemplateHeaderComponentParamsParametersItems],
        Field(...),
    ]


class OutboundCallRecipient(PackModel):
    """OutboundCallRecipient"""

    id: Annotated[
        Optional[str],
        Field(None),
    ]
    phone_number: Annotated[
        Optional[str],
        Field(None),
    ]
    whatsapp_user_id: Annotated[
        Optional[str],
        Field(None),
    ]
    conversation_initiation_client_data: Annotated[
        Optional[ConversationInitiationClientDataRequestInput],
        Field(None),
    ]


class BatchCallWhatsAppParams(PackModel):
    """BatchCallWhatsAppParams"""

    whatsapp_phone_number_id: Annotated[
        Optional[str],
        Field(None),
    ]
    whatsapp_call_permission_request_template_name: Annotated[
        str,
        Field(...),
    ]
    whatsapp_call_permission_request_template_language_code: Annotated[
        str,
        Field(...),
    ]


MCPApprovalPolicy = Literal["auto_approve_all", "require_approval_all", "require_approval_per_tool"]


MCPServerTransport = Literal["SSE", "STREAMABLE_HTTP"]


MCPToolApprovalPolicy = Literal["auto_approved", "requires_approval"]


class MCPToolApprovalHash(PackModel):
    """Model for storing tool approval hashes for per-tool approval."""

    tool_name: Annotated[
        str,
        Field(..., description="The name of the MCP tool"),
    ]
    tool_hash: Annotated[
        str,
        Field(..., description="SHA256 hash of the tool's parameters and description"),
    ]
    approval_policy: Annotated[
        Optional[MCPToolApprovalPolicy],
        Field(None, description="The approval policy for this tool"),
        Gloss("Defaults to `requires_approval` when omitted."),
    ]


McpToolConfigOverrideInputInputOverrides = Union[
    ApiIntegrationWebhookOverridesSchemaOverridesConstant,
    ApiIntegrationWebhookOverridesSchemaOverridesDynamicVariable,
    ApiIntegrationWebhookOverridesSchemaOverridesLlm,
    ApiIntegrationWebhookOverridesSchemaOverridesOmit,
]


McpToolConfigOverrideInputToolCallSound = Literal[
    "typing", "elevator1", "elevator2", "elevator3", "elevator4", "off"
]


class MCPToolConfigOverrideInput(PackModel):
    """MCPToolConfigOverride-Input"""

    tool_name: Annotated[
        str,
        Field(..., description="The name of the MCP tool"),
    ]
    force_pre_tool_speech: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `pre_tool_speech` instead. If set, overrides the "
                "server's force_pre_tool_speech setting for this tool."
            ),
        ),
        Mode("disabled"),
    ]
    pre_tool_speech: Annotated[
        Optional[PreToolSpeechMode],
        Field(
            None,
            description="If set, overrides the server's pre_tool_speech setting for this tool.",
        ),
    ]
    disable_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `interruption_mode` instead. If set, overrides the "
                "server's disable_interruptions setting for this tool."
            ),
        ),
        Mode("disabled"),
    ]
    interruption_mode: Annotated[
        Optional[ToolInterruptionMode],
        Field(
            None,
            description="If set, overrides the server's interruption_mode setting for this tool.",
        ),
    ]
    tool_call_sound: Annotated[
        Optional[McpToolConfigOverrideInputToolCallSound],
        Field(
            None,
            description=(
                "Overrides the server's tool_call_sound setting for this tool. A sound "
                "name plays that sound; 'off' overrides to no sound (silence); null "
                "means do not override (inherit the server default)."
            ),
        ),
    ]
    tool_call_sound_behavior: Annotated[
        Optional[ToolCallSoundBehavior],
        Field(
            None,
            description=(
                "If set, overrides the server's tool_call_sound_behavior setting for this tool"
            ),
        ),
    ]
    execution_mode: Annotated[
        Optional[ToolExecutionMode],
        Field(
            None, description="If set, overrides the server's execution_mode setting for this tool"
        ),
    ]
    response_timeout_secs: Annotated[
        Optional[int],
        Field(
            None,
            ge=5,
            le=300,
            description=(
                "If set, overrides the server's response timeout for this MCP tool (seconds)."
            ),
        ),
    ]
    assignments: Annotated[
        Optional[List[DynamicVariableAssignment]],
        Field(None, description="Dynamic variable assignments for this MCP tool"),
    ]
    input_overrides: Annotated[
        Optional[Dict[str, McpToolConfigOverrideInputInputOverrides]],
        Field(None, description="Mapping of json path to input override configuration"),
    ]
    response_mocks: Annotated[
        Optional[List[ToolResponseMockConfigInput]],
        Field(
            None,
            description=(
                "Mock responses with optional parameter conditions. Evaluated "
                "top-to-bottom; first match wins."
            ),
        ),
    ]


McpServerConfigInputAuthConnection = Union[AuthConnectionLocator, EnvironmentAuthConnectionLocator]


McpServerConfigInputRequestHeaders = Union[
    str, ConvAISecretLocator, ConvAIDynamicVariable, ConvAIEnvVarLocator
]


McpServerConfigInputRequestMeta = Union[
    str, int, float, bool, ConvAISecretLocator, ConvAIDynamicVariable, ConvAIEnvVarLocator
]


class ConvAIUserSecretDBModel(PackModel):
    """User-specific secret model that are not shared with other users in a workspace."""

    name: Annotated[
        str,
        Field(...),
    ]
    encrypted_value: Annotated[
        str,
        Field(...),
    ]
    nonce: Annotated[
        str,
        Field(...),
    ]
    id: Annotated[
        str,
        Field(...),
    ]


McpServerConfigInputSecretToken = Union[ConvAISecretLocator, ConvAIUserSecretDBModel]


McpServerConfigInputUrl = Union[str, ConvAISecretLocator]


class MCPServerConfigInput(PackModel):
    """MCPServerConfig-Input"""

    approval_policy: Annotated[
        Optional[MCPApprovalPolicy],
        Field(None, description="Defines the MCP server-level approval policy for tool execution."),
        Gloss("Defaults to `require_approval_all` when omitted."),
    ]
    tool_approval_hashes: Annotated[
        Optional[List[MCPToolApprovalHash]],
        Field(
            None,
            description=(
                "List of tool approval hashes for per-tool approval when "
                "approval_policy is REQUIRE_APPROVAL_PER_TOOL"
            ),
        ),
    ]
    transport: Annotated[
        Optional[MCPServerTransport],
        Field(None, description="The transport type used to connect to the MCP server"),
        Gloss("Defaults to `SSE` when omitted."),
    ]
    url: Annotated[
        McpServerConfigInputUrl,
        Field(
            ...,
            description=(
                "The URL of the MCP server, if this contains a secret please store as a"
                " workspace secret, otherwise store as a plain string. Must use https"
            ),
        ),
    ]
    secret_token: Annotated[
        Optional[McpServerConfigInputSecretToken],
        Field(
            None,
            description=(
                "The secret token (Authorization header) stored as a workspace secret "
                "or in-place secret"
            ),
        ),
    ]
    request_headers: Annotated[
        Optional[Dict[str, McpServerConfigInputRequestHeaders]],
        Field(None, description="The headers included in the request"),
    ]
    request_meta: Annotated[
        Optional[Dict[str, McpServerConfigInputRequestMeta]],
        Field(
            None,
            description=(
                "Entries sent in the MCP `_meta` field of tools/call requests. Values "
                "may be JSON scalars, or references to a workspace secret, dynamic "
                "variable, or environment variable resolved per call."
            ),
        ),
    ]
    auth_connection: Annotated[
        Optional[McpServerConfigInputAuthConnection],
        Field(
            None,
            description="Optional auth connection to use for authentication with this MCP server",
        ),
    ]
    name: Annotated[
        str,
        Field(...),
    ]
    description: Annotated[
        Optional[str],
        Field(None),
    ]
    force_pre_tool_speech: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `pre_tool_speech` instead. If true, all tools from "
                "this MCP server will require pre-tool execution speech."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    pre_tool_speech: Annotated[
        Optional[PreToolSpeechMode],
        Field(
            None,
            description=(
                "Controls whether the agent speaks before this tool is called. 'auto' "
                "(default) decides based on recent tool latency, 'force' always asks "
                "the agent to speak, 'off' fully opts out regardless of latency. "
                "Applies to every tool from this MCP server unless overridden per tool."
            ),
        ),
    ]
    disable_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "DEPRECATED: use `interruption_mode` instead. If true, the user will "
                "not be able to interrupt the agent while any tool from this MCP server"
                " is running."
            ),
        ),
        Mode("disabled"),
        Gloss("Defaults to `false` when omitted."),
    ]
    interruption_mode: Annotated[
        Optional[ToolInterruptionMode],
        Field(
            None,
            description=(
                "Controls whether the user can interrupt the agent around this tool "
                "call. 'allow' (default) lets the user interrupt at any time, "
                "'disable_during_tool' suppresses interruptions only while the tool is "
                "running, 'disable_during_tool_and_turn' suppresses interruptions while"
                " the tool runs and for the agent response that follows it. Applies to "
                "every tool from this MCP server unless overridden per tool."
            ),
        ),
    ]
    tool_call_sound: Annotated[
        Optional[ToolCallSoundType],
        Field(
            None,
            description=(
                "Predefined tool call sound type to play during tool execution for all "
                "tools from this MCP server"
            ),
        ),
    ]
    tool_call_sound_behavior: Annotated[
        Optional[ToolCallSoundBehavior],
        Field(
            None,
            description=(
                "Determines when the tool call sound should play for all tools from this MCP server"
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    execution_mode: Annotated[
        Optional[ToolExecutionMode],
        Field(
            None,
            description=(
                "Determines when and how all tools from this MCP server execute: "
                "'immediate' executes the tool right away when requested by the LLM, "
                "'post_tool_speech' waits for the agent to finish speaking before "
                "executing, 'async' runs the tool in the background without blocking - "
                "best for long-running operations."
            ),
        ),
        Gloss("Defaults to `immediate` when omitted."),
    ]
    response_timeout_secs: Annotated[
        Optional[int],
        Field(
            None,
            ge=5,
            le=300,
            description=(
                "The maximum time in seconds to wait for each MCP tool call to "
                "complete. Must be between 5 and 300 seconds (inclusive)."
            ),
        ),
        Gloss("Defaults to `30` when omitted."),
    ]
    tool_config_overrides: Annotated[
        Optional[List[MCPToolConfigOverrideInput]],
        Field(
            None,
            description=(
                "List of per-tool configuration overrides that override the "
                "server-level defaults for specific tools"
            ),
        ),
    ]
    disable_compression: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to disable HTTP compression for this MCP server. Enable this "
                "if the server does not support compressed responses."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class EnvironmentVariablesCreateRequestInlineString(PackModel):
    """CreateStringEnvironmentVariableRequest variant"""

    type: Annotated[
        Literal["string"],
        Field(..., description="Discriminator value: string"),
    ]
    label: Annotated[
        str,
        Field(..., description="Unique label for the environment variable."),
    ]
    values: Annotated[
        Dict[str, Annotated[str, Field(min_length=1)]],
        Field(..., description="Environment-specific values. Must include 'production' key."),
    ]


class EnvironmentVariableSecretValueRequest(PackModel):
    """EnvironmentVariableSecretValueRequest"""

    secret_id: Annotated[
        str,
        Field(...),
    ]


class EnvironmentVariablesCreateRequestInlineSecret(PackModel):
    """CreateSecretEnvironmentVariableRequest variant"""

    type: Annotated[
        Literal["secret"],
        Field(..., description="Discriminator value: secret"),
    ]
    label: Annotated[
        str,
        Field(..., description="Unique label for the environment variable."),
    ]
    values: Annotated[
        Dict[str, EnvironmentVariableSecretValueRequest],
        Field(
            ...,
            description="Environment-specific secret references. Must include 'production' key.",
        ),
    ]


class EnvironmentVariableAuthConnectionValueRequest(PackModel):
    """EnvironmentVariableAuthConnectionValueRequest"""

    auth_connection_id: Annotated[
        str,
        Field(...),
    ]


class EnvironmentVariablesCreateRequestInlineAuthConnection(PackModel):
    """CreateAuthConnectionEnvironmentVariableRequest variant"""

    type: Annotated[
        Literal["auth_connection"],
        Field(..., description="Discriminator value: auth_connection"),
    ]
    label: Annotated[
        str,
        Field(..., description="Unique label for the environment variable."),
    ]
    values: Annotated[
        Dict[str, EnvironmentVariableAuthConnectionValueRequest],
        Field(
            ...,
            description=(
                "Environment-specific auth connection references. Must include 'production' key."
            ),
        ),
    ]


class VoiceSettingsResponseModel(PackModel):
    """VoiceSettingsResponseModel"""

    stability: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Determines how stable the voice is and the randomness between each "
                "generation. Lower values introduce broader emotional range for the "
                "voice. Higher values can result in a monotonous voice with limited "
                "emotion."
            ),
        ),
        Gloss("Defaults to `0.5` when omitted."),
    ]
    use_speaker_boost: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "This setting boosts the similarity to the original speaker. Using this"
                " setting requires a slightly higher computational load, which in turn "
                "increases latency."
            ),
        ),
        Gloss("Defaults to `true` when omitted."),
    ]
    similarity_boost: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Determines how closely the AI should adhere to the original voice when"
                " attempting to replicate it."
            ),
        ),
        Gloss("Defaults to `0.75` when omitted."),
    ]
    style: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "Determines the style exaggeration of the voice. This setting attempts "
                "to amplify the style of the original speaker. It does consume "
                "additional computational resources and might increase latency if set "
                "to anything other than 0."
            ),
        ),
        Gloss("Defaults to `0` when omitted."),
    ]
    speed: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "Adjusts the speed of the voice. A value of 1.0 is the default speed, "
                "while values less than 1.0 slow down the speech, and values greater "
                "than 1.0 speed it up."
            ),
        ),
    ]
    clone_strength: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Controls how closely the voice matches the professional voice clone "
                "samples, from 0 (low) to 1 (high). We recommend 0 for most use cases. "
                "Increase this value only if you experience issues with the default "
                "settings. Only applies to professional voice clones fine-tuned for the"
                " selected v4 model."
            ),
        ),
    ]


class PronunciationDictionaryVersionLocatorRequestModel(PackModel):
    """PronunciationDictionaryVersionLocatorRequestModel"""

    pronunciation_dictionary_id: Annotated[
        str,
        Field(..., description="The ID of the pronunciation dictionary."),
    ]
    version_id: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "The ID of the version of the pronunciation dictionary. If not "
                "provided, the latest version will be used."
            ),
        ),
    ]


class TimeRange(PackModel):
    """TimeRange"""

    start_ms: Annotated[
        int,
        Field(...),
    ]
    end_ms: Annotated[
        int,
        Field(...),
    ]


class SectionSource(PackModel):
    """SectionSource"""

    song_id: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=100,
            description=(
                "The ID of the song to source the section from. You can find the song "
                "ID in the response headers when you generate a song."
            ),
        ),
    ]
    range: Annotated[
        TimeRange,
        Field(..., description="The range to extract from the source song."),
    ]
    negative_ranges: Annotated[
        Optional[List[TimeRange]],
        Field(None, description="The ranges to exclude from the 'range'."),
    ]


class SongSection(PackModel):
    """SongSection"""

    section_name: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=100,
            description="The name of the section. Must be between 1 and 100 characters.",
        ),
    ]
    positive_local_styles: Annotated[
        List[str],
        Field(
            ...,
            description=(
                "The styles and musical directions that should be present in this "
                "section. Use English language for best result."
            ),
        ),
    ]
    negative_local_styles: Annotated[
        List[str],
        Field(
            ...,
            description=(
                "The styles and musical directions that should not be present in this "
                "section. Use English language for best result."
            ),
        ),
    ]
    duration_ms: Annotated[
        int,
        Field(
            ...,
            ge=3000,
            le=120000,
            description=(
                "The duration of the section in milliseconds. Must be between 3000ms and 120000ms."
            ),
        ),
    ]
    lines: Annotated[
        List[Annotated[str, Field(max_length=200)]],
        Field(
            ...,
            description=(
                "The lyrics of the section. Max 30 lines per section and max 200 "
                "characters per line."
            ),
        ),
    ]
    source_from: Annotated[
        Optional[SectionSource],
        Field(
            None, description="Optional source to extract the section from. Used for inpainting."
        ),
    ]


class MusicPrompt(PackModel):
    """Composition plan for the `music_v1` model. Using this field with any other model will result in an error."""

    positive_global_styles: Annotated[
        List[str],
        Field(
            ...,
            description=(
                "The styles and musical directions that should be present in the entire"
                " song. Use English language for best result."
            ),
        ),
    ]
    negative_global_styles: Annotated[
        List[str],
        Field(
            ...,
            description=(
                "The styles and musical directions that should not be present in the "
                "entire song. Use English language for best result."
            ),
        ),
    ]
    sections: Annotated[
        List[SongSection],
        Field(..., description="The sections of the song."),
    ]


class AudioRefChunk(PackModel):
    """AudioRefChunk"""

    song_id: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=100,
            description=(
                "The ID of the song to source the chunk from. You can find the song ID "
                "in the response headers when you generate a song."
            ),
        ),
    ]
    range: Annotated[
        TimeRange,
        Field(..., description="The time range to extract from the song."),
    ]


ConditionStrength = Literal["low", "medium", "high", "xhigh"]


GenerationChunkInputContextAdherence = ContentThresholdGuardrailThreshold1


class GenerationChunkInput(PackModel):
    """GenerationChunk-Input"""

    text: Annotated[
        str,
        Field(
            ...,
            max_length=6132,
            description=(
                "The text config to be generated for this chunk. Can contain an "
                "optional section name in square brackets at the beginning, e.g. [Verse"
                " 1], lyrics lines, and inline directions in curly braces, e.g. "
                "{scratching}. Section names must be between 1 and 100 characters. At "
                "most 30 lines are allowed, each at most 200 characters."
            ),
        ),
    ]
    duration_ms: Annotated[
        int,
        Field(
            ...,
            ge=3000,
            le=120000,
            description=(
                "The duration of the chunk in milliseconds. Must be between 3000ms and 120000ms."
            ),
        ),
    ]
    positive_styles: Annotated[
        List[str],
        Field(
            ...,
            description=(
                "The styles and musical directions that should be present in this "
                "chunk. Use English language for best results. The styles for the first"
                " chunk are the most important as they set the overall tone and genre. "
                "Styles for subsequent chunks can be used to add nuance, progression, "
                "emphasis, or change the direction of the song. Aim to have at least "
                "6-7 styles in early chunks until the direction is established. Generic"
                " styles like 'great production quality' are good default styles to "
                "append to the list."
            ),
        ),
    ]
    negative_styles: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "The styles and musical directions that should not be present in this "
                "chunk. Use English language for best results. Leaving empty is a good "
                "default, only use this field if you want to explicitly avoid a "
                "particular style or direction."
            ),
        ),
    ]
    context_adherence: Annotated[
        Optional[GenerationChunkInputContextAdherence],
        Field(
            None,
            description=(
                "How much the model adheres to the context of its surrounding chunks. "
                "Low adherence means the model can deviate from the context and be more"
                " creative. High adherence means the model will be more consistent with"
                " the context."
            ),
        ),
        Gloss("Defaults to `high` when omitted."),
    ]
    conditioning_ref: Annotated[
        Optional[AudioRefChunk],
        Field(
            None,
            description=(
                "The audio reference to condition the generation on. The first chunk is"
                " the most important as it will influence the generation of all "
                "subsequent chunks. Thus, if you want to apply conditioning to the "
                "entire song, start conditioning from the first chunk."
            ),
        ),
    ]
    condition_strength: Annotated[
        Optional[ConditionStrength],
        Field(
            None,
            description=(
                "How strongly the model adheres to the conditioning reference. Low "
                "strength means the model will be more creative and deviate from the "
                "reference. High strength means the model will be more consistent with "
                "the reference."
            ),
        ),
    ]


CompositionPlanChunksItems = Union[GenerationChunkInput, AudioRefChunk]


class CompositionPlan(PackModel):
    """Composition plan for the `music_v2` and `music_v2_5` models. Using this field with any other model will result in an error."""

    chunks: Annotated[
        List[CompositionPlanChunksItems],
        Field(..., description="The chunks that make up the generation."),
    ]


SpeechEngineConfigRequestHeaders = Union[str, ConvAISecretLocator, ConvAIDynamicVariable]


class SpeechEngineAuthConfig(PackModel):
    """SpeechEngineAuthConfig"""

    enable_auth: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If true, starting a conversation with the speech engine requires a "
                "signed URL or token from an authorized caller, rather than only its ID"
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class SpeechEngineConfig(PackModel):
    """SpeechEngineConfig"""

    ws_url: Annotated[
        str,
        Field(..., description="The WebSocket URL for the transcript server"),
    ]
    request_headers: Annotated[
        Optional[Dict[str, SpeechEngineConfigRequestHeaders]],
        Field(None, description="Headers to include in the WebSocket connection request"),
    ]


class BaseTurnConfig(PackModel):
    """BaseTurnConfig"""

    turn_timeout: Annotated[
        Optional[float],
        Field(
            None, description="Maximum wait time for the user's reply before re-engaging the user"
        ),
        Gloss("Defaults to `7` when omitted."),
    ]
    initial_wait_time: Annotated[
        Optional[float],
        Field(
            None,
            description=(
                "How long the agent will wait for the user to start the conversation if"
                " the first message is empty. If not set, uses the regular "
                "turn_timeout."
            ),
        ),
    ]
    silence_end_call_timeout: Annotated[
        Optional[float],
        Field(
            None,
            description="Maximum wait time since the user last spoke before terminating the call",
        ),
        Gloss("Defaults to `-1` when omitted."),
    ]
    turn_eagerness: Annotated[
        Optional[TurnEagerness],
        Field(
            None,
            description=(
                "Controls how eager the agent is to respond. Low = less eager (waits "
                "longer), Standard = default eagerness, High = more eager (responds "
                "sooner)"
            ),
        ),
    ]
    spelling_patience: Annotated[
        Optional[SpellingPatience],
        Field(
            None,
            description=(
                "Controls if the agent should be more patient when user is spelling "
                "numbers and named entities. Auto = model based, Off = never wait extra"
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    speculative_turn: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, starts generating LLM responses during silence before "
                "full turn confidence is reached, reducing perceived latency. May "
                "increase LLM costs."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    retranscribe_on_turn_timeout: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, if VAD detects no speech, attempts to re-transcribe "
                "accumulated audio at turn timeout. Disables silence discount billing "
                "while enabled for the active agent or workflow node."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    turn_model: Annotated[
        Optional[TurnModel],
        Field(None, description="Version of the turn detection model to use."),
        Gloss("Defaults to `turn_v3` when omitted."),
    ]
    interruption_ignore_terms: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "List of terms that should not trigger an interruption when spoken by "
                "the user (e.g. 'gotcha', 'understood'). Uses case-insensitive exact "
                "matching."
            ),
        ),
    ]
    interruption_ignore_term_languages: Annotated[
        Optional[List[str]],
        Field(
            None,
            description=(
                "Language codes for which preset ignore-term categories have been "
                "activated. Stored explicitly so display is not inferred from term "
                "overlap."
            ),
        ),
    ]
    merge_with_default_ignore_terms: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When enabled, the curated default terms for "
                "interruption_ignore_term_languages are used in addition to "
                "interruption_ignore_terms."
            ),
        ),
    ]
    transcribe_on_disabled_interruptions: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "When interruptions are disabled, still transcribe what the user says "
                "so it can carry into the next turn. When off, user speech during a "
                "non-interruptible turn is ignored and won't trigger a turn."
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]


class SpeechEngineConversationInitiationClientDataConfig(PackModel):
    """SpeechEngineConversationInitiationClientDataConfig"""

    first_message: Annotated[
        Optional[bool],
        Field(None, description="Whether the first message can be overridden by the client"),
        Gloss("Defaults to `false` when omitted."),
    ]


class DuplicateSpeechEngineRequest(PackModel):
    """DuplicateSpeechEngineRequest"""

    name: Annotated[
        Optional[str],
        Field(
            None, description="Name for the duplicated speech engine. Defaults to the source name."
        ),
    ]


class DialogueInput(PackModel):
    """DialogueInput"""

    text: Annotated[
        str,
        Field(..., description="The text to be converted into speech."),
    ]
    voice_id: Annotated[
        str,
        Field(..., description="The ID of the voice to be used for the generation."),
    ]


class ToDialogueSettingsResponseModel(PackModel):
    """ToDialogueSettingsResponseModel"""

    stability: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Determines how stable the voice is and the randomness between each "
                "generation. Lower values introduce broader emotional range for the "
                "voice. Higher values can result in a monotonous voice with limited "
                "emotion."
            ),
        ),
        Gloss("Defaults to `0.5` when omitted."),
    ]
    similarity: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Determines how strongly the model is guided while generating. Higher "
                "values make the model adhere more closely to the voice, at the cost of"
                " variation. Not supported by every model."
            ),
        ),
        Gloss("Defaults to `0.75` when omitted."),
    ]
    clone_strength: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "Controls how closely the voice matches the professional voice clone "
                "samples, from 0 (low) to 1 (high). We recommend 0 for most use cases. "
                "Increase this value only if you experience issues with the default "
                "settings. Only applies to professional voice clones fine-tuned for the"
                " selected v4 model."
            ),
        ),
    ]


class VoiceSettings(PackModel):
    """VoiceSettings"""

    cloning_strength: Annotated[
        Optional[int],
        Field(
            None,
            ge=0,
            le=10,
            description="How strongly the dubbed speakers clone the source voices, 0 to 10.",
        ),
        Gloss("Defaults to `7` when omitted."),
    ]


class DubbingSegmentUpdateRequest(PackModel):
    """A partial update to a source segment; omitted fields are left unchanged."""

    text: Annotated[
        Optional[str],
        Field(None, description="New text for the segment."),
    ]
    speaker_id: Annotated[
        Optional[str],
        Field(None, description="New speaker ID for the segment."),
    ]
    start_s: Annotated[
        Optional[float],
        Field(None, description="New start time, in seconds."),
    ]
    end_s: Annotated[
        Optional[float],
        Field(None, description="New end time, in seconds."),
    ]


class DubbingTargetSegmentUpdateRequest(PackModel):
    """A partial edit to a target segment. An omitted field is left unchanged; a provided `null`
    clears it (see each field for what clearing means).
    """

    translation: Annotated[
        Optional[str],
        Field(
            None, description="New translated text, or null to mark the segment for re-translation."
        ),
    ]


class PronunciationDictionaryAliasRuleRequestModel(PackModel):
    """PronunciationDictionaryAliasRuleRequestModel"""

    string_to_replace: Annotated[
        str,
        Field(..., description="The string to replace. Must be a non-empty string."),
    ]
    case_sensitive: Annotated[
        Optional[bool],
        Field(None, description="Whether the rule should match case-sensitively."),
        Gloss("Defaults to `true` when omitted."),
    ]
    word_boundaries: Annotated[
        Optional[bool],
        Field(None, description="Whether the rule should only match at word boundaries."),
        Gloss("Defaults to `true` when omitted."),
    ]
    type: Annotated[
        Literal["alias"],
        Field(..., description="The type of the rule."),
    ]
    alias: Annotated[
        str,
        Field(..., description="The alias for the string to be replaced."),
    ]


class PronunciationDictionaryPhonemeRuleRequestModel(PackModel):
    """PronunciationDictionaryPhonemeRuleRequestModel"""

    string_to_replace: Annotated[
        str,
        Field(..., description="The string to replace. Must be a non-empty string."),
    ]
    case_sensitive: Annotated[
        Optional[bool],
        Field(None, description="Whether the rule should match case-sensitively."),
        Gloss("Defaults to `true` when omitted."),
    ]
    word_boundaries: Annotated[
        Optional[bool],
        Field(None, description="Whether the rule should only match at word boundaries."),
        Gloss("Defaults to `true` when omitted."),
    ]
    type: Annotated[
        Literal["phoneme"],
        Field(..., description="The type of the rule."),
    ]
    phoneme: Annotated[
        str,
        Field(..., description="The phoneme rule."),
    ]
    alphabet: Annotated[
        str,
        Field(..., description="The alphabet to use with the phoneme rule."),
    ]


InlineAudioReferenceMimeType = Literal["audio/mpeg", "audio/wav"]


class AudioReferenceInlineBase64(PackModel):
    """Audio passed inline as base64. The audio is stored as an ephemeral
    asset with no guaranteed retention: it may be deleted at any time after
    the generation completes. To keep an input and reuse it across
    generations, upload it via the assets API (`POST /v1/assets`) and pass
    an `asset` reference instead.
    """

    type: Annotated[
        Literal["inline_base64"],
        Field(...),
    ]
    content_base64: Annotated[
        str,
        Field(
            ...,
            max_length=34952536,
            description=(
                "The media file's bytes, base64-encoded (standard alphabet). Up to 25MB decoded."
            ),
        ),
    ]
    mime_type: Annotated[
        InlineAudioReferenceMimeType,
        Field(..., description="The MIME type of the encoded audio."),
    ]


class ImageReferenceAsset(PackModel):
    """An asset uploaded via the assets API."""

    type: Annotated[
        Literal["asset"],
        Field(..., description="Discriminator value: asset"),
    ]
    asset_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of an asset uploaded via the assets API (`POST /v1/assets`), as"
                " returned in that response's `asset_id`."
            ),
        ),
    ]


class ImageReferenceGeneration(PackModel):
    """The output of a prior generation on this API."""

    type: Annotated[
        Literal["generation"],
        Field(..., description="Discriminator value: generation"),
    ]
    generation_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of the generation whose output to use, as returned when the "
                "generation was created."
            ),
        ),
    ]


AudioReference = Union[ImageReferenceAsset, ImageReferenceGeneration, AudioReferenceInlineBase64]


InlineImageReferenceMimeType = Literal[
    "image/jpeg", "image/png", "image/webp", "image/heic", "image/heif"
]


class ImageReferenceInlineBase64(PackModel):
    """An image passed inline as base64. The image is stored as an ephemeral
    asset with no guaranteed retention: it may be deleted at any time after
    the generation completes. To keep an input and reuse it across
    generations, upload it via the assets API (`POST /v1/assets`) and pass
    an `asset` reference instead.
    """

    type: Annotated[
        Literal["inline_base64"],
        Field(...),
    ]
    content_base64: Annotated[
        str,
        Field(
            ...,
            max_length=34952536,
            description=(
                "The media file's bytes, base64-encoded (standard alphabet). Up to 25MB decoded."
            ),
        ),
    ]
    mime_type: Annotated[
        InlineImageReferenceMimeType,
        Field(..., description="The MIME type of the encoded image."),
    ]


ImageReference = Union[ImageReferenceAsset, ImageReferenceGeneration, ImageReferenceInlineBase64]


VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2AspectRatio = Literal[
    "auto", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16"
]


VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2Resolution = Literal[
    "480p", "720p", "1080p", "4k"
]


VideoReferenceDiscriminatorMappingInlineBase64MimeType = Literal[
    "video/mp4", "video/quicktime", "video/webm"
]


class VideoReferenceInlineBase64(PackModel):
    """A video passed inline as base64. The video is stored as an ephemeral
    asset with no guaranteed retention: it may be deleted at any time after
    the generation completes. To keep an input and reuse it across
    generations, upload it via the assets API (`POST /v1/assets`) and pass
    an `asset` reference instead.
    """

    type: Annotated[
        Literal["inline_base64"],
        Field(..., description="Discriminator value: inline_base64"),
    ]
    content_base64: Annotated[
        str,
        Field(
            ...,
            max_length=34952536,
            description=(
                "The media file's bytes, base64-encoded (standard alphabet). Up to 25MB decoded."
            ),
        ),
    ]
    mime_type: Annotated[
        VideoReferenceDiscriminatorMappingInlineBase64MimeType,
        Field(..., description="The MIME type of the encoded video."),
    ]


VideoReference = Union[ImageReferenceAsset, ImageReferenceGeneration, VideoReferenceInlineBase64]


class WebhookTargetAll(PackModel):
    """Deliver the result to all of the workspace's configured flows webhooks."""

    type: Annotated[
        Literal["all"],
        Field(
            ..., description="Send the result to all of the workspace's configured flows webhooks."
        ),
    ]


class WebhookTargetIds(PackModel):
    """Deliver the result to specific configured flows webhooks."""

    type: Annotated[
        Literal["ids"],
        Field(..., description="Send the result to the listed flows webhooks."),
    ]
    ids: Annotated[
        List[str],
        Field(
            ...,
            description=(
                "The IDs of the workspace flows webhooks to deliver the result to. Each"
                " must be one of the workspace's configured flows webhooks."
            ),
        ),
    ]


WebhookTarget = Union[WebhookTargetAll, WebhookTargetIds]


class VideoGenerationRequestBytedanceSeedanceV2(PackModel):
    """Request body for the ByteDance Seedance 2.0 video model.

    ByteDance models are disabled by default and require explicit approval
    before use. Contact support to request access.
    """

    model_id_: Annotated[
        Literal["bytedance-seedance-v2"],
        Field(..., description="Discriminator value: bytedance-seedance-v2"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the video to generate."),
    ]
    aspect_ratio: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2AspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output video. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    duration_secs: Annotated[
        Optional[int],
        Field(None, ge=4, le=15, description="The duration of the output video in seconds."),
        Gloss("Defaults to `5` when omitted."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "A seed for reproducible generation: the same seed and inputs give "
                "similar output across generations. Omit for random."
            ),
        ),
    ]
    generate_audio: Annotated[
        Optional[bool],
        Field(None, description="Whether to generate audio with the video."),
        Gloss("Defaults to `true` when omitted."),
    ]
    start_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's first frame."),
    ]
    end_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's last frame."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(
            None,
            description=(
                "Up to 9 reference images to draw subjects from. Cannot be combined "
                "with `start_frame`/`end_frame`."
            ),
        ),
    ]
    videos: Annotated[
        Optional[List[VideoReference]],
        Field(
            None,
            description=(
                "Up to 3 reference videos to draw subjects or motion from. Cannot be "
                "combined with `start_frame`/`end_frame`."
            ),
        ),
    ]
    audios: Annotated[
        Optional[List[AudioReference]],
        Field(
            None,
            description=(
                "Up to 3 reference audios, e.g. for lipsync. Requires at least one of "
                "`images` or `videos`, and cannot be combined with "
                "`start_frame`/`end_frame`."
            ),
        ),
    ]
    resolution: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2Resolution],
        Field(None, description="The resolution of the output video."),
        Gloss("Defaults to `720p` when omitted."),
    ]


VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2FastAspectRatio = (
    VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2AspectRatio
)


VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2FastResolution = Literal[
    "480p", "720p"
]


class VideoGenerationRequestBytedanceSeedanceV2Fast(PackModel):
    """Request body for the ByteDance Seedance 2.0 Fast video model.

    ByteDance models are disabled by default and require explicit approval
    before use. Contact support to request access.
    """

    model_id_: Annotated[
        Literal["bytedance-seedance-v2-fast"],
        Field(..., description="Discriminator value: bytedance-seedance-v2-fast"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the video to generate."),
    ]
    aspect_ratio: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2FastAspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output video. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    duration_secs: Annotated[
        Optional[int],
        Field(None, ge=4, le=15, description="The duration of the output video in seconds."),
        Gloss("Defaults to `5` when omitted."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "A seed for reproducible generation: the same seed and inputs give "
                "similar output across generations. Omit for random."
            ),
        ),
    ]
    generate_audio: Annotated[
        Optional[bool],
        Field(None, description="Whether to generate audio with the video."),
        Gloss("Defaults to `true` when omitted."),
    ]
    start_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's first frame."),
    ]
    end_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's last frame."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(
            None,
            description=(
                "Up to 9 reference images to draw subjects from. Cannot be combined "
                "with `start_frame`/`end_frame`."
            ),
        ),
    ]
    videos: Annotated[
        Optional[List[VideoReference]],
        Field(
            None,
            description=(
                "Up to 3 reference videos to draw subjects or motion from. Cannot be "
                "combined with `start_frame`/`end_frame`."
            ),
        ),
    ]
    audios: Annotated[
        Optional[List[AudioReference]],
        Field(
            None,
            description=(
                "Up to 3 reference audios, e.g. for lipsync. Requires at least one of "
                "`images` or `videos`, and cannot be combined with "
                "`start_frame`/`end_frame`."
            ),
        ),
    ]
    resolution: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2FastResolution],
        Field(None, description="The resolution of the output video."),
        Gloss("Defaults to `720p` when omitted."),
    ]


VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2MiniAspectRatio = (
    VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2AspectRatio
)


VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2MiniResolution = Literal[
    "480p", "720p"
]


class VideoGenerationRequestBytedanceSeedanceV2Mini(PackModel):
    """Request body for the ByteDance Seedance 2.0 Mini video model.

    ByteDance models are disabled by default and require explicit approval
    before use. Contact support to request access.
    """

    model_id_: Annotated[
        Literal["bytedance-seedance-v2-mini"],
        Field(..., description="Discriminator value: bytedance-seedance-v2-mini"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the video to generate."),
    ]
    aspect_ratio: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2MiniAspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output video. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    duration_secs: Annotated[
        Optional[int],
        Field(None, ge=4, le=15, description="The duration of the output video in seconds."),
        Gloss("Defaults to `5` when omitted."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "A seed for reproducible generation: the same seed and inputs give "
                "similar output across generations. Omit for random."
            ),
        ),
    ]
    generate_audio: Annotated[
        Optional[bool],
        Field(None, description="Whether to generate audio with the video."),
        Gloss("Defaults to `true` when omitted."),
    ]
    start_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's first frame."),
    ]
    end_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's last frame."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(
            None,
            description=(
                "Up to 9 reference images to draw subjects from. Cannot be combined "
                "with `start_frame`/`end_frame`."
            ),
        ),
    ]
    videos: Annotated[
        Optional[List[VideoReference]],
        Field(
            None,
            description=(
                "Up to 3 reference videos to draw subjects or motion from. Cannot be "
                "combined with `start_frame`/`end_frame`."
            ),
        ),
    ]
    audios: Annotated[
        Optional[List[AudioReference]],
        Field(
            None,
            description=(
                "Up to 3 reference audios, e.g. for lipsync. Requires at least one of "
                "`images` or `videos`, and cannot be combined with "
                "`start_frame`/`end_frame`."
            ),
        ),
    ]
    resolution: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2MiniResolution],
        Field(None, description="The resolution of the output video."),
        Gloss("Defaults to `720p` when omitted."),
    ]


VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV25AspectRatio = (
    VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV2AspectRatio
)


VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV25Resolution = Literal[
    "480p", "720p", "1080p"
]


class VideoGenerationRequestBytedanceSeedanceV25(PackModel):
    """Request body for the ByteDance Seedance 2.5 video model.

    Diverges from the Seedance 2.0 public shape: no 4K, durations up to 30s,
    larger reference caps, audio-only input allowed, and no ``seed`` (Ark
    tolerates it but does not honour it).

    ByteDance models are disabled by default and require explicit approval
    before use. Contact support to request access.
    """

    model_id_: Annotated[
        Literal["bytedance-seedance-v2.5"],
        Field(..., description="Discriminator value: bytedance-seedance-v2.5"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the video to generate."),
    ]
    aspect_ratio: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV25AspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output video. With `auto`, the model picks an "
                "aspect ratio based on the inputs. First-frame / first-and-last-frame "
                "tasks always use `auto`."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    resolution: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingBytedanceSeedanceV25Resolution],
        Field(None, description="The resolution of the output video."),
        Gloss("Defaults to `720p` when omitted."),
    ]
    duration_secs: Annotated[
        Optional[int],
        Field(None, ge=4, le=30, description="The duration of the output video in seconds."),
        Gloss("Defaults to `5` when omitted."),
    ]
    generate_audio: Annotated[
        Optional[bool],
        Field(None, description="Whether to generate audio with the video."),
        Gloss("Defaults to `true` when omitted."),
    ]
    start_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's first frame."),
    ]
    end_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's last frame."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(
            None,
            description=(
                "Up to 30 reference images to draw subjects from. Cannot be combined "
                "with `start_frame`/`end_frame`."
            ),
        ),
    ]
    videos: Annotated[
        Optional[List[VideoReference]],
        Field(
            None,
            description=(
                "Up to 10 reference videos to draw subjects or motion from. Cannot be "
                "combined with `start_frame`/`end_frame`."
            ),
        ),
    ]
    audios: Annotated[
        Optional[List[AudioReference]],
        Field(
            None,
            description=(
                "Up to 10 reference audios, e.g. for lipsync. Cannot be combined with "
                "`start_frame`/`end_frame`."
            ),
        ),
    ]


VideoGenerationRequestDiscriminatorMappingCreatifyAuroraResolution = Literal["480p", "720p"]


class VideoGenerationRequestCreatifyAurora(PackModel):
    """Request body for the Creatify Aurora lipsync video model."""

    model_id_: Annotated[
        Literal["creatify-aurora"],
        Field(..., description="Discriminator value: creatify-aurora"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    image: Annotated[
        ImageReference,
        Field(..., description="The image of the character to animate."),
    ]
    audio: Annotated[
        AudioReference,
        Field(..., description="The speech audio to drive the character's lip movements."),
    ]
    resolution: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingCreatifyAuroraResolution],
        Field(None, description="The resolution of the output video."),
        Gloss("Defaults to `720p` when omitted."),
    ]
    guidance_scale: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=5,
            description=(
                "How strongly the generation adheres to the input image. Omit to use "
                "the model's default."
            ),
        ),
    ]
    audio_guidance_scale: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=5,
            description=(
                "How strongly the lip movements adhere to the audio. Omit to use the "
                "model's default."
            ),
        ),
    ]


VeoImageReferenceRole = Literal["subject", "style"]


class VeoImageReference(PackModel):
    """A reference image guiding a Veo generation, with its role."""

    image: Annotated[
        ImageReference,
        Field(..., description="The reference image."),
    ]
    role: Annotated[
        VeoImageReferenceRole,
        Field(
            ...,
            description=(
                "How the model uses the image: `subject` places its subject or scene "
                "elements into the video; `style` transfers its visual style."
            ),
        ),
    ]


VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001AspectRatio = Literal["16:9", "9:16"]


VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001DurationSecs = Literal["4", "6", "8"]


VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001Resolution = Literal[
    "720p", "1080p", "4K"
]


class VideoGenerationRequestVeo31FastGenerate001(PackModel):
    """Request body for the Google Veo 3.1 Fast video model."""

    model_id_: Annotated[
        Literal["veo-3.1-fast-generate-001"],
        Field(..., description="Discriminator value: veo-3.1-fast-generate-001"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the video to generate."),
    ]
    negative_prompt: Annotated[
        Optional[str],
        Field(None, description="A text description of what the video should avoid."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "A seed for reproducible generation: the same seed and inputs give "
                "similar output across generations. Omit for random."
            ),
        ),
    ]
    enhance_prompt: Annotated[
        Optional[bool],
        Field(None, description="Whether the model may rewrite the prompt to improve results."),
        Gloss("Defaults to `true` when omitted."),
    ]
    duration_secs: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001DurationSecs],
        Field(None, description="The duration of the output video in seconds."),
        Gloss("Defaults to `8` when omitted."),
    ]
    aspect_ratio: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001AspectRatio],
        Field(None, description="The aspect ratio of the output video."),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    resolution: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001Resolution],
        Field(None, description="The resolution of the output video."),
        Gloss("Defaults to `720p` when omitted."),
    ]
    generate_audio: Annotated[
        Optional[bool],
        Field(None, description="Whether to generate audio with the video."),
        Gloss("Defaults to `true` when omitted."),
    ]
    start_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's first frame."),
    ]
    end_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's last frame."),
    ]
    images: Annotated[
        Optional[List[VeoImageReference]],
        Field(
            None,
            description=(
                "Up to 3 reference images to draw subjects or style from. Cannot be "
                "combined with `start_frame`/`end_frame`, and requires the 8-second "
                "duration."
            ),
        ),
    ]


VideoGenerationRequestDiscriminatorMappingVeo31Generate001AspectRatio = Literal["16:9", "9:16"]


VideoGenerationRequestDiscriminatorMappingVeo31Generate001DurationSecs = (
    VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001DurationSecs
)


VideoGenerationRequestDiscriminatorMappingVeo31Generate001Resolution = (
    VideoGenerationRequestDiscriminatorMappingVeo31FastGenerate001Resolution
)


class VideoGenerationRequestVeo31Generate001(PackModel):
    """Request body for the Google Veo 3.1 video model."""

    model_id_: Annotated[
        Literal["veo-3.1-generate-001"],
        Field(..., description="Discriminator value: veo-3.1-generate-001"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the video to generate."),
    ]
    negative_prompt: Annotated[
        Optional[str],
        Field(None, description="A text description of what the video should avoid."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "A seed for reproducible generation: the same seed and inputs give "
                "similar output across generations. Omit for random."
            ),
        ),
    ]
    enhance_prompt: Annotated[
        Optional[bool],
        Field(None, description="Whether the model may rewrite the prompt to improve results."),
        Gloss("Defaults to `true` when omitted."),
    ]
    duration_secs: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingVeo31Generate001DurationSecs],
        Field(None, description="The duration of the output video in seconds."),
        Gloss("Defaults to `8` when omitted."),
    ]
    aspect_ratio: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingVeo31Generate001AspectRatio],
        Field(None, description="The aspect ratio of the output video."),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    resolution: Annotated[
        Optional[VideoGenerationRequestDiscriminatorMappingVeo31Generate001Resolution],
        Field(None, description="The resolution of the output video."),
        Gloss("Defaults to `720p` when omitted."),
    ]
    generate_audio: Annotated[
        Optional[bool],
        Field(None, description="Whether to generate audio with the video."),
        Gloss("Defaults to `true` when omitted."),
    ]
    start_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's first frame."),
    ]
    end_frame: Annotated[
        Optional[ImageReference],
        Field(None, description="The image to use as the video's last frame."),
    ]
    images: Annotated[
        Optional[List[VeoImageReference]],
        Field(
            None,
            description=(
                "Up to 3 reference images to draw subjects or style from. Cannot be "
                "combined with `start_frame`/`end_frame`, and requires the 8-second "
                "duration."
            ),
        ),
    ]


ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5LiteAspectRatio = Literal[
    "auto", "1:1", "3:4", "16:9", "4:3", "9:16"
]


ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5LiteResolution = Literal["2K", "3K"]


class ImageGenerationRequestBytedanceSeedream5Lite(PackModel):
    """Request body for the ByteDance Seedream 5.0 Lite image model.

    ByteDance models are disabled by default and require explicit approval
    before use. Contact support to request access.
    """

    model_id_: Annotated[
        Literal["bytedance-seedream-5-lite"],
        Field(..., description="Discriminator value: bytedance-seedream-5-lite"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 10 reference images to edit or draw from."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5LiteAspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output image. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "A seed for reproducible generation: the same seed and inputs give "
                "similar output across generations. Omit for random."
            ),
        ),
    ]
    resolution: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5LiteResolution],
        Field(None, description="The resolution of the output image."),
        Gloss("Defaults to `2K` when omitted."),
    ]


ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5ProAspectRatio = (
    ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5LiteAspectRatio
)


ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5ProResolution = Literal["1K", "2K"]


class ImageGenerationRequestBytedanceSeedream5Pro(PackModel):
    """Request body for the ByteDance Seedream 5.0 Pro image model.

    ByteDance models are disabled by default and require explicit approval
    before use. Contact support to request access.
    """

    model_id_: Annotated[
        Literal["bytedance-seedream-5-pro"],
        Field(..., description="Discriminator value: bytedance-seedream-5-pro"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 10 reference images to edit or draw from."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5ProAspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output image. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    seed: Annotated[
        Optional[int],
        Field(
            None,
            description=(
                "A seed for reproducible generation: the same seed and inputs give "
                "similar output across generations. Omit for random."
            ),
        ),
    ]
    resolution: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingBytedanceSeedream5ProResolution],
        Field(None, description="The resolution of the output image."),
        Gloss("Defaults to `2K` when omitted."),
    ]


ImageGenerationRequestDiscriminatorMappingGemini25FlashImageAspectRatio = Literal[
    "auto", "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"
]


class ImageGenerationRequestGemini25FlashImage(PackModel):
    """Request body for the Google Gemini 2.5 Flash image model."""

    model_id_: Annotated[
        Literal["gemini-2.5-flash-image"],
        Field(..., description="Discriminator value: gemini-2.5-flash-image"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 5 reference images to edit or draw from."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGemini25FlashImageAspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output image. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]


ImageGenerationRequestDiscriminatorMappingGemini3ProImageAspectRatio = (
    ImageGenerationRequestDiscriminatorMappingGemini25FlashImageAspectRatio
)


ImageGenerationRequestDiscriminatorMappingGemini3ProImageResolution = Literal["1K", "2K", "4K"]


class ImageGenerationRequestGemini3ProImage(PackModel):
    """Request body for the Google Gemini 3 Pro image model."""

    model_id_: Annotated[
        Literal["gemini-3-pro-image"],
        Field(..., description="Discriminator value: gemini-3-pro-image"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 10 reference images to edit or draw from."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGemini3ProImageAspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output image. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    resolution: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGemini3ProImageResolution],
        Field(None, description="The resolution of the output image."),
        Gloss("Defaults to `1K` when omitted."),
    ]


ImageGenerationRequestDiscriminatorMappingGemini31FlashImageAspectRatio = Literal[
    "auto",
    "1:1",
    "2:3",
    "3:2",
    "3:4",
    "4:3",
    "4:5",
    "5:4",
    "9:16",
    "16:9",
    "21:9",
    "1:4",
    "4:1",
    "1:8",
    "8:1",
]


ImageGenerationRequestDiscriminatorMappingGemini31FlashImageResolution = Literal[
    "512", "1K", "2K", "4K"
]


class ImageGenerationRequestGemini31FlashImage(PackModel):
    """Request body for the Google Gemini 3.1 Flash image model."""

    model_id_: Annotated[
        Literal["gemini-3.1-flash-image"],
        Field(..., description="Discriminator value: gemini-3.1-flash-image"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 14 reference images to edit or draw from."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGemini31FlashImageAspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output image. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    resolution: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGemini31FlashImageResolution],
        Field(None, description="The resolution of the output image."),
        Gloss("Defaults to `1K` when omitted."),
    ]


ImageGenerationRequestDiscriminatorMappingGemini31FlashLiteImageAspectRatio = (
    ImageGenerationRequestDiscriminatorMappingGemini25FlashImageAspectRatio
)


class ImageGenerationRequestGemini31FlashLiteImage(PackModel):
    """Request body for the Google Gemini 3.1 Flash Lite image model."""

    model_id_: Annotated[
        Literal["gemini-3.1-flash-lite-image"],
        Field(..., description="Discriminator value: gemini-3.1-flash-lite-image"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 14 reference images to edit or draw from."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGemini31FlashLiteImageAspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output image. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    resolution: Annotated[
        Optional[Literal["1K"]],
        Field(None, description="The resolution of the output image."),
        Gloss("Defaults to `1K` when omitted."),
    ]


ImageGenerationRequestDiscriminatorMappingGptImage1AspectRatio = Literal["1:1", "3:2", "2:3"]


ImageGenerationRequestDiscriminatorMappingGptImage1Background = Literal[
    "transparent", "opaque", "auto"
]


ImageGenerationRequestDiscriminatorMappingGptImage1Quality = ContentThresholdGuardrailThreshold1


class ImageGenerationRequestGptImage1(PackModel):
    """Request body for the OpenAI GPT Image 1 model."""

    model_id_: Annotated[
        Literal["gpt-image-1"],
        Field(..., description="Discriminator value: gpt-image-1"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 5 reference images to edit or draw from."),
    ]
    mask: Annotated[
        Optional[ImageReference],
        Field(
            None,
            description=(
                "An image whose fully transparent areas mark where the first reference "
                "image may be edited; requires `images`."
            ),
        ),
    ]
    quality: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage1Quality],
        Field(None, description="The quality of the output image."),
        Gloss("Defaults to `medium` when omitted."),
    ]
    background: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage1Background],
        Field(
            None,
            description=(
                "The background of the output image. With `auto`, the model picks the "
                "background that suits the image."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage1AspectRatio],
        Field(None, description="The aspect ratio of the output image."),
        Gloss("Defaults to `1:1` when omitted."),
    ]


ImageGenerationRequestDiscriminatorMappingGptImage15AspectRatio = (
    ImageGenerationRequestDiscriminatorMappingGptImage1AspectRatio
)


ImageGenerationRequestDiscriminatorMappingGptImage15Background = (
    ImageGenerationRequestDiscriminatorMappingGptImage1Background
)


ImageGenerationRequestDiscriminatorMappingGptImage15Quality = ContentThresholdGuardrailThreshold1


class ImageGenerationRequestGptImage15(PackModel):
    """Request body for the OpenAI GPT Image 1.5 model."""

    model_id_: Annotated[
        Literal["gpt-image-1.5"],
        Field(..., description="Discriminator value: gpt-image-1.5"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 5 reference images to edit or draw from."),
    ]
    mask: Annotated[
        Optional[ImageReference],
        Field(
            None,
            description=(
                "An image whose fully transparent areas mark where the first reference "
                "image may be edited; requires `images`."
            ),
        ),
    ]
    quality: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage15Quality],
        Field(None, description="The quality of the output image."),
        Gloss("Defaults to `medium` when omitted."),
    ]
    background: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage15Background],
        Field(
            None,
            description=(
                "The background of the output image. With `auto`, the model picks the "
                "background that suits the image."
            ),
        ),
        Gloss("Defaults to `auto` when omitted."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage15AspectRatio],
        Field(None, description="The aspect ratio of the output image."),
        Gloss("Defaults to `1:1` when omitted."),
    ]


ImageGenerationRequestDiscriminatorMappingGptImage2AspectRatio = Literal[
    "auto",
    "1:1",
    "4:5",
    "5:4",
    "3:4",
    "4:3",
    "2:3",
    "3:2",
    "1:2",
    "2:1",
    "9:16",
    "16:9",
    "21:9",
    "1:3",
    "3:1",
]


ImageGenerationRequestDiscriminatorMappingGptImage2Quality = ContentThresholdGuardrailThreshold1


ImageGenerationRequestDiscriminatorMappingGptImage2Resolution = (
    ImageGenerationRequestDiscriminatorMappingGemini3ProImageResolution
)


class ImageGenerationRequestGptImage2(PackModel):
    """Request body for the OpenAI GPT Image 2 model."""

    model_id_: Annotated[
        Literal["gpt-image-2"],
        Field(..., description="Discriminator value: gpt-image-2"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 10 reference images to edit or draw from."),
    ]
    mask: Annotated[
        Optional[ImageReference],
        Field(
            None,
            description=(
                "An image whose fully transparent areas mark where the first reference "
                "image may be edited; requires `images`."
            ),
        ),
    ]
    quality: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage2Quality],
        Field(None, description="The quality of the output image."),
        Gloss("Defaults to `medium` when omitted."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage2AspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output image. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    resolution: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage2Resolution],
        Field(None, description="The resolution of the output image."),
        Gloss("Defaults to `1K` when omitted."),
    ]


ImageGenerationRequestDiscriminatorMappingGptImage25FlareAspectRatio = (
    ImageGenerationRequestDiscriminatorMappingGptImage2AspectRatio
)


ImageGenerationRequestDiscriminatorMappingGptImage25FlareQuality = Literal[
    "low", "medium", "high", "xhigh", "max"
]


ImageGenerationRequestDiscriminatorMappingGptImage25FlareResolution = (
    ImageGenerationRequestDiscriminatorMappingGemini3ProImageResolution
)


class ImageGenerationRequestGptImage25Flare(PackModel):
    """Request body for the OpenAI GPT Image 2.5 Flare model."""

    model_id_: Annotated[
        Literal["gpt-image-2.5-flare"],
        Field(..., description="Discriminator value: gpt-image-2.5-flare"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 10 reference images to edit or draw from."),
    ]
    mask: Annotated[
        Optional[ImageReference],
        Field(
            None,
            description=(
                "An image whose fully transparent areas mark where the first reference "
                "image may be edited; requires `images`."
            ),
        ),
    ]
    quality: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage25FlareQuality],
        Field(None, description="The quality of the output image."),
        Gloss("Defaults to `high` when omitted."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage25FlareAspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output image. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    resolution: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage25FlareResolution],
        Field(None, description="The resolution of the output image."),
        Gloss("Defaults to `1K` when omitted."),
    ]


ImageGenerationRequestDiscriminatorMappingGptImage25SunburstAspectRatio = (
    ImageGenerationRequestDiscriminatorMappingGptImage2AspectRatio
)


ImageGenerationRequestDiscriminatorMappingGptImage25SunburstQuality = (
    ImageGenerationRequestDiscriminatorMappingGptImage25FlareQuality
)


ImageGenerationRequestDiscriminatorMappingGptImage25SunburstResolution = (
    ImageGenerationRequestDiscriminatorMappingGemini3ProImageResolution
)


class ImageGenerationRequestGptImage25Sunburst(PackModel):
    """Request body for the OpenAI GPT Image 2.5 Sunburst model."""

    model_id_: Annotated[
        Literal["gpt-image-2.5-sunburst"],
        Field(..., description="Discriminator value: gpt-image-2.5-sunburst"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    prompt: Annotated[
        str,
        Field(..., description="A text description of the image to generate."),
    ]
    images: Annotated[
        Optional[List[ImageReference]],
        Field(None, description="Up to 10 reference images to edit or draw from."),
    ]
    mask: Annotated[
        Optional[ImageReference],
        Field(
            None,
            description=(
                "An image whose fully transparent areas mark where the first reference "
                "image may be edited; requires `images`."
            ),
        ),
    ]
    quality: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage25SunburstQuality],
        Field(None, description="The quality of the output image."),
        Gloss("Defaults to `high` when omitted."),
    ]
    aspect_ratio: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage25SunburstAspectRatio],
        Field(
            None,
            description=(
                "The aspect ratio of the output image. With `auto`, the model picks an "
                "aspect ratio based on the inputs."
            ),
        ),
        Gloss("Defaults to `16:9` when omitted."),
    ]
    resolution: Annotated[
        Optional[ImageGenerationRequestDiscriminatorMappingGptImage25SunburstResolution],
        Field(None, description="The resolution of the output image."),
        Gloss("Defaults to `1K` when omitted."),
    ]


class ElevenFlashV25VoiceSettings(PackModel):
    """Overrides for the voice's saved settings, applied to one generation."""

    stability: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "How consistent the voice stays across generations. Lower values give "
                "more expressive, varied speech."
            ),
        ),
    ]
    similarity_boost: Annotated[
        Optional[float],
        Field(
            None, ge=0, le=1, description="How closely the output adheres to the original voice."
        ),
    ]
    speed: Annotated[
        Optional[float],
        Field(
            None,
            ge=0.7,
            le=1.2,
            description=(
                "The speed of the generated speech, where 1.0 is the voice's natural pace."
            ),
        ),
    ]


class PronunciationDictionaryVersionLocator(PackModel):
    """A pronunciation dictionary to apply during speech synthesis."""

    pronunciation_dictionary_id: Annotated[
        str,
        Field(
            ...,
            description=(
                "The ID of a pronunciation dictionary created via `POST "
                "/v1/pronunciation-dictionaries/add-from-file` or `POST "
                "/v1/pronunciation-dictionaries/add-from-rules`."
            ),
        ),
    ]
    version_id: Annotated[
        Optional[str],
        Field(
            None,
            description="The version of the dictionary to use. Omit to use the latest version.",
        ),
    ]


TextToSpeechGenerationRequestDiscriminatorMappingElevenFlashV25OutputFormat = Literal[
    "mp3_22050_32",
    "mp3_24000_48",
    "mp3_44100_32",
    "mp3_44100_64",
    "mp3_44100_96",
    "mp3_44100_128",
    "mp3_44100_192",
]


class TextToSpeechGenerationRequestElevenFlashV25(PackModel):
    """Request body for the ElevenLabs Flash v2.5 TTS model."""

    model_id_: Annotated[
        Literal["eleven_flash_v2_5"],
        Field(..., description="Discriminator value: eleven_flash_v2_5"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    text: Annotated[
        str,
        Field(..., description="The text to synthesize into speech."),
    ]
    voice: Annotated[
        str,
        Field(..., description="The ID of the voice to speak with."),
    ]
    output_format: Annotated[
        Optional[TextToSpeechGenerationRequestDiscriminatorMappingElevenFlashV25OutputFormat],
        Field(
            None,
            description=(
                "The audio encoding of the output, as `codec_sampleRateHz_bitrateKbps`."
                " `mp3_44100_192` requires the Creator tier or above."
            ),
        ),
        Gloss("Defaults to `mp3_44100_128` when omitted."),
    ]
    pronunciation_dictionary_locators: Annotated[
        Optional[List[PronunciationDictionaryVersionLocator]],
        Field(
            None,
            description=(
                "Pronunciation dictionaries to apply to the text, in order of precedence. Up to 3."
            ),
        ),
    ]
    language_code: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ISO 639-1 language code to enforce on the output. Omit to detect the "
                "language from the text."
            ),
        ),
    ]
    voice_settings: Annotated[
        Optional[ElevenFlashV25VoiceSettings],
        Field(
            None,
            description=(
                "Overrides for the voice's saved settings, applied to this generation only."
            ),
        ),
    ]


TextToSpeechGenerationRequestDiscriminatorMappingElevenMultilingualV2OutputFormat = (
    TextToSpeechGenerationRequestDiscriminatorMappingElevenFlashV25OutputFormat
)


class TtsVoiceSettings(PackModel):
    """Overrides for the voice's saved settings, applied to one generation."""

    stability: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "How consistent the voice stays across generations. Lower values give "
                "more expressive, varied speech."
            ),
        ),
    ]
    similarity_boost: Annotated[
        Optional[float],
        Field(
            None, ge=0, le=1, description="How closely the output adheres to the original voice."
        ),
    ]
    style: Annotated[
        Optional[float],
        Field(None, ge=0, le=1, description="How strongly the speaking style is exaggerated."),
    ]
    use_speaker_boost: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "Whether to boost similarity to the original speaker, at some latency cost."
            ),
        ),
    ]
    speed: Annotated[
        Optional[float],
        Field(
            None,
            ge=0.7,
            le=1.2,
            description=(
                "The speed of the generated speech, where 1.0 is the voice's natural pace."
            ),
        ),
    ]


class TextToSpeechGenerationRequestElevenMultilingualV2(PackModel):
    """Request body for the ElevenLabs Multilingual v2 TTS model."""

    model_id_: Annotated[
        Literal["eleven_multilingual_v2"],
        Field(..., description="Discriminator value: eleven_multilingual_v2"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    text: Annotated[
        str,
        Field(..., description="The text to synthesize into speech."),
    ]
    voice: Annotated[
        str,
        Field(..., description="The ID of the voice to speak with."),
    ]
    output_format: Annotated[
        Optional[TextToSpeechGenerationRequestDiscriminatorMappingElevenMultilingualV2OutputFormat],
        Field(
            None,
            description=(
                "The audio encoding of the output, as `codec_sampleRateHz_bitrateKbps`."
                " `mp3_44100_192` requires the Creator tier or above."
            ),
        ),
        Gloss("Defaults to `mp3_44100_128` when omitted."),
    ]
    pronunciation_dictionary_locators: Annotated[
        Optional[List[PronunciationDictionaryVersionLocator]],
        Field(
            None,
            description=(
                "Pronunciation dictionaries to apply to the text, in order of precedence. Up to 3."
            ),
        ),
    ]
    voice_settings: Annotated[
        Optional[TtsVoiceSettings],
        Field(
            None,
            description=(
                "Overrides for the voice's saved settings, applied to this generation only."
            ),
        ),
    ]


class ElevenV3VoiceSettings(PackModel):
    """Overrides for the voice's saved settings, applied to one generation."""

    stability: Annotated[
        Optional[float],
        Field(
            None,
            ge=0,
            le=1,
            description=(
                "How consistent the voice stays across generations. Lower values give "
                "more expressive, varied speech."
            ),
        ),
    ]


TextToSpeechGenerationRequestDiscriminatorMappingElevenV3OutputFormat = (
    TextToSpeechGenerationRequestDiscriminatorMappingElevenFlashV25OutputFormat
)


class TextToSpeechGenerationRequestElevenV3(PackModel):
    """Request body for the Eleven v3 TTS model."""

    model_id_: Annotated[
        Literal["eleven_v3"],
        Field(..., description="Discriminator value: eleven_v3"),
        WireName("model_id"),
    ]
    webhook: Annotated[
        Optional[WebhookTarget],
        Field(
            None,
            description=(
                "Include to send the generation's result to the workspace's configured "
                "flows webhooks once it completes or fails. The webhook payload matches"
                " the terminal response of the corresponding GET endpoint."
            ),
        ),
    ]
    text: Annotated[
        str,
        Field(..., description="The text to synthesize into speech."),
    ]
    voice: Annotated[
        str,
        Field(..., description="The ID of the voice to speak with."),
    ]
    output_format: Annotated[
        Optional[TextToSpeechGenerationRequestDiscriminatorMappingElevenV3OutputFormat],
        Field(
            None,
            description=(
                "The audio encoding of the output, as `codec_sampleRateHz_bitrateKbps`."
                " `mp3_44100_192` requires the Creator tier or above."
            ),
        ),
        Gloss("Defaults to `mp3_44100_128` when omitted."),
    ]
    pronunciation_dictionary_locators: Annotated[
        Optional[List[PronunciationDictionaryVersionLocator]],
        Field(
            None,
            description=(
                "Pronunciation dictionaries to apply to the text, in order of precedence. Up to 3."
            ),
        ),
    ]
    language_code: Annotated[
        Optional[str],
        Field(
            None,
            description=(
                "ISO 639-1 language code to enforce on the output. Omit to detect the "
                "language from the text."
            ),
        ),
    ]
    voice_settings: Annotated[
        Optional[ElevenV3VoiceSettings],
        Field(
            None,
            description=(
                "Overrides for the voice's saved settings, applied to this generation only."
            ),
        ),
    ]


TemplateInputReferenceDiscriminatorMappingInlineBase64MimeType = Literal[
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/heic",
    "image/heif",
    "audio/mpeg",
    "audio/wav",
    "video/mp4",
    "video/quicktime",
    "video/webm",
]


class TemplateInputReferenceInlineBase64(PackModel):
    """Media passed inline as base64. Stored as an ephemeral asset with no
    guaranteed retention. To keep an input and reuse it, upload via
    ``POST /v1/assets`` and pass an ``asset`` reference instead.
    """

    type: Annotated[
        Literal["inline_base64"],
        Field(..., description="Discriminator value: inline_base64"),
    ]
    content_base64: Annotated[
        str,
        Field(
            ...,
            max_length=34952536,
            description=(
                "The media file's bytes, base64-encoded (standard alphabet). Up to 25MB decoded."
            ),
        ),
    ]
    mime_type: Annotated[
        TemplateInputReferenceDiscriminatorMappingInlineBase64MimeType,
        Field(..., description="The MIME type of the encoded media."),
    ]


class TemplateInputReferenceVoice(PackModel):
    """A voice this workspace can use."""

    type: Annotated[
        Literal["voice"],
        Field(...),
    ]
    voice_id: Annotated[
        str,
        Field(..., min_length=1, description="The ID of a voice in this workspace."),
    ]


ChapterContentBlockInputModelSubType = Literal["p", "h1", "h2", "h3"]


class ChapterContentParagraphTtsNodeInputModel(PackModel):
    """ChapterContentParagraphTtsNodeInputModel"""

    type: Annotated[
        Literal["tts_node"],
        Field(...),
    ]
    text: Annotated[
        str,
        Field(...),
    ]
    voice_id: Annotated[
        str,
        Field(...),
    ]


class ChapterContentBlockInputModel(PackModel):
    """ChapterContentBlockInputModel"""

    sub_type: Annotated[
        Optional[ChapterContentBlockInputModelSubType],
        Field(None),
    ]
    nodes: Annotated[
        List[ChapterContentParagraphTtsNodeInputModel],
        Field(...),
    ]
    block_id: Annotated[
        Optional[str],
        Field(None),
    ]


class ChapterContentInputModel(PackModel):
    """ChapterContentInputModel"""

    blocks: Annotated[
        List[ChapterContentBlockInputModel],
        Field(...),
    ]


class PronunciationDictionaryVersionLocatorDBModel(PackModel):
    """PronunciationDictionaryVersionLocatorDBModel"""

    pronunciation_dictionary_id: Annotated[
        str,
        Field(...),
    ]
    version_id: Annotated[
        str,
        Field(...),
    ]


class PodcastConversationModeData(PackModel):
    """PodcastConversationModeData"""

    host_voice_id: Annotated[
        str,
        Field(..., description="The ID of the host voice."),
    ]
    guest_voice_id: Annotated[
        str,
        Field(..., description="The ID of the guest voice."),
    ]


class PodcastConversationMode(PackModel):
    """PodcastConversationMode"""

    type: Annotated[
        Literal["conversation"],
        Field(..., description="The type of podcast to create."),
    ]
    conversation: Annotated[
        PodcastConversationModeData,
        Field(..., description="The voice settings for the conversation."),
    ]


class PodcastBulletinModeData(PackModel):
    """PodcastBulletinModeData"""

    host_voice_id: Annotated[
        str,
        Field(..., description="The ID of the host voice."),
    ]


class PodcastBulletinMode(PackModel):
    """PodcastBulletinMode"""

    type: Annotated[
        Literal["bulletin"],
        Field(..., description="The type of podcast to create."),
    ]
    bulletin: Annotated[
        PodcastBulletinModeData,
        Field(..., description="The voice settings for the bulletin."),
    ]


class PodcastTextSource(PackModel):
    """PodcastTextSource"""

    type: Annotated[
        Literal["text"],
        Field(..., description="The type of source to create."),
    ]
    text: Annotated[
        str,
        Field(..., description="The text to create the podcast from."),
    ]


class PodcastURLSource(PackModel):
    """PodcastURLSource"""

    type: Annotated[
        Literal["url"],
        Field(..., description="The type of source to create."),
    ]
    url: Annotated[
        str,
        Field(..., description="The URL to create the podcast from."),
    ]


ColumnFilterOperation = Literal["in", "not_in", "le", "ge", "lt", "gt", "eq", "neq"]


ColumnFilterValuesItems = Union[str, int, float, bool]


class ColumnFilter(PackModel):
    """ColumnFilter"""

    column: Annotated[
        str,
        Field(...),
    ]
    operation: Annotated[
        ColumnFilterOperation,
        Field(...),
    ]
    values: Annotated[
        List[Optional[ColumnFilterValuesItems]],
        Field(...),
    ]


DefaultSharingGroupConfigPermissionLevel = Literal["admin", "editor", "viewer"]


class DefaultSharingGroupConfig(PackModel):
    """DefaultSharingGroupConfig"""

    group_id: Annotated[
        str,
        Field(..., description="The ID of the group to share with"),
    ]
    permission_level: Annotated[
        DefaultSharingGroupConfigPermissionLevel,
        Field(..., description="The permission level to grant to the group"),
    ]


class CreateOAuth2ClientCredsRequest(PackModel):
    """Request model for creating auth connections - inherits common settings and includes sensitive fields"""

    name: Annotated[
        str,
        Field(...),
    ]
    auth_type: Annotated[
        Optional[Literal["oauth2_client_credentials"]],
        Field(None),
        Gloss("Defaults to `oauth2_client_credentials` when omitted."),
    ]
    provider: Annotated[
        str,
        Field(...),
    ]
    client_id: Annotated[
        str,
        Field(...),
    ]
    token_url: Annotated[
        str,
        Field(...),
    ]
    scopes: Annotated[
        Optional[List[str]],
        Field(None),
        Gloss("Defaults to `[]` when omitted."),
    ]
    extra_params: Annotated[
        Optional[Dict[str, str]],
        Field(None),
        Gloss("Defaults to `{}` when omitted."),
    ]
    basic_auth_in_header: Annotated[
        Optional[bool],
        Field(
            None,
            description=(
                "If True, send client credentials in Authorization header as Basic Auth"
                " instead of request body"
            ),
        ),
        Gloss("Defaults to `false` when omitted."),
    ]
    client_secret: Annotated[
        str,
        Field(...),
    ]
    custom_headers: Annotated[
        Optional[Dict[str, str]],
        Field(None),
        Gloss("Defaults to `{}` when omitted."),
    ]


class CreateCustomHeaderAuthRequest(PackModel):
    """CreateCustomHeaderAuthRequest"""

    name: Annotated[
        str,
        Field(...),
    ]
    auth_type: Annotated[
        Optional[Literal["custom_header_auth"]],
        Field(None),
        Gloss("Defaults to `custom_header_auth` when omitted."),
    ]
    provider: Annotated[
        str,
        Field(...),
    ]
    header_name: Annotated[
        str,
        Field(
            ..., description="The name of the header to use for authentication (e.g., 'x-api-key')"
        ),
    ]
    token: Annotated[
        str,
        Field(...),
    ]


class CreateBasicAuthRequest(PackModel):
    """Request model for creating Basic Auth connections - inherits common settings and includes sensitive fields"""

    name: Annotated[
        str,
        Field(...),
    ]
    auth_type: Annotated[
        Optional[Literal["basic_auth"]],
        Field(None),
        Gloss("Defaults to `basic_auth` when omitted."),
    ]
    provider: Annotated[
        str,
        Field(...),
    ]
    username: Annotated[
        str,
        Field(...),
    ]
    password: Annotated[
        str,
        Field(...),
    ]


class CreateBearerAuthRequest(PackModel):
    """Request model for creating Bearer Auth connections - inherits common settings and includes sensitive fields"""

    name: Annotated[
        str,
        Field(...),
    ]
    auth_type: Annotated[
        Optional[Literal["bearer_auth"]],
        Field(None),
        Gloss("Defaults to `bearer_auth` when omitted."),
    ]
    provider: Annotated[
        str,
        Field(...),
    ]
    token: Annotated[
        str,
        Field(...),
    ]


CreateOAuth2JwtRequestAlgorithm = Literal["HS256", "HS384", "HS512", "RS256", "RS384", "RS512"]


CreateOAuth2JwtRequestTokenResponseField = Literal["access_token", "id_token"]


class CreateOAuth2JWTRequest(PackModel):
    """Request model for creating OAuth2 JWT auth connections - inherits common settings and includes sensitive fields"""

    name: Annotated[
        str,
        Field(...),
    ]
    auth_type: Annotated[
        Optional[Literal["oauth2_jwt"]],
        Field(None),
        Gloss("Defaults to `oauth2_jwt` when omitted."),
    ]
    provider: Annotated[
        str,
        Field(...),
    ]
    algorithm: Annotated[
        Optional[CreateOAuth2JwtRequestAlgorithm],
        Field(None, description="JWT signing algorithm"),
        Gloss("Defaults to `HS256` when omitted."),
    ]
    key_id: Annotated[
        Optional[str],
        Field(None, description="Key ID (kid) for JWT header - useful for key rotation"),
    ]
    issuer: Annotated[
        str,
        Field(..., description="JWT issuer (iss claim)"),
    ]
    audience: Annotated[
        str,
        Field(..., description="JWT audience (aud claim)"),
    ]
    subject: Annotated[
        str,
        Field(..., description="JWT subject (sub claim)"),
    ]
    expiration_seconds: Annotated[
        Optional[int],
        Field(None, ge=60, le=86400, description="Token expiration time in seconds"),
        Gloss("Defaults to `3600` when omitted."),
    ]
    extra_params: Annotated[
        Optional[Dict[str, str]],
        Field(None, description="Additional custom claims to include in the JWT"),
    ]
    token_url: Annotated[
        str,
        Field(..., description="Token endpoint URL for exchanging JWT for access token"),
    ]
    scopes: Annotated[
        Optional[List[str]],
        Field(None, description="OAuth2 scopes to request when exchanging JWT for access token"),
    ]
    token_response_field: Annotated[
        Optional[CreateOAuth2JwtRequestTokenResponseField],
        Field(None, description="Token field to extract from the token endpoint response."),
        Gloss("Defaults to `access_token` when omitted."),
    ]
    secret_key: Annotated[
        str,
        Field(...),
    ]


CreatePrivateKeyJwtRequestAlgorithm = CreateOAuth2JwtRequestAlgorithm


class CreatePrivateKeyJWTRequest(PackModel):
    """Request model for creating Private Key JWT auth connections - inherits common settings and includes sensitive fields"""

    name: Annotated[
        str,
        Field(...),
    ]
    auth_type: Annotated[
        Optional[Literal["private_key_jwt"]],
        Field(None),
        Gloss("Defaults to `private_key_jwt` when omitted."),
    ]
    provider: Annotated[
        str,
        Field(...),
    ]
    algorithm: Annotated[
        Optional[CreatePrivateKeyJwtRequestAlgorithm],
        Field(None, description="JWT signing algorithm"),
        Gloss("Defaults to `HS256` when omitted."),
    ]
    key_id: Annotated[
        Optional[str],
        Field(None, description="Key ID (kid) for JWT header - useful for key rotation"),
    ]
    issuer: Annotated[
        str,
        Field(..., description="JWT issuer (iss claim)"),
    ]
    audience: Annotated[
        str,
        Field(..., description="JWT audience (aud claim)"),
    ]
    subject: Annotated[
        str,
        Field(..., description="JWT subject (sub claim)"),
    ]
    expiration_seconds: Annotated[
        Optional[int],
        Field(None, ge=60, le=86400, description="Token expiration time in seconds"),
        Gloss("Defaults to `3600` when omitted."),
    ]
    extra_params: Annotated[
        Optional[Dict[str, str]],
        Field(None, description="Additional custom claims to include in the JWT"),
    ]
    secret_key: Annotated[
        str,
        Field(...),
    ]


class CreateMTLSAuthRequest(PackModel):
    """Request model for creating mTLS auth connections."""

    name: Annotated[
        str,
        Field(...),
    ]
    auth_type: Annotated[
        Optional[Literal["mtls"]],
        Field(None),
        Gloss("Defaults to `mtls` when omitted."),
    ]
    provider: Annotated[
        str,
        Field(...),
    ]
    client_certificate: Annotated[
        str,
        Field(...),
    ]
    client_key: Annotated[
        str,
        Field(...),
    ]
    ca_certificate: Annotated[
        Optional[str],
        Field(None),
    ]
    key_passphrase: Annotated[
        Optional[str],
        Field(None),
    ]


class UpdateOAuth2ClientCredsRequest(PackModel):
    """UpdateOAuth2ClientCredsRequest"""

    auth_type: Annotated[
        Optional[Literal["oauth2_client_credentials"]],
        Field(None),
        Gloss("Defaults to `oauth2_client_credentials` when omitted."),
    ]
    provider: Annotated[
        Optional[str],
        Field(None),
    ]
    client_id: Annotated[
        Optional[str],
        Field(None),
    ]
    scopes: Annotated[
        Optional[List[str]],
        Field(None),
    ]
    extra_params: Annotated[
        Optional[Dict[str, str]],
        Field(None),
    ]
    basic_auth_in_header: Annotated[
        Optional[bool],
        Field(None),
    ]
    client_secret: Annotated[
        Optional[str],
        Field(None),
    ]
    custom_headers: Annotated[
        Optional[Dict[str, str]],
        Field(None),
    ]


class UpdateBasicAuthRequest(PackModel):
    """UpdateBasicAuthRequest"""

    auth_type: Annotated[
        Optional[Literal["basic_auth"]],
        Field(None),
        Gloss("Defaults to `basic_auth` when omitted."),
    ]
    provider: Annotated[
        Optional[str],
        Field(None),
    ]
    username: Annotated[
        Optional[str],
        Field(None),
    ]
    password: Annotated[
        Optional[str],
        Field(None),
    ]


class UpdateBearerAuthRequest(PackModel):
    """UpdateBearerAuthRequest"""

    auth_type: Annotated[
        Optional[Literal["bearer_auth"]],
        Field(None),
        Gloss("Defaults to `bearer_auth` when omitted."),
    ]
    provider: Annotated[
        Optional[str],
        Field(None),
    ]
    token: Annotated[
        Optional[str],
        Field(None),
    ]


UpdateOAuth2JwtRequestAlgorithm = CreateOAuth2JwtRequestAlgorithm


UpdateOAuth2JwtRequestTokenResponseField = Literal["access_token", "id_token"]


class UpdateOAuth2JWTRequest(PackModel):
    """UpdateOAuth2JWTRequest"""

    auth_type: Annotated[
        Optional[Literal["oauth2_jwt"]],
        Field(None),
        Gloss("Defaults to `oauth2_jwt` when omitted."),
    ]
    provider: Annotated[
        Optional[str],
        Field(None),
    ]
    algorithm: Annotated[
        Optional[UpdateOAuth2JwtRequestAlgorithm],
        Field(None),
    ]
    key_id: Annotated[
        Optional[str],
        Field(None),
    ]
    issuer: Annotated[
        Optional[str],
        Field(None),
    ]
    audience: Annotated[
        Optional[str],
        Field(None),
    ]
    subject: Annotated[
        Optional[str],
        Field(None),
    ]
    expiration_seconds: Annotated[
        Optional[int],
        Field(None, ge=60, le=86400),
    ]
    extra_params: Annotated[
        Optional[Dict[str, str]],
        Field(None),
    ]
    scopes: Annotated[
        Optional[List[str]],
        Field(None),
    ]
    token_response_field: Annotated[
        Optional[UpdateOAuth2JwtRequestTokenResponseField],
        Field(None),
    ]
    secret_key: Annotated[
        Optional[str],
        Field(None),
    ]


class WebhookHMACSettings(PackModel):
    """Settings for creating an HMAC-authenticated webhook"""

    auth_type: Annotated[
        Literal["hmac"],
        Field(..., description="The authentication type for this webhook"),
    ]
    name: Annotated[
        str,
        Field(..., description="The display name for this webhook"),
    ]
    webhook_url: Annotated[
        str,
        Field(
            ...,
            description=(
                "The HTTPS callback URL that will be called when this webhook is triggered"
            ),
        ),
    ]
    request_headers: Annotated[
        Optional[Dict[str, str]],
        Field(
            None,
            description="Optional custom request headers to include with each webhook delivery",
        ),
    ]


BranchProtectionStatus = Literal["writer_perms_required", "admin_perms_required"]


MergeProposalStatus = Literal["open", "merged", "closed"]


MergeProposalReviewState = Literal["approved", "changes_requested"]


SortDirection = Literal["asc", "desc"]


AgentSortBy = Literal["name", "created_at", "updated_at", "call_count_7d"]


EvaluationResultFilter = Literal["success", "failure", "unknown", "error"]


V1ConvaiConversationsMessagesTextSearchGetParametersExcludeStatusesSchemaItems = Literal[
    "initiated", "in-progress", "processing", "done", "failed"
]


V1ConvaiConversationsMessagesTextSearchGetParametersSummaryMode = Literal["exclude", "include"]


ConversationProduct = Literal["agents", "speech_engine"]


MessageSearchSortBy = Literal["search_score", "created_at"]


TopicSortBy = Literal["conversations", "sentiment", "success_rate", "frustration"]


V1ConvaiConversationsGetParametersSummaryMode = Literal["exclude", "include"]


V1ConvaiConversationsGetParametersExcludeStatusesSchemaItems = (
    V1ConvaiConversationsMessagesTextSearchGetParametersExcludeStatusesSchemaItems
)


V1ConvaiConversationsConversationIdGetParametersFormat = Literal["json", "opentelemetry"]


AgentConversationTicketStatus = Literal["open", "in_progress", "resolved", "cancelled", "merged"]


AgentConversationTicketSource = Literal["qa", "agent", "manual"]


AgentConversationTicketPriority = Literal["low", "medium", "high", "urgent"]


AgentConversationTicketSortBy = Literal["created_at", "priority"]


AgentConversationTicketIssueType = Literal[
    "knowledge_gap",
    "incorrect_information",
    "documentation_gap",
    "product_feedback",
    "platform_bug",
    "tool_issue",
    "missing_tool",
    "unnecessary_escalation",
    "wrong_action",
]


UsersSortBy = Literal["last_contact_unix_secs", "conversation_count", "average_sentiment_score"]


ToolTypeFilter = Literal["webhook", "client", "api_integration_webhook"]


ToolSortBy = Literal["name", "created_at"]


ToolRequestModelToolConfig = Union[
    PromptAgentApiModelWorkflowOverrideInputToolsItemsClient,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsMcp,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsSystem,
    PromptAgentApiModelWorkflowOverrideInputToolsItemsWebhook,
]


KnowledgeBaseSortBy = Literal["name", "created_at", "updated_at", "size"]


KnowledgeBaseDependentType = Literal["direct", "transitive", "all"]


TestType = Literal["llm", "tool", "simulation", "folder"]


V1ConvaiAgentTestingGetParametersSortMode = Literal["default", "folders_first"]


TestSharingMode = Literal["all", "shared_with_me"]


ConversationalAiTestsUpdateRequest = Union[
    UpdateResponseUnitTestRequest, UpdateToolCallUnitTestRequest, UpdateSimulationTestRequest
]


ConversationalAiTestsCreateRequest = Union[
    CreateResponseUnitTestRequest, CreateToolCallUnitTestRequest, CreateSimulationTestRequest
]


ConversationalAiPhoneNumbersCreateRequest = Union[
    CreateTwilioPhoneNumberRequest,
    CreateExotelPhoneNumberRequest,
    CreateSIPTrunkPhoneNumberRequestV2,
]


TelephonyProvider = Literal["twilio", "sip_trunk", "exotel"]


LivekitStackType = Literal["standard", "static"]


PhoneNumberSortBy = Literal["label", "phone_number"]


SecretDependencyResourceType = Literal["tools", "agents", "phone_numbers"]


PatchConvAiDashboardSettingsRequestChartsItems = Union[
    PatchConvAiDashboardSettingsRequestChartsItemsCallSuccess,
    PatchConvAiDashboardSettingsRequestChartsItemsCriteria,
    PatchConvAiDashboardSettingsRequestChartsItemsDataCollection,
]


TelephonyDirection = Literal["inbound", "outbound"]


BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItems = Union[
    BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItemsBody,
    BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItemsButton,
    BodySendAnOutboundMessageViaWhatsAppV1ConvaiWhatsappOutboundMessagePostTemplateParamsItemsHeader,
]


McpServerConfigUpdateRequestModelRequestHeaders = Union[
    str, ConvAISecretLocator, ConvAIDynamicVariable, ConvAIEnvVarLocator
]


McpServerConfigUpdateRequestModelRequestMeta = Union[
    str, int, float, bool, ConvAISecretLocator, ConvAIDynamicVariable, ConvAIEnvVarLocator
]


McpServerConfigUpdateRequestModelAuthConnection = Union[
    AuthConnectionLocator, EnvironmentAuthConnectionLocator
]


McpToolConfigOverrideCreateRequestModelToolCallSound = McpToolConfigOverrideInputToolCallSound


McpToolConfigOverrideCreateRequestModelInputOverrides = Union[
    ApiIntegrationWebhookOverridesSchemaOverridesConstant,
    ApiIntegrationWebhookOverridesSchemaOverridesDynamicVariable,
    ApiIntegrationWebhookOverridesSchemaOverridesLlm,
    ApiIntegrationWebhookOverridesSchemaOverridesOmit,
]


McpToolConfigOverrideUpdateRequestModelToolCallSound = McpToolConfigOverrideInputToolCallSound


McpToolConfigOverrideUpdateRequestModelInputOverrides = Union[
    ApiIntegrationWebhookOverridesSchemaOverridesConstant,
    ApiIntegrationWebhookOverridesSchemaOverridesDynamicVariable,
    ApiIntegrationWebhookOverridesSchemaOverridesLlm,
    ApiIntegrationWebhookOverridesSchemaOverridesOmit,
]


V1ConvaiEnvironmentVariablesGetParametersTypeSchema = Literal["string", "secret", "auth_connection"]


EnvironmentVariablesCreateRequestInline = Union[
    EnvironmentVariablesCreateRequestInlineString,
    EnvironmentVariablesCreateRequestInlineSecret,
    EnvironmentVariablesCreateRequestInlineAuthConnection,
]


EnvironmentVariablesCreateRequestModel = EnvironmentVariablesCreateRequestInline


UpdateEnvironmentVariableRequestValues = Union[
    Annotated[str, Field(min_length=1)],
    EnvironmentVariableSecretValueRequest,
    EnvironmentVariableAuthConnectionValueRequest,
]


V1TextToSpeechVoiceIdPostParametersOutputFormat = Literal[
    "alaw_8000",
    "mp3_22050_32",
    "mp3_24000_48",
    "mp3_44100_128",
    "mp3_44100_192",
    "mp3_44100_32",
    "mp3_44100_64",
    "mp3_44100_96",
    "opus_48000_128",
    "opus_48000_192",
    "opus_48000_32",
    "opus_48000_64",
    "opus_48000_96",
    "pcm_16000",
    "pcm_22050",
    "pcm_24000",
    "pcm_32000",
    "pcm_44100",
    "pcm_48000",
    "pcm_8000",
    "ulaw_8000",
    "wav_16000",
    "wav_22050",
    "wav_24000",
    "wav_32000",
    "wav_44100",
    "wav_48000",
    "wav_8000",
]


BodyTextToSpeechFullApplyTextNormalization = Literal["auto", "on", "off"]


V1TextToSpeechVoiceIdWithTimestampsPostParametersOutputFormat = (
    V1TextToSpeechVoiceIdPostParametersOutputFormat
)


BodyTextToSpeechFullWithTimestampsApplyTextNormalization = (
    BodyTextToSpeechFullApplyTextNormalization
)


V1TextToSpeechVoiceIdStreamPostParametersOutputFormat = Literal[
    "mp3_22050_32",
    "mp3_24000_48",
    "mp3_44100_32",
    "mp3_44100_64",
    "mp3_44100_96",
    "mp3_44100_128",
    "mp3_44100_192",
    "pcm_8000",
    "pcm_16000",
    "pcm_22050",
    "pcm_24000",
    "pcm_32000",
    "pcm_44100",
    "pcm_48000",
    "ulaw_8000",
    "alaw_8000",
    "opus_48000_32",
    "opus_48000_64",
    "opus_48000_96",
    "opus_48000_128",
    "opus_48000_192",
]


V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaTimestampsGranularity = Literal[
    "none", "word", "character"
]


V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaFileFormat = Literal[
    "pcm_s16le_16", "other"
]


V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaMultichannelOutputStyle = Literal[
    "separate", "combined"
]


V1MusicPostParametersOutputFormat = Literal[
    "auto",
    "mp3_48000_128",
    "mp3_48000_192",
    "mp3_48000_240",
    "mp3_48000_320",
    "mp3_22050_32",
    "mp3_24000_48",
    "mp3_44100_32",
    "mp3_44100_64",
    "mp3_44100_96",
    "mp3_44100_128",
    "mp3_44100_192",
    "pcm_8000",
    "pcm_16000",
    "pcm_22050",
    "pcm_24000",
    "pcm_32000",
    "pcm_44100",
    "pcm_48000",
    "ulaw_8000",
    "alaw_8000",
    "opus_48000_32",
    "opus_48000_64",
    "opus_48000_96",
    "opus_48000_128",
    "opus_48000_192",
]


BodyComposeMusicV1MusicPostCompositionPlan = Union[MusicPrompt, CompositionPlan]


MusicModelID = Literal["music_v1", "music_v2", "music_v2_5"]


V1MusicDetailedPostParametersOutputFormat = V1MusicPostParametersOutputFormat


BodyComposeMusicWithADetailedResponseV1MusicDetailedPostCompositionPlan = Union[
    MusicPrompt, CompositionPlan
]


BodyGenerateCompositionPlanV1MusicPlanPostSourceCompositionPlan = Union[
    MusicPrompt, CompositionPlan
]


AllowedOutputFormats = V1TextToSpeechVoiceIdStreamPostParametersOutputFormat


FinetuneVisibility = Literal["private", "workspace", "public"]


FinetuneCreatedBy = Literal["self", "workspace", "elevenlabs"]


V1MusicFinetunesGetParametersSort = Literal["created_at", "name"]


V1MusicFinetunesGetParametersSortDirection = Literal["asc", "desc"]


UpdateMusicFinetuneRequestModelVisibility = Literal["private", "workspace"]


V1SharedVoicesGetParametersCategory = Literal["professional", "famous", "high_quality"]


V1SharedVoicesGetParametersSort = Literal[
    "created_date", "usage_character_count_1y", "trending", "cloned_by_count"
]


V1TextToDialoguePostParametersOutputFormat = V1TextToSpeechVoiceIdPostParametersOutputFormat


BodyTextToDialogueMultiVoiceV1TextToDialoguePostApplyTextNormalization = (
    BodyTextToSpeechFullApplyTextNormalization
)


V1TextToDialogueWithTimestampsPostParametersOutputFormat = (
    V1TextToSpeechVoiceIdPostParametersOutputFormat
)


BodyTextToDialogueFullWithTimestampsApplyTextNormalization = (
    BodyTextToSpeechFullApplyTextNormalization
)


VoiceDesignRequestModelModelId = Literal["eleven_multilingual_ttv_v2", "eleven_ttv_v3"]


V1SoundGenerationPostParametersOutputFormat = V1TextToSpeechVoiceIdPostParametersOutputFormat


SFXModelId = Literal["eleven_text_to_sound_v2", "eleven_text_to_sound_v3"]


V1DubbingProjectPostRequestBodyContentMultipartFormDataSchemaModelId0 = Literal[
    "dubbing_v1", "dubbing_v2"
]


V1DubbingProjectPostRequestBodyContentMultipartFormDataSchemaModelId = Union[
    V1DubbingProjectPostRequestBodyContentMultipartFormDataSchemaModelId0, str
]


V1DubbingProjectGetParametersSortDirection = Literal["ASCENDING", "DESCENDING"]


V1PronunciationDictionariesAddFromFilePostRequestBodyContentMultipartFormDataSchemaWorkspaceAccess = Literal[
    "admin", "editor", "commenter", "viewer"
]


BodyAddAPronunciationDictionaryV1PronunciationDictionariesAddFromRulesPostRulesItems = Union[
    PronunciationDictionaryAliasRuleRequestModel, PronunciationDictionaryPhonemeRuleRequestModel
]


BodyAddAPronunciationDictionaryV1PronunciationDictionariesAddFromRulesPostWorkspaceAccess = V1PronunciationDictionariesAddFromFilePostRequestBodyContentMultipartFormDataSchemaWorkspaceAccess


V1PronunciationDictionariesGetParametersSortSchema = Literal["creation_time_unix", "name"]


BodySetRulesOnThePronunciationDictionaryV1PronunciationDictionariesPronunciationDictionaryIdSetRulesPostRulesItems = Union[
    PronunciationDictionaryAliasRuleRequestModel, PronunciationDictionaryPhonemeRuleRequestModel
]


BodyAddRulesToThePronunciationDictionaryV1PronunciationDictionariesPronunciationDictionaryIdAddRulesPostRulesItems = Union[
    PronunciationDictionaryAliasRuleRequestModel, PronunciationDictionaryPhonemeRuleRequestModel
]


V1AudioNativePostRequestBodyContentMultipartFormDataSchemaApplyTextNormalization = Literal[
    "auto", "on", "off", "apply_english"
]


V1FlowsVideoGetParametersStatusSchema = Literal["pending", "generating", "completed", "failed"]


VideoGenerationRequest = Union[
    VideoGenerationRequestBytedanceSeedanceV2,
    VideoGenerationRequestBytedanceSeedanceV2Fast,
    VideoGenerationRequestBytedanceSeedanceV2Mini,
    VideoGenerationRequestBytedanceSeedanceV25,
    VideoGenerationRequestCreatifyAurora,
    VideoGenerationRequestVeo31FastGenerate001,
    VideoGenerationRequestVeo31Generate001,
]


V1FlowsImageGetParametersStatusSchema = V1FlowsVideoGetParametersStatusSchema


ImageGenerationRequest = Union[
    ImageGenerationRequestBytedanceSeedream5Lite,
    ImageGenerationRequestBytedanceSeedream5Pro,
    ImageGenerationRequestGemini25FlashImage,
    ImageGenerationRequestGemini3ProImage,
    ImageGenerationRequestGemini31FlashImage,
    ImageGenerationRequestGemini31FlashLiteImage,
    ImageGenerationRequestGptImage1,
    ImageGenerationRequestGptImage15,
    ImageGenerationRequestGptImage2,
    ImageGenerationRequestGptImage25Flare,
    ImageGenerationRequestGptImage25Sunburst,
]


V1FlowsTextToSpeechGetParametersStatusSchema = V1FlowsVideoGetParametersStatusSchema


TextToSpeechGenerationRequest = Union[
    TextToSpeechGenerationRequestElevenFlashV25,
    TextToSpeechGenerationRequestElevenMultilingualV2,
    TextToSpeechGenerationRequestElevenV3,
]


TemplateInputReference = Union[
    ImageReferenceAsset,
    ImageReferenceGeneration,
    TemplateInputReferenceInlineBase64,
    TemplateInputReferenceVoice,
]


# The spec's `TemplateRunInput5` is a list of run inputs, which makes the two
# aliases name each other, and pydantic cannot build a recursive alias. "An
# `array` port takes a JSON array with one value per element", and an element is
# a scalar or a reference, so one level is the whole of what a port takes.
TemplateRunInput = Union[
    str,
    bool,
    int,
    float,
    TemplateInputReference,
    List[Union[str, bool, int, float, TemplateInputReference]],
]


QualityPresetType = Literal["standard", "high", "ultra", "ultra_lossless"]


V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaTargetAudience = Literal[
    "children", "young adult", "adult", "all ages"
]


V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaFiction = Literal[
    "fiction", "non-fiction"
]


V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaApplyTextNormalization = (
    V1AudioNativePostRequestBodyContentMultipartFormDataSchemaApplyTextNormalization
)


V1StudioProjectsPostRequestBodyContentMultipartFormDataSchemaSourceType = Literal[
    "blank", "book", "article", "genfm", "video", "screenplay"
]


BodyCreatePodcastV1StudioPodcastsPostMode = Union[PodcastConversationMode, PodcastBulletinMode]


BodyCreatePodcastV1StudioPodcastsPostSourceOneOf2Items = Union[PodcastTextSource, PodcastURLSource]


BodyCreatePodcastV1StudioPodcastsPostSource2 = List[
    BodyCreatePodcastV1StudioPodcastsPostSourceOneOf2Items
]


BodyCreatePodcastV1StudioPodcastsPostSource = Union[
    PodcastTextSource, PodcastURLSource, BodyCreatePodcastV1StudioPodcastsPostSource2
]


BodyCreatePodcastV1StudioPodcastsPostDurationScale = Literal["short", "default", "long"]


BodyCreatePodcastV1StudioPodcastsPostApplyTextNormalization = (
    V1AudioNativePostRequestBodyContentMultipartFormDataSchemaApplyTextNormalization
)


V1HistoryGetParametersSortDirectionSchema = Literal["asc", "desc"]


V1HistoryGetParametersSourceSchema = Literal["TTS", "STS", "Flows"]


SingleUseTokenType = Literal["realtime_scribe", "batch_scribe", "tts_websocket"]


BodyListApiRequestsV1WorkspaceAnalyticsRequestsPostSort = Literal["asc", "desc"]


BodyGetWorkspaceUsageV1WorkspaceAnalyticsQueryUsageByProductOverTimePostGroupByItems = Literal[
    "product_type",
    "model",
    "voice_id",
    "user_id",
    "fiat_currency",
    "fiat_charge_type",
    "region",
    "reporting_workspace_id",
    "request_source",
    "resource_id",
    "subresource_id",
    "request_queue_type",
    "voice_multiplier",
    "hashed_xi_api_key",
    "billing_group_id",
    "surface",
    "actor",
]


PermissionType = Literal[
    "text_to_speech",
    "speech_to_speech",
    "speech_to_text",
    "models_read",
    "models_write",
    "voices_read",
    "voices_write",
    "voice_collections_read",
    "voice_collections_write",
    "speech_history_read",
    "speech_history_write",
    "sound_generation",
    "audio_isolation",
    "voice_generation",
    "dubbing_read",
    "dubbing_write",
    "pronunciation_dictionaries_read",
    "pronunciation_dictionaries_write",
    "user_read",
    "user_write",
    "projects_read",
    "projects_write",
    "audio_native_read",
    "audio_native_write",
    "workspace_read",
    "workspace_write",
    "forced_alignment",
    "convai_read",
    "convai_write",
    "agents_architect",
    "music_generation",
    "image_video_generation",
    "flows",
    "templates",
    "add_voice_from_voice_library",
    "create_instant_voice_clone",
    "create_professional_voice_clone",
    "publish_voice_to_voice_library",
    "share_voice_externally",
    "create_user_api_key",
    "workspace_analytics_full_read",
    "webhooks_write",
    "service_account_write",
    "group_members_manage",
    "workspace_members_read",
    "workspace_members_invite",
    "workspace_members_remove",
    "terms_of_service_accept",
    "audit_log_read",
    "conversation_privacy_manage",
    "copy_resources_cross_workspace",
    "synthid_detector",
]

AuditClassName = Literal[
    "Account Change",
    "Authentication",
    "Entity Management",
    "User Access Management",
    "Group Management",
]

AuditActivityName = Literal[
    "Account Security Change",
    "Agents User Memory Entity Deleted",
    "Agents User Memory Erased",
    "Agents User Memory Exported",
    "Agents User Memory Fact Deleted",
    "Agents User Memory Viewed",
    "Agents User Properties Reordered",
    "Agents User Property Archived",
    "Agents User Property Created",
    "Agents User Property Unarchived",
    "Agents User Property Updated",
    "API Key Creation",
    "API Key Deletion",
    "API Key Management",
    "API Key Update",
    "Architect Member Spend Limits Update",
    "Auth Connection Creation",
    "Auth Connection Deletion",
    "Auth Connection Management",
    "Auth Connection Update",
    "Billing Management",
    "Child Workspace Resource Override",
    "Content Generation Terms Update",
    "Create workspace custom role",
    "Custom Auth Token Created",
    "Data Export Request",
    "Delete Scribe meeting",
    "Delete workspace custom role",
    "Domain Verification Addition",
    "Domain Verification Management",
    "Domain Verification Removal",
    "Domain Verification Status Update",
    "Encryption Key Deleted",
    "Encryption Key Paused",
    "Encryption Key Registered",
    "Encryption Key Unpaused",
    "Enterprise Copying Toggle",
    "Gift Credit Code Applied",
    "Group Creation",
    "Group Deletion",
    "Group Management",
    "Group Member Addition",
    "Group Member Removal",
    "Group to Billing Group Conversion",
    "Group Update",
    "Identity Provider Update",
    "Influencer Code Applied",
    "In-App Term Acceptance",
    "Logon",
    "MFA Factor Enrollment",
    "MFA Factor Enrollment Reverted (unverified)",
    "MFA Factor Removal",
    "MFA Removal via Backup Code",
    "Model Approvals Update",
    "Notification Preference Creation",
    "Notification Preference Deletion",
    "Notification Preference Management",
    "Notification Preference Update",
    "Password Reset Email Request",
    "Password Reset Link Generation",
    "Reporting Workspace SSO Inheritance Update",
    "Resource Access Granted",
    "Resource Access Management",
    "Resource Access Revoked",
    "Resource Copied to Workspace",
    "Resource Locator Creation",
    "Resource Locator Deletion",
    "Resource Locator Management",
    "Resource Locator Update",
    "Resource Ownership Transferred",
    "SCIM Group Creation",
    "SCIM Group Deletion",
    "SCIM Group Management",
    "SCIM Group Update",
    "SCIM Provisioning Seat Type Updated",
    "SCIM Token Deleted",
    "SCIM Token Generated",
    "SCIM Token Management",
    "SCIM Token Rotated",
    "SCIM User Creation",
    "SCIM User Deletion",
    "SCIM User Management",
    "SCIM User Update",
    "Sensitive Action Verification",
    "Service Account Creation",
    "Service Account Deletion",
    "Service Account Management",
    "Service Account Update",
    "Shared SSO Sibling Workspaces Update",
    "Sign-In Request Approval",
    "Sign-In Request Decline",
    "SMB Free Trial Activation",
    "SMB Reseller Subscription Lifecycle",
    "SMB Reseller Tier Assignment",
    "SMB Reseller Tier Change",
    "SSO Management",
    "SSO Provider Configuration",
    "SSO Provider Removal",
    "Update workspace custom role",
    "User API Key Creation",
    "User API Key Deletion",
    "User API Key Management",
    "User API Key Update",
    "User Auto-Provisioning Disabled",
    "User Auto-Provisioning Enabled",
    "User Creation",
    "User Metadata Update",
    "User Self-Deletion",
    "User Sharing Preferences Update",
    "User Sharing Preferences Update (Admin)",
    "Webhook Creation",
    "Webhook Deletion",
    "Webhook Management",
    "Webhook Update",
    "Workspace Creation",
    "Workspace Deletion",
    "Workspace Deletion Cancellation",
    "Workspace Invitation Accepted",
    "Workspace Invitation Declined",
    "Workspace Invitation Management",
    "Workspace Invitation Reminder Sent",
    "Workspace Invitation Revoked",
    "Workspace Invitation Sent",
    "Workspace Member Removal",
    "Workspace Member Resource Transfer",
    "Workspace Member Update",
    "Workspace Member Usage Limit Update",
    "Workspace Metadata Update",
    "Workspace Ownership Transfer",
    "Workspace Sign-In",
]


BodyCreateServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysPostPermissions0 = List[
    PermissionType
]


BodyCreateServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysPostPermissions = Union[
    BodyCreateServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysPostPermissions0,
    Literal["all"],
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchIsEnabled = (
    Union[bool, Literal["no_update"]]
)


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchPermissions0 = List[
    PermissionType
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchPermissions1 = Literal[
    "all", "no_update"
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchPermissions = Union[
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchPermissions0,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchPermissions1,
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchCharacterLimit1 = Literal[
    "clear", "no_update"
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchCharacterLimit = Union[
    int,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchCharacterLimit1,
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchAllowedIps1 = (
    Literal["clear", "no_update"]
)


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchAllowedIps = Union[
    List[str],
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchAllowedIps1,
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchThirdPartyDisableAllowed1 = Literal[
    "clear", "no_update"
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchThirdPartyDisableAllowed = Union[
    bool,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchThirdPartyDisableAllowed1,
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchTtsConcurrencyLimit1 = Literal[
    "clear", "no_update"
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchTtsConcurrencyLimit = Union[
    int,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchTtsConcurrencyLimit1,
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchDubbingConcurrencyLimit1 = Literal[
    "clear", "no_update"
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchDubbingConcurrencyLimit = Union[
    int,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchDubbingConcurrencyLimit1,
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchMusicConcurrencyLimit1 = Literal[
    "clear", "no_update"
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchMusicConcurrencyLimit = Union[
    int,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchMusicConcurrencyLimit1,
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchExpiresAtUnix1 = Literal[
    "clear", "no_update"
]


BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchExpiresAtUnix = Union[
    int,
    BodyEditServiceAccountApiKeyV1ServiceAccountsServiceAccountUserIdApiKeysApiKeyIdPatchExpiresAtUnix1,
]


WorkspaceAuthConnectionsCreateRequest = Union[
    CreateOAuth2ClientCredsRequest,
    CreateCustomHeaderAuthRequest,
    CreateBasicAuthRequest,
    CreateBearerAuthRequest,
    CreateOAuth2JWTRequest,
    CreatePrivateKeyJWTRequest,
    CreateMTLSAuthRequest,
]


WorkspaceAuthConnectionsUpdateRequest = Union[
    UpdateOAuth2ClientCredsRequest,
    UpdateBasicAuthRequest,
    UpdateBearerAuthRequest,
    UpdateOAuth2JWTRequest,
]


SeatType = Literal["workspace_admin", "workspace_member", "workspace_lite_member"]


WorkspaceResourceType = Literal[
    "voice",
    "voice_collection",
    "pronunciation_dictionary",
    "dubbing",
    "dubbing_project",
    "project",
    "convai_agents",
    "convai_knowledge_base_documents",
    "convai_tools",
    "convai_settings",
    "convai_secrets",
    "workspace_auth_connections",
    "convai_phone_numbers",
    "convai_mcp_servers",
    "convai_api_integration_connections",
    "convai_api_integration_trigger_connections",
    "convai_batch_calls",
    "convai_agent_response_tests",
    "convai_test_suite_invocations",
    "convai_crawl_jobs",
    "convai_crawl_tasks",
    "convai_kb_external_sync_jobs",
    "convai_whatsapp_accounts",
    "convai_agent_versions",
    "convai_agent_branches",
    "convai_agent_versions_deployments",
    "convai_agent_experiments",
    "convai_memory_entries",
    "convai_templates",
    "dashboard",
    "dashboard_configuration",
    "convai_agent_drafts",
    "resource_locators",
    "assets",
    "content_generations",
    "content_templates",
    "content_skills",
    "songs",
    "transcription_tasks",
    "avatars",
    "avatar_video_generations",
    "resource_collection",
    "studio_projects",
    "convai_analysis_items",
]


BodyShareWorkspaceResourceV1WorkspaceResourcesResourceIdSharePostRole = V1PronunciationDictionariesAddFromFilePostRequestBodyContentMultipartFormDataSchemaWorkspaceAccess


WorkspaceWebhookEventType = Literal[
    "voice_library_removal_notice", "speech_to_text", "agent_qa", "flows"
]


V1VoicesAddPostRequestBodyContentMultipartFormDataSchemaLabels = Union[Dict[str, str], str]

V1VoiceChangerVoiceIdPostParametersOutputFormat = V1TextToSpeechVoiceIdPostParametersOutputFormat

V1VoiceChangerVoiceIdPostRequestBodyContentMultipartFormDataSchemaFileFormat = Literal[
    "pcm_s16le_16", "other"
]

V1AudioIsolationPostRequestBodyContentMultipartFormDataSchemaFileFormat = Literal[
    "pcm_s16le_16", "other"
]


class ExportOptionsDocx(PackModel):
    """DocxExportOptions variant"""

    format: Annotated[
        Literal["docx"],
        Field(..., description="Discriminator value: docx"),
    ]
    include_speakers: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    include_timestamps: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    segment_on_silence_longer_than_s: Annotated[
        Optional[float],
        Field(None),
    ]
    max_segment_duration_s: Annotated[
        Optional[float],
        Field(None),
    ]
    max_segment_chars: Annotated[
        Optional[int],
        Field(None),
    ]


class ExportOptionsHtml(PackModel):
    """HtmlExportOptions variant"""

    format: Annotated[
        Literal["html"],
        Field(...),
    ]
    include_speakers: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    include_timestamps: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    segment_on_silence_longer_than_s: Annotated[
        Optional[float],
        Field(None),
    ]
    max_segment_duration_s: Annotated[
        Optional[float],
        Field(None),
    ]
    max_segment_chars: Annotated[
        Optional[int],
        Field(None),
    ]


class ExportOptionsPdf(PackModel):
    """PdfExportOptions variant"""

    format: Annotated[
        Literal["pdf"],
        Field(...),
    ]
    include_speakers: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    include_timestamps: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    segment_on_silence_longer_than_s: Annotated[
        Optional[float],
        Field(None),
    ]
    max_segment_duration_s: Annotated[
        Optional[float],
        Field(None),
    ]
    max_segment_chars: Annotated[
        Optional[int],
        Field(None),
    ]


class ExportOptionsSegmentedJson(PackModel):
    """SegmentedJsonExportOptions variant"""

    format: Annotated[
        Literal["segmented_json"],
        Field(...),
    ]
    include_speakers: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    include_timestamps: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    segment_on_silence_longer_than_s: Annotated[
        Optional[float],
        Field(None),
    ]
    max_segment_duration_s: Annotated[
        Optional[float],
        Field(None),
    ]
    max_segment_chars: Annotated[
        Optional[int],
        Field(None),
    ]


class ExportOptionsSrt(PackModel):
    """SrtExportOptions variant"""

    format: Annotated[
        Literal["srt"],
        Field(...),
    ]
    max_characters_per_line: Annotated[
        Optional[int],
        Field(None),
        Gloss("Defaults to `42` when omitted."),
    ]
    include_speakers: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `false` when omitted."),
    ]
    include_timestamps: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    segment_on_silence_longer_than_s: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `0.8` when omitted."),
    ]
    max_segment_duration_s: Annotated[
        Optional[float],
        Field(None),
        Gloss("Defaults to `4` when omitted."),
    ]
    max_segment_chars: Annotated[
        Optional[int],
        Field(None),
        Gloss("Defaults to `84` when omitted."),
    ]


class ExportOptionsTxt(PackModel):
    """TxtExportOptions variant"""

    format: Annotated[
        Literal["txt"],
        Field(...),
    ]
    max_characters_per_line: Annotated[
        Optional[int],
        Field(None),
        Gloss("Defaults to `100` when omitted."),
    ]
    include_speakers: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    include_timestamps: Annotated[
        Optional[bool],
        Field(None),
        Gloss("Defaults to `true` when omitted."),
    ]
    segment_on_silence_longer_than_s: Annotated[
        Optional[float],
        Field(None),
    ]
    max_segment_duration_s: Annotated[
        Optional[float],
        Field(None),
    ]
    max_segment_chars: Annotated[
        Optional[int],
        Field(None),
    ]


ExportOptions = Union[
    ExportOptionsDocx,
    ExportOptionsHtml,
    ExportOptionsPdf,
    ExportOptionsSegmentedJson,
    ExportOptionsSrt,
    ExportOptionsTxt,
]

AdditionalFormats = List[ExportOptions]

V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaWebhookMetadata = Union[
    str, Dict[str, Any]
]

V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaEntityDetection = Union[str, List[str]]

V1SpeechToTextPostRequestBodyContentMultipartFormDataSchemaEntityRedaction = Union[str, List[str]]

V1MusicUploadPostRequestBodyContentMultipartFormDataSchemaExtractCompositionPlan = Union[
    bool, MusicModelID
]

V1MusicStemSeparationPostRequestBodyContentMultipartFormDataSchemaStemVariationId = Literal[
    "two_stems_v1", "six_stems_v1"
]

V1MusicFinetunesPostRequestBodyContentMultipartFormDataSchemaVisibility = Literal[
    "private", "workspace"
]

V1VoicesVoiceIdEditPostRequestBodyContentMultipartFormDataSchemaLabels = Union[Dict[str, str], str]


resolve_forward_refs(
    ArrayJsonSchemaPropertyInput,
    ObjectJsonSchemaPropertyInput,
    ASTNodeInputAddOperator,
    ASTNodeInputAndOperator,
    ASTNodeInputConditionalOperator,
    ASTNodeInputDivOperator,
    ASTNodeInputEqOperator,
    ASTNodeInputGtOperator,
    ASTNodeInputGteOperator,
    ASTNodeInputLtOperator,
    ASTNodeInputLteOperator,
    ASTNodeInputMulOperator,
    ASTNodeInputNeqOperator,
    ASTNodeInputOrOperator,
    ASTNodeInputSubOperator,
    WorkflowToolResponseModelInputStepsItemsNestedTools,
)
