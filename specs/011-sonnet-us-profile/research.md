# Research: Claude Sonnet 5.5 US Inference Profile

**Date**: 2026-12-04. Findings are based on repository inspection, not a live AWS check.

## 1. Select an authoritative profile ID

- **Decision**: Discover the system-defined Claude Sonnet 5.5 US inference profile in Amazon Bedrock in the live deployment account and source region. Inspect it with `GetInferenceProfile`; record the exact returned ID, ARN, status and model destinations. Verify model identity, US-only routing, and documented support for the existing Converse path. Use the exact returned ID as `ModelId`, not the ARN.
- **Rationale**: `template.yaml` checks only the `us.` shape. It does not establish existence, geography, model identity or account access. Neither the verified Sonnet ID nor live account evidence is present in this checkout. The [validation guide](quickstart.md) makes verification a rollout gate, not an invitation to guess a string.
- **Alternatives considered**: Constructing an ID from an older Claude profile, using a global profile, or using a foundation-model ID. None meets the specification.

## 2. Reuse the configured runtime and model client

- **Decision**: Change only `ModelId` in `cfn-parameters.json`. Keep `ReasoningEffort` at `default` and leave the Strands BedrockModel client and AgentCore invocation flow alone.
- **Rationale**: `template.yaml` maps the parameter to `MODEL_ID`; `src/agent/main.py` uses it as `BedrockModel(model_id=...)` and does not send a reasoning override at `default`. No application change is required by design; live compatibility is proven by the one post-deployment message.
- **Alternatives considered**: Provider-specific request shaping, tuning, direct Anthropic access, or fallback routing. These exceed scope.

## 3. Review effective permissions without invoking the model

- **Decision**: Inspect the live execution role, current stack inputs and effective constraints. Review the same policy with the verified profile ARN substituted, keeping the existing profile-conditioned foundation model permissions. Check that identity policies, permission boundaries and organization SCPs allow the required Bedrock actions for all destinations; confirm account-level access and any provider prerequisites separately.
- **Rationale**: `AgentExecutionRole` parameterizes both the profile resource and the `bedrock:InferenceProfileArn` condition. The current live policy should name Nova before the swap, not Sonnet. Repository policy alone cannot rule out live drift, access restrictions or regional denies.
- **Alternatives considered**: A preflight inference call, broadening IAM, or routing to a single allowed region. The clarification calls for the first test invocation after deployment; permission changes and alternate routing are outside scope. Block if the review cannot confirm readiness.

## 4. Verify a reply and its own log; restore on failure

- **Decision**: Use the existing CLI (`scripts/invoke.py`) against the live AgentCore endpoint for the one smoke message. Match the reply's `requestId` in CloudWatch and compare `modelId` exactly. Use the normal `Main` workflow to deploy and capture the prior Nova deployment before merging. On failure, return `main` to Nova and correct the handbook to describe Nova even if Nova is still live. Verify or restore a working Nova deployment; exact prior image restoration is not required. Slack delivery is not an acceptance criterion.
- **Rationale**: The CLI exposes the correlation ID directly. The log records the configured model ID even on errors, so it is evidence only in combination with a valid reply for that very request. `Branches` runs build checks but does not deploy; a successful pipeline is not runtime acceptance. Reverting keeps the repository and live model selection aligned.
- **Alternatives considered**: Slack smoke test (same runtime, less direct ID correlation), accepting success from a stack parameter or log alone, or silently falling back to Nova. None is preferable to the explicit paired evidence and rollback.

## 5. Reconcile the handbook without expanding scope

- **Decision**: Correct the explicit current selection in `docs/handbook/01-features.md` and `docs/handbook/03-configuration.md`, including the old profile's routing and default-reasoning claims. Check the hard-coded region guidance in `docs/handbook/06-observability.md` against the verified profile; update it only if it misstates the current destinations. Leave the generic README and generic or historical guidance alone.
- **Rationale**: This avoids preserving stale GPT-6 Luna details or inventing Sonnet defaults while keeping tuning and unrelated instructions unchanged.
- **Alternatives considered**: Pin the model in the README as well, or rewrite general model-operation guidance. Neither is required.

**Resolution**: No design clarification is outstanding. Live profile identity, permissions, and smoke results remain required operational evidence; none was verified during planning. An unavailable or unverifiable profile blocks rollout rather than changing the target.
