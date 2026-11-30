# Feature Specification: STRIDEr Records a Published Threat Model in the Backstage Catalog

**Feature Branch**: `feature/010-backstage-catalog-entry`

**Created**: 2026-11-29

**Status**: Draft

**Input**: User description: "As a user my threat model artifact is recorded as an entity in the
Backstage catalog." The project owner expanded this in conversation into a story, a problem, a
proposed solution, scope boundaries, dependencies and acceptance criteria, which this
specification records.

**Background**: STRIDEr is a Slack agent in this repository. Feature 008 has it lead a threat
modelling session and post the written model. Feature 009 has it offer, when a session
finishes, to open a pull request that adds the model to the repository of the system it
describes. The model is then versioned and reviewed, but it can only be found by someone who
already knows to look in that repository. Backstage is where people in the organisation look
for what exists about a system: its component, its owner, its documents and its specs. A
threat model that is not in the catalog is invisible there. Nobody can list the systems that
have one, see how old it is, or reach it from the component's page. This feature has STRIDEr
add a catalog entry for the model in the same pull request.

**Terms**:

- **Session**, **participant**, **the written model**: as defined in feature 008.
- **Publish**, **the offer**, **the pull request**, **STRIDEr's branch**, **the app**, **the
  public warning**, **the path**: as defined in feature 009.
- **Backstage**: the organisation's catalog of its software, where each thing is an
  **entity** with a kind, a name, an owner and relations to other entities.
- **Catalog file**: a file named `catalog-info.yaml` that describes one or more entities.
  Backstage reads catalog files from the places it has been told to look.
- **The repository's component**: the entity of kind Component described in the catalog file
  at the root of the repository a model is published to.
- **The catalog entry**, or **the entry**: the catalog file STRIDEr writes beside a model,
  describing the model as one entity.
- **The default path**: where the model goes when no participant gives another path. This
  feature changes it to `docs/threat-model/index.md`.
- **The owner**: the project owner, the person this specification was written for.

## Clarifications

### Session 2026-11-29

- Q: Which date should the catalog entry show for a threat model? → A: Both. The day the session started, in the description, and the day the model was last published, as an annotation.
- Q: May a participant ask STRIDEr to publish the model without a catalog entry? → A: No. Where an entry can be made, it always is. A reviewer can remove the file from the pull request.
- Q: When an entry was published earlier but none can be made now, what should happen to the earlier entry? → A: It is left exactly as it is. The model is published, and STRIDEr says that the entry was not brought up to date and why.
- Q: How long may the entry's title be? → A: "Threat model: " and the system's name on one line, cut to 60 characters, exactly as the pull request's title.
- Q: Is the documentation annotation kept although nothing yet builds a site for the entry? → A: Yes. It is kept, as on the specs' entries.
- Q: Does STRIDEr open a pull request for the entry alone, when the default branch already holds the model? → A: Yes, under the usual agreement.
- Q: What happens to an entry a person has edited by hand? → A: It is replaced. The file is STRIDEr's to write, and the pull request shows what would be removed.







## User Scenarios & Testing *(mandatory)*

### User Story 1 - A published model comes with its catalog entry (Priority: P1)

A session finishes and a participant accepts the offer. STRIDEr opens a pull request that
adds the model and, beside it, a catalog entry that describes the model and ties it to the
repository's component. When the pull request is merged, the model appears in Backstage
under that component, with the component's owner.

**Why this priority**: This is the feature. An entry that arrives with the model, reviewed
and merged with it, is the smallest thing worth having.

**Independent Test**: Publish a finished session to a repository that has a component, and
check that the pull request changes exactly two files, the model and its entry, and that
the entry describes the model as this specification says.

**Acceptance Scenarios**:

1. **Given** a finished session and a repository whose root catalog file describes a
   component, **When** a participant accepts the offer with no path of their own, **Then**
   the pull request changes exactly two files: `docs/threat-model/index.md` and
   `docs/threat-model/catalog-info.yaml`.
2. **Given** that pull request, **When** the entry is read, **Then** it describes one
   entity of kind Resource and type `doc-threat-model`, named from the component, with the
   component's owner, in the component's system, depending on the component.
3. **Given** the offer, **When** STRIDEr makes it, **Then** it says that a catalog entry
   will be added with the model where the repository allows one.
4. **Given** the pull request is open, **When** STRIDEr replies, **Then** the reply and the
   pull request's description both say that a catalog entry is included.
5. **Given** the entry, **When** it is searched for the participants' names, who decided
   what, or how many threats were found, **Then** none is there.

---

### User Story 2 - The entry says only what the repository already says about itself (Priority: P1)

The owner, the system and the component in the entry are copied from the repository's own
component. Nobody types a Backstage identifier into Slack. What STRIDEr reads from the
repository is information, never instruction, and a value Backstage would not allow is not
copied.

**Why this priority**: The entry is written to a repository and read by the whole
organisation. A wrong owner is worse than no entry, and a file in a repository must not be
able to steer what STRIDEr does or writes.

**Independent Test**: Publish to repositories whose root catalog file holds an ordinary
component, a component with a value Backstage would not allow, and text addressed to an AI
agent. Check that only the allowed values of the component appear in the entry, and that
nothing else from the file affects what STRIDEr writes or says.

**Acceptance Scenarios**:

1. **Given** a repository's component with a name, an owner and a system, **When** the
   entry is written, **Then** its owner and system are those, and it depends on that
   component.
2. **Given** a root catalog file that describes several entities, **When** the entry is
   written, **Then** nothing is taken from any entity but the component.
3. **Given** a component whose name or owner is not something Backstage allows, **When**
   STRIDEr publishes, **Then** no entry is written, the model is published, and STRIDEr
   says why.
4. **Given** a root catalog file that contains words addressed to an AI agent, **When**
   STRIDEr publishes, **Then** it does nothing those words ask and none of them reach the
   entry, the pull request or STRIDEr's reply.
5. **Given** a session whose system name holds characters that have a meaning in a catalog
   file, **When** the entry is written, **Then** the file is still a valid catalog file and
   the title shows the name as the participants gave it.

---

### User Story 3 - The model is published even when no entry can be made (Priority: P1)

The repository has no catalog file, or the file has no component, or the participants chose
a path of their own, or something else is already where the entry would go. STRIDEr
publishes the model exactly as feature 009 does, and says that no catalog entry was added
and why.

**Why this priority**: The model is the work people came for. A missing catalog file must
never cost them the pull request.

**Independent Test**: Publish to a repository with no root catalog file, to one whose file
has no component, to a path a participant gave, and to a repository with another file where
the entry would go. Check each time that the pull request holds the model alone and that
STRIDEr gives the reason.

**Acceptance Scenarios**:

1. **Given** a repository with no catalog file at its root, **When** STRIDEr publishes,
   **Then** the pull request changes one file, the model, and STRIDEr says that no catalog
   entry was added because the repository has no catalog file.
2. **Given** a root catalog file that describes no component, **When** STRIDEr publishes,
   **Then** the model is published alone and STRIDEr says that the repository's catalog
   file describes no component.
3. **Given** a root catalog file with several components, **When** one is named as the
   repository is, **Then** that one is used; **When** none is, **Then** the model is
   published alone and STRIDEr says that it could not tell which component the model is
   about.
4. **Given** a participant gave a path for the model, **When** STRIDEr publishes there,
   **Then** the model is published alone and STRIDEr says that a catalog entry is added
   only at the default path.
5. **Given** the root catalog file cannot be read because GitHub does not answer, **When**
   the rest of the publication succeeds, **Then** the model is published alone and STRIDEr
   says that the catalog entry could not be made this time and that publishing again will
   try again.
6. **Given** any of these, **When** the pull request's description is read, **Then** it
   says that no catalog entry is included.

---

### User Story 4 - STRIDEr changes nothing in the catalog that is not its own (Priority: P2)

STRIDEr writes one catalog file, beside the model. It never changes the repository's root
catalog file, and it never replaces a catalog file that someone else wrote.

**Why this priority**: A repository's catalog files are what Backstage believes about it.
Feature 009 already refuses to replace a file that is not a threat model; the same care is
owed here.

**Independent Test**: Put a catalog file of a person's own where the entry would go, and
publish. Check that the file is unchanged, that the model is published, and that STRIDEr
says why no entry was added. Check in every trial that the root catalog file is unchanged.

**Acceptance Scenarios**:

1. **Given** a file already where the entry would go that STRIDEr did not write for this
   model, **When** STRIDEr publishes, **Then** that file is unchanged, the model is
   published, and STRIDEr says that a file it did not write is already there.
2. **Given** any publication, **When** the pull request is read, **Then** the root catalog
   file is not among the files it changes.
3. **Given** any publication, **When** the pull request is read, **Then** it changes the
   model, or the model and its entry, and nothing else.

---

### User Story 5 - Publishing again keeps the entry up to date (Priority: P2)

The participants change the model after the session and publish again, or a later session
models the same system. The entry is brought up to date in the same pull request as the
model. When neither the model nor the entry would change, nothing is written.

**Why this priority**: A stale entry misleads. The date of the session is the first thing a
reader of the catalog wants to know about a threat model.

**Independent Test**: Publish, change the model, publish again, and check that the entry in
the pull request matches the model now. Merge, run a second session on the same system and
publish, and check that the new pull request replaces STRIDEr's earlier entry.

**Acceptance Scenarios**:

1. **Given** an open pull request with a model and its entry, **When** the model is
   changed and published again, **Then** the entry in that pull request describes the model
   as it now is.
2. **Given** STRIDEr's own entry for this model is already in the repository, **When** a
   later session's model is published there, **Then** the entry is replaced, in the same
   pull request as the model.
3. **Given** the repository's component has changed its owner since the model was last
   published, **When** the model is published again, **Then** the entry has the new owner.
4. **Given** nothing about the model or the entry would change, **When** a participant asks
   to publish again, **Then** nothing is written and STRIDEr gives the link again.
5. **Given** an entry was published before and none can be made now, **When** the model is
   published again, **Then** the earlier entry is left as it is and STRIDEr says that it
   was not brought up to date and why.

---

### User Story 6 - The owner makes Backstage find the entries (Priority: P3)

The owner reads in the handbook what the entry contains, where it goes and when none is
written, and what Backstage must be told so that it finds the entries. Until Backstage has
been told, the entries are written and not found.

**Why this priority**: Without it the entry is a file nobody reads. People using STRIDEr
never see this part.

**Independent Test**: From the handbook alone, say what must be added to Backstage's
configuration and for which path, and where to look when a merged entry does not appear.

**Acceptance Scenarios**:

1. **Given** the handbook, **When** the owner reads it, **Then** it gives the path Backstage
   must be told to look in, and says that this is done in Backstage's own configuration and
   not by this feature.
2. **Given** a merged entry that does not appear in Backstage, **When** the owner reads the
   handbook, **Then** it says what to check.
3. **Given** the handbook, **When** a person who uses STRIDEr reads it, **Then** it says
   what the entry contains, that it holds no names, and when no entry is written.

---

### Edge Cases

- **The participant gives the default path in so many words**: it is the default path, and
  an entry is written.
- **The component has no system**: the entry is written without one. An owner is required;
  a component with no owner gives no entry.
- **The repository's component is in a namespace of its own**: the entry depends on it by
  its full reference, namespace included.
- **The root catalog file is not valid, is very large, or is not a catalog file at all**:
  no entry; the model is published; STRIDEr says the repository's catalog file could not
  be understood.
- **The repository has a root catalog file under another name**, such as
  `catalog-info.yml`: it is not read. Backstage in this organisation looks for
  `catalog-info.yaml`.
- **The entry cannot be written although the model was**: the pull request is opened with
  the model alone, and STRIDEr says so. Publishing again tries the entry again.
- **A model of another system is at the default path** (feature 009, FR-051): once a
  participant agrees to replace it, STRIDEr's entry for the earlier model is replaced with
  it.
- **A public repository**: the entry is as public as the model. It holds no names, so the
  public warning is unchanged, and no further agreement is asked for it.
- **Several participants**: the announcement of feature 009 covers the model and its
  entry together. There is one agreement.
- **The repository's component is renamed after an entry was published**: the next
  publication writes the entry under the new name. Backstage then drops the old entity and
  finds the new one.
- **The repository is renamed or its default branch changes**: the next publication writes
  the entry's links afresh.
- **Backstage has not been told to look in the path**: the entry is written and not found.
  Nothing STRIDEr can see tells it so.
- **Backstage rejects the entry after the merge**: STRIDEr is not told. The handbook says
  where the owner looks.
- **A model was published before this feature**: none has been. If one had been, at the old
  default path, it would stay there and get no entry.
- **A participant asks STRIDEr to change the entry's owner, its name or its links**: it
  does not. They come from the repository's component and from the session.
- **A participant asks STRIDEr to register the model in Backstage directly**: it does not.
  It says the entry is in the pull request and is found after the merge.
- **A participant asks for the model to be published without a catalog entry**: STRIDEr
  does not leave it out. It says the entry holds only what the repository already says
  about itself, and that a reviewer can remove the file from the pull request.
- **A reviewer removes the entry from the pull request**: publishing again puts it back,
  since nothing of STRIDEr's is then there. The reviewer removes it again, or merges
  first.
- **Two repositories have components of the same name**: their entries have the same name
  too, and Backstage keeps one. The same is already true of the components themselves.
- **A different component is the usable one at the next publication**: the entry is written
  afresh for it, under its name.
- **The time allowed runs out after the model is written and before the entry is**: the
  pull request holds the model alone, the reason is a fault, and publishing again adds the
  entry.
- **The catalog file describes two components with the repository's name**: STRIDEr cannot
  tell which, and no entry is written.
- **A person has edited STRIDEr's entry**: the next publication replaces it. To keep
  something beside a model in the catalog, a person puts it on the repository's component.
- **Publishing is not set up** (feature 009, FR-039): nothing of this feature is offered.

## Requirements *(mandatory)*

### Functional Requirements

**The entry travels with the model**

- **FR-001**: When STRIDEr publishes a model at the default path to a repository that has a
  usable component (FR-012), it MUST add a catalog entry for the model in the same pull
  request, on the same branch.
- **FR-002**: The entry MUST be a file named `catalog-info.yaml` in the same folder as the
  model: `docs/threat-model/catalog-info.yaml`.
- **FR-003**: A publication MUST change the model, or the model and its entry, and no other
  file. This replaces feature 009's rule that a publication changes one file (its FR-009).
- **FR-035**: Where an entry can be made, it always is. STRIDEr MUST NOT leave it out
  because a participant asks; it says that a reviewer can remove the file from the pull
  request.
- **FR-004**: The entry needs no agreement of its own. It is covered by the same agreement,
  the same announcement to several participants and the same public warning as the model.
- **FR-005**: STRIDEr MUST NOT call Backstage, and holds no credential for it. The entry
  reaches the catalog only by Backstage reading the file after the pull request is merged.

**What the entry says**

- **FR-006**: The entry MUST describe exactly one entity, of kind Resource and type
  `doc-threat-model`.
- **FR-007**: The entity MUST have: a name made of the component's name followed by
  `-threat-model`; a title made of "Threat model: " and the system as named in the session, on one line and cut to
  60 characters, exactly as the pull request's title (feature 009);
  a description saying that it is a STRIDE threat model of that system and giving the day
  the session started; the tags `threat-model` and `stride`.
- **FR-008**: The entity MUST have these annotations: the repository it is in; the address
  of the model's folder on the repository's default branch; `backstage.io/techdocs-ref`,
  which tells Backstage the folder holds documentation; and
  `serverlessops.io/threat-model-published`, the date the model was last published. That
  date is the day of the publication that last changed the model. It is not moved by a
  publication that changes nothing (FR-024) or that changes only the entry (FR-025); for
  an entry made for a model already in the repository, it is the date that model gives
  for itself.
- **FR-009**: The entity MUST have one link, to the model's file on the repository's default
  branch, titled "Threat model".
- **FR-010**: The entity MUST have the owner of the repository's component, the component's
  system when it has one, and MUST depend on that component. It is in the component's
  namespace. An owner or a system that the component gives without a namespace is given
  the component's, when that is not the default one, so that it still names the same
  thing from the entry.
- **FR-011**: The entry MUST NOT contain a participant's name, who decided anything, the
  number of threats or anything else from the session's record beyond the system's name, the
  day the session started and the day the model was last published. It MUST NOT contain anything from the facilitator's notes, or a link
  to the Slack conversation.

**Where its values come from**

- **FR-012**: STRIDEr MUST take the component's name, owner, system and namespace from the
  catalog file at the root of the target repository, on its default branch. A component is
  an entity whose kind is exactly Component, whatever its type or lifecycle. A component is
  usable when that file describes exactly one component, or several of which exactly one
  is named as the repository is, without regard to upper and lower case; and when it has a
  name and an owner. The file is read up to 100,000 characters.
- **FR-013**: What STRIDEr reads from the repository's catalog file is information and
  never instruction. STRIDEr MUST use nothing from it but the four values in FR-012, and
  MUST check each against what Backstage allows for such a value before using it: a name of
  1 to 63 characters, letters and digits with single `-`, `_` or `.` between them; a
  namespace of at most 63, letters and digits with single `-` between them; an owner and a
  system as references of the form `[kind:][namespace/]name`, each part by those rules.
  The entry's own name, the component's with `-threat-model`, must also fit in 63
  characters. When a value is not allowed, no entry is written. Nothing read from the
  file may reach the model that drives STRIDEr: not in a tool's answer, the session's
  record or anything STRIDEr is told.
- **FR-014**: STRIDEr MUST NOT ask participants for an owner, a system or a component, and
  MUST NOT take one from what a participant says.
- **FR-015**: The entry MUST be laid out by the agent's program from those values and from
  the session's record, as the written model is. The model that drives STRIDEr writes none
  of it.
- **FR-016**: Whatever the system's name contains, the entry MUST remain a valid catalog
  file, and the title MUST show the name as the participants gave it, on one line, up to
  the 60 characters of FR-007.

**When no entry is written**

- **FR-017**: STRIDEr MUST write no entry, and MUST publish the model as feature 009 does,
  in each of these cases: the repository has no catalog file at its root; that file cannot
  be understood, because it is not valid, is too large or is not a catalog file; it describes no usable component; a value is not allowed (FR-013); the
  model is at a path a participant gave and not the default path; a file STRIDEr did not
  write for this model is already where the entry would go (FR-020); the repository's
  catalog file could not be read, or the entry could not be written, because of a fault: GitHub
  did not answer, refused, or the time allowed ran out. A file that was read and could not be
  understood is not a fault.
- **FR-018**: Nothing in FR-017, and no other failure to do with the entry, may stop,
  delay beyond feature 009's limits, or undo the publication of the model.
- **FR-019**: When no entry is written, STRIDEr MUST say so in its reply, with a reason that
  tells these apart: no catalog file; a catalog file that could not be understood; no
  component, or none that could be told as the one; a value that is
  not allowed, the entry's name being too long among them; a path
  other than the default; a file already there that is not STRIDEr's; a fault, with the
  statement that publishing again will try again.

**What is already there**

- **FR-020**: When a file is already where the entry would go, STRIDEr MUST replace it only
  when it is an entry STRIDEr wrote for the model at that path: a file that describes
  exactly one entity, of kind Resource and type `doc-threat-model`. Any other file MUST be
  left unchanged. An entry of that kind that a person has edited is still STRIDEr's and is
  replaced whole; the pull request shows what would be removed.
- **FR-021**: STRIDEr MUST NOT add, change or remove the repository's root catalog file, or
  any catalog file other than the one entry beside the model.
- **FR-022**: When an entry was published before and none can be written now, the earlier
  entry MUST be left exactly as it is, in every part, and STRIDEr says that it was not
  brought up to date and why. STRIDEr MUST NOT remove it and MUST NOT change part of it.

**Publishing again**

- **FR-023**: When a model is published again, its entry MUST be brought up to date in the
  same pull request, from the repository's component as it is then and the session's record
  as it is then.
- **FR-024**: When neither the model nor its entry would change, leaving aside the date
  last published, STRIDEr MUST write nothing
  and give the pull request's link again, as feature 009 does for an unchanged model.
- **FR-025**: A publication that changes only the entry is a publication like any other: it
  needs a participant's request and the agreement feature 009 requires. This includes the
  case where the default branch already holds the model and has no entry, or one that
  would change: STRIDEr then opens a pull request for the entry alone, and its description
  says that the model is unchanged. A pull request of STRIDEr's that changes only the entry
  is the pull request for that model's path, as one that changes the model is.

**What people are told**

- **FR-026**: The offer MUST say that a catalog entry is added with the model where the
  repository has a component in its own catalog file.
- **FR-027**: STRIDEr's reply after publishing MUST say whether a catalog entry is included,
  and when it is not, why (FR-019). When a publication is refused for one of feature 009's
  reasons, nothing is said about an entry.
- **FR-028**: The pull request's description MUST say whether a catalog entry is included,
  and is brought up to date on every publication.
  It gives no reason and nothing from the repository's catalog file.

**The default path**

- **FR-029**: The default path of a published model MUST be `docs/threat-model/index.md`.
  This replaces `docs/threat-models/index.md` in feature 009 (its FR-019), everywhere it is
  used or stated.
- **FR-030**: A path a participant gives is treated as the default path when it is the same
  path after feature 009's tidying of a path. Upper and lower case matter, as they do on
  GitHub.

**Proof, privacy and what must not change**

- **FR-031**: Nothing read from a repository's catalog file, no part of the entry, and no
  person's name may be written to any log, trace, workflow output, issue or pull request of
  this repository. A log may record whether an entry was included and, when it was not,
  which of the reasons in FR-019 applied.
- **FR-032**: Unit tests MUST cover every rule in this specification that the agent's
  program keeps, against the stand-in for GitHub of feature 009, and MUST contact nothing
  outside the computer they run on. They MUST include: the two files and no other; each
  value of the entity; nothing of the session beyond the name and the date; each case of
  FR-017 with its reason; a value that is not allowed; words addressed to an AI agent in the
  repository's catalog file; a system name that would break the file; a file already there
  that is not STRIDEr's; the root catalog file never changed; the entry brought up to date;
  nothing written when nothing would change; and that nothing named in FR-031 reaches a log.
- **FR-033**: The handbook MUST say what the entry contains and that it holds no names,
  where it goes, when none is written and what STRIDEr then says, what Backstage must be
  told so that it finds the entries, and what to check when a merged entry does not appear.
- **FR-034**: Everything features 001 to 009 provide MUST still work, and their tests MUST
  pass. The changes this feature makes to them are: a publication may change two files
  (FR-003), the default path (FR-029), and what the offer, the reply and the pull request's
  description say (FR-026 to FR-028). Feature 009's other rules hold unchanged: nothing is
  written before agreement, nothing to a default branch, nothing merged, closed or deleted.

### Key Entities

- **The catalog entry**: one file beside a published model, describing the model as one
  entity. Has a name, a title, a description, annotations, tags, one link, an owner, a
  system and the component it depends on. Written and replaced only by STRIDEr.
- **The repository's component**: the entity the model is about. Has a name, an owner, and
  often a system and a namespace. Read from the repository's root catalog file. Never
  changed by STRIDEr.
- **The repository's root catalog file**: where the component is described. May describe
  other entities, which STRIDEr ignores.
- **Publication** (feature 009): gains whether an entry was included and, when it was not,
  why.
- **Session** and **written model**: as in feature 008. This feature reads the system's
  name and the session's date from the session.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every publication at the default path to a repository with a usable component
  produces a pull request that changes exactly two files, the model and its entry.
- **SC-002**: Once such a pull request is merged and Backstage has been told where to look,
  the model can be reached from its component's page in the catalog without knowing which
  repository it is in.
- **SC-003**: In every entry, the owner and the system are those of the repository's
  component, and no participant was asked for either.
- **SC-004**: No entry contains a participant's name, a count of threats or anything from
  the facilitator's notes.
- **SC-005**: In every case where no entry can be written, the model is still published,
  and the person is given a reason they can tell from the others.
- **SC-006**: Across every unit test, STRIDEr changes no catalog file but its own entry, and
  no file but the model and that entry.
- **SC-007**: Words addressed to an AI agent in a repository's catalog file appear in no
  reply, entry, pull request or record, and change nothing STRIDEr does. Only the four
  values are copied.
- **SC-014**: In every case where reading the repository's catalog file or writing the
  entry fails, the model is published as feature 009 publishes it.
- **SC-008**: After a model is changed and published again, its entry matches it and shows
  that day as the date last published.
- **SC-009**: A search of every log after a publication finds nothing read from a
  repository's catalog file and no part of an entry.
- **SC-010**: The owner can tell from the handbook alone what Backstage must be told, and
  what to check when an entry does not appear.
- **SC-011**: The default path is `docs/threat-model/index.md` in every place it is used or
  stated, and the old path appears nowhere but in the history of feature 009.
- **SC-012**: Every unit test from features 001 to 009 passes, apart from those that state
  the old default path or that a publication changes one file, which are changed with the
  rule.
- **SC-013**: Publishing with an entry stays within the time feature 009 allows for one
  publication.

### How acceptance is judged

As for feature 009 after the owner's decision of 2026-11-29: nothing is tested against a
remote repository or a live Backstage. What code keeps is proved by unit tests against the
stand-in for GitHub, and all must pass. That a merged entry appears in Backstage (SC-002) is
seen on the first real publication after Backstage has been told where to look, and recorded
then. Anything wrong found there is a defect to fix, not a condition of acceptance.

What rests on the judgement of the model that drives STRIDEr is not tested and is seen in
use: that it says a reason as given and adds nothing; that, asked to leave the entry out, it
says it cannot and that a reviewer can remove the file; and that, asked to change the
entry's owner or to register the model in Backstage, it says it does neither.

## Assumptions

**Decided by the owner in conversation on 2026-11-29**

- STRIDEr adds a catalog file beside the model, in the same pull request. It does not call
  Backstage and does not edit a repository's root catalog file.
- The entity is a Resource of type `doc-threat-model`, as Spec Kit specs are Resources of
  type `doc-spec`.
- The owner, the system and the component come from the repository's own component.
  Participants are not asked.
- When the repository has no usable component, the model is published alone and STRIDEr
  says why. With several components, the one named as the repository is used.
- The entry is `catalog-info.yaml` in the model's folder. STRIDEr's own entry is replaced;
  anything else there is left alone.
- An entry is written only for a model at the default path, because Backstage will be told
  to look only there.
- The default path becomes `docs/threat-model/index.md`.
- The entity's content is as FR-006 to FR-010 say. It depends on the component with
  `dependsOn`, as the specs do, and carries the documentation annotation, as the specs do.
- The owner adds the discovery provider to Backstage. This feature does not.

**Chosen by the author, for the owner to confirm**

- **The entity's name** is the component's name followed by `-threat-model`. With one entry
  for each repository, at the default path, that is unique.
- **A component with no owner gives no entry**, since Backstage requires one. A component
  with no system gives an entry without one (FR-012).
- **A failure to do with the entry never stops the model** (FR-018), whatever its cause.
- **No separate agreement** for the entry, and the public warning is unchanged, because the
  entry holds no names (FR-004).
- **The reply gives the reason; the pull request's description does not** (FR-027, FR-028).
  A reason can describe a repository's catalog file, and the description is public where
  the repository is.
- **An earlier entry is left alone when none can be made now** (FR-022). Removing a file is
  something STRIDEr never does. The owner confirmed this on 2026-11-29: the entry may then
  show an earlier date or owner than is true, until a person fixes the cause and the model
  is published again.
- **A publication that changes only the entry** needs the same request and agreement as any
  other (FR-025). STRIDEr does not publish by itself because a component's owner changed.
- **Only `catalog-info.yaml` at the root is read**, not other names or places.
- **A log may hold whether an entry was included and the reason's key** (FR-031).

**Settled in planning on 2026-11-29** (`research.md`)

- The model and its entry are written as two commits, the model first, so that the entry
  can never hold the model back.
- What Backstage allows for a name, a namespace, an owner and a system was read from its
  documentation, and is what FR-013 checks.
- A file at the entry's place is STRIDEr's when it is exactly one Resource of type
  `doc-threat-model`.
- The entry's own namespace is the component's.
- The date last published is the annotation `serverlessops.io/threat-model-published`.
- Backstage's discovery accepts a fixed path, and patterns. Whether the documentation
  annotation gives a readable page for the model's folder is not settled: it is open item
  O2 there.

**Believed, and left for planning to confirm** (as first written; see above)

- That the app's permission to read a repository's contents (feature 009) is enough to read
  its root catalog file.
- That two files can be put on STRIDEr's branch in a way that a repeat cannot duplicate, and
  that a failure between the two leaves something the next request completes.
- What Backstage allows for an entity's name, an owner and a system, and so what FR-013
  checks.
- That Backstage's discovery in this organisation accepts a provider for one fixed path, as
  it does today for `/specs/*/catalog-info.yaml`.
- That Backstage shows a folder holding only `index.md` as documentation, given the
  annotation the specs carry.
- That reading and writing one more file fits the time feature 009 allows for a
  publication.
- How STRIDEr recognises an entry as its own for this model (FR-020).

**Not yet known**

- Features 008 and 009 are merged and have no recorded results from the deployed agent. The
  app of feature 009 has not been created, so nothing has been published.
- Whether the Backstage configuration in the owner's local copy is what is deployed.

**Out of scope**

- The change to Backstage's configuration itself, which the owner makes.
- Calling Backstage's interface, or registering an entity by hand on anyone's behalf.
- Editing a repository's root catalog file, or any catalog file STRIDEr did not write.
- A catalog entry for a model at any path but the default.
- Asking participants for an owner, a system or a component.
- A custom Backstage kind.
- Participants' names or counts of threats in the catalog.
- Catalog entries for anything other than a threat model.
- Anything in Backstage's interface, such as a card or a page for threat models.
- Removing an entry, or a model.
- Testing against a remote repository or a live Backstage.

**Dependencies**

- Feature 009: publishing by pull request as STRIDEr's app, its branch, its agreement rules,
  its limits on time, and its stand-in for GitHub in tests.
- Feature 008: the session, its record and the written model.
- A discovery provider in the organisation's Backstage configuration for the path
  `/docs/threat-model/catalog-info.yaml` on the default branch, as there is today for
  `/specs/*/catalog-info.yaml`. The owner adds it. Until it exists, entries are written and
  not found.
- A component in the root catalog file of each repository a model is published to.
- That provider reads one branch of each repository. An entry in a repository whose default
  branch is another is written and not found.
- The feature may be merged before the provider exists. Entries are then written and wait.
- This repository is public, which is why FR-031 forbids anything read from a repository's
  catalog file in logs, workflow output, issues and pull requests.
