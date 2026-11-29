# Quickstart: Validating Publishing to GitHub

**Date**: 2026-11-27 | **Spec**: `specs/009-publish-to-github/spec.md`

How to prove the feature works. Nothing here is tested against a remote repository: there
are no test repositories and no trials on GitHub (the owner's decision, 2026-11-29). The
rules are proved by unit tests against a stand-in for GitHub. What cannot be known without
GitHub is looked at on the first real publication, in scenario C.

Record the result of each scenario at the end of this file when it is run.

## Prerequisites

- `pipenv install --dev`
- For B onward: owner's rights in the `ServerlessOpsIO` organisation, and the right to set
  secrets on this repository.
- For C: the `serverlessops` Slack workspace, and the `gh` command.
- Before C: feature 008's fixed session played three times, and its results recorded in
  `specs/008-threat-model-session/quickstart.md`. Feature 008 must be accepted first
  (`spec.md`, "How acceptance is judged").

## A. Unit tests (no AWS, no Slack, no GitHub)

```bash
pipenv run test-unit
```

Expected: every test passes, including those of features 001 to 008 (SC-014).

## B. Set-up, from the handbook alone (US7; SC-011)

Follow `docs/handbook/11-publishing-to-github.md` and nothing else. Note anything it left
out. In outline:

1. `pipenv run github-app create`, and choose **Create GitHub App** on GitHub. Check on the
   app's page that it has three permissions and no others (Contents, read and write; Pull
   requests, read and write; Metadata, read) and no webhook (`research.md`, O9).
2. Install it only on the repositories a threat model belongs in.
3. Check that the secret `X_GITHUB_APP_PRIVATE_KEY_B64` and the variable
   `X_GITHUB_APP_CLIENT_ID` exist: `gh secret list` and `gh variable list`.
4. Merge and let the **Main** workflow deploy.

Expected: the stack has a secret for the key, and the deployment's log shows the key only
as `***`. Until steps 3 and 4 are done, publishing is off and STRIDEr does not offer it.

## C. The first real publication

Not a trial: the first time a real session's model is published. Prefer a repository that
is not public for it. Look at these, which are believed and have not been tried
(`research.md`, open items), and record each in that file:

| Look at | Open item | If it is not so |
|---|---|---|
| STRIDEr offered at the end of the session, said the path, and published only after a yes. | O7 | The rules are kept by code either way; the wording is the skill's. |
| The pull request is open, into the default branch, from `docs/threat-model`, and changes one file. | | A defect. |
| It was opened by the app: `gh pr view <number> --json author` shows a bot whose name is the app's. | O1 | See O1. |
| Its commit is marked **Verified** on GitHub. | O6 | STRIDEr will not recognise its own branch after a merge. See O6. |
| The file is the model posted in Slack. | | A defect. |
| The description has the participants, the counts and the closing statement, and no link to Slack. | | A defect. |
| The agent's log record has `publication`, `publicationRepository` and `publicationPullRequest`, and nothing else about it. | | A defect. |
| The repository was named in the same case as GitHub spells it, or it worked in another case. | O8 | See O8. |

Later, as they happen in use, note in the Results table: publishing again after a change
(one pull request, two commits); publishing after a merge (a new pull request showing only
what differs); and the first publication to a public repository (the warning came first,
and nothing was written until a plain yes).

## D. The key (US7; SC-010, SC-011)

1. Replace the key, following the handbook alone. Expected: STRIDEr publishes with the new
   key, and the old one no longer works once deleted on the app's page.
2. Search the agent's log group and the deployment's log for the first line of the key file
   and for `ghs_`. Expected: nothing.

## E. What features 001 to 008 still do (SC-014)

Run feature 008's quickstart scenarios C (the fixed session) and E (a session in a direct
message). Expected: unchanged, apart from the offer at the end where publishing is set up.

## Results

| Scenario | Date | Result | Notes |
|---|---|---|---|
| A | 2026-11-29 | 1,146 passed | Before this feature: 897 (T001). `sam validate --lint` passes. Run on the feature branch, before the merge. |
| B | | | |
| C | | | |
| D | | | |
| E | | | |
