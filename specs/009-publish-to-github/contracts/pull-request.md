# Contract: what STRIDEr puts on GitHub

**Date**: 2026-11-27 | **Spec**: `specs/009-publish-to-github/spec.md`

Everything here is laid out by the program in `src/agent/publish.py`, and put on GitHub by
`src/common/common/github/pulls.py`, from the session's
record. The model that drives STRIDEr writes none of it. Unit tests check each against
this file.

## The file

- **Content**: exactly what feature 008's `written_model` gives for the record as it
  stands (`specs/008-threat-model-session/contracts/written-model.md`). Nothing is added,
  not even a link to the pull request.
- **Path**: `docs/threat-models/index.md`, or the participant's (`data-model.md`, "Path").
- **One file**. No other file is added, changed or removed (FR-009).

## The branch

`docs/threat-model`, always (`data-model.md`, "Branch name"), made from the default branch's
latest commit.

## The commit

| | |
|---|---|
| Message, new file | `Add threat model: {system}` |
| Message, replaced file | `Update threat model: {system}` |
| Author and committer | Not given, so that the commit is the app's and is shown as Verified. |

`{system}` is the session's system name on one line, cut to 60 characters.

## The pull request

| | |
|---|---|
| Title | `Threat model: {system}` |
| From | STRIDEr's branch |
| Into | the repository's default branch |
| State | open, ready for review |
| Reviewers, assignees, labels | none (FR-033) |

### Description

Laid out afresh, and replaced whole, each time STRIDEr adds to the pull request.

```markdown
A threat model of **{system}**, from a session on {session date}.

| | |
|---|---|
| Participants | {names} |
| Joined after the session | {names} |
| Threats | Critical {n}, High {n}, Medium {n}, Low {n}, Note {n}, Not rated {n} |
| Decisions | Mitigate {n}, Accept {n}, Transfer {n}, Avoid {n}, None yet {n} |
| Stages skipped | {stage names} |
| Stages not finished | {stage names} |

The model is at `{path}`.

---

Opened by STRIDEr, an AI agent. The participants named the threats, rated them and decided
what to do; STRIDEr asked the questions and recorded the answers. Please review it as you
would any change: it becomes this repository's record of those decisions when it is merged.
```

- The rows "Joined after the session", "Stages skipped" and "Stages not finished" are left
  out when they have nothing to show.
- Names are the names Slack displays, as they are in the model (FR-030).
- Text from people is escaped as in the written model, so it cannot break the table.
- Nothing from the facilitator's notes (FR-003, FR-031).
- No link to Slack, no workspace name, no channel (FR-032).
- When the model replaces one that was there, the description says nothing more: the pull
  request's own list of changes shows the difference.

## What STRIDEr says in Slack

Written by the model from the tool's answer, which gives it:

| Outcome | The model is given |
|---------|--------------------|
| `opened` | The pull request's link. Say it is open and awaits review by someone with rights on the repository. |
| `added` | The link. Say the change was added to the pull request that was already open. |
| `unchanged` | The link, when a pull request is open: say nothing has changed since it was last published. With none open: say the repository already holds this model. |
| A refusal | One plain sentence for the reason (`data-model.md`), and that the model is still in the conversation as a file. No token, no key, none of GitHub's error text (FR-042). |
