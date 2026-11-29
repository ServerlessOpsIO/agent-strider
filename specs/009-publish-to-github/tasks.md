# Tasks: STRIDEr Publishes Its Work to GitHub

**Input**: Design documents from `/specs/009-publish-to-github/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md,
contracts/publishing-tools.md, contracts/pull-request.md

**Tests**: Included. FR-045 requires unit tests against a stand-in for GitHub, and none may
contact AWS, Slack or GitHub.

**Organization**: Tasks are grouped by user story. All paths are in this repository
(`engineering-agents`). Tasks marked **(owner)** need the GitHub organisation's settings,
the AWS deployment account, the `serverlessops` Slack workspace or the owner's judgement,
and can only be done by the project owner.

**Rules that apply to every task**:

- No token, key, model text, pull request description, participant's path, person's name
  or GitHub error text is logged, at any level, including in exception handlers (FR-044).
  A response from GitHub, a request to it and an exception from it are never logged. A
  failure is turned into one of the keys in `data-model.md`, "Outcomes", where it happens,
  and only the key travels on.
- No test contacts AWS, Slack or GitHub.
- No package is installed that is not already in the image. `PyJWT` and `cryptography` are
  declared at their locked versions and nothing else in `Pipfile.lock` may move.
- The token and the key are held in memory only, never in the agent's state.
- There is no tool, and no function, that merges, closes, deletes, comments on or reviews a
  pull request, deletes or renames a branch, or writes to a default branch (FR-007).
- Nothing is written to GitHub before a person agrees. Code keeps that, not the model.
- Writes to GitHub are made one at a time, a second apart.
- Feature 008's behaviour does not change, apart from the offer at the end of a session.
  Its tests are changed only where a task says so.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on incomplete tasks)
- **[Story]**: User story label (`[US1]` to `[US8]`)
- Every task names a file path

---

## Phase 1: Setup

**Purpose**: Record the starting point, declare the two libraries, and build the stand-in
for GitHub that every later test uses.

- [X] T001 Run `pipenv install --dev` and `pipenv run test-unit`; record the number of passing tests (897 on 2026-11-29) in `specs/009-publish-to-github/quickstart.md` under Results, so that SC-014 can be checked later
- [X] T002 Declare `pyjwt = "==2.15.1"` and `cryptography = "==50.0.2"` under `[packages]` in `Pipfile` and relock. Read the diff of `Pipfile.lock`: nothing but those two entries moving to the default section and the content hash may change; restore any other entry that moved, as in features 006 and 007 (`plan.md`, "Relocking")
- [X] T003 [P] Write the stand-in for GitHub in `tests/unit/support/fake_github.py`: a class holding repositories (name, default branch, public or not, archived, empty, installed or not, suspended), branches with their commits (author, verified), files at paths on a branch, and pull requests (number, head, base, state, opened by). It answers the calls `research.md` lists (the installation of a repository, the installation token, the repository, a branch, comparing a branch with the default, contents at a path, creating and moving a branch, putting a file, listing, opening and changing a pull request, and the unauthenticated repository probe), records every call in order with its method and whether it was a write, can be told to fail the next call with a status (401, 403 with a rate limit, 404, 409, 422, 5xx, a timeout), and refuses any call it does not know so that an unexpected request fails the test

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Being the app, the rules of a publication, and the record. Every story needs
these, and none needs the model or AWS.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

### Being the app

- [X] T004 Write `src/agent/github_app.py`, part one, signing and tokens (`research.md`, Decision 1 and 2): read the key from Secrets Manager by `GITHUB_APP_KEY_SECRET_ARN` and keep it in memory for five minutes; accept the key as PEM or as base64 of PEM; sign an RS256 JWT with the client ID from `GITHUB_APP_CLIENT_ID` as `iss`, `iat` 60 seconds in the past and `exp` no more than 10 minutes ahead; find the repository's installation; ask for an installation token narrowed to that one repository and to Contents, Pull requests and Metadata; keep a token in memory, by repository, until five minutes before it expires. A function `set_up()` says whether both settings are present. Tests in `tests/unit/test_github_app.py` with a key generated in the test and a fake Secrets Manager client: the claims, both key forms, the caches and their expiry, a key that is not a key, and that the key and the token appear in no log record and in no exception's text
- [X] T005 Write `src/agent/github_app.py`, part two, the calls and the failures: one function that makes a call with the standard library, as `src/agent/github.py` does, follows no redirect, sets a timeout, and turns every failure into one key from `data-model.md` and nothing else: 401 on signing or on the token → `no_identity`; 404 on the installation, then the unauthenticated probe → `not_installed` when a public repository of that name exists, `not_visible` otherwise; 301 → `moved`; a suspended installation → `suspended`; 403 or 429 with a rate limit, 5xx, a timeout or no connection → `unavailable`; 403 otherwise, an archived or empty repository, or a rule refusing the write → `cannot_write`. Writes wait until a second after the last write. Each call has a timeout of 10 seconds, the same as reading in `src/agent/github.py`, and one publication, from its first check to its last write, has 45 seconds in all: when that is spent no further call is made and the publication ends as `unavailable` (SC-013). Both numbers are named constants. Tests in `tests/unit/test_github_app.py`, against `tests/unit/support/fake_github.py`, one for each key, a call that times out, a publication that runs out of its 45 seconds between two writes (with a clock the test controls) and makes no further call, and that GitHub's error text is in no log record, no return value and no exception's text

### The rules of a publication

- [X] T006 [P] Write `src/agent/publish.py`, part one, the rules that touch nothing (`data-model.md`, "Path", "Branch name", "Names in a model"; `contracts/pull-request.md`). The path: the default is `docs/threat-models/index.md`; from a participant's path "leading and trailing spaces and a leading `/` are removed"; it is refused when "it is empty or longer than 200 characters; it has a part that is `.` or `..`, or an empty part; it has a backslash, a control character or a character GitHub does not allow in a path; it does not end `.md`; its first part is `.github` or `.git`, compared without regard to case". The branch name: always `docs/threat-model`, one constant, worked out from nothing. The repository's name: a name only, or the organisation's own owner in front; any other owner or a web address outside the organisation is `bad_repository`; share the checks with `src/agent/github.py` and do not copy them. The names in a model: participants, `joinedAfter`, every threat's `decidedBy`, and every non-empty `owner` of a threat or a mitigation. Tests in `tests/unit/test_publish.py` for each rule and each refusal
- [X] T007 [P] Add to `src/agent/publish.py` the words the program writes (`contracts/pull-request.md`): the title `Threat model: {system}`; the commit messages `Add threat model: {system}` and `Update threat model: {system}`; and the description, laid out from the record in the contract's order (the system and the session's date; the participants and who joined after; threats counted by severity; decisions counted by kind; stages skipped or not finished; the path; the closing statement that STRIDEr, an AI agent, opened it after a session in which the participants did the threat modelling). `{system}` in the title and the commit message is the session's system name "on one line, cut to 60 characters". In the description, "text from people is escaped as in the written model, so it cannot break the table", and the rows "Joined after the session", "Stages skipped" and "Stages not finished" "are left out when they have nothing to show". No link to Slack, no mention, no reviewer, no co-author (FR-030 to FR-032). Tests in `tests/unit/test_publish.py`: a full record, one with stages skipped, one with nobody joined after, a system name of more than 60 characters and one with a line break, a name holding `|`, and that the facilitator's notes and any Slack address are nowhere in it
- [X] T008 Add to `src/agent/publish.py` what is at the path and whose a branch is (`data-model.md`, "What is at the path"; `research.md`, Decisions 4 and 8), reading through `src/agent/github_app.py`: nothing; a folder (`bad_path`); a file whose first line is `# Threat model: <system>` of the same system, "compared after trimming and without regard to case" (replace); the same of a different system (`other_system`, with the system's name and nothing else of the file); any other file (`bad_path`). A branch is STRIDEr's when a pull request from it was opened by the app, or every commit it has ahead of the default branch is by the app and marked Verified; otherwise `branch_not_mine`. Tests in `tests/unit/test_publish.py` for each row and both branch rules, that no content of an existing file is returned beyond the system's name, and that nothing read from the repository is put into the session's record (FR-023)

### The record

- [X] T009 Add `publications` and `pendingPublication` to `src/agent/session/record.py` with the fields and rules of `data-model.md`: a publication has `repository`, `path`, `branch`, `number`, `url`, `public`, `warnedNames`, `publishedOnTurn`, and "the same repository and path identify a publication", names "compared without regard to case"; a pending publication has `repository`, `path`, `announcedOnTurn`, `public`, `reasons` (a list of `group`, `public`, `other_session`, `other_system`), `newNames`, `existing`; "at most one", and "requesting another publication while one is pending replaces it". Both are restored with the rest of the record for a repeated or unfinished message (feature 008, FR-063). A record written before this feature reads as having neither. Tests in `tests/unit/session/test_record.py`

**Checkpoint**: `pipenv run test-unit` passes. Nothing STRIDEr does has changed yet.

---

## Phase 3: User Story 1 - A finished model becomes a pull request (Priority: P1) 🎯 MVP

**Goal**: One person finishes a session, is offered a pull request, names a repository that
is not public, and gets the link.

**Independent Test**: the unit tests of this phase, against the stand-in for GitHub. Nothing is
tested against a remote repository.

- [X] T010 [US1] Write the steps of publishing in `src/agent/publish.py` for the case where nothing is there yet (`research.md`, Decision 5): find a pull request with `head` STRIDEr's branch; with none open, create the branch from the default branch's head, put the file with no author or committer given (so GitHub marks the commit as the app's), and open the pull request into the default branch with the title and description of T007. The file is byte for byte `written_model(record, repositories, today)` from `src/agent/session/render.py`, the same call that makes the Slack file (FR-002). First, when no pull request is open and the file at the path on the default branch equals the model, "ignoring the model's Date line", nothing is written and the outcome is `unchanged` with no link: the repository already holds this model (FR-025). Otherwise it returns `opened`, the number and the address. The function takes a document, a path, a title, a description and a commit message, and knows nothing of threat models (FR-005). Tests in `tests/unit/test_publish.py` against the stand-in: the calls in order, exactly three writes, none to the default branch, the file equal to the model, and no call that writes when the default branch already holds the same model with another date
- [X] T011 [US1] Add `request_publication(repository, path="")` to the `Turn` class in `src/agent/session/tools.py` (`contracts/publishing-tools.md`), for the path that publishes at once: the checks of `data-model.md`, "States of a publication request", none of which writes; then, when there is one participant, the repository is not public and nothing is in the way, publish, add the publication to the record with `publishedOnTurn`, and answer with the outcome, the link and a line telling the model to give the link (FR-034). Until their own phases add them (US3, US4, US6), a public repository, a session with more than one participant, another session's open pull request, an open pull request for another path (FR-052), a latest pull request closed without merging (FR-053) and another system's model at the path are each refused with a fixed sentence and no write: nothing this phase leaves out may fall through to publishing. Tests in `tests/unit/session/test_tools.py` with the stand-in: the path that publishes, no write for a public repository, for a group, with a pull request open for another path, or after one closed without merging, and that the tool takes no account of who asks: a request on a message from a person who joined after the session is handled as any other, and no call is made about a person's rights on the repository (FR-013)
- [X] T012 [US1] Offer the tools and the offer: in `src/agent/session/tools.py`, `tools_for(record)` includes the two publishing tools only when `github_app.set_up()` is true and the last session is finished, not abandoned (20 tools then, 18 without); and when `resolve_change` confirms a finish and publishing is set up, its answer ends with the instruction to offer a pull request, giving the default path and the repository to propose "when exactly one was read in the session" (FR-010). Tests in `tests/unit/session/test_tools.py`: each row of "When the tools are offered", the instruction with one repository read, with none and with two
- [X] T013 [P] [US1] Show publications to the model in `src/agent/session/summary.py`: for each, the repository, the path and the pull request's address; and a pending one with what it is waiting for. When publishing is not set up and the last session is finished, the summary carries one line instead: publishing to GitHub is not set up for this deployment, and if asked STRIDEr says so and that the owner can turn it on (FR-039). Tests in `tests/unit/session/test_summary.py`, including that the line is absent when publishing is set up and during a session in progress
- [X] T014 [US1] In `src/agent/main.py`, pass what the tools need to reach GitHub as the app, and add to the request's log record `publication`, `publicationRepository` and `publicationPullRequest` when a publication was attempted, and nothing else about it (`data-model.md`, "Log record"). Tests in `tests/unit/test_main.py` with the scripted model of `tests/unit/support/fake_model.py`: a session finished and published in one run, the three fields present, and a distinctive token, key line, name, path and line of the model in no log record
- [X] T015 [P] [US1] Add a "Publishing" section to `src/agent/skills/stride-threat-model/SKILL.md` and the offer to `src/agent/skills/stride-threat-model/references/model.md`: offer once, after the model and the notes are posted; state the path; propose the repository when the tool's answer names one; a participant may ask later without being offered (FR-012); give the link when it is done; never say a pull request was merged, closed or deleted. Tests in `tests/unit/test_skills.py` that each rule is there

**Checkpoint**: A session by one person ends in a pull request, in unit tests.

---

## Phase 4: User Story 2 - STRIDEr writes only what was agreed, where it is allowed (Priority: P1)

**Goal**: Nothing unfinished, nothing but the model, nothing on a default branch, nothing
on a branch that is not STRIDEr's.

**Independent Test**: the unit tests of this phase, against the stand-in for GitHub. Nothing is
tested against a remote repository.

- [X] T016 [US2] In `src/agent/session/tools.py`, refuse `request_publication` with `not_finished` for a session in progress and for an abandoned one, checked in the tool as well as by the tool not being offered (FR-004); and add to `src/agent/skills/stride-threat-model/SKILL.md` that STRIDEr says an abandoned session is not published. Tests in `tests/unit/session/test_tools.py` and `tests/unit/test_skills.py`
- [X] T017 [US2] In `src/agent/publish.py`, refuse with `branch_not_mine`, before any write, when a branch of STRIDEr's name exists and T008 does not find it STRIDEr's (FR-008, FR-028); and refuse to write when the branch to be written is the repository's default branch, whatever its name. Tests in `tests/unit/test_publish.py`: a branch a person made, STRIDEr's branch with one commit by a person added, a repository whose default branch is itself named `docs/threat-model`; no write in any
- [X] T018 [P] [US2] Tests in `tests/unit/test_publish.py` and `tests/unit/session/test_tools.py` for what is never done: across every test in both files the stand-in records no merge, close, delete, comment, review or change to a default branch (assert it in one shared check on the stand-in's record of calls); the facilitator's notes are in no file, title, description or commit message (FR-003); `src/agent/session/tools.py` offers no tool whose name or description speaks of merging, closing or deleting; and a file at the path that is not a threat model is refused with `bad_path` and no write (FR-022)

**Checkpoint**: US1 and US2 together are the least that can be deployed.

---

## Phase 5: User Story 3 - A public repository needs a second yes (Priority: P2)

**Goal**: Before anything is written to a public repository, a warning and one
participant's plain yes on a later message.

**Independent Test**: the unit tests of this phase, against the stand-in for GitHub. Nothing is
tested against a remote repository.

- [X] T019 [US3] In `src/agent/session/tools.py`, make `request_publication` answer `pending` with the reason `public` when the repository is public: set the pending publication with `announcedOnTurn`, write nothing, and answer with the two facts the model must say, "that the pull request will be readable by anyone from the moment it is opened, and that the model names the participants and who decided what" (FR-016, FR-017). Add `resolve_publication(confirmed)`: `false` drops the pending request and answers `dropped`; `true` "is refused on the turn the request was made"; `true` on a later turn asks GitHub again whether the repository is public and what state the pull request is in, then publishes and records `public` and `warnedNames`; "if the repository has become public and no warning was given, it goes back to pending with the warning" (FR-018). Tests in `tests/unit/session/test_tools.py`: no write before the yes, `true` on the same turn refused, `false` drops, a repository that turns public between the request and the yes, one that turns private
- [X] T020 [P] [US3] Add to `src/agent/skills/stride-threat-model/SKILL.md`: after the public warning, only a message that plainly agrees is a yes; "yes", "go ahead" and "publish it" are; a question, a yes with a condition ("ok, but take my name out"), a change of subject, or silence about it is a no; asked to undo a public pull request, STRIDEr says it cannot and that closing it does not make unread what was read; either participant's yes is enough and an objection that arrives first drops it (`spec.md`, Clarifications). Tests in `tests/unit/test_skills.py`

**Checkpoint**: A public repository can be published to, and never without the warning.

---

## Phase 6: User Story 4 - A changed model, and a second model, show what changed (Priority: P2)

**Goal**: Publishing again adds to the open pull request; a merged or closed one gives a
new one; an existing model is replaced so the difference shows; nobody else's work is
touched unasked.

**Independent Test**: the unit tests of this phase, against the stand-in for GitHub. Nothing is
tested against a remote repository.

- [X] T021 [US4] In `src/agent/publish.py`, the steps when this session's pull request is open (`research.md`, Decision 5): read the file on STRIDEr's branch; when it equals the model, "ignoring the model's Date line", write nothing and return `unchanged`; otherwise put the file with the file's `sha` and the message `Update threat model: {system}`, bring the description up to date, and return `added` (FR-024, FR-025). No second pull request is ever opened while one is open. Tests in `tests/unit/test_publish.py`: unchanged with a new date, a changed model (two writes), the description changed with it
- [X] T022 [US4] In `src/agent/publish.py`, the steps for a new pull request after an earlier one (FR-026; `research.md`, Decision 6; after a merged one at once, after one closed without merging only when T023's question has been answered): with no branch left, create it; with STRIDEr's branch left and holding nothing but STRIDEr's own commits, move it to the default branch's head and go on as for a new pull request; with anything else on it, `branch_not_mine`. Replace the record's entry for that repository and path. Treat GitHub's "already exists" for a branch or a pull request as found, and read what is there (FR-027). Tests in `tests/unit/test_publish.py`: merged with the branch deleted, merged with the branch left, closed, the same request made twice, and a failure after each of the three writes followed by the request again, each ending with one branch and one pull request
- [X] T023 [US4] In `src/agent/session/tools.py`, the three cases that must be asked about first: the latest pull request from STRIDEr's branch was closed without being merged, whichever session opened it → `pending` with the reason `closed_before` and `existing` holding its number and address, and a new one is opened only on `resolve_publication(true)` (FR-053); an open pull request from STRIDEr's branch that this session's record does not hold → `pending` with the reason `other_session` and `existing` holding its number and address (FR-049); a model of another system at the path → `pending` with the reason `other_system` and `existing` holding that system's name (FR-051). `resolve_publication(true)` then adds to the one or replaces the other; An open pull request from STRIDEr's branch for a different path, whichever session opened it, is refused with `other_path_open` and its address, and nothing is written (FR-052); the path of a pull request this session did not open is read from the files it changes. A model of the same system at the path is replaced with no question, and the answer says the pull request will show the difference (FR-021). Tests in `tests/unit/session/test_tools.py` for each
- [X] T024 [US4] In `src/agent/session/tools.py`, warn again only for a new name (FR-050): publishing again to a public repository is `pending` with `public` only when the names of T006 hold one that the publication's `warnedNames` does not, and `newNames` carries those names for the warning; otherwise it publishes with no second warning. A publication whose pull request GitHub now shows merged or closed counts as never warned, so the new pull request there always gets the warning; this is decided when the request is made, before the record's entry is replaced. Tests in `tests/unit/session/test_tools.py`: a change that names nobody new, a new owner, a person joined after, a second repository that is public (always warned the first time), and a new pull request after a merged one and after a closed one (always warned)
- [X] T025 [P] [US4] Add to `src/agent/skills/stride-threat-model/SKILL.md`: say that a commit was added to the existing pull request and not a new one opened; say when nothing had changed; put the question for another session's pull request and for another system's model, and take another path as an answer. Tests in `tests/unit/test_skills.py`

**Checkpoint**: Publishing twice is safe and shows what changed.

---

## Phase 7: User Story 5 - When it cannot be done, the person knows why (Priority: P2)

**Goal**: Each reason a person can act on is told apart, nothing is retried by STRIDEr, and
asking again is safe.

**Independent Test**: the unit tests of this phase, against the stand-in for GitHub. Nothing is
tested against a remote repository.

- [X] T026 [US5] In `src/agent/session/tools.py`, give each refusal of `data-model.md`, "Outcomes", one fixed sentence for the model, written in the code and holding nothing from GitHub: `not_set_up`, `not_finished`, `bad_repository`, `bad_path` (three forms: not allowed, a folder, a file that is not a threat model), `not_installed`, `not_visible` (saying it may not exist or may be private without the app), `moved`, `suspended`, `cannot_write`, `other_path_open`, `branch_not_mine`, `no_identity`, `unavailable`; each says the model is still in Slack and that asking again is safe (FR-040, FR-041). No call is retried by the code. Tests in `tests/unit/session/test_tools.py`: one for each, driving the stand-in to fail, asserting the key, the sentence, no write after the failure, and that the stand-in's error text is in no answer
- [X] T027 [P] [US5] Tests in `tests/unit/test_main.py` that a refused publication logs its key in `publication` and the repository's name, with no pull request number, and that the reply is an ordinary reply and not the apology of feature 007; and in `tests/unit/test_publish.py` that a failure between writes leaves the record without a publication, so the next request reads GitHub and carries on
- [X] T028 [P] [US5] Add to `src/agent/skills/stride-threat-model/SKILL.md`: say the reason as given and add nothing to it; do not try again unasked; say what the person can do. Tests in `tests/unit/test_skills.py`

**Checkpoint**: Every refusal in the data model has a test and a sentence.

---

## Phase 8: User Story 6 - Several people agree before anything is published (Priority: P2)

**Goal**: With more than one participant STRIDEr announces the repository and the path, and
acts on the next message unless it objects.

**Independent Test**: the unit tests of this phase, against the stand-in for GitHub. Nothing is
tested against a remote repository.

- [X] T029 [US6] In `src/agent/session/tools.py`, make `request_publication` answer `pending` with the reason `group` when the session has more than one participant, counting those who joined after: the answer tells the model to announce the repository and the path; `resolve_publication` is true on the next message unless it objects (FR-014, FR-016). When several reasons apply, "one pending request carries all the reasons, and STRIDEr says all of them in one reply", and one later message that plainly agrees resolves it. Tests in `tests/unit/session/test_tools.py`: a group and a repository that is not public; a group and a public one (one pending, both reasons, one yes); an objection; a second request replacing the first
- [X] T030 [P] [US6] Add to `src/agent/skills/stride-threat-model/SKILL.md` the announcement for a group, on feature 008's rule for announcing and objecting, and that with `public` among the reasons the stricter reading of a yes applies. Tests in `tests/unit/test_skills.py`

**Checkpoint**: All the ways agreement works in `contracts/publishing-tools.md` have tests.

---

## Phase 9: User Story 7 - The owner sets up and looks after STRIDEr's identity (Priority: P3)

**Goal**: The app's key travels as the Slack secrets do, only the agent can read it, and
with no key the feature is off and nothing else changes.

**Independent Test**: `quickstart.md`, scenarios B and D.

- [X] T031 [US7] In `template.yaml`: parameters `GitHubAppClientId` (default empty) and `GitHubAppPrivateKey` (`NoEcho`, default empty); a condition true only when both are given; under it the Secrets Manager secret `GitHubAppKeyStore` holding the key; on the agent's role, under the condition, `secretsmanager:GetSecretValue` on that one secret and nothing else; in the runtime's environment, under the condition, `GITHUB_APP_CLIENT_ID` and `GITHUB_APP_KEY_SECRET_ARN`. In `cfn-parameters.json`, add `GitHubAppClientId` as a plain value and `GitHubAppPrivateKey` from the secret `X_GITHUB_APP_PRIVATE_KEY_B64`, in the same jq form as the Slack secrets. Run `sam validate --lint`
- [X] T032 [P] [US7] Tests in `tests/unit/test_main.py` and `tests/unit/session/test_tools.py` for a deployment with publishing off (FR-039): with either setting absent no publishing tool is offered at any stage, the finish's answer carries no offer, the session summary carries the line of T013 saying publishing is not set up, Secrets Manager is never asked, and every test of feature 008 passes unchanged
- [X] T033 [P] [US7] Write `docs/handbook/11-publishing-to-github.md`: creating the app in the organisation (its name, no webhook, permissions Contents read and write, Pull requests read and write, Metadata read, and nothing else); installing it on chosen repositories only, and why (`plan.md`, "The app can do more than STRIDEr does"); that a pull request from STRIDEr starts the target repository's workflows; the client ID in `cfn-parameters.json`; storing the key with `base64 -i strider.private-key.pem | tr -d '\n' | gh secret set X_GITHUB_APP_PRIVATE_KEY_B64`, and deleting the file; replacing the key and withdrawing the old one, and what to do if the key is exposed: withdraw it at GitHub, replace it, and look at what the app has done recently (FR-047); turning publishing off; what people in a session need to know (the offer, the public warning, that names are published); and each refusal with what to do about it
- [X] T042 [US7] Added on 2026-11-29 at the owner's request: create the app from a manifest, as the Slack app is. `github/manifest.json` holds the name, the three permissions and no webhook; `scripts/github_app_setup.py` (`pipenv run github-app create`) serves a page on `127.0.0.1` that posts it to GitHub, takes the code GitHub sends back (checked against a random `state`), exchanges it, and stores the key as the secret `X_GITHUB_APP_PRIVATE_KEY_B64` and the client ID as the variable `X_GITHUB_APP_CLIENT_ID` with `gh`, the values on standard input. The key is never written to a file or printed; the client secret and webhook secret are not kept. Tests in `tests/unit/test_github_app_setup.py`, including that the manifest's permissions equal the agent's, and that no secret is in anything printed or in any argument (`research.md`, Decision 12)
- [X] T043 Added on 2026-11-29 at the owner's request: move the GitHub client code from the agent to the common module. `src/agent/github_app.py` becomes `src/common/common/github/app.py`; the steps of publishing (the survey, the writes, the rules for a repository's name and a path) move from `src/agent/publish.py` to `src/common/common/github/pulls.py`, taking the branch and the default path as arguments; reading without a credential moves from `src/agent/github.py` to `src/common/common/github/public.py`. The agent keeps its reading tools and what is particular to a threat model. `src/agent/Dockerfile` copies the common package beside the agent and `.dockerignore` lets it into the build; nothing new is installed. Tasks above name the files as they were first written. Tests in `tests/unit/test_image.py`
- [X] T044 Added on 2026-11-29 at the owner's request, so that GitHub access can become an option of a project made from this one: move the rest of `src/agent/github.py` to `src/common/common/github/reading.py` and delete it from the agent. The two tools that read a repository no longer know of a session: they keep their own entry in the agent's state, refuse and answer by themselves, and are told by the agent what to say after a file is read. `hold_finding`, which changes the session's record, becomes one of the session's tools in `src/agent/session/tools.py`. The agent now reaches GitHub only through `common.github`
- [X] T045 Added on 2026-11-29 at the owner's request: move the session handling to the common module, whole. `src/agent/session/` becomes `src/common/common/session/`, and `src/agent/publish.py` goes with it as `src/common/common/session/publish.py`, because the session's tools use it and common code may not depend on the agent. The agent keeps `main.py`, `prompt.py`, `loader.py`, the persona and the skills. `tests/unit/test_image.py` checks that the session code needs nothing the image lacks, that the GitHub code does not depend on sessions, and that nothing in the common package depends on the agent. Tasks above, and feature 008's documents, name the files as they were first written
- [ ] T034 [US7] **(owner)** Create the GitHub App with `pipenv run github-app create`, which stores the client ID and the key, and install it only on the repositories a threat model belongs in (no repository is made for testing), following `docs/handbook/11-publishing-to-github.md` alone, and note anything it left out in `specs/009-publish-to-github/quickstart.md`, scenario B (SC-011). Do this before the merge, or leave both out on purpose: with no key the stack deploys with publishing off (`research.md`, O4)

**Checkpoint**: The feature can be deployed, on or off.

---

## Phase 10: User Story 8 - The owner can show that publishing works (Priority: P3)

**Removed.** The owner decided on 2026-11-29 that nothing is tested against a remote
repository. `scripts/play_session.py`, its session file and its tests are as feature 008
left them.

**Independent Test**: the unit tests of this phase, against the stand-in for GitHub. Nothing is
tested against a remote repository.

- [X] T035 [US8] ~~Add the turns that publish to `data/sessions/stride-fixed-session.yaml`, marked so they are played only when a repository is given: after the finish, one participant agrees and names the repository; STRIDEr announces (two participants); the other answers with a plain yes ("Yes, go ahead"). A plain yes, not silence or the absence of an objection, because every play is a new session: a second play finds the first's open pull request (FR-049) and a play after the owner closed one finds it closed (FR-053), and both ask a question that only a yes answers. One plain yes resolves every reason at once. Structural checks: the reply to the last carries a pull request's address. Behavioural checks: the offer was made once and stated the path~~ **Removed on 2026-11-29 at the owner's request, after it was built: nothing is tested against a remote repository. The change was taken out again.**
- [X] T036 [US8] ~~Add `--repository` to `scripts/play_session.py` (`research.md`, Decision 11): with it, first ask `gh` whether the repository is public and, if it is, play nothing and stop with a sentence saying the fixed session publishes only to a repository that is not public and that `quickstart.md`, scenario D, covers a public one; otherwise play the publishing turns, then check with the `gh` command, never with the app's key, that the pull request in the reply exists, is open, was opened by a bot account (the login is read from the pull request itself and must end `[bot]`; no name is fixed in the script, see `research.md`, O1), targets the default branch, comes from `docs/threat-model`, changes exactly one file at `docs/threat-models/index.md`, and that the file equals the written model the agent returned (FR-046). Write the result beside the transcript. Without it, nothing changes. Print no token and no content of the model. Tests in `tests/unit/test_play_session.py` against saved replies and a fake `gh`: each check passing and failing, a second play that adds to the first's open pull request and leaves one (US8, scenario 3), a play after a closed pull request that opens a new one, a public repository refused before any turn is played, and the command without `--repository` behaving as before~~ **Removed on 2026-11-29 at the owner's request, after it was built: nothing is tested against a remote repository. The change was taken out again.**
- [X] T037 [P] [US8] ~~Add to `docs/handbook/10-threat-model-sessions.md` how to play the fixed session with `--repository`, that the repository must not be public, what it leaves behind in the test repository, and that the owner closes those pull requests by hand, without merging them, so that the test repository's default branch never holds the model~~ **Removed on 2026-11-29 at the owner's request, after it was built: nothing is tested against a remote repository. The change was taken out again.**

**Checkpoint**: Every story has its tests; the rest needs a deployment.

---

## Phase 11: Polish & Cross-Cutting Concerns

- [X] T038 [P] Update `docs/handbook/00-index.md` (the new page), `01-features.md`, `03-configuration.md` (the two parameters, the secret, the settings), `04-architecture.md` (the calls to GitHub as the app, the Secrets Manager secret), `06-observability.md` (the three log fields and what is never logged) and `10-threat-model-sessions.md` (the offer, the two tools, 20 tools after a finish)
- [X] T039 Run `pipenv run test-unit` over `tests/unit/` and `sam validate --lint` on `template.yaml`; every test passes and the count is not below T001's (SC-014). `grep -rn "merge\|delete" src/common/common/github src/agent/publish.py` finds no call that merges or deletes
- [ ] T040 **(owner)** Merge and deploy. First play feature 008's fixed session three times with no repository and record the results in `specs/008-threat-model-session/quickstart.md` (its T058); feature 008 must be accepted by its own rule before this feature is (`spec.md`, "How acceptance is judged"). Then run `quickstart.md` scenarios A, B, D and E and fill in its Results table. On the first real publication, look at what scenario C lists. Record open items O1, O3, O5, O6, O7 and O8, as each is seen, in `specs/009-publish-to-github/research.md`; for O1 and O6, read the first real pull request's `user.login` and whether its commit is marked Verified, and if either differs from what was believed, change the one constant or apply the fallback given there before going on
- [ ] T041 Review every log line the agent wrote during T040, and the deployment's own log in GitHub Actions, for a token, a key, a name, a path, model text or GitHub's error text (SC-010), and record the result in `specs/009-publish-to-github/quickstart.md`

---

## Dependencies & Execution Order

### Phase dependencies

- **Setup (Phase 1)**: T001 first. T002 and T003 in parallel.
- **Foundational (Phase 2)**: after Setup. Blocks every story. T004 → T005; T006 and T007
  beside them; T008 needs T005 and T006; T009 any time.
- **US1 (Phase 3)**: after Phase 2. T010 → T011 → T012 → T014. T013 and T015 beside them.
- **US2 (Phase 4)**: after US1. T016 and T017 in either order; T018 after both.
- **US3 (Phase 5)**: after US1. T019 brings in `resolve_publication`, which US4 and US6
  need.
- **US4 (Phase 6)**: after US3. T021 → T022 in `publish.py`; T023 → T024 in `tools.py`.
- **US5 (Phase 7)**: after US1; T026 is best done after US4, when every refusal exists.
- **US6 (Phase 8)**: after US3.
- **US7 (Phase 9)**: T031 and T033 any time after Phase 2; T032 after T012 and T013. T034 before
  the merge of T040.
- **US8 (Phase 10)**: removed.
- **Polish (Phase 11)**: last. T040 needs T034.

### Files more than one story changes

`src/agent/session/tools.py`, `src/agent/publish.py`,
`src/agent/skills/stride-threat-model/SKILL.md`, `tests/unit/session/test_tools.py` and
`tests/unit/test_publish.py` are each changed by several stories. Stories that touch the
same file are done one after another, not in parallel. A `[P]` task is parallel only with
the other tasks of its own phase.

### Parallel opportunities

- Phase 1: T002 and T003.
- Phase 2: T006 and T007 with T004 and T005; T009 with any of them.
- US1: T013 and T015 beside T010 to T012.
- US7: T031, T032 and T033 together, and beside US3 to US6.
- The skill's tasks (T020, T025, T028, T030) beside the code of their own phase.
- Polish: T038 beside T039.

## Implementation Strategy

### MVP first

Phases 1 to 4, with T031 and T034 from US7, without which nothing can be deployed switched
on. At the end of Phase 4 one person can publish a finished model to a repository that is
not public, and STRIDEr cannot write anything else. Until Phase 5 a public
repository is refused, and until Phase 8 so is a session with more than one participant
(T011), so a deployment that stops early publishes less, never without the warning or the
announcement.

### Then, in order

US3, then US4 and US6 in either order, US5, Polish. Each ends at a checkpoint where
`pipenv run test-unit` passes.

### Merges

Branch deployments are off (issue #10), so the first real run is on `main`, at T040. One
merge is enough: everything before it is proved against the stand-in. The owner merges.
With the secret unset the merge changes nothing STRIDEr does.
