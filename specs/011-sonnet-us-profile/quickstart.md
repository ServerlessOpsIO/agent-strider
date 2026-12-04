# Quickstart: Validate the Sonnet US Profile Rollout

Run from the repository root during implementation and rollout. None of these checks was run during planning.

## 1. Verify prerequisites before merging

Use AWS CLI credentials for the **production deployment account**, with access to read the stack, Bedrock profile metadata, the runtime role and CloudWatch Logs, and to invoke the AgentCore runtime after deployment. Arrange review with someone who can inspect effective organization and IAM restrictions. Use Python 3.14, Pipenv, and AWS SAM CLI for local validation. Confirm access to the GitHub `Main` production deployment and its rollback path.

Set `AWS_REGION` to the actual deployment region (confirm it from the live stack or last successful `Main` run). The commands assume the usual `agent-strider-main` stack; confirm its name before proceeding.

```bash
export STACK=agent-strider-main
aws sts get-caller-identity
aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$STACK" \
  --query "Stacks[0].Parameters[?ParameterKey=='ModelId' || ParameterKey=='ContainerTag']"
aws bedrock list-inference-profiles --region "$AWS_REGION" --type-equals SYSTEM_DEFINED \
  --query 'inferenceProfileSummaries[].{Name:inferenceProfileName,Id:inferenceProfileId,Status:status}'
```

Identify the exact Sonnet 5.5 US entry from AWS metadata and the Bedrock model catalog. Set `PROFILE_ID` by copying its returned ID, never by deriving it from the name. Record the previously successful `Main` run, deployment ref and image tag, and confirm that its inputs and image are available if needed for restoration. The current stack should show `us.amazon.nova-2-lite-v1:0`; investigate unexpected state before proceeding.

```bash
aws bedrock get-inference-profile --region "$AWS_REGION" \
  --inference-profile-identifier "$PROFILE_ID" \
  --query '{Id:inferenceProfileId,Arn:inferenceProfileArn,Name:inferenceProfileName,Status:status,Type:type,Models:models[].modelArn}'
ROLE=$(aws cloudformation describe-stack-resource --region "$AWS_REGION" \
  --stack-name "$STACK" --logical-resource-id AgentExecutionRole \
  --query StackResourceDetail.PhysicalResourceId --output text)
aws iam get-role-policy --role-name "$ROLE" --policy-name AgentRuntime \
  --query "PolicyDocument.Statement[?starts_with(Sid, 'Model')]"
```

**Expected**: The profile is active, system-defined, for Claude Sonnet 5.5, routes only to verified US destinations, and supports the existing Converse path. Confirm model access in the deployment account and any provider prerequisites without making an inference call. Compare the live role's Nova policy with the existing template resolved using the verified ID: both the profile resource and the foundation-model condition must resolve to the Sonnet profile ARN. Review invocation actions, permission boundaries, and applicable SCPs for all returned destinations. If any prerequisite is missing or uncertain, stop without merging; do not change IAM in this feature or choose another profile. **No preflight invocation.**

Whoever performs the rollout must record the verified profile and effective-permission evidence in a comment on issue #33 before merging. That comment is the record required to proceed; it does not replace the prerequisite checks above.

## 2. Review the change and deploy

Set `ModelId` to `PROFILE_ID` in `cfn-parameters.json` and reconcile the current-model references identified in [research](research.md). On the implementation branch, review against the target base:

```bash
git diff --name-only origin/main...HEAD
git diff origin/main...HEAD -- cfn-parameters.json docs/handbook README.md
git grep -niE 'gpt-6 luna|us\.openai\.gpt-6-luna|nova.?2.?lite|sonnet|inference.profile|us-west-2' -- docs/handbook README.md
pipenv install --dev
pipenv run test-unit
sam validate --lint
```

**Expected**: Outside planning artifacts, only `ModelId` and in-scope documentation change. Every explicit current-model reference matches the verified selection; generic and historical references may remain. Unit checks and lint pass, but neither proves live availability. Merge only after Step 1: the merge triggers the existing `Main` build/deploy. Branch CI is not a live test. Wait for production deployment to succeed, then verify the stack's `ModelId` exactly matches `PROFILE_ID` by repeating the parameter query from Step 1. If deployment fails or the value differs, do not send the acceptance message. Mark the rollout failed and follow Step 4 even if Nova is already live.

## 3. Send one CLI message and match its log

The existing CLI and the matching request log are sufficient for rollout acceptance. Slack delivery is not tested as part of acceptance.

```bash
export AGENT_RUNTIME_ARN=$(aws cloudformation describe-stacks --region "$AWS_REGION" \
  --stack-name "$STACK" \
  --query "Stacks[0].Outputs[?OutputKey=='AgentRuntimeArn'].OutputValue" --output text)
RUNTIME_ID=$(aws cloudformation describe-stacks --region "$AWS_REGION" \
  --stack-name "$STACK" \
  --query "Stacks[0].Outputs[?OutputKey=='AgentRuntimeId'].OutputValue" --output text)
LOG_GROUP="/aws/bedrock-agentcore/runtimes/${RUNTIME_ID}-DEFAULT"
pipenv run python scripts/invoke.py "What can you do?"
```

This is the first test invocation. Check for `kind: answer` with nonempty text answering the question, not just exit status. Copy its `requestId` into `REQUEST_ID`, then look up that exact request:

```bash
aws logs filter-log-events --region "$AWS_REGION" --log-group-name "$LOG_GROUP" \
  --filter-pattern "{ \$.requestId = \"$REQUEST_ID\" }" \
  --query 'events[].message' --output text
```

Allow up to five minutes after a valid reply for log delivery; retry only the lookup, not the message. This is an operator decision window, not a latency requirement. **Pass** only with a valid reply and its [matching record](contracts/model-selection.md), including `kind: answer` and `modelId` exactly equal to `PROFILE_ID`. Record the deployment ref, verified ID and request ID, without copying message content into logs.

## 4. Restore on failure

If deployment fails, the live stack does not report the verified profile ID, or either acceptance check fails (including no reply, generic error, missing record or a different ID), mark the Sonnet rollout **failed**.

1. **Reconcile the repository.** Through the normal `main` process, return `ModelId` to `us.amazon.nova-2-lite-v1:0` even if Nova is already live. Correct the handbook to describe Nova; do not restore stale GPT-6 Luna references.
2. **Verify or restore live service.** Check whether Nova is still live and check the outcome of any deployment triggered by the `main` correction. If restoration is needed, use the normal `Main` deployment path. If it cannot restore service, use the approved production recovery process with the recorded last-known-good inputs and artifact. A working Nova deployment is required; the exact prior image need not be restored.
3. **Confirm recovery.** Check that the live stack `ModelId`, runtime selection, and role point to `us.amazon.nova-2-lite-v1:0`. Verify service with one ordinary message and its matching Nova request log. Record the recovery result separately and escalate if it cannot be confirmed. Do not accept Sonnet based on Nova recovery.
