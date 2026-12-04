# Data Model: Claude Sonnet 5.5 US Inference Profile

The change adds no persisted entities, schema changes, or migrations.

| Existing entity or operational evidence | Relevant fields | Validation and relationship |
|---|---|---|
| Bedrock inference profile | `inferenceProfileId`, `inferenceProfileArn`, `type`, `status`, `models[].modelArn` | The deployment account and source region must expose an active system-defined US profile for Claude Sonnet 5.5. All returned destinations must be US and allowed. The ID is copied verbatim; the ARN identifies the resource for the permission review, not the value to deploy. |
| Stack model selection | `ModelId` in `cfn-parameters.json`; runtime `MODEL_ID` | Replaces `us.amazon.nova-2-lite-v1:0` with the verified profile ID. Value must match the existing `us.` constraint and the verified ID exactly. The same input drives runtime configuration and the profile-specific IAM resource and condition. `ReasoningEffort` remains `default`. |
| Runtime reply | `requestId`, `kind`, `text` | Must be an `answer` with nonempty text that addresses the smoke prompt. `requestId` joins to the single corresponding request record. |
| CloudWatch request record | `requestId`, `kind`, `modelId` (other fields unchanged) | Must represent the same request, have `kind: answer`, and have `modelId` equal to the deployed, verified ID exactly. The record does not contain message or reply text. |
| Rollout evidence (operator notes, not new app storage) | Account/region, profile metadata, permission review outcome, prior deployment ref, deployed ref, smoke request ID and result, rollback outcome if applicable | Keep references and outcome metadata, not secrets or message bodies. |

## Rollout states

- **Nova baseline → Ready** only after profile and permissions verification, scope checks, and confirmation of the Nova baseline and recovery path. Otherwise stay on Nova and mark the rollout blocked.
- **Ready → Deployed, unverified** after the production deploy succeeds and the stack reports the verified ID.
- **Deployed, unverified → Accepted** only when the valid reply and exact matching log are both present for the one CLI smoke message. Slack delivery is not part of acceptance.
- **Ready or Deployed, unverified → Failed** if deployment fails, the live ID differs, or acceptance evidence is missing or wrong. Do not run the acceptance test after a deployment failure or live ID mismatch. Return `main` to Nova and correct the handbook to describe Nova even if Nova is still live. Verify or restore a working Nova deployment, not necessarily the exact prior image, and record recovery separately from Sonnet acceptance.
