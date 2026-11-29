# Implementation Plan: STRIDEr Publishes Its Work to GitHub

**Branch**: `feature/009-publish-to-github` | **Date**: 2026-11-27 | **Spec**: `specs/009-publish-to-github/spec.md`

**Input**: Feature specification from `specs/009-publish-to-github/spec.md`

## Summary

When a threat modelling session finishes, STRIDEr offers to open a pull request that adds
the written model to a repository the participants name. It writes only on a yes, only by
pull request, and only to its own branch.

STRIDEr acts on GitHub as an app of its own. The agent holds the app's key, signs a
short-lived proof of identity with it, and exchanges that for a token that lasts an hour
and is narrowed to the one repository. The key travels as the Slack secrets do: a GitHub
secret, a hidden stack parameter, a Secrets Manager secret that only the agent may read.

Two new tools carry the feature, on the pattern feature 008 set for finishing a session:
one requests a publication and one resolves it. Code decides what must be said and agreed
before anything is written: the announcement to a group, the warning for a public
repository, another session's open pull request, another system's model at the path. The
program lays out the commit, the pull request and its description from the session's
record. The model that drives STRIDEr supplies a repository's name and, sometimes, a path.

GitHub is asked what exists before every write, so the same request made twice finds what
the first attempt made and adds nothing.

## Technical Context

**Language/Version**: Python 3.14, in the agent's container on AgentCore Runtime (arm64).
AWS SAM template.

**Primary Dependencies**: `PyJWT` 2.15.1 and `cryptography` 50.0.2, to sign as the app.
Both are **already in the agent's image**, brought in by the packages it pins; they are now
declared in `Pipfile` at those versions. `boto3`, already in the image, to read the key.
The Python standard library for the calls to GitHub, as in feature 008. Nothing new is
installed.

**Storage**: AgentCore Memory, as now. A session's publications are added to its record.
One new Secrets Manager secret for the app's key. No database. See `data-model.md`.

**Testing**: `pytest` through `pipenv run test-unit`, with a stand-in for GitHub and the
scripted model from feature 008. No test contacts AWS, Slack or GitHub. Nothing is tested
against a remote repository (the owner's decision, 2026-11-29). What is first seen on real
use is in `quickstart.md`.

**Target Platform**: AWS, the account and region the agent is in. GitHub's REST interface.

**Project Type**: Changes to an existing agent, its skill, its template and one script.

**Performance Goals**: A publication inside feature 007's 100 seconds for one reply
(SC-013). A first publication makes about ten calls to GitHub, three of them writes spaced
a second apart, so a few seconds. One call is given 10 seconds and one publication 45 in
all, which leaves more than half of the 100 for the model.

**Constraints**:

- No token, key, model text, pull request description, participant's path, person's name
  or GitHub error text in any log, trace, workflow output, issue or pull request of this
  repository (FR-044). The repository is public.
- STRIDEr never writes to a default branch and never merges, closes or deletes. There is no
  tool that could.
- Nothing is written before a person agrees. Code keeps that, not the model.
- GitHub will not say whether a private repository is missing or lacks the app.
- The app's permission, Contents: write, is wider than this feature's use of it. The limit
  is this code and where the app is installed.
- Feature 008's behaviour does not change, apart from the offer at the end of a session.
- Branch deployments are off (issue #10); the first real run is on `main`.

**Scale/Scope**: One workspace, a few publications a week. About 700 lines of Python with
tests; additions to the skill; one new handbook page and edits to five others; a secret, a
permission and two settings in the template.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Not performed, before or after design. `.specify/memory/constitution.md` is still the
unfilled Spec Kit template, so there are no principles or gates to evaluate. This remains
an open item for the project owner and is not treated as a gate failure.

## Decisions the owner should look at

Made by the author during planning. Each is in `research.md` under the number given. The
first two changed the spec.

1. **"No such repository" and "private, without the app" get one reason** (Decision 3).
   GitHub answers both the same way on purpose. STRIDEr can tell a *public* repository
   without the app from one that does not exist, and does. **FR-041, user story 5 and
   SC-008 were reworded.**
2. **STRIDEr may move its own branch** (Decision 6), to open a clean pull request after an
   earlier one was merged or closed. Only when the branch holds nothing but STRIDEr's own
   commits. **FR-026 was reworded.** This is the one place STRIDEr rewrites anything.
3. **The key is stored base64-encoded, in a GitHub secret named `X_GITHUB_APP_PRIVATE_KEY_B64`**
   (Decision 2). Base64 because a key file's line breaks may not survive the deployment;
   that name, chosen by the owner, because GitHub reserves names beginning `GITHUB_`. The
   client ID is the repository variable `X_GITHUB_APP_CLIENT_ID`.
4. **No new package** (Decision 1). The two libraries needed are already in the image, and
   are now declared so that they cannot vanish in an upgrade.
5. **STRIDEr's branch is recognised by GitHub marking its commits as the app's**
   (Decision 4), not by a name anyone could type.
6. **Agreement is kept by code** (Decision 7): two tools, and the second cannot run on the
   message that made the request. Whether a message "plainly agrees" is still the model's
   reading; anything else must be answered as no.
7. **The model never sees a private repository's file** (Decision 8). Of a file already at
   the path it is told only whether it is a threat model, and of which system.
8. **"Unchanged" ignores the model's Date line** (Decision 5), which changes daily.
9. **Reading is left as it is** (Decision 10). Using the app to read public repositories
   would lift GitHub's hourly limit, and belongs with issue #18.
10. **The fixed session checks the pull request with the `gh` command** (Decision 11), so
    the play command never holds the app's key.
11. **With these two tools, 20 are offered at once after a finished session**, the most
    anywhere. It was 18.

Three things the owner should know that are not decisions:

- **A pull request from STRIDEr starts the target repository's workflows**, with its
  secrets. STRIDEr can change one Markdown file and nothing under `.github`, so it cannot
  change what they do. But they will run.
- **The app can do more than STRIDEr does.** Contents: write covers any file on any
  unprotected branch of every repository the app is installed on. Install it only where a
  model belongs.
- **Feature 008 has no recorded test results.** This feature adds an offer, a warning and
  two tools at the end of a session, where the conversation is longest. Playing 008's
  fixed session first would say whether the model copes.

## Owner's answers, 2026-11-29

Given while the checklist and the analysis were walked through. Each is in `spec.md`.

1. **The branch is always `docs/threat-model`** (FR-008). A repository has one open pull
   request from STRIDEr at a time, and another path while one is open is refused (FR-052).
   This replaces the name made from the path.
2. **After a pull request closed without merging, STRIDEr asks before opening another**
   (FR-053). After a merged one it opens the new one at once.
3. **One call to GitHub has 10 seconds and one publication 45** (SC-013).
4. **When publishing is not set up, the session summary says so**, and no tool is offered
   (FR-039).
5. **Nothing is tested against a remote repository.** No test repositories are made, and
   the fixed session's command is not changed. This removed user story 8, FR-046, SC-012
   and decision 10 above.
6. **Acceptance**: every unit test passes, the owner has set the app up from the handbook,
   and **feature 008 has been accepted first**. What rests on the model's judgement is not
   tested and is seen in use. This replaced an earlier answer, under which a trial against
   a public repository blocked acceptance.
7. **The app is created from a manifest**, with one command and one click, as the Slack
   app is (`research.md`, Decision 12).

## Project Structure

### Documentation (this feature)

```text
specs/009-publish-to-github/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── catalog-info.yaml
├── contracts/
│   ├── publishing-tools.md    # The two tools, and how agreement works
│   └── pull-request.md        # The file, the branch, the commit, the pull request
├── checklists/
│   └── requirements.md
└── tasks.md                   # Created later by /speckit-tasks
```

### Source Code (repository root)

```text
src/agent/
├── github_app.py                # New: signing as the app, tokens, the calls to GitHub
├── publish.py                   # New: the rules and the steps of publishing; the
│                                #   description, title and commit message
├── session/
│   ├── record.py                # Changed: publications and the pending publication
│   ├── tools.py                 # Changed: the two tools; the offer after a finish
│   └── summary.py               # Changed: publications and a pending one, for the model
├── main.py                      # Changed: publishing set up or not; log fields
├── github.py                    # Changed: shares its name and path checks; reading unchanged
└── skills/stride-threat-model/
    ├── SKILL.md                 # Changed: a "Publishing" section
    └── references/model.md      # Changed: the offer, after the finish

scripts/play_session.py          # Not changed (see "Owner's answers", 5)
scripts/github_app_setup.py      # New: creates the app from github/manifest.json
github/manifest.json             # New: the app's name, permissions and no webhook
data/sessions/stride-fixed-session.yaml   # Changed: the turns that publish, used only
                                          #   when a repository is given

tests/unit/
├── test_github_app.py           # New: signing, tokens, each refusal, nothing logged
├── test_publish.py              # New: every rule and every path through the steps
├── support/fake_github.py       # New: a stand-in that answers and records the calls
├── session/test_record.py       # Changed
├── session/test_tools.py        # Changed: the two tools, the offer, when they are offered
├── session/test_summary.py      # Changed
├── test_main.py                 # Changed: set up and not set up; the log
├── test_skills.py               # Changed: the publishing rules are in the skill
└── test_skills.py               # (as above; test_play_session.py is not changed)

template.yaml                    # Changed: two parameters, a condition, the secret, the
                                 #   agent's permission to read it, two settings
cfn-parameters.json              # Changed: the client ID and the key
Pipfile, Pipfile.lock            # Changed: PyJWT and cryptography declared; versions as locked

docs/handbook/
├── 11-publishing-to-github.md   # New: creating and installing the app, the key and
│                                #   replacing it, what people need to know, failures
└── 00, 01, 03, 04, 06, 10       # Changed
```

**Moved on 2026-11-29, at the owner's request**: the GitHub client code is in the common
module, `src/common/common/github/`: `app.py` (was `src/agent/github_app.py`), `pulls.py`
(the steps of publishing, from `src/agent/publish.py`) and `public.py` (reading without a
credential, from `src/agent/github.py`) and `reading.py` (the two tools that read a
repository, the rest of that file, which is gone from the agent). The agent keeps what is
particular to a threat model, and the session tool that records a finding. The image copies the common package
beside the agent. The file names below are as first planned.

**Moved again the same day**: the session handling is in the common module too, whole, as
`src/common/common/session/`, with `publish.py` beside it. The agent keeps its entry point,
the prompt builder, the loader, the persona and the skills.

**Structure Decision**: Publishing sits beside reading, in the agent. `github_app.py` knows
how to be the app and how to call GitHub; `publish.py` knows the rules and is written so
that any skill can hand it a document, a path and a description (FR-005). The session's
tools call it. Nothing in the Slack worker changes: a publication's result is words in a
reply.

## Implementation notes

- **Order of work**:
  1. The stand-in for GitHub, then `github_app.py` and `publish.py` with their tests. No
     model and no AWS needed; this proves every rule.
  2. The record, the two tools, the offer, the skill's section.
  3. The template, the parameters and the handbook page for setting the app up.
  4. The owner creates the app and stores its key. Then merge and deploy.
  5. The quickstart, on the first real publication.
- **The app must exist before the merge**, or be deliberately left out. With no key the
  feature is off and nothing else changes (FR-039). Whether an unset GitHub secret gives an
  empty parameter or a failed deployment is open item O4; setting the secret first avoids
  the question.
- **Never log a response from GitHub, a request to it, or an exception from it.** GitHub's
  errors can quote what was sent. A failure is turned into one of the keys in
  `data-model.md` at the point it happens, and only the key travels on. Unit tests assert
  that a distinctive token, key line, name, path and line of the model appear in no log.
- **The token and the key are held in memory only**, never in the agent's state, which is
  saved to AgentCore Memory.
- **Relocking**: declaring two packages at their locked versions should change nothing but
  hashes' ordering. Check the diff, and restore any other entry that moved, as in features
  006 and 007.
- **IAM**: the agent's role gains `secretsmanager:GetSecretValue` on the one new secret,
  and nothing else.
- **Writes are spaced a second apart** and never made in parallel, as GitHub asks.

## Complexity Tracking

No constitution, so no violations to justify.
