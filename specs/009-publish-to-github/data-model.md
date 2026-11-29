# Data Model: STRIDEr Publishes Its Work to GitHub

**Date**: 2026-11-27 | **Spec**: `specs/009-publish-to-github/spec.md`

There is still no database. What this feature remembers is added to feature 008's session
record, which is kept in the agent's state with the conversation. What exists on GitHub is
asked of GitHub each time: the record is a note of what STRIDEr did, and GitHub is the
truth about what is there (`research.md`, Decision 5).

No token, key, model text, pull request description or person's name is ever logged
(FR-044).

## Added to the session record

Feature 008's record (`specs/008-threat-model-session/data-model.md`) gains two fields.

| Field | Type | Rules |
|-------|------|-------|
| `publications` | list of publications | One for each repository and path this session's model has been published to. |
| `pendingPublication` | pending publication, or none | A request to publish that STRIDEr has announced and not yet acted on. At most one. |

Both are part of the record, so feature 008's rule for a repeated or unfinished message
puts them back with everything else (its FR-063).

### Publication

| Field | Type | Rules |
|-------|------|-------|
| `repository` | string | The repository's name, in GitHub's spelling. |
| `path` | string | The file's path in the repository. |
| `branch` | string | STRIDEr's branch: always `docs/threat-model` (see "Branch name"). |
| `number` | integer | The pull request's number. |
| `url` | string | The pull request's address, given in Slack. |
| `public` | boolean | Whether the repository was public when last published to. |
| `warnedNames` | list of names | For a public repository: every name in the model when the public warning was last given and agreed to. Empty for one that is not public. |
| `publishedOnTurn` | integer | The session's turn when last published. |

A publication is added when a pull request is opened and brought up to date when STRIDEr
adds to it. When its pull request is found merged, or closed and a participant has said to open
another (FR-053), the next publish there opens a
new one and replaces the entry.

**The same repository and path** identify a publication. Names of repositories are compared
without regard to case.

### Pending publication

| Field | Type | Rules |
|-------|------|-------|
| `repository`, `path` | strings | What was asked for, after checking. |
| `announcedOnTurn` | integer | It can be resolved only on a later turn. |
| `public` | boolean | What GitHub said when it was requested. Asked again before writing (FR-018). |
| `reasons` | list of `group`, `public`, `other_session`, `other_system`, `closed_before` | Why it is pending. Each is something STRIDEr had to say first. |
| `newNames` | list of names | For `public`: who the warning must name as newly named. Empty on the first warning. |
| `existing` | object, or none | For `other_session`: the open pull request's `number` and `url`. For `closed_before`: the same, of the pull request closed without merging (FR-053). For `other_system`: the `system` named in the file at the path. |

Requesting another publication while one is pending replaces it. An objection, or any
answer that is not agreement, drops it.

## Names in a model

Used for FR-050. Worked out by the program from the record:

- every name in `participants`;
- every name in `joinedAfter`;
- every name in any threat's `decidedBy`;
- every threat's and mitigation's `owner` that is not empty.

The public warning is owed again when this set holds a name that `warnedNames` does not.

## Path

| Rule | |
|------|---|
| Default | `docs/threat-models/index.md` (FR-019). |
| Given by a participant | Leading and trailing spaces and a leading `/` are removed. |
| Refused when | it is empty or longer than 200 characters; it has a part that is `.` or `..`, or an empty part; it has a backslash, a control character or a character GitHub does not allow in a path; it does not end `.md`; its first part is `.github` or `.git`, compared without regard to case (FR-020). |

### Branch name

Always `docs/threat-model`, in every repository and for every path (FR-008). It is not
worked out from anything. So a repository has at most one open pull request from STRIDEr,
and a request to publish to a different path while one is open is refused (FR-052).

## What is at the path

Read by the program from the default branch when a publication is requested, and from
STRIDEr's branch when it writes. Never shown to the model beyond the last column.

| What is there | What follows | The model is told |
|---------------|--------------|-------------------|
| Nothing | The file is added. | Nothing is there. |
| A folder | Refused (FR-020). | The path is a folder. |
| A file whose first line is `# Threat model: <system>`, same system as the session | Replaced (FR-021). | A model of this system is there and will be replaced; the pull request will show the difference. |
| The same, of a different system | Pending, reason `other_system` (FR-051). | A model of `<system>` is there. Ask whether to replace it or use another path. |
| Any other file | Refused (FR-022). | A file that is not a threat model is there. Ask for another path. |

Systems are compared after trimming and without regard to case.

## States of a publication request

```text
                       ┌─────────── nothing to say first ───────────┐
ask ──▶ checks pass ──▶│                                            ├──▶ published
          │            └─ pending ──next message agrees──▶ re-check ┘
          ▼                  │
        refused              └──anything else──▶ dropped
```

- **Checks** (no write): publishing is set up; the session is finished; the path is
  allowed; the app is installed; the repository is in the organisation, not archived and
  not empty; what is at the path; whether a pull request from the branch is open, whose, and for which path.
- **Nothing to say first** only when there is one participant, the repository is not
  public (or no warning is owed, FR-050), and none of `other_session`, `other_system` and `closed_before`
  applies.
- **Re-check** before writing: the repository's visibility and the pull request's state
  are asked again. If the repository has become public and no warning was given, the
  request goes back to pending with the warning.

## Outcomes

How one attempt to publish ends. Returned by the tools, said by STRIDEr in its own words,
and logged by its key alone.

| Outcome | Meaning |
|---------|---------|
| `opened` | A new pull request was opened. |
| `added` | A commit was added to this session's open pull request. |
| `unchanged` | The model was the same as what is there, on the open pull request or, with none open, on the default branch. Nothing was written. |
| `pending` | Something must be said first. Nothing was written. |
| `dropped` | The pending request was dropped. |

| Refusal | Meaning (FR-041) |
|---------|------------------|
| `not_set_up` | Publishing is not set up for this deployment. The tools are not offered then, so the model learns this from the session summary; the key is kept for the tool's own check. |
| `not_finished` | The session is in progress, or was abandoned. |
| `bad_repository` | Not a repository's name, or an owner that is not the organisation. |
| `bad_path` | The path is not allowed, is a folder, or holds a file that is not a threat model. |
| `not_installed` | A public repository of that name exists and the app is not installed on it. |
| `not_visible` | No repository of that name can be seen: there is none, or it is private and the app is not installed on it. |
| `moved` | The repository has been renamed or moved. |
| `suspended` | The app's access has been suspended. |
| `cannot_write` | The repository is archived, empty, or its rules do not let the app write. |
| `other_path_open` | STRIDEr's open pull request in that repository is for a different path. It must be merged or closed first (FR-052). |
| `branch_not_mine` | A branch of STRIDEr's name exists and holds work that is not STRIDEr's. |
| `no_identity` | STRIDEr could not prove to GitHub who it is: the key is missing, wrong or withdrawn. |
| `unavailable` | GitHub did not answer, or is limiting requests. |

## Settings and the secret

| Name | Kind | Value |
|------|------|-------|
| `GitHubAppClientId` | stack parameter, from the repository variable `X_GITHUB_APP_CLIENT_ID` | The app's client ID. Not secret. Empty turns publishing off. |
| `GitHubAppPrivateKey` | stack parameter, `NoEcho`, from the GitHub secret `X_GITHUB_APP_PRIVATE_KEY_B64` | The app's key, base64 on one line. Empty turns publishing off. |
| `GitHubAppKeyStore` | Secrets Manager secret, made only when both are given | Holds the key. Readable only by the agent's role. |
| `GITHUB_APP_CLIENT_ID`, `GITHUB_APP_KEY_SECRET_ARN` | the agent's environment | Absent when publishing is off. |
| `GitHubOrg` | stack parameter (feature 008) | The organisation. Unchanged. |

One call to GitHub is given 10 seconds, as reading is in feature 008. One publication,
from its first check to its last write, is given 45 seconds in all; when they are spent it
ends as `unavailable` and asking again carries on from what is there (SC-013).

The key is read when first needed and kept in memory for five minutes. A token for a
repository is kept in memory until five minutes before it expires. Neither is written
anywhere.

## Log record

The agent's record for a request gains, when a publication was attempted:

| Field | Value |
|-------|-------|
| `publication` | The outcome or refusal key from the tables above. |
| `publicationRepository` | The repository's name. |
| `publicationPullRequest` | The pull request's number, when there is one. |

No path, no title, no description, no model text, no name, no token and none of GitHub's
error text.
