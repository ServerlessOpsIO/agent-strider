# Implementation Plan: STRIDEr Records a Published Threat Model in the Backstage Catalog

**Branch**: `feature/010-backstage-catalog-entry` | **Date**: 2026-11-29 | **Spec**: `specs/010-backstage-catalog-entry/spec.md`

**Input**: Feature specification from `specs/010-backstage-catalog-entry/spec.md`

## Summary

When STRIDEr publishes a threat model at the default path, the same pull request gains a
second file beside it: a Backstage catalog entry that describes the model as a Resource of
type `doc-threat-model` and ties it to the repository's own component.

STRIDEr reads the repository's root `catalog-info.yaml` as its GitHub App, takes four values
from the component in it, checks each against Backstage's own rules, and lays the entry out
as text. What it reads is data: nothing else in the file is used, and none of it reaches the
model that drives STRIDEr. The entry is written in a second commit after the model's, so
that nothing to do with the entry can stop or delay the model. When no entry can be made,
the model is published as today and STRIDEr says why.

Feature 009's steps of publishing gain one idea, a companion file, and still know nothing
of Backstage. A new part of the common module knows Backstage's catalog format and nothing
of GitHub or sessions.

The default path of a model changes to `docs/threat-model/index.md`.

## Technical Context

**Language/Version**: Python 3.14, in the agent's container on AgentCore Runtime (arm64).

**Primary Dependencies**: `pyyaml` 6.0.3, to read a repository's catalog file. It is
**already in the agent's image**, brought in by the packages it pins, and is now declared
in `Pipfile` at that version. Everything else is what feature 009 uses. Nothing new is
installed.

**Storage**: AgentCore Memory, as now. Two fields are added to a publication in the
session's record. See `data-model.md`.

**Testing**: `pytest` through `pipenv run test-unit`, with feature 009's stand-in for
GitHub. No test contacts AWS, Slack, GitHub or Backstage. Nothing is tested against a
remote repository or a live Backstage (`spec.md`, "How acceptance is judged"). What is
first seen in real use is in `quickstart.md`.

**Target Platform**: AWS, as now. GitHub's REST interface. Backstage is not called.

**Project Type**: Changes to the common module that an existing agent uses, to its skill
and to its handbook.

**Performance Goals**: A publication with an entry inside feature 009's 45 seconds
(SC-013). It makes three more reads and one more write than today, about one second more.

**Constraints**:

- Nothing read from a repository's catalog file, and no part of an entry, in any log,
  trace, workflow output, issue or pull request of this repository (FR-031). The repository
  is public.
- What is read from a repository is data, never instruction. It does not reach the model
  that drives STRIDEr.
- Nothing to do with the entry may stop, delay beyond feature 009's limits, or undo the
  publication of the model (FR-018).
- STRIDEr changes no catalog file but its own entry, and removes nothing.
- Feature 009's rules hold unchanged: nothing before agreement, nothing to a default
  branch, nothing merged, closed or deleted.
- The GitHub code and the session code in the common module stay separable
  (`tests/unit/test_image.py`). The Backstage code depends on neither.
- Branch deployments are off (issue #10); the first real run is on `main`.

**Scale/Scope**: About 300 lines of Python with tests; a section of the skill; changes to
one handbook page and small edits to others. No new stack parameter, secret or permission.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Not performed, before or after design. `.specify/memory/constitution.md` is still the
unfilled Spec Kit template, so there are no principles or gates to evaluate. This remains
an open item for the project owner and is not treated as a gate failure.

## Decisions the owner should look at

Made by the author during planning. Each is in `research.md` under the number given.

1. **The entry's own namespace is the component's** (Decision 4). The spec does not say.
   For nearly every repository that is `default`, and the line is left out of the file.
2. **The annotation for the date last published is
   `serverlessops.io/threat-model-published`** (Decision 4), following the specs'
   `serverlessops.io/spec-…` annotations.
3. **Two commits, the model first** (Decision 1). One commit holding both files was
   rejected, because it would make the model wait on the entry.
4. **A file is STRIDEr's own entry when it is exactly one Resource of type
   `doc-threat-model`** (Decision 6). A person who writes such a file by hand at that place
   has made STRIDEr's entry, and it will be replaced.
5. **A component's name that leaves no room for `-threat-model`** within Backstage's 63
   characters gives no entry (Decision 4), with the reason for a value that is not allowed.
6. **The root catalog file is read up to 100,000 characters and 50 entities** (Decision 2).
   Beyond that it "could not be understood".
7. **No new package** (Decision 2). `pyyaml` is already in the image and is now declared.
8. **A new part of the common module, `common/backstage/`** (Decision 9), beside
   `common/github/` and `common/session/`.

Three things the owner should know that are not decisions:

- **The entry's own Docs tab will be empty until a workflow builds it.** Documentation here
  is built by workflows in each repository (`research.md`, D6 and D7). The specs have one
  for each spec's entity; nothing does that for a threat model's entity. You chose on
  2026-11-29 to keep the annotation. The model is meanwhile readable as a page of its
  component's documentation, wherever `techdocs-docs.yml` runs.
- **A repository whose default branch is not `main` is not discovered**, if the new
  provider copies the specs' branch filter. STRIDEr writes the entry all the same.
- **Nothing of feature 009 has run against GitHub yet**, so this feature is built on steps
  that are themselves untried.

## Owner's answers, 2026-11-29

Given while the checklist and the analysis were walked through. Each is in `spec.md`.

1. **The title is cut to 60 characters**, as the pull request's is (FR-007, FR-016).
2. **The documentation annotation is kept**, although nothing yet builds a site for the
   entry (FR-008).
3. **STRIDEr opens a pull request for the entry alone** when the default branch already
   holds the model (FR-025). Three rules follow: such a pull request is the model's path's
   own; the date last published then comes from the model in the repository; and the
   description says the model is unchanged.
4. **An entry a person has edited is replaced whole** (FR-020).

Decisions 1 to 8 above stand as proposed.

## Project Structure

### Documentation (this feature)

```text
specs/010-backstage-catalog-entry/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── catalog-info.yaml
├── contracts/
│   └── catalog-entry.md       # The file, the commit, and what is said about it
├── checklists/
│   └── requirements.md
└── tasks.md                   # Created later by /speckit-tasks
```

### Source Code (repository root)

```text
src/common/common/
├── backstage/
│   ├── __init__.py              # New
│   └── catalog.py               # New: read a component from a catalog file's text, check
│                                #   its values, lay out an entry. No GitHub, no sessions.
├── github/
│   └── pulls.py                 # Changed: a companion file in the survey and the writes
└── session/
    ├── publish.py               # Changed: the default path; the entry for a threat model;
    │                            #   the description's new line; commit messages
    ├── record.py                # Changed: two fields on a publication
    ├── tools.py                 # Changed: the reason said; the offer's words; the outcome
    └── summary.py               # Changed: whether a publication has an entry

src/agent/
├── main.py                      # Changed: one log field
└── skills/stride-threat-model/
    ├── SKILL.md                 # Changed: the entry in "Publishing to GitHub"
    └── references/model.md      # Changed: the offer mentions the entry

tests/unit/
├── test_backstage_catalog.py    # New: reading, checking, laying out
├── test_publish.py              # Changed: the companion; two files and no other
├── test_image.py                # Changed: what the Backstage code may import
├── support/fake_github.py       # Changed: only if a call is missing
├── session/test_tools.py        # Changed: each reason; the offer; publishing again
├── session/test_record.py       # Changed
├── session/test_summary.py      # Changed
├── test_main.py                 # Changed: the log field; nothing of the file logged
└── test_skills.py               # Changed: the new rules are in the skill

Pipfile, Pipfile.lock            # Changed: pyyaml declared; version as locked

docs/handbook/
├── 11-publishing-to-github.md   # Changed: the entry, when none is written, what Backstage
│                                #   must be told, what to check; the default path
└── 01, 04, 06, 10               # Changed
```

**Structure Decision**: Three parts of the common module, each knowing one thing. The
catalog format lives in `common/backstage/` and depends on nothing else here. The steps of
publishing in `common/github/` learn of a second file, not of Backstage. The session's code
joins the two for a threat model.

## Implementation notes

- **Order of work**:
  1. `common/backstage/catalog.py` with its tests. No GitHub needed; this proves the
     reading, the checks and the layout.
  2. The companion file in `common/github/pulls.py`, against the stand-in.
  3. The session's code: the default path, the entry, the record, what is said.
  4. The skill and the handbook.
- **Never log, and never hand to the model, anything from a repository's catalog file.**
  The four values go into the entry and nowhere else. A reason is a key. Unit tests put a
  distinctive word in the file, in a value and beside one, and assert it is in no log, no
  tool answer, no pull request description and no part of the session's record.
- **A fault with the entry is caught at the entry.** Reading the root file, reading the
  entry's place and writing the entry each turn a failure into the reason `fault`, and the
  publication carries on. Tests fail each of those calls in turn and check the model is
  published.
- **Relocking**: declaring `pyyaml` at its locked version should change the hash and one
  entry's `index` line. Restore any other entry that moved, as in feature 009.
- **`tests/unit/test_image.py`**: the Backstage code may import the standard library and
  `yaml`; the GitHub code must not import it; the session code may.
- **The old default path** must be gone from the code, the skill, the handbook and the
  tests. Feature 009's spec documents keep it.

## Complexity Tracking

No constitution, so no violations to justify.
