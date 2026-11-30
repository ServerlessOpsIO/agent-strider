# Tasks: STRIDEr Records a Published Threat Model in the Backstage Catalog

**Input**: Design documents from `/specs/010-backstage-catalog-entry/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md,
contracts/catalog-entry.md

**Tests**: Included. FR-032 requires unit tests against the stand-in for GitHub, and none
may contact AWS, Slack, GitHub or Backstage.

**Organization**: Tasks are grouped by user story. All paths are in this repository
(`engineering-agents`). Tasks marked **(owner)** need the organisation's Backstage, the AWS
deployment account or the owner's judgement, and can only be done by the project owner.

**The owner's answers of 2026-11-29** (`plan.md`, "Owner's answers") are in these tasks: a
pull request for the entry alone (T007, T017), and an entry a person edited replaced whole
(T005).

**Rules that apply to every task**:

- Nothing read from a repository's catalog file, and no part of an entry, is logged, at any
  level, including in exception handlers (FR-031). Nor does any of it reach the model that
  drives STRIDEr: not in a tool's answer, not in the session's record, not in the summary.
  Only the four checked values are used, and only in the entry.
- Nothing to do with the entry may stop, delay beyond feature 009's limits, or undo the
  publication of the model (FR-018). A failure with the entry is caught at the entry and
  becomes the reason `fault`.
- STRIDEr changes no catalog file but its own entry, and removes nothing (FR-020 to FR-022).
- No test contacts AWS, Slack, GitHub or Backstage.
- No package is installed that is not already in the image. `pyyaml` is declared at its
  locked version and nothing else in `Pipfile.lock` may move.
- In the common module, the Backstage code imports nothing of GitHub or of sessions, and
  the GitHub code imports nothing of Backstage or of sessions (`tests/unit/test_image.py`).
- Feature 009's rules hold unchanged: nothing before agreement, nothing to a default
  branch, nothing merged, closed or deleted.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on incomplete tasks)
- **[Story]**: User story label (`[US1]` to `[US6]`)
- Every task names a file path

---

## Phase 1: Setup

**Purpose**: Record the starting point and declare the one library.

- [X] T001 Run `pipenv install --dev` and `pipenv run test-unit`; record the number of passing tests (1,185 on 2026-11-29) in `specs/010-backstage-catalog-entry/quickstart.md` under Results, so that SC-012 can be checked later
- [X] T002 Declare `pyyaml = "==6.0.3"` under `[packages]` in `Pipfile` and relock. Read the diff of `Pipfile.lock`: nothing but that entry and the content hash may change; restore any other entry that moved, as feature 009 did (`plan.md`, "Relocking"). The dev-packages line for `pyyaml` goes, since the package is now in both

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: The catalog format, the second file in the steps of publishing, the new
default path, and the record. Every story needs these, and none needs the model or AWS.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

### The catalog format

- [X] T003 [P] Create `src/common/common/backstage/__init__.py` and write `src/common/common/backstage/catalog.py`, part one, reading a component from a catalog file's text (`data-model.md`, "The repository's component"; `research.md`, Decision 2). Parse with `yaml.safe_load_all`. The text is refused when it has more than 100,000 characters, is not valid, or holds no mapping with `apiVersion` and `kind`; "at most 50 entities looked at". A component is an entity whose `kind` is exactly `Component`. Which one: "the only entity of kind Component in the file; or, of several, the one whose name equals the repository's name without regard to case; otherwise none"; two with that name count as none. Take only `metadata.name`, `metadata.namespace`, `spec.owner` and `spec.system`. Check each: the name "1 to 63 characters, sequences of [a-z0-9A-Z] possibly separated by one of [-_.]"; the namespace "sequences of [a-zA-Z0-9] possibly separated by -, at most 63 characters", `default` when absent; the owner required and the system optional, each "an entity reference, `[<kind>:][<namespace>/]<name>`: a kind of letters only, a namespace and a name by the rules above"; "a value that is not a string is not allowed". The function returns the four values, or raises with one key: `not_understood`, `no_component` or `not_allowed`. It keeps nothing else of the text, and its exceptions carry the key alone. Tests in `tests/unit/test_backstage_catalog.py` for every rule and every key, a file of several documents, a list at the top level, an alias bomb within the size limit, and that no word of the text is in any exception
- [X] T004 [P] Add to `src/common/common/backstage/catalog.py`, part two, laying out an entry as text (`contracts/catalog-entry.md`, "The file"; `research.md`, Decisions 3 and 4): a function given the component's four values, the organisation, the repository, the default branch, the model's folder and file name, a title, a description and the date last published, returning the file exactly as the contract shows it. The name is the component's name and `-threat-model`; when that is longer than 63 characters it raises `not_allowed`. The `namespace` line is "left out when the component's namespace is `default`"; the `system` line "is left out when the component has no system"; an owner or system "written without a namespace is given the component's when that is not `default`"; it depends on `component:{namespace}/{component}`. "Every value in braces is written as a double-quoted string, escaped so that nothing in it can end the string or start another line." Tests in `tests/unit/test_backstage_catalog.py`: the whole file compared with the contract for an ordinary component; each line that may be left out; a namespace of the component's own; values holding `"`, `\`, `:`, `#`, a line break and `---`, each of which must read back with `yaml.safe_load` as the value given; and that the result reads back as one Resource of type `doc-threat-model`
- [X] T005 [P] Add to `src/common/common/backstage/catalog.py`, part three, what STRIDEr needs to know about a file already at the entry's place (`research.md`, Decisions 5 and 6): a function saying whether a text is an entry of this kind, true when it "parses as exactly one entity, of kind Resource and `spec.type` `doc-threat-model`" and false for anything else, an unreadable text included; a function giving the date in its `serverlessops.io/threat-model-published` annotation, or nothing when it is absent or not a date; and a function saying whether two entries are the same "with that annotation's line left out". Tests in `tests/unit/test_backstage_catalog.py`, including an entry a person has edited (still STRIDEr's, CHK005), a file of two entities, a Component, and a Resource of another type
- [X] T006 Update `tests/unit/test_image.py`: the Backstage code may import the standard library and `yaml` and nothing of `common.github` or `common.session`; the GitHub code may not import `yaml` or `common.backstage`; the session code may import `common.backstage`; the agent may import `common.backstage`; `pyyaml` is declared in `Pipfile`'s `[packages]`

### The second file in the steps of publishing

- [X] T007 Add a companion file to `src/common/common/github/pulls.py` (`research.md`, Decisions 1 and 7). `survey` takes an optional companion: a path and a test for "this file is mine". It reads what is at that path on the default branch and, when a pull request is open, on the app's branch, and adds to what it returns: whether a file is there, whether it is the app's own, its `sha` and its text when it is the app's own (never the text of a file that is not). `carry_out` takes the companion's content and commit messages: it writes the document as now and then, in a second commit, the companion, when the content is given and differs. A publication is `unchanged` only when neither file would be written, `added` when either is written to an open pull request. Reading or writing the companion never raises out of these functions: a failure is caught there and reported in what they return as the companion's outcome, `fault`, with the document published as if there were no companion (FR-018). An open pull request is this path's when its changed files include the document or its companion, since a pull request may change the companion alone (FR-025); feature 009 looked for the document only. The steps still know nothing of Backstage. Tests in `tests/unit/test_publish.py` against `tests/unit/support/fake_github.py`: a first publication is four writes in order, the document's commit before the companion's; exactly two files differ from the default branch; a companion that is not the app's is left unchanged and its text is not returned; each of the companion's reads and its write failing in turn, with the document still published and one pull request; the 45 seconds running out after the document is written; asking again after each of those adds the companion; a pull request that changes the companion alone, followed by a changed document, which is added to it and not refused as another path's; and no companion given behaves exactly as before

### The default path and the record

- [X] T008 [P] Change the default path (FR-029, FR-030): `DEFAULT_PATH` in `src/common/common/session/publish.py` becomes `docs/threat-model/index.md`, and every statement of `docs/threat-models/` in `src/`, `tests/`, `docs/handbook/` and the skill under `src/agent/skills/stride-threat-model/` is changed with it. Feature 009's documents under `specs/009-publish-to-github/` are left as they are. `grep -rn "threat-models" src tests docs` must then find nothing. Tests in `tests/unit/test_publish.py`: the default; a participant's path equal to it, with and without a leading slash, is the default path; one differing in case is not
- [X] T009 [P] Add `catalogEntry` and `catalogEntryKept` to a publication in `src/common/common/session/record.py` (`data-model.md`, "Added to a publication"): `catalogEntry` is "`included`, or a reason from the table"; `catalogEntryKept` is "true when STRIDEr's earlier entry was there and was left as it is, because a reason applied". "A record written before this feature reads as having neither." Tests in `tests/unit/session/test_record.py`

**Checkpoint**: `pipenv run test-unit` passes. Publishing behaves as before, at the new
default path.

---

## Phase 3: User Story 1 - A published model comes with its catalog entry (Priority: P1) 🎯 MVP

**Goal**: A model published at the default path to a repository with a component arrives
with its entry, in the same pull request.

**Independent Test**: The unit tests of this phase, against the stand-in for GitHub: a
scripted session ends with a pull request that changes exactly two files.

- [X] T010 [US1] In `src/common/common/session/publish.py`, make the entry for a threat model (`data-model.md`, "The catalog entry"; `contracts/catalog-entry.md`): read `catalog-info.yaml` at the root of the default branch through the repository's client, hand its text to `common.backstage.catalog` and to nothing else, and lay the entry out with the title "Threat model: " and the system's name "on one line, cut to 60 characters", the description "STRIDE threat model of {system}, from a session on {session started}" from the record's `startedOn`, and the date last published "today when this publication writes the model; else the date in STRIDEr's earlier entry; else the date in the Date line of the model on the default branch; else today". The order is fixed (`research.md`, Decision 7): the survey first, with the entry's path and the test for "mine"; then the root catalog file is read and the entry laid out, since its date depends on whether the model is written; then the writes. The entry's place is `catalog-info.yaml` in the model's folder. Add the commit messages `Add catalog entry: {system}` and `Update catalog entry: {system}`, and the description's line: ``A Backstage catalog entry for it is at `docs/threat-model/catalog-info.yaml`.`` when one is in the pull request. Tests in `tests/unit/test_publish.py` with a root catalog file in the stand-in: the two files, the entry equal to the contract's, the description's line
- [X] T011 [US1] In `src/common/common/session/tools.py`, publish with the entry: `request_publication` and `resolve_publication` pass the companion through, record `catalogEntry` on the publication, and add to their answer the sentence for an entry that was written (`contracts/catalog-entry.md`, "What STRIDEr is told to say"). The offer's instruction after a finish adds: "say that a Backstage catalog entry is added with the model where the repository has a component" (FR-026). Tests in `tests/unit/session/test_tools.py`: a session published with its entry under one agreement, for one participant, for several, and for a public repository with no second warning for the entry (FR-004); the offer's words; that nothing of the root catalog file is in any answer
- [X] T012 [P] [US1] Show in `src/common/common/session/summary.py`, beside each publication, whether it has a catalog entry. Tests in `tests/unit/session/test_summary.py`
- [X] T013 [P] [US1] In `src/agent/main.py`, add `publicationCatalogEntry` to the request's log record when a publication got as far as deciding about an entry: `included`, or the reason's key (`data-model.md`, "Log record"). Tests in `tests/unit/test_main.py`: the field for a publication with an entry; and a distinctive word placed in the root catalog file's component, beside it, and in another entity is in no log record
- [X] T014 [P] [US1] Add to the "Publishing to GitHub" section of `src/agent/skills/stride-threat-model/SKILL.md`, and to the offer in `src/agent/skills/stride-threat-model/references/model.md`: the offer says a catalog entry is added where the repository has a component; the reply says whether one is included; the entry is part of the same pull request and needs no agreement of its own. Tests in `tests/unit/test_skills.py` that each rule is there

**Checkpoint**: A session ends in a pull request with two files, in unit tests.

---

## Phase 4: User Story 2 - The entry says only what the repository already says about itself (Priority: P1)

**Goal**: Four checked values of the component reach the entry. Nothing else in the file
reaches anything.

**Independent Test**: The unit tests of this phase: root catalog files holding an ordinary
component, a value that is not allowed, and words addressed to an AI agent.

- [X] T015 [US2] Tests in `tests/unit/session/test_tools.py` and `tests/unit/test_publish.py`, and whatever they show is missing in `src/common/common/session/publish.py`: the entry's owner, system and component are the repository's; nothing is taken from any other entity in the file (FR-012); a root catalog file holding words addressed to an AI agent, in a comment, in a description and in the component's title, leaves the entry as the contract's and puts none of those words in a tool's answer, the session's record, the summary, the pull request's title or description, or a commit message (FR-013, SC-007); a session whose system name holds `"`, `:`, `#` and a line break gives a file that reads back as valid, with the title on one line (FR-016); no tool takes an owner, a system or a component as an argument (FR-014); and across both files the stand-in is asked for nothing that is not GitHub's, so Backstage is never called (FR-005)

**Checkpoint**: US1 and US2 together are the least that can be deployed.

---

## Phase 5: User Story 3 - The model is published even when no entry can be made (Priority: P1)

**Goal**: Every case in which no entry is written still publishes the model, and tells the
person why.

**Independent Test**: The unit tests of this phase: one for each reason, each ending with a
pull request that holds the model alone.

- [X] T016 [US3] In `src/common/common/session/publish.py`, decide whether an entry is written in the order of `data-model.md`, "Whether an entry is written": `not_default_path`; `fault` reading the root file; `no_catalog_file`; `not_understood`; `no_component`; `not_allowed`; `not_mine`; `fault` writing. "The first that applies gives the reason." In `src/common/common/session/tools.py`, give each reason its one fixed sentence from `contracts/catalog-entry.md`, written in the code and holding nothing from the repository's file, and add the description's line `No Backstage catalog entry is included.` when none is in the pull request. Tests in `tests/unit/session/test_tools.py`: one for each reason, asserting the key on the publication, the sentence, the description's line, one changed file, and that the model is published exactly as feature 009 publishes it; a participant's own path; the root file unreadable for a 500, a rate limit and a timeout; and that the root catalog file is not read at all for a path that is not the default
- [X] T017 [US3] In `src/common/common/session/tools.py`, cover the cases the reasons meet with feature 009's (FR-024, FR-025; CHK004): when the default branch already holds this model and an entry could be written that is not there or differs, a request to publish opens a pull request for the entry alone, under the usual agreement, its description carrying the line `The model itself is unchanged.` (`contracts/catalog-entry.md`), its date last published taken from the model in the repository; when a publication is refused for one of feature 009's reasons, nothing is said about an entry; another session's open pull request, one closed without merging, and another system's model at the path are asked about as before, and the entry follows the model once a participant answers. Tests in `tests/unit/session/test_tools.py` for each
- [X] T018 [P] [US3] Add to `src/agent/skills/stride-threat-model/SKILL.md`: when no entry was added, say the reason as given and add nothing to it; the model is published all the same; for a fault, publishing again will try again. Tests in `tests/unit/test_skills.py`

**Checkpoint**: Every reason in the data model has a test and a sentence.

---

## Phase 6: User Story 4 - STRIDEr changes nothing in the catalog that is not its own (Priority: P2)

**Goal**: One catalog file, beside the model, and never anyone else's.

**Independent Test**: The unit tests of this phase: a person's catalog file at the entry's
place is unchanged after a publication.

- [X] T019 [US4] Tests in `tests/unit/test_publish.py` and `tests/unit/session/test_tools.py`, and whatever they show is missing: a file at the entry's place that is a Component, a Resource of another type, two entities, or not a catalog file is byte for byte unchanged on every branch after a publication, with the reason `not_mine` and the model published (FR-020); across every test in both files the stand-in records no write to `catalog-info.yaml` at the root (FR-021), asserted in one shared check; every pull request changes the model, or the model and its entry, and no other file (FR-003); nothing is ever deleted

**Checkpoint**: The rules of what may be changed have tests.

---

## Phase 7: User Story 5 - Publishing again keeps the entry up to date (Priority: P2)

**Goal**: The entry follows the model and the component, and nothing is written when
nothing would change.

**Independent Test**: The unit tests of this phase: publish, change, publish again, merge,
publish again.

- [X] T020 [US5] In `src/common/common/session/publish.py` and `src/common/common/session/tools.py`, publishing again (FR-022 to FR-025; `research.md`, Decision 5): the entry in an open pull request is replaced when it differs, "the date last published aside"; the date moves to today only when this publication writes the model, and is otherwise carried from STRIDEr's earlier entry; a component whose owner or name has changed gives the entry the new values, under the new name; when neither the model nor the entry would change nothing is written and the link is given again; when STRIDEr's earlier entry is there and a reason now applies, the earlier entry "is left exactly as it is", `catalogEntryKept` is true, and the sentence ends "the earlier catalog entry was left as it is and was not brought up to date"; an entry a reviewer removed from the pull request is put back by the next publication (FR-035). Tests in `tests/unit/session/test_tools.py` for each, and for a new pull request after a merge replacing STRIDEr's merged entry
- [X] T021 [P] [US5] Add to `src/agent/skills/stride-threat-model/SKILL.md`: an entry cannot be left out when asked, and a reviewer can remove the file from the pull request (FR-035); STRIDEr does not change an entry's owner, name or links when asked, and does not register anything in Backstage; say when an earlier entry was not brought up to date. Tests in `tests/unit/test_skills.py`

**Checkpoint**: Publishing twice is safe for both files.

---

## Phase 8: User Story 6 - The owner makes Backstage find the entries (Priority: P3)

**Goal**: The handbook says what the entry is, when there is none, and what Backstage must
be told.

**Independent Test**: `quickstart.md`, scenario B.

- [X] T022 [P] [US6] Add a section "The catalog entry" to `docs/handbook/11-publishing-to-github.md` (FR-033): what the entry contains, shown as in `contracts/catalog-entry.md`, and that it holds no names; where it goes; that it comes from the repository's own component and cannot be declined; that the file is STRIDEr's to write, so an edit made to it by hand is replaced at the next publication, and anything a person wants beside a model in the catalog goes on the repository's component; each reason no entry is written, with what STRIDEr says and what to do; what Backstage must be told, with the provider's lines for `/docs/threat-model/catalog-info.yaml`, that it is added in `backstage-app` and not by this repository, and that a repository whose default branch the provider does not read is not found; that an entry appears up to 30 minutes after the merge; what to check when a merged entry does not appear; and that the entry's own Docs tab is empty until a workflow publishes a site for it, while the model is readable as a page of its component's documentation (`research.md`, D6 and D7). Change "What STRIDEr does, and what it never does" and "Limits" on that page for two files and the new default path
- [ ] T023 [US6] **(owner)** Add the discovery provider for `/docs/threat-model/catalog-info.yaml` to the organisation's Backstage configuration, following `docs/handbook/11-publishing-to-github.md` alone, and deploy Backstage. Note anything the handbook left out in `specs/010-backstage-catalog-entry/quickstart.md`, scenario B (SC-010)

**Checkpoint**: Every story has its tests; the rest needs Backstage and a deployment.

---

## Phase 9: Polish & Cross-Cutting Concerns

- [X] T024 [P] Update `docs/handbook/01-features.md` (the catalog entry), `04-architecture.md` (`common/backstage/`, and that the agent reads one more file of a repository), `06-observability.md` (the new log field and what is never logged) and `10-threat-model-sessions.md` (the offer mentions the entry)
- [X] T025 Run `pipenv run test-unit` over `tests/unit/` and `sam validate --lint` on `template.yaml`; every test passes and the count is not below T001's (SC-012). `grep -rn "threat-models" src tests docs` finds nothing (SC-011). `grep -rn "delete\|merge" src/common/common/backstage src/common/common/github` finds no call that deletes or merges
- [ ] T026 **(owner)** Merge and deploy. On the first real publication to a repository with a component, look at what `quickstart.md`, scenario C, lists, fill in its Results table, and record open items O1, O3 and O4 in `specs/010-backstage-catalog-entry/research.md`
- [ ] T027 Review every log line the agent wrote during T026 for anything read from a repository's catalog file or any part of an entry (SC-009), and record the result in `specs/010-backstage-catalog-entry/quickstart.md`

---

## Dependencies & Execution Order

### Phase dependencies

- **Setup (Phase 1)**: T001 first, then T002.
- **Foundational (Phase 2)**: after Setup. Blocks every story. T003, T004 and T005 are one
  file and are done in that order; T006 after them; T007, T008 and T009 beside them.
- **US1 (Phase 3)**: after Phase 2. T010 → T011. T012, T013 and T014 beside them.
- **US2 (Phase 4)**: after US1.
- **US3 (Phase 5)**: after US1. T016 → T017. T018 beside them.
- **US4 (Phase 6)**: after US3, whose `not_mine` reason it tests further.
- **US5 (Phase 7)**: after US3.
- **US6 (Phase 8)**: T022 any time after Phase 2. T023 before T026.
- **Polish (Phase 9)**: last.

### Files more than one story changes

`src/common/common/session/publish.py`, `src/common/common/session/tools.py`,
`src/agent/skills/stride-threat-model/SKILL.md`, `tests/unit/session/test_tools.py` and
`tests/unit/test_publish.py` are each changed by several stories. Stories that touch the
same file are done one after another, not in parallel. A `[P]` task is parallel only with
the other tasks of its own phase.

### Parallel opportunities

- Phase 2: T007, T008 and T009 beside the catalog work (T003 to T006).
- US1: T012, T013 and T014 beside T010 and T011.
- The skill's tasks (T014, T018, T021) beside the code of their own phase.
- T022 beside US3 to US5.
- Polish: T024 beside T025.

## Implementation Strategy

### MVP first

Phases 1 to 5. US1 alone would publish an entry but fail a publication to a repository
with no catalog file, so US3 is part of the least that can be deployed, and US2 is the
proof that what is read from a repository goes nowhere but the entry.

### Then, in order

US4, US5, US6, Polish. Each ends at a checkpoint where `pipenv run test-unit` passes.

### Merges

Branch deployments are off (issue #10), so the first real run is on `main`, at T026. One
merge is enough: everything before it is proved against the stand-in. The owner merges.
Merging before T023 is safe: entries are then written and not found.
