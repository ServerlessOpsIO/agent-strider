# Contract: the publishing tools

**Date**: 2026-11-27 | **Spec**: `specs/009-publish-to-github/spec.md`

Two tools let the model that drives STRIDEr publish a session's written model. They follow
feature 008's contract (`specs/008-threat-model-session/contracts/session-tools.md`): the
rules in the right-hand column are kept by the tool's code whatever the model was told, and
a refused call answers with a sentence and is not an error for the caller.

The model never supplies a title, a description, a branch name, a commit message or the
file's content. It supplies a repository's name and, when a participant gave one, a path.

## When the tools are offered

| When | Offered |
|------|---------|
| Publishing is not set up (FR-039) | Neither, ever. After a finished session the session summary tells the model so in one line, so that it can say so when asked. |
| No session, or a session in progress | Neither. |
| The last session is finished | Both, with feature 008's tools for a finished session. That makes 20 at once, the most anywhere. |
| The last session was abandoned | Neither. Asked to publish, STRIDEr says an abandoned session is not published (FR-004); the skill says so. |

## The tools

| Tool | Arguments | What it does, and what the code enforces |
|------|-----------|------------------------------------------|
| `request_publication` | `repository`, `path` (may be empty) | Checks, without writing anything: the session is finished; the repository's name; the path (`data-model.md`, "Path"); that the app is installed and may write; what is at the path; whether a pull request from STRIDEr's branch is open, and whose. Then one of three things. **Refused**, with one of the reasons in `data-model.md`. **Published at once**, when nothing has to be said first. **Pending**, with an answer that tells the model exactly what to say: the announcement to a group; the public warning, naming who is newly named when it is a repeat; that an open pull request from another session exists, with its link; or that a model of another system is at the path. |
| `resolve_publication` | `confirmed` (true, false) | `false` drops the pending request. `true` is refused on the turn the request was made, so it can only follow a later message. `true` asks GitHub again whether the repository is public and what state the pull request is in, then publishes. If the repository has become public and no warning was given, it goes back to pending with the warning. |

**Publishing** is the steps of `research.md`, Decision 5. The tool's answer gives the
outcome (`opened`, `added`, `unchanged`), the pull request's link, and a line telling the
model to give the link and, for `added`, to say that it added to the existing pull request
(FR-034).

**The public warning** is given in the tool's answer as two facts the model must say: that
the pull request will be readable by anyone from the moment it is opened, and that the
model names the participants and who decided what. On a repeat it adds who is newly named
(FR-050).

## How agreement works

| Situation | Messages |
|-----------|----------|
| One participant, a repository that is not public, nothing in the way | The person agrees to the offer and names the repository. `request_publication` publishes. |
| Several participants | One agrees. `request_publication` answers pending; STRIDEr announces the repository and the path. On the next message: `resolve_publication`, true unless it objects. |
| A public repository | `request_publication` answers pending with the warning. On the next message: `resolve_publication`, true **only if it plainly agrees**. Anything else is false. |
| Another session's open pull request, or another system's model at the path | `request_publication` answers pending with the question. If the next message says to add to it or replace it: `resolve_publication`, true. If it gives another path: `request_publication` again with that path, which is refused with `other_path_open` while a pull request from STRIDEr is open in that repository (FR-052). |
| The latest pull request from STRIDEr's branch was closed without merging (FR-053) | `request_publication` answers pending, reason `closed_before`, with its link and the question whether to open a new one. On the next message: `resolve_publication`, true only if it says to. |
| Several of these at once | One pending request carries all the reasons, and STRIDEr says all of them in one reply. One later message that plainly agrees resolves it. |

## The offer

Not a tool. When `resolve_change` confirms a finish and publishing is set up, its answer
ends with an instruction to offer a pull request: the path, and the repository to propose
when exactly one was read in the session (FR-010). The skill carries the rule; the tool's
answer prompts it at the right moment.

## What code cannot enforce

Judged by a person reading a transcript, and by the fixed session:

- That the offer is made, and made once.
- That "plainly agrees" is read strictly after the public warning (FR-016).
- That STRIDEr's words about a failure add nothing to the reason it was given.
- That STRIDEr does not claim to have merged, closed or deleted anything.

## What is not offered

There is no tool to merge, close, delete, re-open, comment on or review a pull request, to
delete or rename a branch, or to change any file but the one at the path. FR-007 is kept by
those tools not existing.
