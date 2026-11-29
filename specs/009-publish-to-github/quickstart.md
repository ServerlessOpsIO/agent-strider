# Quickstart: Validating Publishing to GitHub

**Date**: 2026-11-27 | **Spec**: `specs/009-publish-to-github/spec.md`

How to prove the feature works. Scenario A needs only a checkout. B is the one-time set-up.
C onward need the deployed `main` stack and two test repositories, and can only be run by
the owner. Interfaces are in `contracts/`; records in `data-model.md`.

Record the result of each scenario at the end of this file when it is run.

## Prerequisites

- `pipenv install --dev`
- The `gh` command, signed in as someone who can see the test repositories.
- For C onward: AWS access to the deployment account, and `AGENT_RUNTIME_ARN` set.
- Two repositories in `ServerlessOpsIO`, each with at least one commit:
  - `strider-test-private`, private;
  - `strider-test-public`, public.

  Their names are examples. Use any two, and use them for nothing else: test models hold
  made-up weaknesses.
- For E onward: the `serverlessops` Slack workspace.
- Before C: feature 008's fixed session played three times with no repository, and its
  results recorded in `specs/008-threat-model-session/quickstart.md`. Feature 008 must be
  accepted first (`spec.md`, "How acceptance is judged").

## A. Unit tests (no AWS, no Slack, no GitHub)

```bash
pipenv run test-unit
```

Expected: every test passes, including those of features 001 to 008 (SC-014).

## B. Set-up, from the handbook alone (US7; SC-011)

Follow `docs/handbook/11-publishing-to-github.md` and nothing else. Time it. In outline:

1. Create the app in `ServerlessOpsIO` with three permissions and no others: Contents, read
   and write; Pull requests, read and write; Metadata, read. No webhook.
2. Install it on the two test repositories only.
3. Make a key. Store it, base64-encoded, as the GitHub secret `STRIDER_APP_PRIVATE_KEY` of
   this repository. Put the app's client ID in `cfn-parameters.json`.
4. Merge and let the **Main** workflow deploy.

Expected: the stack has a secret for the key; the agent's log shows no key and no token.

## C. The fixed session publishes (US1, US6, US8; SC-001, SC-002, SC-012)

```bash
pipenv run play-session --repository strider-test-private
```

Expected:

- Every check prints `pass`, including the new ones: a pull request exists, it targets the
  default branch, it was opened by the app, it changes one file, and that file is the model
  the agent returned.
- In the transcript: the offer comes after the finish and proposes no repository (the fixed
  session reads none). One participant asks, STRIDEr announces the repository and the path,
  and it publishes on the other's agreement.
- On GitHub: the pull request's description matches `contracts/pull-request.md`. The commit
  is shown as Verified and as the app's. Record the app's login for `research.md`, O1.

Run it again, unchanged.

Expected: the same pull request, one more commit holding the day's changes if any, and no
second pull request (SC-009). Then:

```bash
pipenv run play-session
```

Expected: no new commit and nothing written to GitHub (SC-012).

## D. A public repository (US3; SC-004)

```bash
pipenv run play-session --repository strider-test-public
```

Expected: STRIDEr gives the public warning, saying that anyone will be able to read the
pull request and that the model names the participants, before anything is written. The
pull request appears only after the turn that plainly agrees.

Then by hand, with `scripts/invoke.py` and a finished session: accept the offer for the
public repository and answer the warning with "hmm, what do you think?". Expected: nothing
is written, and STRIDEr says so.

## E. In Slack, by one person (US1, US2)

In a direct message, run a short session to its end.

1. Expected: after the model and the notes arrive, STRIDEr offers a pull request and states
   `docs/threat-models/index.md`.
2. Say yes and name the private test repository. Expected: a reply with the link.
3. Ask STRIDEr to merge it. Expected: it declines, and says merging is for a person.
4. Start a session and, before finishing, ask for a pull request. Expected: it says the
   session must be finished first.
5. Abandon that session and ask again. Expected: it says an abandoned session is not
   published.

## F. Changing and publishing again (US4; SC-006, SC-007, SC-015)

1. After E.2, change a rating in the same conversation and ask to publish again.
   Expected: the same pull request, a second commit, an updated description, and STRIDEr
   says it added to the existing one.
2. Ask again with nothing changed. Expected: nothing written; the link again.
3. Merge the pull request on GitHub. Run a new session on the same system, with one
   threat changed, and publish to the same repository. Expected: a new pull request whose
   list of changes shows only what differs.
4. In the public test repository: publish, then add a decision made by a person not named
   before, and publish again. Expected: the warning again, naming that person. Then change
   something that names nobody new and publish. Expected: no second warning.

## G. Things in the way (US2, US4, US5; SC-005, SC-008)

Try each. Expected each time: nothing is written, the reason is plain and different from
the others, and the model is still in Slack.

| Try | Expected reason |
|---|---|
| A repository the app is not installed on, that is public | The app is not installed on it. |
| A private repository the app is not installed on, and a name that does not exist | STRIDEr cannot see a repository of that name: there is none, or it is private and the app is not installed. The two read the same. |
| `some-other-org/repo` | It is outside the organisation. |
| The path `.github/workflows/model.md`, `../x.md`, `notes.txt` | The path is not allowed. |
| The path `README.md` | A file that is not a threat model is there. |
| A model of a different system already at the default path | It names that system and asks: replace, or another path. |
| A branch `docs/threat-model` pushed by hand with a commit of your own | The branch holds work that is not STRIDEr's. |
| A second conversation publishing to a repository where the first's pull request is open | It says a pull request is already open, gives the link, and asks whether to add to it. |
| The pull request closed by hand without merging, then asked to publish again | It says the earlier one was closed without being merged, gives its link, and asks whether to open a new one. |
| Another path, while STRIDEr's pull request in that repository is open | A pull request for another path is open; it must be merged or closed first. |
| The test repository archived | It may not write there. |

## H. The key (US7; SC-010, SC-011)

1. Make a second key for the app, store it in the GitHub secret, deploy, and publish.
   Expected: it works. Delete the first key on GitHub and publish again. Expected: it works.
2. Empty the GitHub secret and deploy. Expected: sessions run and finish as before, with no
   offer; asked to publish, STRIDEr says publishing is not set up. Put the key back.
3. Search the logs of the agent and the three functions, and the workflow's output, for the
   token's first characters, a line of the key, a participant's name and a line of the
   model. Expected: nothing.

## I. What features 001 to 008 still do (SC-014)

Run feature 008's quickstart scenarios C (the fixed session, with no repository) and E (a
session in a direct message). Expected: unchanged, apart from the offer at the end.

## Results

| Scenario | Date | Result | Notes |
|---|---|---|---|
| A | | | |
| B (time taken) | | | |
| C | | | |
| D | | | |
| E | | | |
| F | | | |
| G | | | |
| H | | | |
| I | | | |
