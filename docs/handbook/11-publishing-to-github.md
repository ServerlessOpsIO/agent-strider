# Publishing to GitHub

When a threat modelling session finishes, STRIDEr offers to open a pull request that adds
the written model to a repository. This page says how to set that up, what people need to
know, and what to do when it does not work.

Publishing is **off until it is set up**. Without the two values described below, STRIDEr
leads and finishes sessions exactly as before, does not offer to publish, and says that
publishing is not set up when asked.

## What STRIDEr does, and what it never does

- It publishes **only the written model**, and beside it a Backstage catalog entry for the
  model (see "The catalog entry"). The facilitator's notes stay in Slack. A pull request
  changes those two files and no other.
- It publishes **only a finished session**: not one in progress, and not an abandoned one.
- It **always opens a pull request**, from its own branch, `docs/threat-model`, into the
  repository's default branch. The file goes to `docs/threat-model/index.md` unless a
  participant gives another path.
- It **writes nothing until a person agrees**. With several participants it says what it
  is about to do and acts on the next message unless it objects.
- It **never writes to a default branch, and never merges, closes or deletes** anything.
  The program has no function that could. A person with rights on the repository reviews
  and merges.
- It makes no check of the rights of the person who asks. Any participant may ask; review
  and merging on GitHub are the control.
- A repository has **one open pull request from STRIDEr at a time**. Publishing again adds
  a commit to it. Another path in the same repository is refused until that pull request
  is merged or closed.

These rules are kept by code, in `src/common/common/github/pulls.py`, `src/common/common/session/publish.py`
and `src/common/common/session/tools.py`,
whatever the model was told. The model supplies a repository's name and, when a
participant gave one, a path. It writes no title, description, commit message or file.

## What people in the workspace need to know

- **The offer comes once**, when a session finishes. After that, ask: "open a pull request
  for this in `<repository>`". You can ask again after changing the model.
- **Name the repository by its name.** STRIDEr publishes only to repositories of the
  organisation on which its app is installed.
- **A public repository gets a warning first.** The pull request is readable by anyone
  from the moment it is opened, and the model names the participants and who decided
  what. STRIDEr writes only when the next message plainly agrees: "yes", "go ahead",
  "publish it". A question or a yes with a condition is not agreement. One participant's
  yes is enough, so a participant who does not want to be named publicly must say so
  before it.
- **A public pull request cannot be taken back.** Closing it does not make unread what was
  already read.
- **The warning is repeated only when the model names someone new.**
- When a model of another system is already at the path, when an earlier pull request was
  closed without being merged, or when another conversation's pull request is open,
  STRIDEr says so and asks before doing anything.

## Setting it up

You need to be an owner of the GitHub organisation, able to set secrets and variables on
this repository, and signed in to the `gh` command.

### The quick way: one command and one click

```bash
pipenv run github-app create
```

GitHub will not create an app without a person agreeing in a browser, so this is run by
hand, once. It does the rest:

1. It opens a page on your own computer that sends `github/manifest.json` to GitHub. The
   manifest holds the app's name, its three permissions and that it has no webhook.
2. On GitHub, check the name and the permissions and choose **Create GitHub App**. The
   name must be one nobody else on GitHub has taken; change it there if GitHub says so.
3. GitHub sends your browser back to the page on your computer, and the command takes the
   app's client ID and its first private key from GitHub.
4. It stores the key, base64-encoded, as the secret `X_GITHUB_APP_PRIVATE_KEY_B64`, and
   the client ID as the variable `X_GITHUB_APP_CLIENT_ID`, with `gh`.

**The key is never written to a file and never printed.** It is in the command's memory
for the seconds between GitHub giving it and `gh` storing it. The app's client secret and
webhook secret, which STRIDEr does not use, are thrown away.

Two things are then left, and the command prints both: **install the app on chosen
repositories only** (step 2 below, which says why), and **run Main** (step 5).

If the key cannot be stored, the command says so and throws it away: delete that key on
the app's page and follow step 4 below. If `X_GITHUB_APP_CLIENT_ID` is already set, the
command stops, because an app seems to exist; `--replace` makes another anyway.

To change what the app asks for, change `github/manifest.json`. That affects only an app
created afterwards: an existing app's permissions are changed on its settings page. A unit
test keeps the manifest's permissions equal to the ones the agent asks for in its token.

### By hand

The same result, step by step. Use this if the command cannot be used, and for the parts
it leaves to you.

### 1. Create the app

In the organisation's settings, under **Developer settings**, **GitHub Apps**, choose
**New GitHub App**.

| Field | Value |
| --- | --- |
| Name | `STRIDEr`, or the nearest name GitHub will allow. It is the name shown on every pull request and commit. |
| Homepage URL | This repository's address |
| Webhook | **Not active.** STRIDEr receives nothing from GitHub. |
| Repository permissions: **Contents** | Read and write |
| Repository permissions: **Pull requests** | Read and write |
| Repository permissions: **Metadata** | Read-only (GitHub selects it) |
| Every other permission | No access |
| Where can this app be installed? | Only on this account |

Give it no other permission. In particular, do not give it **Workflows**: without it
GitHub itself refuses any change under `.github/workflows`.

After creating it, note the **Client ID** shown on the app's page. It is not a secret.

### 2. Install it on chosen repositories only

On the app's page choose **Install App**, pick the organisation, and select **Only select
repositories**. Add the repositories that a threat model belongs in, and no others.

**Contents: read and write is wider than what STRIDEr does with it.** The permission
allows any file on any unprotected branch of every repository the app is installed on.
STRIDEr's code changes one Markdown file on its own branch, but the limit that does not
depend on that code is where you install the app. To add a repository later, or take one
away, open the installation's **Configure** page.

**A pull request from STRIDEr starts that repository's workflows**, as any pull request
does, with that repository's secrets. STRIDEr can change one Markdown file and nothing
under `.github`, so it cannot change what they do. But they will run.

### 3. Give the deployment the client ID

Store the client ID as a variable of this repository, named `X_GITHUB_APP_CLIENT_ID`. It is
a variable and not a secret, because it is not secret:

```bash
gh variable set X_GITHUB_APP_CLIENT_ID --body "<the client ID>"
```

`cfn-parameters.json` passes it to the stack as `GitHubAppClientId`.

### 4. Store the key

On the app's page, under **Private keys**, choose **Generate a private key**. A `.pem`
file is downloaded. Store it as a secret of this repository, base64-encoded on one line,
and then delete the file:

```bash
base64 -i strider.private-key.pem | tr -d '\n' | gh secret set X_GITHUB_APP_PRIVATE_KEY_B64
rm strider.private-key.pem
```

The key is one line of base64 because the deployment cannot carry line breaks: a key file
pasted as it is would reach the stack as its first line only. One line also lets GitHub
hide the whole of it in the deployment's log.

Never paste the key anywhere else: not in an issue, a pull request, a chat or this
repository.

### 5. Deploy

Run **Main**, or merge a change to `main`. The stack then keeps the key in a Secrets
Manager secret, `GitHubAppKeyStore`, which only the agent's role may read, and gives the
agent the client ID and that secret's address. STRIDEr offers to publish at the end of
the next session.

## Where the key is, and replacing it

| Where | What |
| --- | --- |
| GitHub secret `X_GITHUB_APP_PRIVATE_KEY_B64` | The only place it is put by hand |
| Stack parameter `GitHubAppPrivateKey` | Hidden (`NoEcho`); passed by the deployment |
| Secrets Manager secret `GitHubAppKeyStore` | What the agent reads, at most once in five minutes |

The agent never keeps the key or a token anywhere but in memory. With the key it signs a
proof that lasts a few minutes, and exchanges it for a token that lasts an hour and is
narrowed to the one repository being published to.

**To replace the key**: generate a new one on the app's page, store it with the command in
step 4, run **Main**, check that STRIDEr can publish, and then delete the old key on the
app's page. An app can have several keys at once, so nothing stops working in between.

**If the key may have been exposed**: delete it on the app's page at once, which stops it
working. Then replace it as above. Look at what the app has done recently: its pull
requests and commits are listed under the app's name in each repository, and the
organisation's audit log shows its activity.

**To turn publishing off**: delete the secret or the variable, and run
**Main**. The stack removes the secret and the agent's permission to read it.

## The catalog entry

A model published at the default path, `docs/threat-model/index.md`, comes with a second
file in the same pull request: `docs/threat-model/catalog-info.yaml`. Once the pull request
is merged, Backstage reads it and the model appears in the catalog, tied to the component it
is about.

```yaml
apiVersion: backstage.io/v1alpha1
kind: Resource
metadata:
  name: "billing-threat-model"
  title: "Threat model: Billing service"
  description: "STRIDE threat model of Billing service, from a session on 2026-11-20"
  annotations:
    github.com/project-slug: "ServerlessOpsIO/billing"
    backstage.io/source-location: "url:https://github.com/ServerlessOpsIO/billing/tree/main/docs/threat-model/"
    backstage.io/techdocs-ref: "dir:."
    serverlessops.io/threat-model-published: "2026-11-29"
  tags:
    - threat-model
    - stride
  links:
    - url: "https://github.com/ServerlessOpsIO/billing/blob/main/docs/threat-model/index.md"
      title: "Threat model"
      icon: docs
spec:
  type: doc-threat-model
  owner: "group:payments-team"
  system: "payments"
  dependsOn:
    - "component:default/billing"
```

- **It holds no names.** No participant, nobody who decided anything, and no count of
  threats. Those are in the model. The description gives the day the session started, and
  the last annotation the day the model was last published.
- **Its owner, system and component are the repository's own.** STRIDEr reads the
  `catalog-info.yaml` at the repository's root, takes the name, namespace, owner and system
  of the `Component` in it, and checks each against what Backstage allows. Nothing else in
  that file is used, and none of it is shown to the model that drives STRIDEr or logged.
  With several components, the one named as the repository is used.
- **It needs no agreement of its own, and cannot be declined.** It travels with the model.
  A reviewer who does not want it removes the file from the pull request.
- **The file is STRIDEr's to write.** It is laid out afresh at every publication, so an edit
  made to it by hand is replaced; the pull request shows what would go. Put anything else
  you want beside a model in the catalog on the repository's component. STRIDEr never
  changes the root `catalog-info.yaml`, and never replaces a catalog file it did not write.
- **Publishing again keeps it current**, in the same pull request as the model. If the
  default branch already holds the model and has no entry, publishing again opens a pull
  request for the entry alone.

### When no entry is written

The model is always published. STRIDEr says why there is no entry, and the pull request's
description says only that none is included.

| STRIDEr says | The log's `publicationCatalogEntry` | What to do |
| --- | --- | --- |
| One is added only at the default path | `not_default_path` | Publish without giving a path, if you want an entry |
| The repository has no `catalog-info.yaml` at its root | `no_catalog_file` | Add one, with a `Component` |
| The repository's `catalog-info.yaml` could not be understood | `not_understood` | It is not valid, is over 100,000 characters, or is not a catalog file |
| It describes no component, or several and none with the repository's name | `no_component` | Add a `Component`, or name one as the repository is named |
| The component has no owner, or a name Backstage would not accept | `not_allowed` | Give it an owner. A component's name must also leave room for `-threat-model` within 63 characters |
| A file STRIDEr did not write is already there | `not_mine` | Move or remove the file at `docs/threat-model/catalog-info.yaml` |
| It could not be made this time | `fault` | Publish again |

When an entry was published earlier and none can be made now, the earlier one is left
exactly as it is, and STRIDEr says it was not brought up to date.

### What Backstage must be told

Backstage reads catalog files only where it has been told to look. This is configured in
the `backstage-app` repository, not here. For each organisation whose repositories models
are published to, add a discovery provider beside the one for specs:

```yaml
serverlessOpsIOThreatModels:
  organization: 'ServerlessOpsIO'
  catalogPath: '/docs/threat-model/catalog-info.yaml'
  filters:
    branch: 'main'
  schedule:
    frequency: { minutes: 30 }
    timeout: { minutes: 3 }
```

Until that is deployed, entries are written and not found. Nothing breaks.

**When a merged entry does not appear**, check in this order:

1. Wait 30 minutes: that is how often Backstage looks.
2. The provider exists in the deployed Backstage configuration, for this organisation.
3. The repository's default branch is the one the provider's `filters.branch` names. An
   entry in a repository whose default branch has another name is never found.
4. Backstage's catalog shows no processing error for the file. Search the catalog's
   unprocessed entities for the repository's name.
5. No other entity is already named `<component>-threat-model`. Two repositories whose
   components have the same name give entries of the same name, and Backstage keeps one.

**The entry's own Docs tab is empty.** Documentation here is built by workflows in each
repository, and none publishes a site for a threat model's entity. The model is still
readable in Backstage as a page of its component's documentation, in any repository that
runs the **Techdocs - Docs** workflow, and through the entry's link to GitHub.

## When a publication fails

STRIDEr says why in plain words, stops, and does not try again by itself. The model is
still in the conversation as a file, and asking again is always safe: STRIDEr asks GitHub
what is already there before writing, so a repeat leaves one branch and one pull request.

| STRIDEr says | The log's `publication` | What to do |
| --- | --- | --- |
| Publishing is not set up | (none) | Follow "Setting it up" |
| Only a finished session is published | `not_finished` | Finish the session first. An abandoned one is not published. |
| Not a repository of the organisation | `bad_repository` | Give the repository's name alone, as GitHub spells it |
| The path is not allowed, is a folder, or holds a file that is not a threat model | `bad_path` | Give another path: a `.md` file, not under `.github` |
| The app is not installed on that repository | `not_installed` | Install it there (step 2) |
| It cannot see a repository of that name | `not_visible` | Check the name. If the repository is private, install the app on it. GitHub does not let these two be told apart. |
| The repository has been renamed or moved | `moved` | Give its name as it is now |
| The app's access has been suspended | `suspended` | Look at the installation in the organisation's settings |
| It may not write to that repository | `cannot_write` | The repository is archived or empty, a rule forbids the branch, or a branch named `docs` is in the way |
| A pull request for another path is open | `other_path_open` | Merge or close that pull request first |
| The branch holds work that is not STRIDEr's | `branch_not_mine` | Someone has put commits on `docs/threat-model`. Merge, move or delete that branch by hand. |
| It could not reach GitHub as itself | `no_identity` | The key is missing, wrong or withdrawn. Replace it. |
| GitHub did not answer, or is limiting requests | `unavailable` | Ask again later |

The agent's log record for the request holds `publication`, `publicationRepository` and,
when there is one, `publicationPullRequest`. See [Observability](06-observability.md).
It never holds a path, a title, any text of the model, a name, a token or GitHub's own
error text.

`pending` and `dropped` in the log are not failures: `pending` means STRIDEr announced or
warned and is waiting for the next message, and `dropped` means that message did not
agree.

## How it is proved

By unit tests, against a stand-in for GitHub that refuses a write to a default branch and
has no answer for merging, closing or deleting (`tests/unit/support/fake_github.py`). No
test contacts GitHub, and there is no test repository. What can only be seen on GitHub,
such as the app's name on a pull request and the **Verified** mark on its commit, is
looked at on the first real publication:
`specs/009-publish-to-github/quickstart.md`, scenario C.

## Limits

| Limit | Value | Where |
| --- | --- | --- |
| One call to GitHub | 10 seconds | `src/common/common/github/app.py` |
| One publication, from its first check to its last write | 45 seconds | `src/common/common/github/app.py` |
| Between two writes | 1 second, never in parallel | `src/common/common/github/app.py` |
| A path | 200 characters, ending `.md`, not under `.github` or `.git` | `src/common/common/github/pulls.py` |
| Files changed by one publication | The model, and its catalog entry | `src/common/common/github/pulls.py` |
| A repository's `catalog-info.yaml` that is read | 100,000 characters, 50 entities | `src/common/common/backstage/catalog.py` |
| A component's name, to get an entry | 50 characters | `src/common/common/backstage/catalog.py` |
| Open pull requests from STRIDEr in one repository | 1 | The branch has one name |
| The system's name in a title and a commit message | 60 characters | `src/common/common/session/publish.py` |
