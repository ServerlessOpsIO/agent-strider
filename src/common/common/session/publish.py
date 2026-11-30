"""Publishing a threat model to a repository as a pull request.

The steps of publishing are in common.github.pulls, which knows nothing of
threat models (specs/009-publish-to-github, FR-005). This module fixes what is
STRIDEr's own: its branch, the default path, what makes a file a threat model,
and the words of the commit and the pull request, all laid out by the program
from the session's record.

A model at the default path is published with a Backstage catalog entry beside
it (specs/010-backstage-catalog-entry). The catalog format is in
common.backstage.catalog, which knows nothing of GitHub. This module joins the
two: it reads the repository's own catalog file for its component, and hands
the steps a second file. What is read from a repository is data. Four checked
values of it go into the entry, and nothing of it goes anywhere else: not into
a log, and not to the model that drives STRIDEr.

Nothing here logs.
"""

import re
from dataclasses import dataclass

from common.backstage import catalog
from common.github import pulls
from common.github.app import Failed  # noqa: F401  (re-exported for callers)
from common.github.pulls import ADDED, OPENED, UNCHANGED, repository_name  # noqa: F401
from common.session import render
from common.session.record import DECISIONS, SEVERITIES
from common.session.render import STAGE_TITLES

BRANCH = "docs/threat-model"
DEFAULT_PATH = "docs/threat-model/index.md"
SYSTEM_CHARS = 60

# The repository's own catalog file, and the entry STRIDEr writes beside a model.
ROOT_CATALOG = "catalog-info.yaml"
ENTRY_FOLDER, MODEL_FILE = DEFAULT_PATH.rsplit("/", 1)
ENTRY_PATH = f"{ENTRY_FOLDER}/catalog-info.yaml"
# An entry is compared with what is there exactly. Its date last published is the
# earlier entry's whenever the model is not written (see plan_entry), so an entry
# that differs only in that date is one whose model has just changed.
ENTRY = pulls.Companion(path=ENTRY_PATH, mine=catalog.is_entry, same=lambda one, other: one == other)

INCLUDED = "included"


def check_path(text):
    """Return the path the model's file will have, or raise Failed("bad_path") (FR-019, FR-020)."""
    return pulls.check_path(text, DEFAULT_PATH)


def survey(repo, path, document, recognise, same):
    """Read what is there on STRIDEr's branch and at the path, without writing.

    For a model at the default path it also looks at where the catalog entry goes.
    """
    return pulls.survey(repo, BRANCH, path, document, recognise, same,
                        companion=ENTRY if path == DEFAULT_PATH else None, keep=model_date)


def carry_out(repo, found, path, document, title, description, add_message, update_message,
              entry=None, entry_messages=("", "")):
    """Publish to STRIDEr's branch, from what `survey` just found. Only after a person has agreed.

    entry is what `plan_entry` returned. The model is written first and the
    entry after it, so that nothing about the entry can hold the model back.
    """
    content = entry.content if entry is not None else None
    return pulls.carry_out(repo, BRANCH, found, path, document, title, description,
                           add_message, update_message,
                           companion=ENTRY if content is not None else None,
                           companion_content=content, companion_messages=entry_messages)


# --- the catalog entry --------------------------------------------------------


@dataclass
class Entry:
    """Whether a catalog entry goes with this publication: its text, or the reason there is none."""

    content: str = None
    reason: str = ""    # a key from data-model.md, "Whether an entry is written"; "" when there is content
    kept: bool = False  # STRIDEr's earlier entry is there and is left exactly as it is


def writes_model(found):
    """Say whether this publication would write the model itself."""
    return not (found.unchanged if found.open_pull else found.already_there)


def plan_entry(repo, found, record, path, today):
    """Decide whether a catalog entry goes with the model, and lay it out. Reads; never writes.

    The first reason that applies is the one given. Nothing here raises: a fault
    reading the repository's catalog file is a reason like any other, and the
    model is published all the same.
    """
    if path != DEFAULT_PATH:
        return Entry(reason="not_default_path")
    kept = found.companion == "mine"
    if found.companion == "fault":
        return Entry(reason="fault")
    try:
        kind, text, _ = pulls._file(repo, ROOT_CATALOG, found.base)
    except Failed:
        return Entry(reason="fault", kept=kept)
    if kind == "nothing":
        return Entry(reason="no_catalog_file", kept=kept)
    if kind != "file":
        return Entry(reason="not_understood", kept=kept)
    try:
        component = catalog.component(text, found.name)
    except catalog.CatalogError as problem:
        return Entry(reason=problem.reason, kept=kept)
    if found.companion not in ("nothing", "mine"):
        return Entry(reason="not_mine")

    if writes_model(found):
        published = today
    else:
        earlier = catalog.published(found.companion_text) if kept else ""
        published = earlier or found.kept or today
    try:
        content = catalog.entry(
            component, repo.app.org, found.name, found.base, ENTRY_FOLDER, MODEL_FILE,
            title(record), f"STRIDE threat model of {_system(record)}, from a session on {record['startedOn']}",
            published)
    except catalog.CatalogError as problem:
        return Entry(reason=problem.reason, kept=kept)
    return Entry(content=content)


def wants_entry(found, entry):
    """Say whether this publication would write the entry."""
    return entry is not None and pulls.wants_companion(found, ENTRY, entry.content)


def entry_outcome(found, entry):
    """Say how the entry stood once the publication was done: "included", or the reason there is none."""
    if entry is None:
        return None
    if entry.reason:
        return entry.reason
    if found.companion_written in ("written", "unchanged"):
        return INCLUDED
    return "fault" if found.companion_written == "fault" else "not_mine"


def entry_messages(record):
    return (f"Add catalog entry: {_system(record)}", f"Update catalog entry: {_system(record)}")


# --- what is particular to a threat model -------------------------------------

_TITLE_LINE = re.compile(r"^# Threat model: (.*)$")
_DATE_LINE = re.compile(r"^- \*\*Date\*\*: .*$", re.MULTILINE)
_DATE_VALUE = re.compile(r"^- \*\*Date\*\*: (\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)


def model_date(text):
    """Return the day a written model says it was written out, or "" when it does not say."""
    found = _DATE_VALUE.search(text or "")
    return found.group(1) if found else ""


def _key(system):
    return re.sub(r"\s+", " ", str(system or "")).strip().casefold()


def recogniser(system):
    """Return the function that says whether a file is a threat model, and of this system (FR-021)."""
    mine = _key(render._text(system))

    def recognise(text):
        first = (text or "").splitlines()[0] if text else ""
        found = _TITLE_LINE.match(first.strip())
        if not found:
            return None
        other = found.group(1).strip()
        return ("same", "") if _key(other) == mine else ("other", other[:SYSTEM_CHARS])

    return recognise


def same_model(one, other):
    """Say whether two written models are the same, leaving out the date they were written on."""
    return _DATE_LINE.sub("", one or "") == _DATE_LINE.sub("", other or "")


def names(record):
    """Return every name the written model holds, in the order they appear (FR-050)."""
    found = list(record["participants"]) + list(record["joinedAfter"])
    for threat in record["threats"]:
        found.extend(threat["decidedBy"])
        found.append(threat["owner"])
    found.extend(mitigation["owner"] for mitigation in record["mitigations"])
    return list(dict.fromkeys(name.strip() for name in found if isinstance(name, str) and name.strip()))


def _system(record):
    return re.sub(r"\s+", " ", str(record["system"])).strip()[:SYSTEM_CHARS].strip()


def title(record):
    return f"Threat model: {_system(record)}"


def commit_message(record, new):
    return f"{'Add' if new else 'Update'} threat model: {_system(record)}"


def description(record, path, entry_included=False, model_unchanged=False):
    """Return the pull request's description, laid out from the record.

    The layout is in specs/009-publish-to-github/contracts/pull-request.md, with
    the lines about the catalog entry from specs/010-backstage-catalog-entry.
    """
    severities = {severity: 0 for severity in SEVERITIES}
    decisions = {decision: 0 for decision in DECISIONS}
    unrated = undecided = 0
    for threat in record["threats"]:
        if threat["severity"]:
            severities[threat["severity"]] += 1
        else:
            unrated += 1
        if threat["decision"]:
            decisions[threat["decision"]] += 1
        else:
            undecided += 1
    stages = [(stage, status) for stage, status in record.unfinished_stages() if stage != "model"]
    skipped = [STAGE_TITLES[stage] for stage, status in stages if status == "skipped"]
    unfinished = [STAGE_TITLES[stage] for stage, status in stages if status != "skipped"]

    rows = [("Participants", ", ".join(render._text(n) for n in record["participants"]) or render.EMPTY)]
    if record["joinedAfter"]:
        rows.append(("Joined after the session", ", ".join(render._text(n) for n in record["joinedAfter"])))
    rows.append(("Threats", ", ".join(f"{s.capitalize()} {n}" for s, n in severities.items())
                 + f", Not rated {unrated}"))
    rows.append(("Decisions", ", ".join(f"{d.capitalize()} {n}" for d, n in decisions.items())
                 + f", None yet {undecided}"))
    if skipped:
        rows.append(("Stages skipped", ", ".join(skipped)))
    if unfinished:
        rows.append(("Stages not finished", ", ".join(unfinished)))

    return "\n".join([
        f"A threat model of **{render._text(_system(record))}**, from a session on {record['startedOn']}.",
        "",
        "| | |",
        "|---|---|",
        *(f"| {label} | {value} |" for label, value in rows),
        "",
        f"The model is at `{path}`."
        + (" The model itself is unchanged." if model_unchanged else ""),
        (f"A Backstage catalog entry for it is at `{ENTRY_PATH}`." if entry_included
         else "No Backstage catalog entry is included."),
        "",
        "---",
        "",
        "Opened by STRIDEr, an AI agent. The participants named the threats, rated them and decided",
        "what to do; STRIDEr asked the questions and recorded the answers. Please review it as you",
        "would any change: it becomes this repository's record of those decisions when it is merged.",
        "",
    ])
