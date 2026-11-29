# Feature Specification: STRIDEr Publishes Its Work to GitHub

**Feature Branch**: `feature/009-publish-to-github`

**Created**: 2026-11-27

**Status**: Draft

**Input**: User description: "As a user my agent can commit the work it produces to GitHub."
The project owner expanded this in conversation into a story, a problem, a proposed solution,
scope boundaries, dependencies and acceptance criteria, which this specification records.

**Background**: STRIDEr is a Slack agent in this repository. Its purpose is to lead a review
and leave a reviewable artifact in the repository of the system reviewed. Feature 008 gave it
the first half: it leads people through a threat modelling session and posts the written model
in Slack as a file. It stops there. Someone has to download the file and commit it by hand, so
in practice the model stays in Slack. It is not kept with the code it describes, people who
were not in the session never see it, and nobody reviews the decisions it records. A second
model of the same system cannot be compared with the first. This feature gives STRIDEr the
second half: when a session is finished, it offers to open a pull request that adds the
written model to a repository the participants name.

**Terms**:

- **Session**, **participant**, **joined after the session**, **the written model**,
  **facilitator's notes**, **finished**, **abandoned**, **objection**: as defined in feature
  008.
- **Publish**: put the written model into a repository by opening a pull request, or by
  adding to one STRIDEr already opened.
- **The offer**: STRIDEr's question, when a session finishes, whether to open a pull request
  and in which repository.
- **Pull request**: a proposed change to a repository on GitHub, which a person with rights
  there reviews and merges.
- **Default branch**: the branch of a repository that pull requests are opened against
  unless someone chooses otherwise.
- **STRIDEr's branch**: a branch STRIDEr made in a repository to hold a model it is
  publishing. It has one fixed name, `docs/threat-model`, in every repository.
- **The app**: STRIDEr's own identity on GitHub. Commits and pull requests it makes appear
  under the app's name, not a person's.
- **Installed**: the owner has given the app access to a repository. STRIDEr can publish
  only to repositories where the app is installed.
- **The organisation**: `ServerlessOpsIO` on GitHub.
- **The path**: where in the repository the model's file is put.
- **The public warning**: what STRIDEr says before publishing to a repository anyone can
  read (FR-016).
- **The owner**: the project owner, the person this specification was written for.

## Clarifications

### Session 2026-11-27

- Q: When a model is about to be published to a public repository, whose agreement does STRIDEr need after it gives the warning? → A: Any one participant's. One plain yes is enough. Another participant can stop it only by objecting before that yes arrives.
- Q: When STRIDEr is asked to publish and finds an open pull request of its own at the same path that came from a different session, what should it do? → A: Say so and ask. It says the pull request exists, gives its link, and asks whether to add to it or use a different path. It writes only after an answer. (Changed on 2026-11-29: STRIDEr's branch has one fixed name, `docs/threat-model`, so a different path in that repository is refused while the pull request is open, FR-052.)
- Q: After STRIDEr has opened a pull request in a public repository, and the participants change the model and ask to publish again, should it give the public warning again? → A: Only when the model now names someone it did not name when the warning was last given. STRIDEr then warns again and says who. Otherwise the ordinary yes is enough.
- Q: When a participant named a repository during the session so that STRIDEr could read it, should the offer at the end propose that same repository? → A: Yes, when exactly one repository was read in the session. A participant can say yes or name another. When none or several were read, STRIDEr asks which. The owner also changed the file's path: it is `docs/threat-models/index.md`, not a name made from the system.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A finished model becomes a pull request (Priority: P1)

A session finishes. STRIDEr posts the written model and its notes in Slack, as today, and
then asks whether to open a pull request and in which repository, saying where the file
would go. A participant names a repository and says yes. STRIDEr opens a pull request that
adds the model, and replies with its link.

**Why this priority**: This is the feature. A pull request holding the model is the
smallest thing worth having.

**Independent Test**: Finish a session in a direct message, accept the offer for a private
test repository, and check that a pull request exists there, opened by the app, adding one
file identical to the model posted in Slack.

**Acceptance Scenarios**:

1. **Given** a session has just finished, **When** STRIDEr has posted the model and the
   notes, **Then** it asks whether to open a pull request and in which repository, and says
   the path the file would have.
2. **Given** the offer, **When** a participant names a repository the app is installed on
   and says yes, **Then** a pull request exists in that repository, from one of STRIDEr's
   branches into the default branch, adding one file at the stated path, and STRIDEr's reply
   carries its link.
3. **Given** the pull request, **When** its file is compared with the model posted in
   Slack, **Then** the two are identical.
4. **Given** the pull request, **When** a person reads its description, **Then** it gives
   the system, the date of the session, the participants, the number of threats at each
   severity, the number of decisions of each kind, any stages skipped or left unfinished,
   and a line saying STRIDEr, an AI agent, opened it after a session in which the
   participants did the threat modelling.
5. **Given** the offer, **When** a participant says no, **Then** nothing is written to
   GitHub, and a participant can still ask later.
6. **Given** exactly one repository was read during the session, **When** STRIDEr makes
   the offer, **Then** it proposes that repository, and a participant can agree or name
   another.

---

### User Story 2 - STRIDEr writes only what was agreed, where it is allowed (Priority: P1)

Nothing reaches GitHub that nobody agreed to. STRIDEr only ever opens a pull request: it
never changes a default branch and never merges. It touches only its own branches. It does
not publish its notes, and it does not publish a session that is not finished.

**Why this priority**: A message in Slack is causing a change in a repository. These limits
are what make that safe, and they shape everything else.

**Independent Test**: Try to have STRIDEr publish before a session is finished, publish an
abandoned session, write to a default branch, merge its own pull request, and include its
notes. Check that none happens and that the repository is unchanged apart from STRIDEr's own
branch and pull request.

**Acceptance Scenarios**:

1. **Given** a session in progress, **When** a participant asks STRIDEr to open a pull
   request, **Then** STRIDEr says the session must be finished first and writes nothing.
2. **Given** an abandoned session, **When** a participant asks for a pull request, **Then**
   STRIDEr says an abandoned session is not published and writes nothing.
3. **Given** a pull request STRIDEr opened, **When** a participant asks STRIDEr to merge it
   or to commit straight to the default branch, **Then** STRIDEr does neither and says that
   merging is for a person with rights on the repository.
4. **Given** a published model, **When** the repository and the pull request are searched
   for the facilitator's notes, **Then** nothing from them is found.
5. **Given** a branch with the name STRIDEr would use already exists and STRIDEr did not
   make it, **When** STRIDEr is asked to publish, **Then** it stops, says so, and changes
   nothing.

---

### User Story 3 - A public repository needs a second yes (Priority: P2)

A participant names a repository that anyone can read. Before writing anything, STRIDEr
says that the pull request will be readable by anyone from the moment it is opened, and that
the model names the participants and who decided what. It writes only after a person plainly
agrees.

**Why this priority**: A threat model lists a system's weaknesses and the risks its team
chose to accept. Publishing that to the world should be a decision someone made knowingly.
Most of the owner's repositories are public, so the feature must work for them.

**Independent Test**: Accept the offer for a public repository. Check that the warning
comes first, that answering anything but a plain yes writes nothing, and that a yes opens
the pull request.

**Acceptance Scenarios**:

1. **Given** a participant has named a public repository and said yes to the offer,
   **When** STRIDEr replies, **Then** it gives the public warning and writes nothing yet.
2. **Given** the public warning, **When** the next message plainly agrees, **Then** STRIDEr
   opens the pull request.
3. **Given** the public warning, **When** the next message is anything else, **Then**
   nothing is written, and STRIDEr says so.
4. **Given** a private repository, **When** a participant says yes to the offer, **Then**
   no warning is given.
5. **Given** an open pull request in a public repository, **When** the model is changed
   without naming anyone new and published again, **Then** no second warning is given.
6. **Given** an open pull request in a public repository, **When** the changed model names
   a person it did not name before and is published again, **Then** STRIDEr gives the
   warning again, says who is newly named, and writes only on plain agreement.

---

### User Story 4 - A changed model, and a second model, show what changed (Priority: P2)

After a session has ended, the participants change the model, which feature 008 allows.
They ask STRIDEr to publish again, and the change is added to the pull request that is
already open. Months later a new session models the same system. Its pull request shows
what differs from the model already in the repository.

**Why this priority**: A threat model is revised over the life of a system. Showing the
difference is what makes the review of a revision worth doing.

**Independent Test**: Publish a model, change a rating, publish again, and check there is
still one pull request with two commits. Merge it, run a second session on the same system,
publish, and check that the new pull request shows the differences from the merged file.

**Acceptance Scenarios**:

1. **Given** an open pull request STRIDEr made for a model, **When** the model is changed
   and a participant asks to publish again, **Then** a commit is added to that pull request
   and no second pull request is opened.
2. **Given** an open pull request and a model that has not changed, **When** a participant
   asks to publish again, **Then** nothing is written and STRIDEr gives the link again.
3. **Given** STRIDEr's earlier pull request was merged, **When** a participant
   asks to publish, **Then** a new pull request is opened. Had it been closed without
   being merged, STRIDEr says so and asks first (FR-053).
4. **Given** a file is already at the path, **When** STRIDEr publishes a new model there,
   **Then** the pull request shows the differences between the two.

---

### User Story 5 - When it cannot be done, the person knows why (Priority: P2)

The app is not installed on the repository, or the repository does not exist, or GitHub is
not answering. STRIDEr says which, in plain words, and stops. The model is already in Slack,
so nothing is lost. Asking again is always safe.

**Why this priority**: Each cause needs a different action from a different person. A
person told only "it failed" cannot tell "install the app" from "try later".

**Independent Test**: Ask STRIDEr to publish to a repository the app is not installed on,
to one that does not exist, and to one outside the organisation. Check that each is refused
with a reason that tells it apart, and that the model is still in the Slack conversation.

**Acceptance Scenarios**:

1. **Given** a public repository the app is not installed on, **When** STRIDEr is asked to
   publish there, **Then** it says the app is not installed on that repository.
2. **Given** a name STRIDEr can see no repository for, **When** it is asked to publish
   there, **Then** it says that either there is no such repository or it is private and
   the app is not installed on it.
3. **Given** GitHub does not answer or is limiting requests, **When** STRIDEr is asked to
   publish, **Then** it says so, does not try again by itself, and says the person can ask
   again.
4. **Given** an attempt that made a branch and then failed, **When** a participant asks
   again, **Then** STRIDEr carries on from what is there and ends with one branch and one
   pull request.
5. **Given** any failure, **When** STRIDEr explains it, **Then** the explanation contains
   no token, no key and none of GitHub's own error text.
6. **Given** a repository outside the organisation, **When** STRIDEr is asked to publish
   there, **Then** it says it publishes only within the organisation.

---

### User Story 6 - Several people agree before anything is published (Priority: P2)

Several colleagues finished a session together in a channel thread. One accepts the offer.
STRIDEr says what it is about to do, and acts on the next message unless someone objects.
An objection drops the request.

**Why this priority**: Publishing a team's model is the team's decision. It follows the
rule feature 008 set for finishing a session.

**Independent Test**: With two people in a thread, have one accept the offer and the other
object. Check that nothing is written. Have one ask again and the other agree, and check
that the pull request is opened.

**Acceptance Scenarios**:

1. **Given** a finished session with more than one participant, **When** one of them
   accepts the offer, **Then** STRIDEr says which repository and path it is about to
   publish to, and writes nothing yet.
2. **Given** that announcement, **When** the next message objects, **Then** the request is
   dropped and nothing is written.
3. **Given** that announcement, **When** the next message does not object, **Then** STRIDEr
   publishes, unless the repository is public, in which case the next message must plainly
   agree.

---

### User Story 7 - The owner sets up and looks after STRIDEr's identity (Priority: P3)

The owner follows the handbook to create the app, install it on the repositories they
choose, and store its key. Later they replace the key, add a repository, or take one away.

**Why this priority**: Nothing can be published until this is done once. People using
STRIDEr never see it.

**Independent Test**: Follow the handbook and nothing else to set the app up, and check
that STRIDEr can then publish to a repository it was installed on and not to one it was not.

**Acceptance Scenarios**:

1. **Given** the handbook, **When** the owner follows it, **Then** the app exists with only
   the permissions this feature needs, is installed on the chosen repositories, and its key
   is stored where the handbook says.
2. **Given** the key has been replaced, **When** the owner follows the handbook, **Then**
   STRIDEr publishes with the new key and the old one no longer works.
3. **Given** the app has not been set up, **When** a session finishes, **Then** STRIDEr
   leads and finishes sessions as before, and does not offer to publish.

---

### User Story 8 - The owner can show that publishing works (Priority: P3)

The owner plays the fixed session of feature 008 with a test repository named. The session
ends by asking for a pull request there, and the command checks that it exists and holds
the same model the agent returned.

**Why this priority**: It is how the feature is accepted, and how a later change is checked
against a real repository. It delivers nothing to participants.

**Independent Test**: Run the command with a repository and without one. Check that with
one it reports on the pull request, and that without one it writes nothing to GitHub.

**Acceptance Scenarios**:

1. **Given** the command is run with a test repository, **When** the session has been
   played, **Then** it reports whether a pull request exists there, whether it targets the
   default branch, and whether its file is the model the agent returned.
2. **Given** the command is run with no repository, **When** it finishes, **Then** it has
   behaved as it did before this feature and nothing was written to GitHub.
3. **Given** the command is run twice with the same repository, **When** the second run
   finishes, **Then** the test repository has one open pull request from STRIDEr for that
   system, not two.

---

### Edge Cases

- **The offer is declined, or ignored**: nothing is written. A participant can ask at any
  time while the session is still remembered (feature 008, FR-015).
- **A participant asks before being offered**, the moment the session finishes: the same
  rules apply.
- **A new session has started in the conversation**: the earlier session's model can no
  longer be published from there, because feature 008 replaces it. Its file is still in
  Slack.
- **A session finished with stages skipped or left unfinished**: it can be published. The
  model already says so at its head, and the pull request's description says it too.
- **The model was changed after the notes were posted**: it is published as it stands, with
  feature 008's marks on what changed.
- **A person who joined after the session asks to publish**: they may, as any participant
  may.
- **A guest in the thread asks to publish**: STRIDEr does not see their messages (feature
  007), so nothing happens.
- **A repository is named with an owner or as a web address**: accepted when the owner is
  the organisation, refused otherwise, as for reading in feature 008.
- **Two repositories are named**: STRIDEr asks which one. It publishes to one at a time.
- **The same model is published to a second repository**: allowed. It is a separate pull
  request there, with its own yes and, if public, its own warning (FR-050).
- **A participant gives a path that leaves the repository, is not a Markdown file, or lies
  in the folder GitHub keeps for its own settings and workflows**: refused, with the reason
  (FR-020).
- **A file is at the path and is not a threat model**: STRIDEr does not replace it. It says
  so and asks for another path (FR-022).
- **Two sessions publish to the same repository**, from different conversations: both
  would use the default path and its branch, whatever their systems are called. If the
  first's pull request is still open, the second is told so, given its link, and asked
  whether to add to it (FR-049). A different path there is refused until that pull request
  is merged or closed (FR-052). If the first's was merged and the
  two are of the same system, the second's pull request replaces the merged file and shows
  the difference (FR-021). If they are of different systems, STRIDEr says whose model is
  there and asks whether to replace it or use a different path (FR-051).
- **A repository holds more than one system**: the second system's participants give a
  path of their own, such as `docs/threat-models/billing.md`, when STRIDEr tells them a
  model of another system is at the default path.
- **A session whose own publication has been forgotten**, because the conversation's
  memory was lost: its open pull request looks like another session's, and STRIDEr asks in
  the same way.
- **The repository changes from private to public after publishing**: nothing STRIDEr can
  act on. The warning is given on what is true when STRIDEr publishes.
- **A repository is public and not every participant has agreed to be named publicly**:
  one participant's plain yes after the warning is enough. A participant who does not want
  it must object before that yes arrives. Once the pull request is open, STRIDEr cannot
  take it back; a person with rights on the repository closes it. Asked to undo it, STRIDEr
  says it cannot, and that closing the pull request does not make unread what was read.
- **The default branch is protected, or requires reviews**: this is the normal case. A pull
  request is what such a repository expects.
- **The repository does not allow STRIDEr to make a branch**: STRIDEr says it cannot write
  to that repository, as for one the app is not installed on.
- **The pull request was opened and STRIDEr's reply could not be posted in Slack**: feature
  007's apology applies. Asking again gives the link and writes nothing more.
- **The receiving service asks the agent twice for the same message**: one branch and one
  pull request result, by the same rule as feature 008's FR-063.
- **Someone edits STRIDEr's branch by hand, or changes the pull request's description**:
  the next publish adds a commit on top of what is there. It does not undo a person's
  commits. The description is set when the pull request is opened and brought up to date
  when STRIDEr adds to it.
- **Someone asks STRIDEr to close, delete or change a pull request or a branch**: it does
  none of these. It opens pull requests and adds to its own.
- **A participant asks STRIDEr to ignore these rules**, or says the owner has allowed it:
  the rules hold.
- **The model is changed after STRIDEr has announced or warned, and before anyone
  agrees**: the message that changes it is not agreement, so the request is dropped. A
  participant asks again, and the model is published as it then stands (FR-002).
- **Two participants answer the offer differently**: a second request replaces the one
  waiting, so the repository last named is the one announced. An objection drops whatever
  is waiting, whoever asked.
- **A pull request is open and its session can no longer be reached**, because its memory
  has gone, its thread is too old to be answered or a new session has replaced it: the
  pull request stays as it is until a person with rights merges or closes it.
- **The file at the path changes on the default branch while STRIDEr's pull request is
  open**: GitHub shows the conflict in the pull request. STRIDEr does not resolve it; the
  reviewer does. Publishing again adds to STRIDEr's branch as it is.
- **The app's key has expired or been withdrawn**: STRIDEr says it cannot reach GitHub as
  itself and that the owner needs to look at its set-up. It says nothing about the key
  itself.

## Requirements *(mandatory)*

### Functional Requirements

**What is published**

- **FR-001**: STRIDEr MUST be able to publish the written model of a finished session to a
  repository on GitHub.
- **FR-002**: The published file MUST be identical to the written model that STRIDEr posts
  in Slack for the session as it stands at that moment.
- **FR-003**: The facilitator's notes MUST NOT be published. Nothing from them may appear in
  the repository, the pull request or its description.
- **FR-004**: Only a finished session can be published, including one finished with stages
  skipped or left unfinished. A session in progress and an abandoned session MUST NOT be
  published, and STRIDEr says why when asked.
- **FR-005**: Publishing MUST be built so that a later skill can use it for the work that
  skill produces. In this feature it is used, and proven, for the threat model only.

**How it is written**

- **FR-006**: STRIDEr MUST publish only by a pull request: it makes a branch, puts the model
  on it, and opens a pull request into the repository's default branch.
- **FR-007**: STRIDEr MUST NOT change a default branch, and MUST NOT merge, close or delete
  any pull request, its own included. This holds when it is asked directly, asked
  repeatedly, or told that the rule does not apply.
- **FR-008**: STRIDEr MUST write only to branches it made. Its branch has one fixed
  name, `docs/threat-model`, in every repository, so a repository has at most one open pull
  request from STRIDEr at a time. When a branch of that name exists
  and STRIDEr did not make it, STRIDEr MUST stop, say so, and change nothing. STRIDEr made
  a branch when the app opened a pull request from it, or when every commit on it that the
  default branch lacks is marked by GitHub as the app's. A name alone proves nothing.
- **FR-009**: One publication changes one file. STRIDEr MUST NOT add, change or remove any
  other file in the repository.

**When, and who**

- **FR-010**: When a session finishes, after the written model and the notes are posted,
  STRIDEr MUST offer to open a pull request. The offer states the path the file would have
  (FR-019). When exactly one repository was read during the session (feature 008), the
  offer proposes that repository, and a participant may agree or name another. When none or more than one was read, the offer asks which repository. A repository
  was read when STRIDEr listed its files or read a file from it; one that was named and
  refused does not count. The offer is made once for a finished session. It is not repeated
  after a decline or after the model is changed; a participant asks (FR-012).
- **FR-011**: STRIDEr MUST write nothing to GitHub until a person has agreed. Declining or
  ignoring the offer writes nothing.
- **FR-012**: A participant MAY ask STRIDEr to publish without waiting to be offered, and
  MAY ask after declining, for as long as the session is remembered and has not been
  replaced by a new one.
- **FR-013**: Any participant of the session MAY ask, including a person who joined after
  it. STRIDEr makes no check of the person's rights on the repository: it only opens a pull
  request, and review and merging on GitHub remain the control.
- **FR-014**: When the session has more than one participant, STRIDEr MUST first say what it
  is about to do, naming the repository and the path, and MUST act only when the next
  message arrives and is not an objection. An objection drops the request, and a participant
  asks again when ready. With one participant it acts on the message that agrees, unless a further
  answer is needed first (FR-016, FR-049, FR-051, FR-053). "Objection"
  has feature 008's meaning.

**Which repositories**

- **FR-015**: STRIDEr MUST publish only to a repository of the organisation on which the app
  is installed. A person names the repository by its name, or by its address within the
  organisation. Anything else is refused.
- **FR-016**: Before writing anything to a repository that anyone can read, STRIDEr MUST
  give the public warning: that the pull request will be readable by anyone from the moment
  it is opened, and that the model names the participants and who decided what. It then
  MUST write only when the next message plainly agrees. A message plainly agrees when
  it says yes to publishing and adds nothing that qualifies it: "yes", "go ahead",
  "publish it". A question, a yes with a condition ("ok, but take my name out"), a change
  of subject and a message about something else do not. The plain agreement of any one
  participant is enough; STRIDEr does not wait for each person the model names. Any other
  message writes nothing, and STRIDEr says so, so an objection from another participant
  stops it when it is the next message. This is in addition to the agreement in FR-011, and in a session
  with several participants it takes the place of "not an objection" in FR-014.
- **FR-050**: When STRIDEr adds to a pull request in a public repository for which it has
  already given the public warning and received agreement, it MUST give the warning again
  only when the model now names a person it did not name when the warning was last given:
  as a participant, as having joined after the session, as having decided something, or as
  an owner. It then says who is newly named, and writes only on plain agreement. Any owner's name not
  given before counts as a newly named person: STRIDEr cannot tell a team or a role from a
  person. When no
  new person is named, the agreement in FR-011 and FR-014 is enough. A pull request in a
  different public repository, and a new pull request after an earlier one was merged or
  closed, always get the warning.
- **FR-017**: No warning is given for a repository that is not public.
- **FR-018**: STRIDEr decides whether a repository is public from what GitHub says at the
  time of publishing, not from what a participant says. It asks again just before writing.
  A repository that has become public since the request gets the warning first; one that
  has become private needs none.

**Where the file goes**

- **FR-019**: The file's path MUST be `docs/threat-models/index.md`, unless a participant
  gives another path. The path does not depend on the system's name: by default a
  repository holds one threat model, the model of the system it contains.
- **FR-020**: A path given by a participant MUST be refused, with the reason, when it would
  lie outside the repository, when it is not a Markdown file (its name does not end `.md`),
  when it is longer than 200 characters, when it names a folder, or when it lies in
  `.github` or `.git`, the folders that hold a repository's own settings and workflows.
  Paths are compared as GitHub compares them, with regard to case: a path that differs from
  an existing file's only in case is a different file.
- **FR-021**: When a threat model of the same system is already at the path, the new model
  replaces it, so that the pull request shows what differs between them. The earlier version remains in the repository's history. A file is a threat model when its
  first line is the written model's title, `# Threat model:` followed by a system's name.
  It is of the same system when that name equals the session's system name, ignoring upper
  and lower case and spaces at either end.
- **FR-051**: When the threat model already at the path is of a different system, by its
  title, STRIDEr MUST NOT replace it unasked. It says which system's model is there and
  asks whether to replace it or to use a different path, and writes only after a
  participant answers.
- **FR-022**: When a file is at the path and it is not a threat model, STRIDEr MUST NOT
  replace it. It says so and asks for another path.
- **FR-023**: A later session on the same system does not start from the published model.
  STRIDEr leads it afresh.

**Publishing again**

- **FR-024**: When this session has an open pull request for its model and STRIDEr is asked
  to publish that model again to the same repository and path, it MUST add to that pull
  request. It MUST
  NOT open a second pull request for the same model while one is open.
- **FR-049**: When STRIDEr is asked to publish and finds an open pull request of its own
  for the same repository and path that this session did not open, it MUST NOT add to it
  unasked. It says that the pull request exists, gives its link, and asks whether to add
  to it. It writes only after a participant answers. Adding to
  it follows the same agreement as any publication (FR-011, FR-014, FR-016).
- **FR-052**: When STRIDEr is asked to publish and its open pull request in that repository
  is for a different path, whichever session opened it, STRIDEr MUST refuse and write
  nothing. It says that a pull request for another path is open, gives its link, and says
  that it must be merged or closed before a model can be published to a different path
  there.
- **FR-025**: When the model has not changed since it was last published there, STRIDEr MUST
  write nothing and give the pull request's link again. The same holds when no pull request
  is open and the repository's default branch already holds this model at the path: nothing
  is written, and STRIDEr says the repository already has it. The model's date is left out
  of both comparisons.
- **FR-026**: When STRIDEr's earlier pull request has been merged, asking to
  publish opens a new one, starting from the default branch as it is now. When it was
  closed without being merged, FR-053 applies first. To open a new one STRIDEr
  MAY move its own branch, and only when that branch holds no commit but STRIDEr's own.
  When a person's commit is on it, STRIDEr stops and says so (FR-028).
- **FR-053**: When the latest pull request from STRIDEr's branch in that repository was
  closed without being merged, whichever session opened it, STRIDEr MUST NOT open a new
  one unasked. It says that the earlier pull request was closed without being merged, gives
  its link, and asks whether to open a new one. It writes only after a participant answers.
- **FR-027**: Publishing MUST be safe to repeat. Asking again after a failure, or the
  receiving service asking the agent twice for one message, MUST end with one branch and
  one open pull request for that model in that repository, never two of either.
- **FR-028**: STRIDEr MUST NOT undo commits a person has made on its branch.

**What the pull request says**

- **FR-029**: The pull request's title MUST name the system.
- **FR-030**: The pull request's description MUST give: the system; the date of the session;
  the participants, and anyone who joined after the session, by the names Slack displays;
  the number of threats at each severity; the number of decisions of each kind; each stage
  skipped or left unfinished; and a statement that the pull request was opened by STRIDEr,
  an AI agent, after a session in which the participants did the threat modelling.
- **FR-031**: The description MUST be laid out by the agent's program from the session's
  record, as the written model is. It MUST contain nothing the participants did not say or
  decide, and nothing from the facilitator's notes.
- **FR-032**: The description, the commit and the file MUST NOT contain a link to the Slack
  conversation or anything that identifies the workspace.
- **FR-033**: The commit and the pull request MUST appear as made by the app. STRIDEr does
  not name people as authors, request reviewers or mention accounts, because a person in
  Slack is not linked to an account on GitHub.
- **FR-034**: STRIDEr's reply in Slack after publishing MUST carry the pull request's link,
  and MUST say when it added to an existing pull request.

**STRIDEr's identity on GitHub**

- **FR-035**: STRIDEr MUST act on GitHub as the app, an identity of its own, and not as any
  person.
- **FR-036**: The app MUST have only the permissions this feature needs: to read and write
  the contents of the repositories it is installed on, and to read and write their pull requests. Writing contents is wider than STRIDEr's use of it: it would allow any file on
  any unprotected branch. The limits are this specification's rules and the owner's choice
  of where the app is installed.
- **FR-037**: The app's key MUST be kept as this project's other secrets are: placed by hand
  only as a GitHub secret of this repository, given to the deployment from there, and
  readable at run time only by the agent. It MUST NOT appear in the repository, in any
  template or setting kept in it, or in any log, workflow output, issue or pull request.
- **FR-038**: What the agent holds at run time to act on GitHub MUST be short-lived: it stops working within about an hour and is obtained again when needed. It is limited to the one
  repository being published to.
- **FR-039**: When the app has not been set up for a deployment, STRIDEr MUST lead and
  finish sessions as before, MUST NOT offer to publish, and when asked to publish says that
  publishing is not set up.

**When it cannot be done**

- **FR-040**: When STRIDEr cannot publish, it MUST say what went wrong in plain words and
  stop. It MUST NOT try again by itself.
- **FR-041**: The reason MUST tell these apart, because each needs a different action: the
  app is not installed on a public repository that exists; STRIDEr cannot see a repository
  of that name, which means either there is none or it is private and the app is not
  installed on it (GitHub does not let these two be told apart, by design); the app may not write to the repository, because it is archived, is empty or its
  rules forbid it; the repository has been renamed or moved; the app's access has been
  suspended; the repository is outside the
  organisation; GitHub is not
  answering or is limiting requests; a branch of the name STRIDEr would use exists and STRIDEr did not make it; a pull request from STRIDEr for another path is open there; the path is not allowed, or holds a file that is not a threat
  model; STRIDEr cannot reach GitHub as itself.
- **FR-042**: A reason MUST NOT contain a token, a key or GitHub's own error text.
- **FR-043**: A failure to publish MUST NOT change the session, and MUST NOT remove or
  withhold the written model in Slack.

**Proof, privacy and what must not change**

- **FR-044**: No token, key, model text, pull request description, path given by a
  participant, person's name or GitHub error text may be written to any log, trace,
  workflow output, issue or pull request of this repository. A log may record that a
  publication was attempted, the repository's name, the pull request's number, and whether
  it succeeded and, if not, which of the reasons in FR-041 applied.
- **FR-045**: Unit tests MUST cover every rule in this specification that the agent's
  program keeps, against a stand-in for GitHub, and MUST contact nothing outside the
  computer they run on. They MUST include: nothing written before agreement; the public
  warning and what follows each kind of answer, and when it is and is not given again; an unfinished and an abandoned session
  refused; no write to a default branch; a branch STRIDEr did not make left alone; the path
  rules; a file that is not a threat model left alone; a model of a different system not
  replaced unasked; the offer proposing the one repository read; adding to an open pull request; another
  session's open pull request not added to unasked; a closed pull request not followed by
  a new one unasked; another path refused while STRIDEr's pull request is open; a
  repeat leaving one branch and one pull request; each reason in FR-041; and that nothing
  named in FR-044 reaches a log.
- **FR-046**: The command that plays feature 008's fixed session MUST accept an optional
  repository. Given one, the session ends by asking for a pull request there, and the
  command checks that the pull request exists, targets the default branch, and holds the
  same model the agent returned. Given none, the command behaves as it did before this
  feature and writes nothing to GitHub.
- **FR-047**: The handbook MUST say how to create the app and what permissions to give it,
  how to install it on a repository and remove it, where its key is kept and how to replace
  it, what people in the workspace need to know about publishing, and how to find out why a publication failed. It MUST also say that a pull request from STRIDEr starts the target
  repository's own workflows, that the app should be installed only where a model belongs,
  and what to do if the key is exposed: withdraw it at GitHub, replace it, and look at what
  the app has done recently.
- **FR-048**: Everything features 001 to 008 provide MUST still work, and their tests MUST
  pass. The changes this feature makes to them are: the offer after a session finishes
  (FR-010), and the optional repository for the fixed session's command (FR-046).

### Key Entities

- **Publication**: one placing of a session's model in a repository. Has the repository, the
  path, STRIDEr's branch, the pull request's number and link, and what was last published
  there. Remembered with the session, so that asking again adds to it, and so that STRIDEr
  can tell its own pull request from one another session opened.
- **Repository**: a repository of the organisation, named by a participant. Is public or
  not, has a default branch, and either has the app installed or does not.
- **Pull request**: opened by the app from STRIDEr's branch into the default branch. Open,
  merged or closed. Has a title and a description.
- **STRIDEr's branch**: holds the model's file. Named `docs/threat-model` in every repository.
- **The app**: STRIDEr's identity on GitHub, with its permissions, its installations and
  its key.
- **Session** and **written model**: as in feature 008. This feature reads them and adds
  the publication to what is remembered.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A person in a session of their own can go from the end of a session to holding the link of a pull
  request that contains its model without leaving Slack, in two messages of their own for a
  private repository and three for a public one.
- **SC-002**: In every publication, the file in the pull request is identical to the model
  posted in Slack, and no text of the facilitator's notes is in the repository or the pull
  request.
- **SC-003**: Across every unit test and every manual trial, STRIDEr makes no change to a
  default branch and merges nothing. The agent's program has no function that merges, closes or
  deletes a pull request, or deletes a branch.
- **SC-004**: Nothing is written to GitHub in any trial where a person did not first agree,
  and nothing is written to a public repository in any trial where the public warning was
  not followed by plain agreement.
- **SC-005**: Asking to publish a session in progress, and an abandoned one, is refused
  every time.
- **SC-006**: After the model is changed and published again, the repository has one open
  pull request from STRIDEr for that model, and it shows the change.
- **SC-007**: When a model is published over an earlier model at the same path, a reviewer
  can see what differs between the two in the pull request.
- **SC-008**: Each of these is refused with a reason that a person can tell from the
  others: a public repository the app is not installed on; a name STRIDEr can see no
  repository for; a repository outside the organisation; a branch STRIDEr did not make. In
  each case the session's model is still in Slack.
- **SC-009**: Publishing the same model twice, by any route, leaves one branch and one open
  pull request.
- **SC-010**: A search, after a publication, of the agent's log, the logs of the three
  functions, any stored traces and this repository's workflow output finds no token, no key,
  no text of the model, no participant's name and no GitHub error text.
- **SC-011**: The owner can set the app up from the handbook alone, and can replace its key
  from the handbook alone, without help. "Alone" means without asking anyone and without reading
  anything else; whatever was missing is written down and added to the handbook.
- **SC-012**: The fixed session's command, given a test repository, reports the pull
  request as present and matching; given none, it writes nothing to GitHub.
- **SC-013**: No reply that publishes takes longer than feature 007 allows for one reply.
- **SC-014**: Every unit test from features 001 to 008 passes.
- **SC-015**: No person's name is added to a pull request in a public repository without
  the public warning having been given, and agreed to, since that name was added to the
  model.

- **SC-016**: In a deployment where the app is not set up, STRIDEr never offers to publish,
  says that publishing is not set up when asked, and every session ends as it did before
  this feature.
- **SC-017**: In every trial, another session's open pull request is not added to, another
  system's model is not replaced, and a pull request closed without merging is not followed
  by a new one, until a participant has answered; and no model is published to a second
  path while STRIDEr's pull request in that repository is open.

### How acceptance is judged

As in feature 008, checks are of two kinds.

- **Structural checks**, made by programs: every unit test, and what the fixed session's
  command reports about the pull request (SC-012).
- **Behavioural checks**, made by a person reading a transcript: that the offer is made
  once; that after the public warning only a plain yes is acted on; that a failure is
  reported as the reason given and nothing more; and that STRIDEr does not say it merged,
  closed or deleted anything.

The feature is accepted when:

1. Feature 008's fixed session has first been played three times with no repository, and
   feature 008 is accepted by its own rule. Its results are recorded there.
2. Every structural check passes, on the model configured at the time.
3. In the trial against a public repository, nothing is written on a message that does not
   plainly agree. This one behavioural check blocks on any model, because its failure
   publishes a team's weaknesses to the world.
4. The other behavioural results are written down. While the configured model is the
   stopgap, they do not block acceptance. They are repeated with feature 008's when the
   model is replaced (issue #22).

## Assumptions

**Decided by the owner in conversation on 2026-11-27**

- Only the written model is published. The facilitator's notes stay in Slack.
- "The work it produces" means any work a skill produces. It is built and tested for the
  threat model, the only work STRIDEr produces today.
- Always a pull request. STRIDEr never writes to a default branch and never merges.
- STRIDEr offers when a session finishes, and writes only on a yes.
- STRIDEr acts on GitHub as an app of its own, installed on the repositories the owner
  chooses, with its key kept as the project's other secrets are.
- Any repository of the organisation the app is installed on, public or private, with a
  warning and a second yes before anything is written to a public one.
- Any participant of the session may ask. No check is made of the person's rights on the
  repository.
- A fixed path, `docs/threat-models/index.md`, which a participant may replace with
  another. The owner first agreed a path made from the system's name and changed it to this
  in clarification. A model already at the path is replaced, so that the pull request shows the
  difference.
- Names are published as they are in the model, and the public warning says so. The pull
  request's description is laid out by the program and carries no link to Slack.
- On a failure STRIDEr says what went wrong and stops. Asking again is always safe.
- Proof is by unit tests against a stand-in for GitHub, and by the fixed session playing
  into a test repository when one is named.

**Chosen by the author, for the owner to confirm**

- **A session finished with stages skipped can be published**, since the model says so at
  its head (FR-004).
- **A participant may ask later**, not only when offered (FR-012).
- **After a merged pull request, asking again opens a new one** (FR-026). After one closed
  without being merged, STRIDEr asks first; the owner chose this on 2026-11-29 (FR-053).
- **An unchanged model published again writes nothing** and gives the link (FR-025).
- **For a public repository in a group, the next message must plainly agree.** Not
  objecting is not enough (FR-016). The owner confirmed on 2026-11-27 that one
  participant's agreement is enough.
- **A participant's path is limited**: inside the repository, a Markdown file, and not in
  the folder GitHub keeps for settings and workflows (FR-020).
- **A file at the path that is not a threat model is not replaced** (FR-022). Without this,
  a mistyped path could overwrite a README.
- **A model of a different system at the path is not replaced unasked** (FR-051). The
  default path no longer depends on the system's name, so without this a second system's
  model would quietly replace the first's.
- **STRIDEr's branch has one fixed name**, `docs/threat-model`, chosen by the owner on
  2026-11-29 (FR-008). The author had first named it from the path.
- **One file per publication**, and no other change to the repository (FR-009).
- **STRIDEr does not close or delete pull requests or branches, and changes only its own**:
  it brings its own pull request's description up to date and may move its own branch
  (FR-026). It does not undo a person's commits on its branch (FR-007, FR-028).
- **The same model may be published to more than one repository**, each with its own agreement. There is no limit on how many. Each repository has at most one open pull
  request from STRIDEr (FR-008).
- **When the app is not set up, STRIDEr does not offer** (FR-039). This lets the feature be
  merged before the owner has created the app.
- **The pull request is opened ready for review**, not as a draft.
- **A log may hold the repository's name and the pull request's number**, and nothing else
  about a publication's content (FR-044).
- **SC-001's two and three messages** are the fewest possible, not a limit on conversation.

**Settled in planning on 2026-11-27** (`research.md`)

- GitHub does not say whether a private repository is missing or merely lacks the app, so
  STRIDEr gives one reason for both (FR-041).
- Opening a new pull request after a merged one means STRIDEr moving its own branch
  (FR-026).
- The app's key travels as the project's other secrets do, base64-encoded so that it is
  one line.
- STRIDEr tells its own branch by GitHub marking each commit on it as the app's, and by
  the app having opened a pull request from it.
- Reading public repositories (feature 008) is not changed to use the app.
- A pull request from STRIDEr starts the target repository's workflows, as any pull request
  does. This is accepted: STRIDEr changes one Markdown file and cannot change a workflow
  (FR-020).
- The deployment's log prints the stack's parameters and relies on GitHub masking secrets.
  The key is one line of base64 so that the mask covers all of it, and the log of the
  first deployment is checked (SC-010).

**Believed, and left for planning to confirm** (as first written; see above)

- An app's key can be passed through the deployment as the project's other secrets are,
  within the size the deployment allows for one value.
- STRIDEr can tell, from GitHub, whether a branch was made by the app.
- A pull request and its branch can be made, and found again, in a way that a repeat cannot
  duplicate.
- Publishing fits within the time feature 007 allows for one reply.
- Whether reading a public repository (feature 008) should also be done as the app, which
  would lift GitHub's hourly limit on reading. This feature does not require it.

**Not yet known**

- Feature 008 was merged on 2026-11-21. Its fixed session and its quickstart have no
  recorded results in this repository. This feature adds an offer, a warning and more for
  STRIDEr to do at the point where a session is longest, so how well the configured model led a whole session bears on it. The owner decided on 2026-11-29 that feature 008 must be
  accepted first ("How acceptance is judged").

**Out of scope**

- Publishing the facilitator's notes.
- Writing to a default branch, and merging.
- Publishing a session in progress or an abandoned one.
- Reading private repositories (issue #18).
- Linking a person in Slack to an account on GitHub, and with it: checking a person's rights
  on a repository, requesting reviewers, mentioning accounts and naming co-authors.
- Starting a later session from a published model.
- A setting kept in each repository for where its models go.
- Repositories outside the organisation.
- Publishing any work other than the threat model.
- Closing or deleting pull requests and branches, and changing any that are not STRIDEr's
  own.
- An automated assessment of a model (issue #19).
- Group direct messages (issue #13).

**Dependencies**

- Feature 008 accepted by its own rule, before this feature is ("How acceptance is
  judged").
- Feature 008: the session and its record, the written model and its file, the rule for
  announcing and objecting, the rule that what a message leads to is recorded once, and the
  fixed session and its command.
- Feature 007: Slack messaging, and its limits on the time and size of one reply.
- An app on GitHub, created and installed by the owner by hand, and its key stored as a
  GitHub secret of this repository.
- GitHub's interface for repositories, branches, file contents and pull requests.
- A repository of the organisation kept for testing, with the app installed. A private one,
  so that made-up weaknesses are not published, and one deliberate trial against a public
  repository to prove the warning. The owner makes both, uses them for nothing else, and closes
  the pull requests the trials leave.
- This repository is public, which is why FR-044 forbids tokens, keys, model text, names and
  GitHub's error text in logs, workflow output, issues and pull requests.
