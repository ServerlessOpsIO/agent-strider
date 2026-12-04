# Implementation Plan: Claude Sonnet 5.5 US Inference Profile

**Branch**: `feature/011-sonnet-us-profile` | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

## Summary

Replace the Nova 2 Lite stopgap with the exact AWS-verified Claude Sonnet 5.5 US inference profile ID in `cfn-parameters.json`. The existing template carries that value into the runtime and its profile-scoped IAM permissions. Correct explicit current-model handbook references; the README is currently generic. Verify the profile and review live permissions before rollout. Whoever performs the rollout records the verified profile and effective-permission evidence in a comment on issue #33; that comment is the record required to proceed. After deployment, send one ordinary message to the deployed runtime through the existing CLI and check its own request log. If deployment or acceptance fails, mark the Sonnet rollout failed and verify or restore a working Nova deployment; exact prior image restoration is not required. Return `main` to Nova even if Nova is already live, and correct the handbook to describe Nova.

## Technical Context

**Language/Version**: Python 3.14 agent unchanged; SAM/CloudFormation YAML, existing deployment parameter file, and Markdown.

**Primary Dependencies**: Existing Strands Agents SDK `BedrockModel`, Bedrock US inference profile and Converse path, AWS SAM/CloudFormation, AgentCore Runtime, IAM and CloudWatch Logs; GitHub Actions `Main` for production deployment.

**Storage**: No new storage or schema; existing runtime request logs are used for validation. Memory is unchanged.

**Testing**: Existing `pipenv run test-unit` and `sam validate --lint`, diff/documentation review, and one post-deployment CLI smoke message with an exact `requestId` log join. The CLI smoke test and matching log are sufficient for rollout acceptance; Slack delivery is not in scope.

**Target Platform**: Existing Amazon Bedrock AgentCore Linux arm64 runtime; check metadata and permissions in the actual production account and source region.

**Project Type**: Existing Slack/AgentCore service; deployment configuration and documentation only.

**Performance Goals**: None added.

**Constraints**: Change only the `ModelId` deployment value and affected handbook/README references. No code, prompt, skill, logging, role-template, pipeline, or tuning changes; `ReasoningEffort` stays `default`. No guessed ID, substitute profile, or preflight inference.

**Scale/Scope**: One live deployment, one model parameter, two identified handbook pages plus conditional routing text correction, and one smoke request. Exact profile and live permission evidence are rollout prerequisites, not facts established by this plan.

## Constitution Check

- **Before research — PASS (no applicable ratified gates):** `.specify/memory/constitution.md` contains only an unfilled template. Example comments are not project requirements. The feature's explicit scope and rollout gates still apply.
- **After design — PASS:** The design reuses the existing deployment, IAM binding, model client, interface and logging, without adding runtime components or broadening permissions. It preserves rollback and the no-preflight rule. No constitutional violation or exception was identified. Passing this design check does not approve the live rollout; missing profile or permission evidence blocks it.

## Project Structure

### Feature documentation

```text
specs/011-sonnet-us-profile/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── contracts/
│   └── model-selection.md
└── quickstart.md
```

### Repository paths

```text
cfn-parameters.json                 # change only ModelId at implementation
README.md                           # review; generic today, no edit expected
docs/handbook/
├── 01-features.md                  # model and profile
├── 03-configuration.md             # access, routing, parameter and stale default claim
└── 06-observability.md             # verify destination guidance; update only if stale
template.yaml                      # reference only: parameter, runtime env and IAM
src/agent/main.py                   # reference only: model construction and request log
scripts/invoke.py                   # existing smoke client
.github/workflows/main.yml          # existing production rollout/restore path
```

**Structure decision**: Reuse the single existing deployment and runtime. Review all handbook pages and the README for explicit current-model references; leave generic and historical wording alone. The old example in `template.yaml` is outside the allowed implementation diff.

## Phase 0: Research

[research.md](research.md) resolves the selection, integration, permissions, evidence, rollback, and documentation approach from repository context. The production operator must obtain the actual profile ID from AWS before setting the parameter; no identifier has been assumed or live access claimed.

## Phase 1: Design and Contracts

- [Data model](data-model.md): existing configuration, identity and evidence fields; no migrations.
- [Model-selection contract](contracts/model-selection.md): exact profile input and unchanged invocation/log interfaces, with paired acceptance evidence.
- [Quickstart](quickstart.md): scope checks, read-only production prerequisites, `Main` deployment, one-message verification, and explicit restoration on failure.

| Requirements | Verification |
|---|---|
| FR-001 | Verify exact system US profile, review effective permissions, and confirm live stack value. |
| FR-002–003 / SC-001–002 | Confirm one meaningful reply and its same-request CloudWatch record with the exact deployed profile ID. |
| FR-004 / SC-003 | Review handbook and README for zero conflicting current-model references. |
| FR-005 | Diff confirms only `ModelId` and in-scope documentation changed outside planning artifacts; test and lint with existing checks. |

Planning stops after Phase 1; no implementation, deployment, or acceptance validation is performed here.
