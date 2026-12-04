# Feature Specification: Claude Sonnet 5.5 US Inference Profile

**Feature Branch**: Existing working branch (unchanged)

**Created**: Date not recorded

**Status**: Draft

**Input**: Replace the agent’s Amazon Nova 2 Lite stopgap with Claude Sonnet 5.5 through an Amazon Bedrock US inference profile. Update current-model references in the handbook and README where present. Do not change agent code, prompts, skills, or tuning.

## Clarifications

- Q: What evidence is required before switching the live agent to the Claude Sonnet 5.5 US inference profile? → A: Verify the exact profile and review the live agent’s permissions before rollout. Use the post-deployment message as the first invocation test; no preflight invocation is required.
- Q: What should happen to the live deployment if the post-deployment test does not produce both a valid reply and a matching model ID in its request log? → A: Restore the previous Nova 2 Lite deployment and mark the Sonnet rollout as failed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Get and verify a reply from Claude Sonnet 5.5 (Priority: P1)

As a developer, I can send the deployed agent a message the usual way and verify that its reply used Claude Sonnet 5.5 through a US inference profile rather than the Nova stopgap.

**Why this priority**: A successful reply and matching request record prove that the deployed agent made the switch, not just that its configuration changed.

**Independent Test**: Send one valid message that normally receives a reply to the updated deployment. Check that the reply answers the message and that the request’s log record contains the exact verified US profile identifier configured for the deployment.

**Acceptance Scenarios**:

1. **Given** the updated deployment can invoke the Bedrock US inference profile for Claude Sonnet 5.5, **When** a developer sends a valid message that normally receives a reply, **Then** the agent answers the message using Claude Sonnet 5.5 through that profile.
2. **Given** the agent answered the test message, **When** a developer inspects the log record for that same request, **Then** the recorded model ID exactly matches the deployed US profile ID.
3. **Given** the proposed deployment and documentation changes, **When** a reviewer checks their scope and accuracy, **Then** the deployment change is limited to the selected model, all explicit current-model references in the handbook and README agree with that selection, and code, prompts, skills, and tuning are untouched.

### Edge Cases

- A global profile or single-region model ID fails acceptance even if it produces a Claude Sonnet 5.5 reply.
- If the US profile cannot be verified or invoked from the deployment account and region, acceptance is blocked. A reply from another model or profile does not count.
- If the post-deployment test does not produce both a valid reply and a request log record with the exact deployed US profile ID, restore the previous Amazon Nova 2 Lite deployment and mark the Sonnet rollout as failed.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The deployment MUST select the Amazon Bedrock US inference profile for Claude Sonnet 5.5 in place of Amazon Nova 2 Lite. A global profile and a single-region model ID are not acceptable substitutes.
- **FR-002**: The deployed agent MUST answer a valid message through the selected profile using the existing messaging flow.
- **FR-003**: The request log record for that reply MUST show the exact model ID of the selected US inference profile.
- **FR-004**: Every explicit reference to the current model in the handbook or README MUST agree with the new deployment selection. Generic and historical references need not change. The handbook currently names GPT-6 Luna despite the deployment parameter selecting Nova 2 Lite; the README refers to the configured model generically.
- **FR-005**: The deployment change MUST be limited to the value of `ModelId` in `cfn-parameters.json`. Outside that value, only the current-model documentation updates in FR-004 are in scope. Agent code, prompts, skills, and tuning MUST remain unchanged.

### Key Entities

- **US inference profile**: The Bedrock selection that identifies Claude Sonnet 5.5 and limits inference routing to the US.
- **Request log record**: The existing evidence for an individual request, including the model identifier used to verify the switch.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: At least one valid post-deployment test message receives a reply that addresses the message, produced by Claude Sonnet 5.5 through the verified US profile.
- **SC-002**: The log record for that same test request shows an exact match to the verified US profile identifier.
- **SC-003**: Zero explicit references in the handbook or README identify a different model or profile as the current deployment selection.

## Assumptions

- The deployment account is believed to have access to Claude Sonnet 5.5 in Amazon Bedrock. Before rollout, verify the exact US profile identifier for the deployment region and review the live agent’s permissions to invoke it. Do not infer the identifier from the model name. The post-deployment message is the first invocation test; no preflight invocation is required.
- Use one ordinary message and its existing request log for the post-deployment check. No new logging, routing behavior, performance target, or tuning is requested.
