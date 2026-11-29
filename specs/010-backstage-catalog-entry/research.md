# Research: STRIDEr Records a Published Threat Model in the Backstage Catalog

**Date**: 2026-11-29 | **Spec**: `specs/010-backstage-catalog-entry/spec.md`

Each fact below is marked with how it is known:

- **Documented**: read on the named vendor page on 2026-11-29.
- **Source**: read in this repository, in the packages it pins, or in the owner's local copy
  of another repository.
- **Inferred**: follows from the documentation, and is not stated outright.
- **Believed**: from common practice. Not in the documentation.

Nothing here has been tried against GitHub or Backstage. "Open items" at the end lists what
is first seen in real use and what happens if it turns out wrong.

## Facts checked: a Backstage entity

Source for B1 to B9: backstage.io, "Descriptor Format of Catalog Entities" and "Entity
References".

| # | Fact | Status |
|---|------|--------|
| B1 | `metadata.name` is required, 1 to 63 characters, "sequences of [a-z0-9A-Z] possibly separated by one of [-_.]". It is unique for a kind within a namespace, without regard to case. | Documented |
| B2 | `metadata.namespace` is optional and defaults to `default`. Sequences of `[a-zA-Z0-9]` possibly separated by `-`, at most 63 characters. | Documented |
| B3 | `metadata.title` is a display name with no strict format. `metadata.description` has no formal rule. | Documented |
| B4 | A tag is "sequences of [a-z0-9:+#] separated by -, at most 63 characters". | Documented |
| B5 | An annotation's key is an optional prefix, a slash, and a name of `[a-zA-Z0-9]` separated by `[-_.]`, at most 63 characters. Its value is a string of any length. The prefix `backstage.io/` is reserved for Backstage's own. | Documented |
| B6 | A link has a `url` (required), a `title` and an `icon` (optional). | Documented |
| B7 | A Resource needs `spec.type` and `spec.owner`. `spec.system`, `spec.dependsOn` and `spec.dependencyOf` are optional. `dependsOn` takes references to Components or Resources. `apiVersion` is exactly `backstage.io/v1alpha1`. | Documented |
| B8 | A Component needs `spec.type`, `spec.lifecycle` and `spec.owner`. `spec.system` is optional. | Documented |
| B9 | An entity reference is `[<kind>:][<namespace>/]<name>`. A missing kind or namespace is filled from context: for `owner` the kind defaults to Group, for `system` to System, and the namespace to the entity's own. | Documented |
| B10 | One catalog file may hold several entities, separated by `---`. | Believed. Not on the page; universal in practice, and this repository's own files are written one entity to a file. |

## Facts checked: how Backstage finds and shows the entry

| # | Fact | Status | Source |
|---|------|--------|--------|
| D1 | GitHub discovery's `catalogPath` may be any path, and "you can use wildcards - *, ** or a glob pattern". `filters.branch` filters by branch name and "defaults to the default branch of the repository". | Documented | backstage.io, GitHub discovery |
| D2 | This organisation's Backstage has, for each GitHub organisation, a provider for `/catalog-info.yaml` and another for `/specs/*/catalog-info.yaml`, both with `filters.branch: main`, read every 30 minutes. | Source | The owner's local `backstage-app/src/app-config.yaml`, on a branch; what is deployed was not checked |
| D3 | With `filters.branch: main`, a repository whose default branch has another name is not read. | Inferred | D1, D2 |
| D4 | The specs' entries carry `backstage.io/techdocs-ref: dir:.` in a folder that holds Markdown files and no `mkdocs.yml`. | Source | `specs/*/catalog-info.yaml` |
| D5 | TechDocs expects an `mkdocs.yml` beside the catalog file, and the Markdown in a `docs` folder that holds at least `index.md`. | Documented | backstage.io, TechDocs, creating and publishing |
| D6 | In this organisation a repository's documentation is built by workflows in that repository, not by Backstage. `techdocs-docs.yml` builds everything under `docs/` and publishes it as the documentation of the entity in the root catalog file. `techdocs-specs.yml` builds each spec folder and publishes it for the entity in that folder's catalog file. Each writes the MkDocs configuration itself. | Source | `backstage-app/.github/workflows/`, read 2026-11-29; copied into this repository the same day at the owner's request |
| D7 | So a model at `docs/threat-model/index.md` is already part of the repository's own documentation, under its component, wherever `techdocs-docs.yml` runs. Nothing builds a site for the model's own entity. | Inferred | D6 |

## Facts checked: this repository

| # | Fact | Status | Source |
|---|------|--------|--------|
| R1 | `pyyaml` 6.0.3 is already in the agent's image, brought in by the packages it pins. | Source | `Pipfile.lock`, `default` |
| R2 | Publishing reads and writes through `src/common/common/github/pulls.py`: `survey` reads what is there, `carry_out` writes one file with the contents interface and opens or updates the pull request. A file's `sha` guards each write. | Source | That file |
| R3 | `survey` refuses with `other_path_open` when the open pull request's changed files do not include the model's path. With an entry, the pull request has two changed files; the check is on the model's path and needs no change. | Source | That file |
| R4 | One publication has 45 seconds, one call 10, and writes are a second apart. A first publication makes three writes today. | Source | `src/common/common/github/app.py` |
| R5 | The app's token has Contents: write, which includes reading any file of the repository. | Source | `PERMISSIONS` in that file |
| R6 | The session records the day it started (`startedOn`) and no other date. The written model's Date line is the day it is written out. | Source | `src/common/common/session/record.py`, `render.py` |
| R7 | `tests/unit/test_image.py` allows the common module's GitHub code only the standard library and two packages, and its session code those plus the agent framework. | Source | That file |

## Decisions

### Decision 1: two files, two commits, the model first

- **Decision**: The entry is written with the contents interface, as the model is, in a
  second commit straight after the model's. The model is written first.
- **Rationale**: It reuses the one way of writing that feature 009 has, with the same guard
  against a crossed write. If the second write fails, the pull request holds the model
  alone, which is exactly what FR-018 asks for, and the next request finds the entry
  missing and adds it.
- **Alternatives considered**: one commit holding both files, made with GitHub's
  lower-level interface for trees and commits. Rejected: it is a second way of writing,
  it is not known whether GitHub marks such a commit as the app's (feature 009's open item
  O6 already rests on that mark), and a single commit would make the model wait on the
  entry.
- **Cost**: a publication with an entry makes one more write and three more reads. A first
  publication goes from three writes to four, about one second more.

### Decision 2: reading the repository's component

- **Decision**: The root `catalog-info.yaml` is read from the default branch as the app, with
  the call feature 009 already uses for a file. It is parsed with `pyyaml`'s safe loader,
  which builds only plain data. Nothing is read when the file is larger than 100,000
  characters, and at most 50 entities are looked at.
- **What is taken**: from entities of kind Component only, and from each only
  `metadata.name`, `metadata.namespace`, `spec.owner` and `spec.system`.
- **Which component**: the only one; or, of several, the one whose name equals the
  repository's name without regard to case; otherwise none.
- **Each value is checked** before use (B1, B2, B9): the name and the namespace against
  Backstage's own rules; the owner and the system as entity references whose parts each
  meet those rules, with a kind of letters only. A value that is not a string, or does not
  pass, gives no entry.
- **`pyyaml` is declared** in `Pipfile` at the version already locked (R1), as feature 009
  did for its two libraries. Nothing new enters the image.

### Decision 3: the entry is laid out by the program, as text

- **Decision**: The entry is written line by line by the program. Every value that comes
  from a session or a repository is written as a double-quoted string, escaped as JSON
  escapes it, which is valid in a catalog file whatever the value holds (FR-016).
- **Alternatives considered**: producing it with `pyyaml`. Rejected: the layout would
  depend on the library's choices, and the test of "unchanged" compares text.
- **The title** is the system's name on one line, cut to the 60 characters feature 009
  already uses for a title.

### Decision 4: the entity

- **Name**: the component's name and `-threat-model`. When that is longer than 63
  characters (B1), no entry is written, as for any value that is not allowed.
- **Namespace**: the component's. Left out of the file when it is `default`. **A decision
  for the owner to confirm**: the spec does not say.
- **Owner and system**: written as the component gives them, except that a reference with
  no namespace is given the component's when that is not `default`, so that it still
  points at the same thing from the entry (B9).
- **Depends on**: `component:<namespace>/<name>`, in full.
- **Annotations**: `github.com/project-slug`; `backstage.io/source-location`;
  `backstage.io/techdocs-ref: dir:.`; and `serverlessops.io/threat-model-published`, the
  day the model was last published. The last follows the specs' own
  `serverlessops.io/spec-…` annotations.
- **Tags**: `threat-model` and `stride` (B4).
- The whole of it is in `contracts/catalog-entry.md`.

### Decision 5: the date last published

- **Decision**: It is today when this publication writes the model. Otherwise it is the
  date in STRIDEr's earlier entry, read from that entry. When there is none, as for an
  entry made for a model already in the repository, it is the date in that model's own
  Date line, and today only if it has none.
- **Rationale**: FR-008 says the date is not moved by a publication that changes nothing.
  Reading it from the entry needs nothing new in the session's record, and is right even
  when the conversation's memory has gone.
- **"Unchanged"** (FR-024) is judged with that annotation's line left out, as the model's
  is judged with its Date line left out.

### Decision 6: which file is STRIDEr's own

- **Decision**: A file already at the entry's place is STRIDEr's when it parses as exactly
  one entity, of kind Resource and `spec.type` `doc-threat-model`. Anything else is left
  alone (FR-020).
- **Rationale**: The type is this feature's own, and the place is the model's folder. A
  person who writes such an entry by hand at that place has made STRIDEr's entry. The owner
  confirmed on 2026-11-29 that an entry a person has edited is replaced whole.
- **Not used**: who committed the file. Feature 009 keeps that test for its branch.

### Decision 7: the steps, and where the entry fits in them

- **Decision**: Feature 009's steps gain a **companion file**: a second file that is
  written after the document and never decides whether the document is published.
  `survey` reads what is at the companion's place on the default branch and, when a pull
  request is open, on STRIDEr's branch. `carry_out` writes the document as now and then
  the companion. The steps still know nothing of Backstage: they are given a path, the
  content, and a test for "this file is mine".
- **The order**: the survey comes first, given the entry's path and the test for "mine". It
  returns the repository's name in GitHub's spelling, its default branch, whether the model
  will be written, and STRIDEr's earlier entry when there is one. Only then is the root
  catalog file read and the entry laid out, because its date depends on whether the model
  is written. Then the writes.
- **Which pull request is this path's**: feature 009 looks for the document among a pull
  request's changed files. A pull request may now change the entry alone (FR-025), so one
  that changes the document or its companion is this path's.
- **A fault with the companion** (reading or writing) is caught where it happens and
  becomes the reason `fault`. It never becomes a refusal of the publication (FR-018). The
  45 seconds still bound everything: when they run out before the companion is written,
  the model is already there.
- **The outcome** of a publication is as now, with one addition: it is `added` when only
  the entry changed.

### Decision 8: what is said, and what is logged

- **The reasons** for no entry are keys, each with one fixed sentence in the code, as
  feature 009's refusals are: `no_catalog_file`, `not_understood`, `no_component`,
  `not_allowed`, `not_default_path`, `not_mine`, `fault`. When STRIDEr's earlier entry is
  there and none can be made now, the sentence also says that the earlier entry was left as
  it is (FR-022).
- **The pull request's description** gains one line: that a catalog entry is included, or
  that none is. No reason (FR-028).
- **The log** gains one field, `publicationCatalogEntry`: `included`, `unchanged`, or the
  reason's key (FR-031).
- **The skill** gains the rule that an entry cannot be declined and what to say when asked
  (FR-035), and the offer's words (FR-026).

### Decision 9: where the new code lives

- **Decision**: A new part of the common module, `src/common/common/backstage/catalog.py`,
  reads a component from a catalog file's text and lays out an entry. It knows nothing of
  GitHub or of sessions. `src/common/common/session/publish.py` joins it to publishing.
- **Rationale**: It follows the moves of 2026-11-29, which put what talks to GitHub and
  what runs a session in separate parts of the common module, so that a project made from
  this one can take either without the other.

### Decision 10: the default path

- **Decision**: `DEFAULT_PATH` becomes `docs/threat-model/index.md` (FR-029). The branch is
  already named `docs/threat-model`; a branch and a folder may share a name.
- Every statement of the old path in the code, the skill, the handbook and the tests is
  changed. Feature 009's own documents keep it, as history.

## Things the owner should know

- **The entry's own Docs tab will be empty until something builds it** (D6, D7). Documentation
  is built by workflows in each repository. The specs have one that publishes a site for
  each spec's entity; nothing does that for a threat model's entity. The owner chose on
  2026-11-29 to keep the annotation. Meanwhile the model is readable in Backstage as a page
  of its component's documentation, in any repository that runs `techdocs-docs.yml`, and by
  the entry's link to GitHub. A workflow that publishes a site for the model's entity would
  be a small addition to each such repository, and is not part of this feature.
- **Repositories whose default branch is not `main` are not discovered** (D3), if the new
  provider copies the specs' filter. STRIDEr writes the entry all the same.
- **The entry is found up to 30 minutes after the merge** (D2).
- **A second repository with a component of the same name** would give two entries of the
  same name (B1). The same is already true of the components themselves.

## Open items

| # | What is believed | First seen | If it is not so |
|---|------------------|-----------|-----------------|
| O1 | That Backstage accepts the entry as laid out, with quoted values. | The first merged entry, once the provider exists. | The catalog shows a processing error for the file. The layout is one function. |
| O2 | Settled by reading the workflows (D6, D7): the entry's own Docs tab has nothing to show until a workflow publishes a site for that entity. The annotation is kept, by the owner's choice. | The first merged entry. | Add a workflow like `techdocs-specs.yml` for `docs/threat-model/`, or remove the annotation from the layout. |
| O3 | That the provider's fixed path is read as the specs' pattern is (D1, D2). | The same. | The entry is not found. Nothing STRIDEr does changes. |
| O4 | That what is deployed matches the owner's local Backstage configuration (D2). | When the owner adds the provider. | The handbook's instructions are adjusted. |
