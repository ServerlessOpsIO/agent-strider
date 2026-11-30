"""Publishing a document to a repository as a pull request, as a GitHub App.

- One file is put on the app's own branch and a pull request is opened into the
  default branch. Nothing is written to a default branch, and there is no
  function here that merges, closes or removes anything.
- GitHub is asked what is there before anything is written, so that asking
  twice leaves one branch and one pull request.
- `survey` only reads. `carry_out` writes, and is for the caller to use only
  after a person has agreed.

The steps take a branch, a document, a path, a title, a description and commit
messages, and know nothing of what the document is.

Nothing here logs. A failure is a key (app.Failed), never GitHub's words.
"""

import base64
import re
import urllib.parse
from dataclasses import dataclass, field

from common.github.app import NAME, Failed

MAX_PATH_CHARS = 200
MAX_COMMITS_LOOKED_AT = 250

OPENED, ADDED, UNCHANGED = "opened", "added", "unchanged"


# --- the rules that touch nothing ---------------------------------------------


def repository_name(text, org):
    """Return the repository's name from what a person gave: a name, or an address in the organisation."""
    text = (text or "").strip()
    text = re.sub(r"^(https?://)?(www\.)?github\.com/", "", text, flags=re.IGNORECASE).strip("/")
    owner, slash, name = text.rpartition("/")
    if slash and owner.lower() != org.lower():
        raise Failed("bad_repository")
    if name.lower().endswith(".git"):
        name = name[:-4]
    if not NAME.match(name) or name in (".", ".."):
        raise Failed("bad_repository")
    return name


def check_path(text, default):
    """Return the path a file will have, or raise Failed("bad_path"). An empty one is the default."""
    path = (text or "").strip()
    if not path:
        return default
    if path.startswith("/"):
        path = path[1:]
    parts = path.split("/")
    if (len(path) > MAX_PATH_CHARS
            or any(part in ("", ".", "..") for part in parts)
            or re.search(r"[\\\x00-\x1f\x7f]", path)
            or any(part != part.strip() for part in parts)
            or not path.lower().endswith(".md") or parts[-1].lower() == ".md"
            or parts[0].lower() in (".github", ".git")):
        raise Failed("bad_path")
    return path


# --- what is there ------------------------------------------------------------


@dataclass
class Survey:
    """What GitHub says is there, read just before deciding or writing. Nothing of a file's content."""

    name: str                      # the repository's name, in GitHub's spelling
    public: bool
    base: str                      # the default branch
    base_sha: str
    at_path: str                   # "nothing", "same" or "other"
    other: str = ""                # for "other": what the file says it is of
    base_file_sha: str = ""        # the file at the path on the default branch, when there is one
    already_there: bool = False    # the default branch already holds this document
    open_pull: dict = field(default_factory=dict)    # {"number", "url"} when STRIDEr's is open
    closed_pull: dict = field(default_factory=dict)  # the same, when the latest was closed unmerged
    branch_exists: bool = False
    branch_file_sha: str = ""      # the file on STRIDEr's branch, when a pull request is open
    unchanged: bool = False        # the open pull request already holds this document
    kept: str = ""                 # what `keep` took from the document already held, when it is the same
    # The companion file, when one was asked about. Where it would be written is the
    # app's branch when a pull request is open, and otherwise the default branch,
    # which a new branch starts from.
    companion: str = ""            # "nothing", "mine", "other" or "fault"; "" when none was asked about
    companion_text: str = ""       # its text, only when it is the app's own
    companion_sha: str = ""
    companion_written: str = ""    # set by carry_out: "written", "unchanged", "fault" or ""


@dataclass
class Companion:
    """A second file published beside a document. It never decides whether the document is published."""

    path: str
    mine: object    # mine(text) says whether a file already there is the app's own to replace
    same: object    # same(a, b) says whether two versions are the same for the purpose of publishing


def _quote(path):
    return urllib.parse.quote(path, safe="/")


def _file(repo, path, ref):
    """Return (kind, text, sha) for what is at a path: "nothing", "folder" or "file"."""
    status, found = repo.get(f"/contents/{_quote(path)}?ref={urllib.parse.quote(ref, safe='')}",
                             accept=(200, 404))
    if status == 404:
        return "nothing", "", ""
    if isinstance(found, list) or not isinstance(found, dict) or found.get("type") != "file":
        return "folder", "", ""
    try:
        text = base64.b64decode(found.get("content") or "").decode("utf-8", errors="replace")
    except ValueError:
        text = ""
    return "file", text, str(found.get("sha") or "")


def _pull(found):
    return {"number": found["number"], "url": found["html_url"]}


def _is_strider(repo, base, branch):
    """Say whether the app's branch holds nothing but STRIDEr's own commits (Decision 4, rule 2)."""
    _, compared = repo.get(
        f"/compare/{urllib.parse.quote(base, safe='')}...{urllib.parse.quote(branch, safe='')}")
    commits = compared.get("commits") or []
    if compared.get("total_commits", len(commits)) > len(commits) or len(commits) > MAX_COMMITS_LOOKED_AT:
        return False
    return all(
        ((commit.get("author") or {}).get("login") == repo.bot
         and ((commit.get("commit") or {}).get("verification") or {}).get("verified") is True)
        for commit in commits
    )


def _look_at_companion(repo, found, companion, ref):
    """Note what is at the companion's place. A failure is noted, never raised."""
    try:
        kind, text, sha = _file(repo, companion.path, ref)
    except Failed:
        found.companion = "fault"
        return
    if kind == "nothing":
        found.companion = "nothing"
    elif kind == "file" and companion.mine(text):
        found.companion, found.companion_text, found.companion_sha = "mine", text, sha
    else:
        found.companion = "other"  # Its text is not kept: it is not the app's.


def survey(repo, branch, path, document, recognise, same, companion=None, keep=None):
    """Read what is there, without writing. Raises Failed when publishing cannot go on.

    recognise(text) says what a file is: None when it is not this kind of
    document, else ("same" or "other", what it is of). same(a, b) says whether
    two documents are the same for the purpose of publishing. keep(text), when
    given, takes something from a document already held that is the same.

    companion, when given, is a second file to publish beside the document.
    Nothing about it can make this raise.
    """
    repo.connect()
    _, about = repo.get("")
    if str((about.get("owner") or {}).get("login", "")).lower() != repo.app.org.lower():
        raise Failed("bad_repository")
    if about.get("archived") or about.get("disabled"):
        raise Failed("cannot_write")
    repo.name = str(about.get("name") or repo.name)
    base = str(about.get("default_branch") or "")
    if not base or base == branch:
        # STRIDEr's branch is never the default branch: nothing is written there.
        raise Failed("branch_not_mine" if base else "cannot_write")
    status, ref = repo.get(f"/git/ref/heads/{_quote(base)}", accept=(200, 404, 409))
    if status != 200:
        raise Failed("cannot_write")  # an empty repository has no branch to start from
    found = Survey(
        name=repo.name,
        public=about.get("private") is not True or about.get("visibility") == "public",
        base=base, base_sha=ref["object"]["sha"], at_path="nothing",
    )

    kind, text, sha = _file(repo, path, base)
    if kind == "folder":
        raise Failed("bad_path", detail="folder")
    if kind == "file":
        what = recognise(text)
        if what is None:
            raise Failed("bad_path", detail="other_file")
        found.at_path, found.other = what[0], (what[1] if what[0] == "other" else "")
        found.base_file_sha = sha
        found.already_there = what[0] == "same" and same(text, document)
        if found.already_there and keep:
            found.kept = keep(text)

    head = urllib.parse.quote(f"{repo.app.org}:{branch}", safe="")
    _, pulls = repo.get(f"/pulls?head={head}&state=all&per_page=100")
    pulls = [p for p in pulls or [] if (p.get("head") or {}).get("ref") == branch]
    opened = [p for p in pulls if p.get("state") == "open"]
    status, _ = repo.get(f"/git/ref/heads/{_quote(branch)}", accept=(200, 404))
    found.branch_exists = status == 200

    if opened:
        pull = opened[0]
        if (pull.get("user") or {}).get("login") != repo.bot:
            raise Failed("branch_not_mine")
        _, files = repo.get(f"/pulls/{pull['number']}/files?per_page=100")
        changed = [f.get("filename") for f in files or []]
        # A pull request may change the companion alone, when the default branch
        # already holds the document. It is this path's all the same.
        if path not in changed and not (companion and companion.path in changed):
            raise Failed("other_path_open", link=pull["html_url"])
        found.open_pull = _pull(pull)
        kind, text, sha = _file(repo, path, branch)
        if kind != "file":
            raise Failed("branch_not_mine")
        found.branch_file_sha = sha
        found.unchanged = same(text, document)
        if found.unchanged and keep:
            found.kept = keep(text)
        if companion:
            _look_at_companion(repo, found, companion, branch)
        return found

    if found.branch_exists and not _is_strider(repo, base, branch):
        raise Failed("branch_not_mine")
    if pulls and pulls[0].get("state") == "closed" and not pulls[0].get("merged_at"):
        found.closed_pull = _pull(pulls[0])
    if companion:
        _look_at_companion(repo, found, companion, base)
    return found


# --- writing ------------------------------------------------------------------


def _put(repo, branch, path, document, message, sha):
    body = {
        "message": message,
        "content": base64.b64encode(document.encode("utf-8")).decode("ascii"),
        "branch": branch,
    }
    if sha:
        body["sha"] = sha
    # No author and no committer: the commit is then the app's, and GitHub marks it so.
    repo.write("PUT", f"/contents/{_quote(path)}", body, accept=(200, 201))


def wants_companion(found, companion, content):
    """Say whether the companion would be written: it is given, its place is free or the app's, and it differs."""
    if not companion or content is None or found.companion not in ("nothing", "mine"):
        return False
    return found.companion == "nothing" or not companion.same(found.companion_text, content)


def _put_companion(repo, branch, found, companion, content, messages, fresh):
    """Write the companion, after the document. A failure is noted on `found`, never raised.

    fresh says the branch was just made or moved, so what the survey saw on the
    default branch is what is there now.
    """
    try:
        if fresh:
            kind, text, sha = _file(repo, companion.path, branch)
            if kind == "file" and not companion.mine(text):
                kind = "other"
        else:
            kind, text, sha = ("file" if found.companion == "mine" else "nothing",
                               found.companion_text, found.companion_sha)
        if kind not in ("file", "nothing"):
            found.companion_written = ""
            return
        if kind == "file" and companion.same(text, content):
            found.companion_written = "unchanged"
            return
        _put(repo, branch, companion.path, content, messages[1] if kind == "file" else messages[0], sha)
        found.companion_written = "written"
    except Failed:
        found.companion_written = "fault"


def _describe(description, found):
    """Return the description, which may depend on whether the companion is in the pull request."""
    if callable(description):
        return description(found.companion_written in ("written", "unchanged"))
    return description


def carry_out(repo, branch, found, path, document, title, description, add_message, update_message,
              companion=None, companion_content=None, companion_messages=("", "")):
    """Publish, from what `survey` just found. Return (outcome, number, address).

    Called only after a person has agreed. The number and address are None when
    nothing was written because the default branch already holds the document.

    The document is written first and the companion after it, in a commit of its
    own, so that nothing about the companion can hold the document back. What
    became of the companion is left on `found.companion_written`. description
    may be a function of whether the companion is in the pull request.
    """
    if found.base == branch:
        raise Failed("branch_not_mine")
    wants = wants_companion(found, companion, companion_content)
    if companion and companion_content is not None and found.companion == "mine" and not wants:
        found.companion_written = "unchanged"

    if found.open_pull:
        if found.unchanged and not wants:
            return UNCHANGED, found.open_pull["number"], found.open_pull["url"]
        if not found.unchanged:
            _put(repo, branch, path, document, update_message, found.branch_file_sha)
        if wants:
            _put_companion(repo, branch, found, companion, companion_content, companion_messages, False)
        if found.unchanged and found.companion_written != "written":
            return UNCHANGED, found.open_pull["number"], found.open_pull["url"]
        repo.write("PATCH", f"/pulls/{found.open_pull['number']}",
                   {"title": title, "body": _describe(description, found)}, accept=(200,))
        return ADDED, found.open_pull["number"], found.open_pull["url"]

    if found.already_there and not wants:
        return UNCHANGED, None, None

    if found.branch_exists:
        # STRIDEr's own branch, holding only its own commits: start again from the default branch.
        repo.write("PATCH", f"/git/refs/heads/{_quote(branch)}",
                   {"sha": found.base_sha, "force": True}, accept=(200,))
    else:
        status, _ = repo.write("POST", "/git/refs",
                               {"ref": f"refs/heads/{branch}", "sha": found.base_sha},
                               accept=(201, 422))
        if status == 422 and not _is_strider(repo, found.base, branch):
            # It appeared since the survey, and is not STRIDEr's.
            raise Failed("branch_not_mine")

    wrote = False
    if not found.already_there:
        kind, text, sha = _file(repo, path, branch)
        if kind == "folder":
            raise Failed("bad_path", detail="folder")
        if kind != "file" or text != document:
            _put(repo, branch, path, document, update_message if kind == "file" else add_message, sha)
        wrote = True
    if wants:
        _put_companion(repo, branch, found, companion, companion_content, companion_messages, True)
        wrote = wrote or found.companion_written == "written"
    if not wrote:
        # Only the companion was to be written, and it could not be. There is nothing to open.
        return UNCHANGED, None, None

    status, pull = repo.write(
        "POST", "/pulls",
        {"title": title, "head": branch, "base": found.base, "body": _describe(description, found)},
        accept=(201, 422))
    if status == 422:
        # One was opened since the survey: use it.
        head = urllib.parse.quote(f"{repo.app.org}:{branch}", safe="")
        _, pulls = repo.get(f"/pulls?head={head}&state=all&per_page=100")
        opened = [p for p in pulls or [] if p.get("state") == "open"
                  and (p.get("user") or {}).get("login") == repo.bot]
        if not opened:
            raise Failed("cannot_write")
        pull = opened[0]
    return OPENED, pull["number"], pull["html_url"]
