---
description: "Implementation and rollout tasks for the Claude Sonnet 5.5 US inference profile"
---

# Tasks: Claude Sonnet 5.5 US Inference Profile

**Branch**: `feature/011-sonnet-us-profile` | **Date**: 2026-12-04  
**Input**: [Plan](plan.md), [specification](spec.md), [research](research.md), [data model](data-model.md), [model-selection contract](contracts/model-selection.md), and [quickstart](quickstart.md)  
**Tests**: Run the existing unit and SAM checks and the specified live acceptance check. No new automated tests, runtime code, or test invocation before deployment.  
**Paths**: Repository-relative. `[P]` marks work that can run in parallel on separate files once its prerequisites are complete.

## Phase 1: Setup

**Purpose**: Prepare the existing tools and identify the production deployment target; do not initialize a new project.

- [ ] T001 Prepare Python 3.14, Pipenv dev dependencies, SAM CLI, and AWS CLI per `specs/011-sonnet-us-profile/quickstart.md`; confirm operator access to the production stack, Bedrock metadata, IAM review, AgentCore invocation, CloudWatch Logs, and the approved deploy/recovery path in `.github/workflows/main.yml`. Confirm the actual account with STS and the source region and stack name from the live stack or last successful Main run.
- [ ] T002 Capture the current stack `ModelId` and `ContainerTag` and the prior successful Main run, deployment ref, and image tag per `specs/011-sonnet-us-profile/quickstart.md`; verify the Nova baseline is `us.amazon.nova-2-lite-v1:0` and confirm the normal and approved recovery paths. Retain the prior inputs and artifact for the recovery path if needed; exact image reuse is not a recovery criterion. Stop and investigate unexpected baseline state.

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish the authoritative selection and effective permissions before implementation and merge. Both checks are read-only; keep Nova in place and record the rollout as blocked if either cannot be established.

- [ ] T003 In the confirmed production account and source region, list system profiles and use `GetInferenceProfile` plus the Bedrock catalog as described in `specs/011-sonnet-us-profile/quickstart.md`. Enforce “The deployment account and source region must expose an active system-defined US profile for Claude Sonnet 5.5. All returned destinations must be US and allowed.” Confirm existing Converse support and account/provider access without invoking inference; capture the exact returned `inferenceProfileId`, `inferenceProfileArn`, `type`, `status`, and `models[].modelArn`. Reject guessed, global, and single-region selections. “The ID is copied verbatim; the ARN identifies the resource for the permission review, not the value to deploy.”
- [ ] T004 Resolve live `AgentExecutionRole` and inspect its `AgentRuntime` model policy per `specs/011-sonnet-us-profile/quickstart.md`. Compare the Nova policy with `template.yaml` resolved using the verified ID: both the profile resource and `bedrock:InferenceProfileArn` condition must resolve to the verified ARN, with foundation-model access scoped through it. Verify required Bedrock invocation actions under effective identity policies, permission boundaries and applicable SCPs for every returned destination. Do not edit IAM, try another profile, or make a preflight inference call.

## Phase 3: User Story 1 — Get and verify a reply from Claude Sonnet 5.5 (P1, MVP)

**Goal**: Replace the Nova selection with the verified Sonnet US profile, align the current-model documentation, and prove the deployed agent answers through that exact profile.

**Independent Test**: On the updated deployment, send one ordinary message that expects a reply. Require an `answer` with nonempty, relevant text and a usable `requestId`; the single CloudWatch request record for that ID must show `kind: answer` and the exact verified, deployed `modelId`. Separately review the diff for only the model value and in-scope documentation changes, and zero conflicting current-model references.

### Implementation and pre-merge checks

- [ ] T005 [P] [US1] Replace only the Nova `ModelId` value in `cfn-parameters.json` with the exact ID from T003, not the ARN. “Value must match the existing `us.` constraint and the verified ID exactly.” The `template.yaml` pattern is `^us\.[a-zA-Z0-9.:_-]+$`; leave its `MODEL_ID` and IAM bindings and `src/agent/main.py` unchanged. “ReasoningEffort remains `default`.” Preserve every other parameter and add no fallback.
- [ ] T006 [P] [US1] Replace the explicit current model and profile in `docs/handbook/01-features.md` with Claude Sonnet 5.5 and the verified US inference profile from T003; leave unrelated and historical text alone.
- [ ] T007 [P] [US1] Update `docs/handbook/03-configuration.md` model access, routing destinations, `ModelId` table and example to match T003. Remove the old model's reasoning-default claim, retaining the explanation that `default` sends no override; do not assert a Sonnet reasoning level.
- [ ] T008 [P] [US1] Compare the fixed region list in `docs/handbook/06-observability.md` with T003 destination metadata; correct the troubleshooting guidance only if stale. Keep logging and generic observability guidance unchanged.
- [ ] T009 [US1] Follow Step 2 of `specs/011-sonnet-us-profile/quickstart.md` to review the diff against `origin/main` and search all `docs/handbook/` pages and `README.md` for conflicting explicit current-model references. Correct only such references; leave the README unchanged if still generic. Confirm that outside planning artifacts the diff changes only `ModelId` in `cfn-parameters.json` and those documentation references; no agent code, prompts, skills, tuning, template, pipeline, or logging changes.
- [ ] T010 [US1] Run `pipenv run test-unit` and `sam validate --lint` per `specs/011-sonnet-us-profile/quickstart.md` against the proposed change; require both to pass before merge without widening scope. These checks and branch CI do not establish live model access.

### Deployment, contract verification, and conditional restoration

- [ ] T011 [US1] Only after T004 and T009–T010 pass and the person performing the rollout has recorded the T003–T004 evidence in a comment on issue #33, merge through the normal main process and wait for `.github/workflows/main.yml` Main production deployment to succeed. Requery the live stack and require its `ModelId` to equal the exact T003 ID. If deploy fails or the value differs, skip T012–T013, mark the rollout failed, and use T014 to reconcile `main` and the handbook and verify or restore live Nova service.
- [ ] T012 [US1] After T011 succeeds, resolve the live stack's `AgentRuntimeArn` and `AgentRuntimeId` outputs and send the first and only Sonnet test message using `pipenv run python scripts/invoke.py "What can you do?"` as in `specs/011-sonnet-us-profile/quickstart.md`. For the reply, “Must be an `answer` with nonempty text that addresses the smoke prompt.” Capture a usable `requestId`. No reply, an error, or unusable reply evidence fails the rollout; proceed to T014 rather than sending again.
- [ ] T013 [US1] Check the request evidence contract in `specs/011-sonnet-us-profile/contracts/model-selection.md`: filter `/aws/bedrock-agentcore/runtimes/<runtime-id>-DEFAULT` in the deployment region by exact reply `requestId`. “`requestId` joins to the single corresponding request record.” The record “Must represent the same request, have `kind: answer`, and have `modelId` equal to the deployed, verified ID exactly. The record does not contain message or reply text.” Allow up to five minutes after a valid reply for log delivery; retry only the lookup. Accept Sonnet only with both the valid CLI reply and exact matching log; Slack delivery is not required. Otherwise mark it failed and proceed to T014.
- [ ] T014 [US1] On rollout failure, follow Step 4 of `specs/011-sonnet-us-profile/quickstart.md`: return `main` to `us.amazon.nova-2-lite-v1:0` even if Nova is already live, and correct the handbook to describe Nova rather than restoring stale GPT-6 Luna references. Check the result of any resulting `Main` deployment; verify live Nova service or restore it via the normal deployment path, using approved production recovery with the T002 inputs and image if needed. The exact prior image is not required. Confirm the live stack value, runtime selection, and role point to `us.amazon.nova-2-lite-v1:0`; verify recovery with one ordinary message and its matching Nova request log. Record recovery separately, escalate if not confirmed, and never treat Nova recovery as Sonnet acceptance. If Sonnet passed, mark this task not applicable.

## Phase 4: Polish & Cross-Cutting Concerns

**Purpose**: Close the rollout with traceable, privacy-preserving evidence and no extra production changes.

- [ ] T015 Reconcile the operator rollout notes against `specs/011-sonnet-us-profile/data-model.md` and `specs/011-sonnet-us-profile/quickstart.md`. Record the account and region, available profile metadata and permission outcome, prior and deployed refs, smoke request ID and outcome if attempted, and rollback outcome if applicable. State blocked, accepted, or failed with the reason; distinguish recovery from acceptance. “Keep references and outcome metadata, not secrets or message bodies.” Add no application storage or logging.

## Dependencies & Execution Order

- **Setup → Foundation → US1 → Closeout**. T001 → T002 → T003 → T004. A blocked prerequisite prevents deployment and goes directly to T015 for closeout.
- **US1** is the sole story and has no cross-story dependencies. After T004, T005–T008 can run together; T009 waits for all four. T009 → T010 → T011.
- **Live gate**: T011 → T012 → T013 on the successful path. Failed deployment or acceptance goes to T014; T015 follows acceptance or the documented failure/recovery outcome. T013 uses T012's request ID and cannot run independently of the reply.

### Parallel Example: User Story 1

After the profile and permission checks, assign T005 (`cfn-parameters.json`), T006 (`docs/handbook/01-features.md`), T007 (`docs/handbook/03-configuration.md`), and T008 (`docs/handbook/06-observability.md`) to separate workers using the same verified metadata. Join for T009; keep deployment and live validation serial.

## Implementation Strategy

**MVP first**: Complete Setup, Foundation, and US1. Stage the parameter and documentation changes only after verification; deploy only after scope review and local checks; stop at the live contract gate to accept or restore. Configuration or pipeline success alone is not an MVP pass.

**Incremental delivery**: Work in reviewable increments—read-only readiness evidence, scoped config/documentation diff, then one gated production rollout with closeout. There is no later story or substitute model to ship if readiness or acceptance fails.
