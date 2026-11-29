# Research: STRIDEr Publishes Its Work to GitHub

**Date**: 2026-11-27 | **Spec**: `specs/009-publish-to-github/spec.md`

Each fact below is marked with how it is known:

- **Documented**: read on the named vendor page on 2026-11-27.
- **Source**: read in this repository, or in the packages it pins.
- **Inferred**: follows from the documentation, and is not stated outright.
- **Believed**: from common practice or community reports. Not in the documentation.

Nothing here has been tried against GitHub or AWS. "Open items" at the end lists what must
be tried and what happens if it turns out wrong.

## Facts checked: acting as an app

| # | Fact | Status | Source (docs.github.com unless noted) |
|---|------|--------|---------------------------------------|
| G1 | An app proves who it is with a token it signs itself (a JWT, algorithm RS256): `iss` is the app's client ID ("Use of the client ID is recommended"), `iat` 60 seconds in the past, `exp` at most 10 minutes ahead. | Documented | apps, generating a JSON web token |
| G2 | `GET /repos/{owner}/{repo}/installation`, sent with that token, says whether the app is installed on a repository and gives the installation's ID and `suspended_at`. It answers 404 when the app is not installed **and** when the repository does not exist, and 301 when it has moved. | Documented | rest/apps |
| G3 | GitHub answers 404 for a private repository the caller may not see "to avoid confirming the existence of private repositories". So "no such repository" and "private, and the app is not installed" cannot be told apart. | Documented | rest, troubleshooting |
| G4 | A public repository's existence can be seen by anyone: `GET /repos/{owner}/{repo}` with no credential answers 200. | Documented (feature 008's research, G2) | rest/repos |
| G5 | `POST /app/installations/{id}/access_tokens` gives a token that lasts one hour. It can be narrowed to named repositories (`repositories`) and to fewer permissions (`permissions`). | Documented | rest/apps |
| G6 | The token's format is changing to a longer one. Its length must not be assumed. | Documented | rest/apps |
| G7 | "API requests made by an app installation are attributed to the app." A commit made through the contents interface with no author given is authored and committed by the app. | Documented | apps, authenticating as an installation; rest/repos/contents |
| G8 | Such a commit is shown as Verified only when no author, committer or signature is supplied. | Documented | authentication, about commit signature verification |
| G9 | The app's user is named `<slug>[bot]`, where the slug comes from `GET /app`. | Believed | Universal in practice; not stated |
| G10 | An app's token allows at least 5,000 requests an hour. No more than 80 content-creating requests a minute. For requests that change something: "wait at least one second between each request", one at a time. | Documented | rest, rate limits; best practices |
| G11 | Over a limit: 403 or 429, with `x-ratelimit-remaining: 0` or `retry-after`. A 403 can also mean "not allowed", so the headers must be read to tell them apart. | Documented | rest, rate limits |
| G12 | An app can have up to 25 keys at once, "to rotate keys without downtime". A key is made and deleted in the app's settings. The file is PEM, in PKCS#1 form. | Documented | apps, managing private keys |

## Facts checked: permissions and effects

| # | Fact | Status | Source |
|---|------|--------|--------|
| P1 | Reading a repository's details needs Metadata: read. Reading a branch, a file or a comparison needs Contents: read. Making a branch or a file needs Contents: write. Listing, opening and changing pull requests needs Pull requests: read and write. | Documented | rest, permissions required for GitHub Apps |
| P2 | Writing under `.github/workflows` needs a further permission, Workflows, which the app will not have. | Documented | as P1 |
| P3 | A pull request opened by an app **does** start the repository's `pull_request` workflows, unlike one opened with a workflow's own token. | Documented | actions, trigger a workflow |
| P4 | Those workflows have the repository's secrets, because the branch is in the same repository and not a fork. | Inferred | Stated only for forks |
| P5 | No setting of an organisation or repository stops an app opening pull requests, other than not installing it. | Inferred | The one such setting is tied to workflows' own token |
| P6 | A repository's rules can restrict who may create branches matching a pattern, and an app can be on the list of those allowed. | Documented | repositories, available rules for rulesets |

## Facts checked: the calls

| # | Fact | Status | Source |
|---|------|--------|--------|
| C1 | `GET /repos/{owner}/{repo}` gives `private`, `visibility`, `default_branch`, `archived`, `disabled`, `delete_branch_on_merge`. | Documented | rest/repos |
| C2 | `GET /repos/{o}/{r}/git/ref/heads/{branch}` gives the branch's commit. 404 when there is no such branch; 409 when the repository is empty. A branch cannot be made in an empty repository. | Documented | rest/git/refs; using the REST API with the Git database |
| C3 | `POST /repos/{o}/{r}/git/refs` with `refs/heads/<name>` and a commit makes a branch: 201. A name with a slash is fine. | Documented | rest/git/refs |
| C4 | When the branch exists it answers 422, "Reference already exists". | Believed | Only "422 Validation failed" is documented |
| C5 | `PATCH /repos/{o}/{r}/git/refs/heads/{branch}` with `force: true` moves a branch to another commit. | Documented | rest/git/refs |
| C6 | `GET /repos/{o}/{r}/contents/{path}?ref=` gives a file's content (base64) and its `sha`; a list when the path is a folder; 404 when nothing is there. | Documented | rest/repos/contents |
| C7 | `PUT /repos/{o}/{r}/contents/{path}` with `message`, `content`, `branch`, and `sha` when replacing, makes one commit: 201 for a new file, 200 for a replaced one, 409 when `sha` is out of date. It must not be called in parallel. | Documented | as C6 |
| C8 | `GET /repos/{o}/{r}/pulls?head={org}:{branch}&state=all` lists pull requests from a branch, with `number`, `html_url`, `state`, `merged_at`, `user.login`, `head.ref`. A merged one has `state` `closed` and a `merged_at`. | Documented | rest/pulls |
| C9 | `POST /repos/{o}/{r}/pulls` with `title`, `head`, `base`, `body` opens one: 201. `PATCH …/pulls/{n}` changes its title and body. | Documented | as C8 |
| C10 | Opening a second pull request for the same branch answers 422, "A pull request already exists". | Believed | Not documented |
| C11 | `GET /repos/{o}/{r}/compare/{base}...{head}` lists the commits on `head` that are not on `base`, oldest first, each with `author.login` and `commit.verification.verified`; at most 250 without paging. | Documented | rest/commits |
| C12 | There is no field that says who created a branch. | Documented | rest/branches (schema) |
| C13 | Whether a merged pull request's branch is deleted is a setting of each repository. | Documented | repositories, managing the automatic deletion of branches |

## Facts checked: this repository and AWS

| # | Fact | Status | Source |
|---|------|--------|--------|
| R1 | The agent's image already has `PyJWT` 2.15.1 and `cryptography` 50.0.2, brought in by the packages it pins. Together they sign what G1 needs. | Source | `Pipfile.lock`, `default` |
| R2 | Python's standard library cannot sign with an RSA key. | Believed | No such function exists in it |
| R3 | A GitHub secret's name may not begin with `GITHUB_`. | Documented | actions, using secrets |
| R4 | One CloudFormation parameter holds at most 4,096 bytes. A 2,048-bit key in PEM is about 1,700; in base64 about 2,300. | Documented | CloudFormation user guide, limits |
| R5 | Nothing documents whether a parameter's value may hold line breaks when passed on a command line. | Not documented | aws CLI and SAM references |
| R6 | The two Slack secrets travel from GitHub secrets, through `cfn-parameters.json`, into `NoEcho` parameters and then Secrets Manager. | Source | `template.yaml`, `cfn-parameters.json` |
| R9 | The deployment is done by `ServerlessOpsIO/gha-deploy-aws-sam@v1`. It turns `cfn-parameters.json` into one line of `Name="value"` pairs, writes that line to the step's output with `echo "parameters=…" >> $GITHUB_OUTPUT`, and passes it to `sam deploy --parameter-overrides`. A value that is `null`, as an unset secret is, becomes `Name=` with nothing after it. | Source | The action's `action.yaml`, read on 2026-11-27 |
| R10 | A step's output written that way holds one line. A value with line breaks is cut at the first, and the lines after it are read as further outputs or rejected. | Documented | GitHub Actions, workflow commands, multiline strings |
| R7 | The agent's role today may write logs, call its model and use its memory. It may read no secret. | Source | `template.yaml`, `AgentExecutionRole` |
| R8 | AWS KMS can hold an imported RSA key and sign with it, after the key is converted and wrapped by hand. | Documented | KMS developer guide, importing key material |

## Decisions

### Decision 1: the app's key, and how it is used

- **Decision**: The agent signs with `PyJWT` and `cryptography` (R1), which are declared in
  `Pipfile` at the versions already locked, so nothing new enters the image. `iss` is the
  app's client ID (G1). For each repository it asks for a token narrowed to that one
  repository and to Contents, Pull requests and Metadata (G5), and keeps it in memory until
  five minutes before it expires. The token's length is not assumed (G6).
- **Alternatives considered**: signing in AWS KMS (R8), which keeps the key out of the
  agent altogether. Rejected: the key would have to be converted, wrapped and imported into
  AWS by hand, against the owner's rule that secrets are kept by hand only in GitHub.

### Decision 2: how the key reaches the agent

- **Decision**: As the Slack secrets do (R6). A GitHub secret, `X_GITHUB_APP_PRIVATE_KEY_B64`,
  holds the key **base64-encoded on one line**; `cfn-parameters.json` passes it to a
  `NoEcho` parameter; the stack keeps it in a Secrets Manager secret that only the agent's
  role may read (R7). The app's client ID is not secret and is a repository variable,
  `X_GITHUB_APP_CLIENT_ID`, which `cfn-parameters.json` passes on (the owner's choice,
  2026-11-29; an unset variable is believed to give an empty parameter, as an unset secret
  does). The agent reads the secret when it first needs it and keeps it for
  five minutes, so a replaced key is picked up by the deployment that brings it.
- **Why base64**: a key file has line breaks, and this project's deployment cannot carry
  them. The deploy action writes all the parameters to a step's output as one line (R9),
  and a step's output written that way is cut at the first line break (R10). A key in PEM
  form would reach the stack as its first line only, or fail the step. Base64 is one line
  with no spaces or quotes, so it passes whole. The agent accepts either form, so if the
  action is ever changed to carry line breaks, a PEM key will work with no change here.
- **Why that name**: GitHub does not allow a secret's name to begin with `GITHUB_` (R3).
- **When no key is given**, the parameter is empty, no secret is made, and publishing is
  off: STRIDEr does not offer it (FR-039).

### Decision 3: finding out about a repository

- **Decision**: In this order, all read-only: is the app installed (G2); a token (G5); the
  repository's details (C1). When G2 answers 404, one more question is asked with no
  credential (G4), to see whether a public repository of that name exists.
- **What can and cannot be told apart** (G3):

  | What GitHub shows | What STRIDEr says |
  |---|---|
  | Installed | Carries on. |
  | Not installed; a public repository of that name exists | The app is not installed on that repository. |
  | Not installed; nothing visible | It cannot see a repository of that name: either there is none, or it is private and the app is not installed on it. |
  | The installation is suspended | The app's access has been suspended. |
  | Moved (301) | The repository has been renamed or moved. |

- **The spec was changed to match.** FR-041 asked for "not installed" and "no such
  repository" to be told apart. For a private repository GitHub makes that impossible on
  purpose. FR-041, user story 5 and SC-008 now say what is above.

### Decision 4: which branch, and whether it is STRIDEr's

- **Decision**: The branch is always `docs/threat-model`, the owner's choice on 2026-11-29
  (FR-008). It replaced a name worked out from the path, and with it the question of two
  paths giving one name. A repository therefore has one open pull request from STRIDEr at a
  time; a different path while one is open is refused (FR-052). Git cannot hold this branch
  beside a branch named `docs`, or one named `docs/threat-model/...`; creating it then
  fails, and that is reported as `cannot_write`.
- **A branch is STRIDEr's** when either holds:
  1. a pull request from it, open or not, was opened by the app; or
  2. every commit on it that the default branch lacks was made by the app and is shown as
     Verified (C11, G8). A branch level with the default branch counts.

  Otherwise it is someone else's, and STRIDEr stops (FR-008). An author's name alone is not
  trusted: anyone who can push can write any name, but cannot make GitHub mark a commit as
  the app's.
- **There is no "who created this branch"** to ask (C12).

### Decision 5: the steps of publishing, and why a repeat is safe

- **Decision**: GitHub is asked what is there before anything is written, and each write is
  one that cannot be done twice.

  1. Look for pull requests from the branch, `docs/threat-model` (C8).
  2. **An open one for another path**: stop, `other_path_open` (FR-052).
  3. **An open one for this path, opened by the app**: if this session's record does not
     hold it, ask first (FR-049). Then read the file on the branch (C6). If the new model
     is the same as what is there, write nothing (FR-025). Otherwise replace the file (C7)
     and bring the description up to date (C9).
  4. **None open**: if the file on the default branch is already this model, write nothing
     (FR-025). If the latest pull request from the branch was closed without merging, ask
     first (FR-053). Then read the branch (C2).
     - No branch: make it from the default branch's latest commit (C3).
     - A branch that is STRIDEr's by Decision 4, rule 2: move it to the default branch's
       latest commit (C5). See below.
     - A branch that is not STRIDEr's: stop.
     Then put the file on it (C7) and open the pull request (C9).
  5. Remember the publication with the session.

  One publication has 45 seconds in all and each call 10 (SC-013). When they are spent it
  ends as `unavailable`, and asking again carries on from what is there.

- **Why a repeat is safe** (FR-027): the same request finds the branch and the pull request
  the first attempt made, and takes path 3. "Already exists" from C3 or C9 (C4, C10) is
  treated as success and the existing thing is used. The file's `sha` on C7 stops two
  writes crossing. Feature 008 already puts the session's record back before a repeated
  message is handled; GitHub, not the record, is what says what exists.
- **"The same model"** is judged with the model's Date line left out, because that line
  changes every day and nothing else would have.
- **One second between writes** (G10). A first publication makes three, so it takes a few
  seconds, well inside the time one reply is allowed.

### Decision 6: a new pull request after a merged or closed one

- **Changed on 2026-11-29**: after a pull request closed without merging, STRIDEr asks
  before opening another (FR-053). After a merged one it opens the new one as below.

- **Decision**: STRIDEr moves its own branch to the default branch's latest commit before
  committing (C5), and only when the branch holds nothing but STRIDEr's own commits
  (Decision 4, rule 2). If a person's commit is on it, STRIDEr stops and says the branch
  holds work that is not its own.
- **Rationale**: after a merge that squashes, the old commits are still on the branch, and
  a pull request from it would show the whole file as new or would conflict. Starting from
  the default branch as it is now makes the pull request show exactly what changed.
- **This rewrites a branch**, which FR-007 and FR-028 guard. It is STRIDEr's own branch,
  holding only its own already-merged or abandoned commits, so no person's work is undone.
  **FR-026 was reworded to say so.** Many repositories delete a merged branch themselves
  (C13), and then there is nothing to move.

### Decision 7: agreement is kept by code

- **Decision**: Two tools, on the pattern of feature 008's `request_change` and
  `resolve_change`.
  - `request_publication` checks everything that can be checked without writing, and works
    out what must be said first: the group announcement, the public warning, another
    session's open pull request, a model of another system at the path.
  - `resolve_publication` publishes, and is refused on the message that made the request,
    so it can only follow a later message.
  - When nothing needs saying, which is one participant and a private repository with
    nothing in the way, `request_publication` publishes at once: the person has just said
    yes to the offer.
- **Kept by code**: no write before a request; a later message before a group's, a public
  repository's, or a conflict's publication; only a finished session; the path rules; the
  rules about what may be replaced; when the public warning is owed (FR-050).
- **Left to the model's reading**: whether the later message plainly agrees. Anything else
  must be resolved as "no", which writes nothing.

### Decision 8: what the program writes, and what the model does not

- **Decision**: The pull request's title, its description and the commit's message are laid
  out by the program from the session's record (`contracts/pull-request.md`), as the written
  model is. The model that drives STRIDEr writes none of them and never sees the file's
  content from a private repository: of a file already at the path, it is told only whether
  it is a threat model and of which system.
- **A threat model is recognised** by its first line, `# Threat model: <system>`, which
  feature 008's renderer always writes.
- **Reading that one file in a private repository is not issue #18.** The program reads it
  to decide whether it may be replaced. The model cannot ask for any other file.

### Decision 9: the offer

- **Decision**: When a finish is confirmed and publishing is set up, the tool's answer tells
  the model to make the offer, with the path, and with the repository to propose when
  exactly one was read in the session (FR-010). When publishing is not set up, the answer
  says nothing about it, and the publishing tools are not offered (FR-039).

### Decision 10: reading stays as it is

- **Decision**: Feature 008's reading of public repositories is not changed to use the
  app's token. The spec left this to planning.
- **Rationale**: it would lift the limit of 60 requests an hour, which is real. But it
  changes a working feature for a benefit this one does not need, and reading as the app
  is the first step of issue #18, where it belongs.

### Decision 11: proving it

- **Decision**: Unit tests use a stand-in for GitHub that answers the calls above and
  records them, as feature 008's does for reading. It refuses a write to a default branch
  and has no answer for merging, closing or deleting, and a test fails if the agent asks.
- **Changed on 2026-11-29**: the owner decided that nothing is tested against a remote
  repository. The fixed session's command was to gain `--repository` and check the pull
  request with `gh`; that was built and then removed. The open items below are therefore
  first seen on the first real publication.

### Decision 12: creating the app from a manifest

- **Decision** (the owner's, 2026-11-29): `pipenv run github-app create` creates the app by
  GitHub's manifest flow, as the Slack app is made from its manifest. The manifest is
  `github/manifest.json`. The command serves a page on `127.0.0.1` that posts the manifest
  to `https://github.com/organizations/{org}/settings/apps/new?state=…`; the owner chooses
  **Create GitHub App**; GitHub sends the browser back with a `code`; the command exchanges
  it with `POST /app-manifests/{code}/conversions`, which needs no credential, and stores
  the client ID and the key with `gh`. Installing the app stays a step by hand.
- **Documented** (docs.github.com, "Registering a GitHub App from a manifest", and the REST
  reference, read 2026-11-29): the two addresses; the form field `manifest`; `state`,
  echoed back; the manifest's fields; the one hour allowed; the exchange call and that its
  answer holds `client_id`, `client_secret`, `webhook_secret` and `pem`.
- **Why not a workflow**, as for Slack: there is no call that creates an app without a
  person in a browser, so it cannot run unattended.
- **The key** is never written to a file or printed. `client_secret` and `webhook_secret`
  are not kept.

## Things the owner should know

- **A pull request from STRIDEr starts the target repository's workflows** (P3), and they
  have its secrets (P4). STRIDEr changes one Markdown file and may not write under
  `.github` (FR-020), so it cannot change what those workflows do. But a repository whose
  workflows act on any pull request will act on STRIDEr's.
- **The app's permission is wider than its use.** "Contents: write" lets the app change any
  file on any branch that is not protected, in every repository it is installed on. This
  feature uses it for one file on its own branch. The limit is this code, and the choice of
  where to install the app.
- **A repository's own rules can stop STRIDEr making its branch** (P6). STRIDEr then says it
  may not write there.

## Open items

| # | What is not known | How it is found out | If it is wrong |
|---|-------------------|---------------------|----------------|
| O1 | That the app's user is `<slug>[bot]` (G9). | The first real pull request: read its `user.login`. | Take the login from that pull request's own data, or from `GET /app`. One constant changes. |
| O2 | The words of GitHub's refusals (C4, C10). | Not tried. Seen only if a write's answer is ever lost in real use. | They are a fallback only. The check before each write is what prevents a duplicate. |
| O3 | That a base64 key passes through the deployment whole (R4, R5). | The first deployment: STRIDEr makes the offer, and a publication works. | The stack fails to deploy, or STRIDEr says it cannot reach GitHub as itself. Nothing is published wrongly. |
| O4 | That a missing GitHub secret gives an empty parameter and not a failed deployment. **Settled by reading the deploy action (R9): an unset secret becomes an empty parameter**, so the stack deploys with publishing off. | Seen on the first deployment made before the secret exists. | Set the secret before merging. |
| O5 | That the narrowed token's permission names are accepted (G5). | The first publication. | Ask for the token without narrowing permissions. It is still narrowed to one repository. |
| O6 | That commits made this way are shown as Verified (G8), which Decision 4 relies on. | The first real pull request. | Judge a branch by rule 1 of Decision 4 only, and treat a branch with no pull request as not STRIDEr's. |
| O7 | Whether the configured model makes the offer and calls the two tools in order. | The first real session that ends with publishing set up. | The rules are kept by code either way. The model's part is the wording and the reading of a yes. |
| O8 | That GitHub accepts a repository's name in any case when a token is narrowed to it (G5). The name is sent as the participant gave it, before GitHub's own spelling is known. Found while implementing, 2026-11-29. | The first publication asked for with a name in another case, such as `bill-gn` for `Bill-GN`. | STRIDEr says it may not write to that repository. Ask with the name as GitHub spells it. If this happens, the fix is to ask for the token by the repository's ID. |
| O9 | That the manifest flow accepts a `redirect_url` on `127.0.0.1`, and that `hook_attributes` with `active: false` leaves the app with no webhook (Decision 12). Neither is stated in the documentation. | The first run of `pipenv run github-app create`. | Create the app by hand, as the handbook also describes. Nothing is half-made: the command stores nothing until GitHub has handed the app over. |
