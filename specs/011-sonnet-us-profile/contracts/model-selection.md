# Contract: US Model Selection and Request Evidence

No new HTTP, Slack, CLI, or log interface is introduced. This contract describes how the existing deployment input and externally observable runtime behavior are used for this feature.

## Deployment input

- `cfn-parameters.json` → SAM/CloudFormation `ModelId` → AgentCore `MODEL_ID` → Strands `BedrockModel`.
- `ModelId` is the exact AWS-verified Claude Sonnet 5.5 US system inference **profile ID**, not a profile ARN, a global profile, a foundation-model ID, or a guessed ID. The template's `^us\.[a-zA-Z0-9.:_-]+$` check is necessary but insufficient. Runtime permissions must follow the selected profile via the existing template.
- All other parameter values are unchanged. No fallback model is introduced.

## Runtime and evidence

- The existing [AgentCore request and reply contract](../../008-threat-model-session/contracts/agent-interface.md) and [Slack event contract](../../007-slack-agent-messaging/contracts/slack-events.md) are unchanged. For acceptance, use the existing CLI to send an ordinary addressed prompt that expects a reply. Slack delivery is not part of acceptance.
- A passing reply has `kind: answer`, text addressing the message, and a usable `requestId`. In the deployed runtime's CloudWatch logs, the [existing request record](../../003-observability/contracts/request-record.md) must have that same `requestId`, `kind: answer`, and a `modelId` equal to the exact deployed profile ID. A reply claiming a model name, a matching log for another request, or a matching ID in a failed request is not evidence of success.
- Deployment or acceptance failure requires verifying or restoring a working Nova deployment, not the exact prior image. Return `main` to Nova and correct the handbook to describe Nova even if Nova remains live. This is an operator action, not per-request fallback behavior.

See the [validation guide](../quickstart.md) for the rollout procedure and the [data model](../data-model.md) for field relationships and rollout states.
