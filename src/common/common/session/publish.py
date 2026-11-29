"""Publishing a threat model to a repository as a pull request.

The steps of publishing are in common.github.pulls, which knows nothing of
threat models (specs/009-publish-to-github, FR-005). This module fixes what is
STRIDEr's own: its branch, the default path, what makes a file a threat model,
and the words of the commit and the pull request, all laid out by the program
from the session's record.

Nothing here logs.
"""

import functools
import re

from common.github import pulls
from common.github.app import Failed  # noqa: F401  (re-exported for callers)
from common.github.pulls import ADDED, OPENED, UNCHANGED, repository_name  # noqa: F401
from common.session import render
from common.session.record import DECISIONS, SEVERITIES
from common.session.render import STAGE_TITLES

BRANCH = "docs/threat-model"
DEFAULT_PATH = "docs/threat-models/index.md"
SYSTEM_CHARS = 60


def check_path(text):
    """Return the path the model's file will have, or raise Failed("bad_path") (FR-019, FR-020)."""
    return pulls.check_path(text, DEFAULT_PATH)


def survey(repo, path, document, recognise, same):
    """Read what is there on STRIDEr's branch and at the path, without writing."""
    return pulls.survey(repo, BRANCH, path, document, recognise, same)


def carry_out(repo, found, path, document, title, description, add_message, update_message):
    """Publish to STRIDEr's branch, from what `survey` just found. Only after a person has agreed."""
    return pulls.carry_out(repo, BRANCH, found, path, document, title, description,
                           add_message, update_message)


# --- what is particular to a threat model -------------------------------------

_TITLE_LINE = re.compile(r"^# Threat model: (.*)$")
_DATE_LINE = re.compile(r"^- \*\*Date\*\*: .*$", re.MULTILINE)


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


def description(record, path):
    """Return the pull request's description, laid out from the record (contracts/pull-request.md)."""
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
        f"The model is at `{path}`.",
        "",
        "---",
        "",
        "Opened by STRIDEr, an AI agent. The participants named the threats, rated them and decided",
        "what to do; STRIDEr asked the questions and recorded the answers. Please review it as you",
        "would any change: it becomes this repository's record of those decisions when it is merged.",
        "",
    ])
