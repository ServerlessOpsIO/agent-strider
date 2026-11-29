"""The tools the model calls to change the session record.

One Turn is made for each request. Its public methods are the tools; make_tools
wraps the ones the model may be offered. Each tool reads the record from the
agent's state, applies one change through record.py, saves it, and answers with
a short sentence the model acts on.

The rules in contracts/session-tools.md are kept here and in record.py, whatever
the model was told. A refused call answers with the reason and is not an error.

Nothing in this module logs what a tool was given or what it answered: both
hold what people said. A failure is logged by its type alone.
"""

import functools
import logging
import re

from strands import tool

from common.session import publish
from common.github.app import Failed
from common.session import record as rec
from common.session import render
from common.session.record import Record, Refused

logger = logging.getLogger("agent")

CHANNEL_THREAD = "channel_thread"
DIRECT_MESSAGE = "direct_message"

START = "start_session"
SESSION_TOOLS = (
    "complete_stage", "go_to_stage", "request_change", "resolve_change", "add_open_question",
    "give_hint", "hint_taken_up", "add_note", "write_model",
)
READING_TOOLS = ("list_repository_files", "read_repository_file")
REPOSITORY_TOOLS = READING_TOOLS + ("hold_finding",)
STAGE_TOOLS = {
    "scope": ("add_scope_item", "remove_item"),
    "system": ("add_element", "add_data_flow", "add_trust_boundary", "change_element",
               "description_complete", "remove_item"),
    "threats": ("add_threat", "none_found", "remove_item"),
    "rating": ("rate_threat", "add_threat"),
    "mitigations": ("add_mitigation", "decide_threat", "rate_threat", "add_threat", "remove_item"),
    "model": (),
}
ALL_STAGE_TOOLS = tuple(dict.fromkeys(name for names in STAGE_TOOLS.values() for name in names))
PUBLISH_TOOLS = ("request_publication", "resolve_publication")
ALL_TOOLS = (START,) + SESSION_TOOLS + REPOSITORY_TOOLS + ALL_STAGE_TOOLS + PUBLISH_TOOLS

# What the model is told to do with a repository file once it has read it.
AFTER_READING = (
    "This content will not be shown to you again: record what matters now, with hold_finding."
)

SOMETHING_WENT_WRONG = (
    "That could not be done because of a fault, not because of what was asked. "
    "Tell the participants it was not recorded and carry on."
)


def tools_for(record, publishing=False):
    """Return the names of the tools the model is offered for the record as it stands.

    The publishing tools are offered only where publishing is set up, and only
    for a session that finished: not one in progress, and not an abandoned one.
    """
    if record is None:
        return (START,) + READING_TOOLS
    if record.in_progress:
        return SESSION_TOOLS + REPOSITORY_TOOLS + STAGE_TOOLS[record["stage"]]
    offered = (START,) + REPOSITORY_TOOLS + ALL_STAGE_TOOLS + ("add_open_question", "write_model")
    if publishing and record.finished:
        offered += PUBLISH_TOOLS
    return offered


# --- publishing: what the model is told, in words fixed here ------------------

STILL_HERE = (
    "Nothing was lost: the written model is still in this conversation as a file, and asking "
    "again is safe."
)
NOT_PUBLISHED = {
    "not_set_up": "Publishing to GitHub is not set up for this deployment. The owner can turn it on.",
    "in_progress": "Only a finished session is published, and this one is still in progress. "
                   "Say the session must be finished first.",
    "abandoned": "An abandoned session is not published. Say so.",
    "bad_repository": "That is not a repository of the organisation. STRIDEr publishes only within "
                      "the organisation. Ask for the repository's name alone, as GitHub spells it.",
    "bad_path": "That path is not allowed. It must be a Markdown file inside the repository, at "
                "most 200 characters, and not under .github or .git. Ask for another path.",
    "folder": "That path is a folder, not a file. Ask for another path.",
    "other_file": "A file that is not a threat model is already at that path, and it is not "
                  "replaced. Ask for another path.",
    "not_installed": "STRIDEr's app is not installed on that repository. The owner can install it there.",
    "not_visible": "STRIDEr cannot see a repository of that name. Either there is none, or it is "
                   "private and STRIDEr's app is not installed on it. The two look the same to STRIDEr.",
    "moved": "That repository has been renamed or moved. Ask for its name as it is now.",
    "suspended": "The access of STRIDEr's app has been suspended. The owner needs to look at it.",
    "cannot_write": "STRIDEr may not write to that repository: it is archived, or empty, or its "
                    "rules do not allow it.",
    "other_path_open": "A pull request from STRIDEr for another path is open in that repository: "
                       "{link} . It must be merged or closed by a person before a model can be "
                       "published to a different path there.",
    "branch_not_mine": "The branch STRIDEr uses there, docs/threat-model, holds work that is not "
                       "STRIDEr's, so nothing was changed. A person needs to look at that branch.",
    "no_identity": "STRIDEr could not reach GitHub as itself. The owner needs to look at its set-up.",
    "unavailable": "GitHub did not answer in time, or is limiting requests. Do not try again "
                   "yourself; say the person can ask again later.",
}
# What the model is told about the Backstage catalog entry of a publication. Each
# sentence is fixed here and holds nothing read from a repository's catalog file
# (specs/010-backstage-catalog-entry/contracts/catalog-entry.md).
ENTRY_PATH = publish.ENTRY_PATH
ENTRY_SAID = {
    "included": "A Backstage catalog entry is included in the pull request, and the model will "
                "appear in the catalog under its component after the merge. Say so.",
    "not_default_path": "No Backstage catalog entry was added: one is added only when the model "
                        "is at the default path. Say so.",
    "no_catalog_file": "No Backstage catalog entry was added: the repository has no "
                       "catalog-info.yaml at its root. Say so.",
    "not_understood": "No Backstage catalog entry was added: the repository's catalog-info.yaml "
                      "could not be understood. Say so.",
    "no_component": "No Backstage catalog entry was added: the repository's catalog-info.yaml "
                    "describes no component, or several and none with the repository's name. Say so.",
    "not_allowed": "No Backstage catalog entry was added: the repository's component has no "
                   "owner, or a name Backstage would not accept. Say so.",
    "not_mine": f"No Backstage catalog entry was added: a file STRIDEr did not write is already "
                f"at {ENTRY_PATH}, and it was left alone. Say so.",
    "fault": "The Backstage catalog entry could not be made this time. Publishing again will "
             "try again. Say so.",
}
ENTRY_KEPT = " The earlier catalog entry was left as it is and was not brought up to date."

PLAIN_YES = (
    "On the next message call resolve_publication: confirmed true ONLY if that message plainly "
    "agrees and adds no condition, such as \"yes\", \"go ahead\" or \"publish it\". A question, "
    "a yes with a condition, a change of subject or anything else is false."
)
UNLESS_OBJECTS = (
    "On the next message call resolve_publication: confirmed true unless that message objects."
)


def _plain(text):
    """Return a few words taken from a repository, made safe to put in front of the model."""
    return re.sub(r"[^\w .,:()'/-]", "", str(text or "")).strip()[:60]


def _answers(method):
    """Make a tool method answer with a sentence whatever happens inside it."""
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        self.tool_calls += 1
        try:
            return method(self, *args, **kwargs)
        except Refused as refusal:
            return f"Not done. {refusal}"
        except Exception as error:  # A fault must not cost the reply, or reach a log with its text.
            logger.error("Tool %s failed: %s", method.__name__, type(error).__name__)
            return SOMETHING_WENT_WRONG
    return wrapper


def _changes(method):
    """Run a tool method against the session record and save what it did."""
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        session = rec.load(self.state)
        if session is None:
            raise Refused("There is no session. Start one first.")
        answer = method(self, session, *args, **kwargs)
        rec.save(self.state, session)
        return answer
    wrapper.__signature__ = _without_session(method)
    return wrapper


def _without_session(method):
    import inspect
    signature = inspect.signature(method)
    parameters = [p for name, p in signature.parameters.items() if name != "session"]
    return signature.replace(parameters=parameters)


def _recorded(what):
    return f"Recorded as {what} Say this back to the participants in one line, with the identifier."


class Turn:
    """What one request needs to run the tools: the state, who is speaking, and what to attach."""

    def __init__(self, state, speaker, conversation_type=DIRECT_MESSAGE, thread_ends_at=None,
                 today=None, skill="stride-threat-model", publisher=None):
        self.state = state
        self.speaker = speaker
        self.conversation_type = conversation_type
        self.thread_ends_at = thread_ends_at
        self.today = today
        self.skill = skill
        self.documents = []
        self.tool_calls = 0
        self.publisher = publisher  # STRIDEr's app on GitHub, or None where publishing is off
        self.publication = None     # for the log: {"outcome", "repository", "number"}, no more

    # --- documents ------------------------------------------------------------

    def _attach(self, kind, markdown, system):
        name = render.filename(system, kind)
        self.documents = [d for d in self.documents if d["filename"] != name]
        self.documents.append({
            "filename": name, "title": render.title(system, kind), "markdown": markdown,
        })

    def _attach_documents(self, session, notes):
        repositories = rec.load_repositories(self.state)
        self._attach(render.MODEL, render.written_model(session, repositories, self.today), session["system"])
        if notes:
            self._attach(render.NOTES, render.facilitator_notes(session), session["system"])

    # --- starting -------------------------------------------------------------

    @_answers
    def start_session(self, system: str) -> str:
        """Start a threat modelling session on a system. Use only when someone asks for one.

        Args:
            system: The name of the system to be modelled, as the person gave it.
        """
        last = rec.load(self.state)
        if last and last.in_progress:
            raise Refused(
                f"A session on \"{last['system']}\" is in progress. Ask whether to continue it "
                "or abandon it."
            )
        if last and last["replaceWarnedOnTurn"] in (None, last["turn"]):
            last.data["replaceWarnedOnTurn"] = last["turn"]
            rec.save(self.state, last)
            raise Refused(
                f"The session on \"{last['system']}\" has ended. Tell them that starting a new one "
                "replaces it: it can then no longer be changed or asked for, though its files "
                "stay in Slack. If they still want to, call start_session again on their next message."
            )

        session = Record.start(self.skill, system, self.speaker, self.today)
        rec.save(self.state, session)
        repositories = rec.load_repositories(self.state)
        for repository in repositories:
            repository["filesRead"] = []
        rec.save_repositories(self.state, repositories)

        points = [
            "the six stages: scope, system, threats, rating, mitigations and decisions, the written model",
            "the participants do the work and you facilitate: you will not name threats, rate "
            "them or choose what to do",
            "you keep notes on what was missed, posted with the model when the session ends",
        ]
        if self.conversation_type == CHANNEL_THREAD:
            points += [
                "you may stay quiet when they talk among themselves, and a mention always gets a reply",
                "you see only what full members of the workspace write",
            ]
            if self.thread_ends_at:
                points.append(f"this thread stops being answered at {self.thread_ends_at} (UTC), "
                              "so the session must finish before then")
        return (
            f"Session started on \"{session['system']}\". Give the opening now, in about six "
            "sentences, covering: " + "; ".join(points) + ". Then name the scope stage and ask "
            "its first question."
        )

    # --- moving through the session -------------------------------------------

    @_answers
    @_changes
    def complete_stage(self, session) -> str:
        """Mark the current stage complete and enter the next. Use when the participants have nothing more to add to it."""
        done = session.complete_stage()
        parts = [f"The {done['left']} stage is complete."]
        if done["uncovered"]:
            by_element = {}
            for element, category in done["uncovered"]:
                by_element.setdefault(element, []).append(category.replace("_", " "))
            listed = "; ".join(f"{e}: {', '.join(c)}" for e, c in by_element.items())
            parts.append(
                f"Not looked at: {listed}. Say once that these will show as \"Not considered\" "
                "and that they can go back. This is not a hint; name no threat."
            )
        if done["released"]:
            parts.append(self._findings_text(done["released"]))
        if done["entered"]:
            parts.append(f"Now in the {done['entered']} stage. Name it and ask its first question.")
        else:
            parts.append("That was the last stage. Ask whether the participants want to finish.")
        return " ".join(parts)

    @_answers
    @_changes
    def go_to_stage(self, session, stage: str) -> str:
        """Go to another stage, earlier or later, without completing or skipping the current one.

        Args:
            stage: One of scope, system, threats, rating, mitigations, model.
        """
        session.go_to_stage(stage)
        return f"Now in the {stage} stage. Say so."

    @_answers
    @_changes
    def request_change(self, session, action: str) -> str:
        """Record that a participant asked to skip the current stage, finish the session or abandon it.

        Args:
            action: One of skip_stage, finish, abandon.
        """
        if session.request_change(action) == "applied":
            return f"Skipped. Now in the {session['stage']} stage. Name it and ask its first question."
        if action == "skip_stage":
            return (
                "Pending. Tell the participants the stage is about to be skipped. On the next "
                "message call resolve_change, confirmed true unless that message objects."
            )
        return (
            "Pending. Tell the participants that the written model and your notes are about to "
            "be posted and that changes made afterwards will be marked. On the next message "
            "call resolve_change, confirmed true unless that message objects."
        )

    @_answers
    @_changes
    def resolve_change(self, session, confirmed: bool) -> str:
        """Confirm or drop the change that was announced. Use on the message after the announcement.

        Args:
            confirmed: True when the message does not object. False when it objects, asks to wait or questions it.
        """
        action = session.resolve_change(confirmed)
        if action is None:
            return "Dropped. Carry on with the session. If they ask again later, announce it afresh."
        if action == "skip_stage":
            return f"Skipped. Now in the {session['stage']} stage. Name it and ask its first question."
        self._attach_documents(session, notes=True)
        word = "finished" if action == "finish" else "abandoned"
        said = (
            f"The session is {word}. The written model and the facilitator's notes are attached "
            "to this reply as files. Say so in a sentence or two. Do not write them out."
        )
        if action == "finish" and self.publishing:
            said += " " + self._offer()
        return said

    @_answers
    @_changes
    def write_model(self, session) -> str:
        """Attach the written model to this reply as a file. Use when asked for the model."""
        self._attach_documents(session, notes=session.ended)
        if session.ended:
            return ("The written model and the facilitator's notes are attached as files. "
                    "Say so. Do not write them out.")
        return ("The written model as it stands is attached as a file, with unfinished stages "
                "marked. Say so. Do not write it out.")

    @_answers
    @_changes
    def add_open_question(self, session, text: str) -> str:
        """Record something the participants could not answer or agree on.

        Args:
            text: The question, in their words.
        """
        question = session.add_open_question(text)
        return _recorded(f"{question['id']}, an open question: {question['text']}.")

    # --- hints and notes ------------------------------------------------------

    @_answers
    @_changes
    def give_hint(self, session, point: str, element: str = "") -> str:
        """Record that you are about to give a hint. Call this before giving it.

        Args:
            point: What the participants have missed. For your notes, not for saying.
            element: The element it is about. Leave empty in the scope stage.
        """
        hint = session.give_hint(element, point)
        return (
            f"Noted as {hint['id']}. Now give the hint: point at the area and DO NOT name the "
            "threat. If they take it up, call hint_taken_up."
        )

    @_answers
    @_changes
    def hint_taken_up(self, session, hint: str) -> str:
        """Record that the participants raised the point after a hint.

        Args:
            hint: The hint's identifier, such as H1.
        """
        session.hint_taken_up(hint)
        return "Noted."

    @_answers
    @_changes
    def add_note(self, session, kind: str, text: str, element: str = "", threat: str = "",
                 mitigation: str = "") -> str:
        """Add to your facilitator's notes. Say nothing about it to the participants.

        Args:
            kind: not_raised for a missed point you could not hint at; questioned_kept for a rating or mitigation you questioned and they kept.
            text: The point, or what you questioned.
            element: The element it is about, if any.
            threat: The threat it is about, if any.
            mitigation: The mitigation it is about, if any.
        """
        session.add_note(kind, text, element or None, threat or None, mitigation or None)
        return "Noted. Do not mention it."

    # --- scope ----------------------------------------------------------------

    @_answers
    @_changes
    def add_scope_item(self, session, kind: str, text: str) -> str:
        """Record one thing about the scope.

        Args:
            kind: included, excluded or assumption.
            text: What the participants said.
        """
        item = session.add_scope_item(kind, text)
        return _recorded(f"{item['id']}, {item['kind']}: {item['text']}.")

    @_answers
    @_changes
    def remove_item(self, session, id: str) -> str:
        """Remove something the participants withdraw.

        Args:
            id: The identifier of a scope item, element, trust boundary, threat, mitigation or open question.
        """
        also = session.remove(id)
        return f"Removed {id}. {also}".strip() + " Say so."

    # --- the system -----------------------------------------------------------

    @_answers
    @_changes
    def add_element(self, session, kind: str, name: str, description: str = "") -> str:
        """Record a part of the system the participants described.

        Args:
            kind: component, data_store or external_party.
            name: Its name.
            description: What it does, if they said.
        """
        element = session.add_element(kind, name, description)
        return _recorded(f"{element['id']}, a {kind.replace('_', ' ')}: {element['name']}.")

    @_answers
    @_changes
    def add_data_flow(self, session, source: str, target: str, data: str) -> str:
        """Record data moving from one element to another.

        Args:
            source: The identifier of the element the data leaves.
            target: The identifier of the element the data reaches.
            data: What travels.
        """
        flow = session.add_data_flow(source, target, data)
        return _recorded(f"{flow['id']}, a data flow from {source} to {target}: {flow['data']}.")

    @_answers
    @_changes
    def add_trust_boundary(self, session, name: str, inside: list[str]) -> str:
        """Record a trust boundary the participants described.

        Args:
            name: Its name.
            inside: The identifiers of the elements inside it.
        """
        boundary = session.add_boundary(name, inside)
        holds = ", ".join(boundary["inside"]) or "nothing yet"
        return _recorded(f"{boundary['id']}, a trust boundary: {boundary['name']}, holding {holds}.")

    @_answers
    @_changes
    def change_element(self, session, id: str, name: str = "", description: str = "") -> str:
        """Change an element's name or description when a participant corrects it.

        Args:
            id: The element's identifier.
            name: The new name, or empty to keep it.
            description: The new description, or empty to keep it.
        """
        element = session.change_element(id, name, description)
        return _recorded(f"{element['id']}: {element['name']}.")

    def _findings_text(self, findings):
        if not findings:
            return "Nothing from a repository was being held back."
        listed = " ".join(
            f"[{f['kind'].replace('_', ' ')}] {f['repository']}/{f['file']}: {f['fact']}"
            for f in findings
        )
        return (
            "Report these repository findings now, together, as facts, naming each file, and "
            "ask the participants which is right or whether a part belongs in the model. Add "
            f"nothing to the record until they say so. {listed}"
        )

    @_answers
    @_changes
    def description_complete(self, session) -> str:
        """Record that the participants have said their description of the system is complete."""
        return "Noted. " + self._findings_text(session.mark_description_complete())

    @_answers
    @_changes
    def hold_finding(self, session, kind: str, repository: str, file: str, fact: str) -> str:
        """Record something you found in a repository file that bears on the participants' description.

        Args:
            kind: differs when the file disagrees with what a participant said; not_mentioned for a part of the system nobody has mentioned.
            repository: The repository's name.
            file: The path of the file it was found in.
            fact: What the file shows, stated as a fact about the repository.
        """
        entry = next((r for r in rec.load_repositories(self.state)
                      if r["name"].lower() == (repository or "").strip().lower()), None)
        if entry is None:
            raise Refused("That repository has not been read.")
        finding = session.add_finding(kind, entry["name"], file, fact, entry.get("filesRead") or [])
        if finding["reported"]:
            return (
                "Recorded. State it now as a fact, naming the file, and ask the participants "
                "which is right or whether the part belongs in the model. Add nothing until they say."
            )
        return (
            "Held. DO NOT mention it yet: the participants have not said their description is "
            "complete. It will be given back to you when they do."
        )

    # --- threats, ratings, mitigations, decisions -----------------------------

    @_answers
    @_changes
    def add_threat(self, session, element: str, category: str, description: str) -> str:
        """Record a threat a participant named. Never one of your own.

        Args:
            element: The identifier of the element it affects.
            category: spoofing, tampering, repudiation, information_disclosure, denial_of_service or elevation_of_privilege.
            description: The threat, in the participant's words, shortened if need be.
        """
        threat = session.add_threat(element, category, description)
        return _recorded(
            f"{threat['id']}: {category.replace('_', ' ')} on {element}, {threat['description']}."
        )

    @_answers
    @_changes
    def none_found(self, session, element: str, category: str) -> str:
        """Record that the participants looked at a category for an element and found no threat.

        Args:
            element: The element's identifier.
            category: The STRIDE category they looked at.
        """
        session.none_found(element, category)
        return f"Recorded none found for {category.replace('_', ' ')} on {element}."

    @_answers
    @_changes
    def rate_threat(self, session, threat: str, likelihood: str, likelihood_reason: str,
                    impact: str, impact_reason: str) -> str:
        """Record the participants' rating of a threat. The severity is worked out for you.

        Args:
            threat: The threat's identifier.
            likelihood: high, medium or low, as the participants said.
            likelihood_reason: Their reason.
            impact: high, medium or low, as the participants said.
            impact_reason: Their reason.
        """
        severity = session.rate_threat(threat, likelihood, likelihood_reason, impact, impact_reason)
        return _recorded(
            f"{threat}: likelihood {likelihood}, impact {impact}. The severity that follows "
            f"from the table is {severity}. State it."
        )

    @_answers
    @_changes
    def add_mitigation(self, session, description: str, threats: list[str], owner: str = "") -> str:
        """Record a mitigation a participant proposed. Never one of your own.

        Args:
            description: What they will do.
            threats: The identifiers of the threats it addresses.
            owner: Who is responsible, if they said. May be empty.
        """
        mitigation = session.add_mitigation(description, threats, owner)
        return _recorded(
            f"{mitigation['id']}: {mitigation['description']}, addressing "
            f"{', '.join(mitigation['threats'])}, owner {mitigation['owner'] or 'none named'}."
        )

    @_answers
    @_changes
    def decide_threat(self, session, threat: str, decision: str, decided_by: list[str],
                      reason: str = "", owner: str = "") -> str:
        """Record the participants' decision about a threat. Never your own.

        Args:
            threat: The threat's identifier.
            decision: mitigate, accept, transfer or avoid.
            decided_by: The names of whoever said it, and of everyone who agreed.
            reason: Their reason. Required when the decision is accept.
            owner: Who is responsible for carrying it out. May be empty.
        """
        ask = session.decide_threat(threat, decision, reason, decided_by, owner)
        said = _recorded(
            f"{threat}: {decision}, decided by {', '.join(decided_by)}, "
            f"owner {owner.strip() or 'none named'}."
        )
        if ask:
            said += " No owner was named: ask once who is responsible. If none is named, leave it."
        return said


    # --- publishing (specs/009-publish-to-github/contracts/publishing-tools.md) ----

    @property
    def publishing(self):
        return self.publisher is not None and bool(self.publisher.set_up)

    def _offer(self):
        read = [r["name"] for r in rec.load_repositories(self.state) if r.get("listed")]
        which = (f"Propose the repository {read[0]}, which was read in this session; they may "
                 "agree or name another." if len(read) == 1 else "Ask which repository.")
        return (
            "Then offer, once, to open a pull request on GitHub that adds the written model to "
            f"a repository, at the path {publish.DEFAULT_PATH}; say the path, and say that a "
            "Backstage catalog entry is added with the model where the repository has a "
            f"component. {which} Publish nothing until a participant agrees; then call "
            "request_publication."
        )

    def _not_published(self, problem):
        """Note the reason for the log and refuse with its fixed sentence. Nothing of GitHub's is kept."""
        self.publication = {"repository": None, **(self.publication or {}),
                            "outcome": problem.reason, "number": None}
        sentence = NOT_PUBLISHED[problem.detail if problem.detail in NOT_PUBLISHED else problem.reason]
        if "{link}" in sentence:
            sentence = sentence.format(link=problem.link or "")
        raise Refused(f"Nothing was published. {sentence} {STILL_HERE}")

    def _reasons(self, session, found, path, entry=None):
        """Return what must be said and agreed before publishing: (reasons, newly named, existing)."""
        reasons, new_names, existing = [], [], {}
        if found.open_pull and found.unchanged and not publish.wants_entry(found, entry):
            # The open pull request already holds this very model, so nothing will be
            # written and there is nothing to agree to. This is also what a message
            # handled twice finds: the pull request its first handling opened.
            return reasons, new_names, existing
        entry = session.publication(found.name, path)
        mine = bool(entry and found.open_pull and entry["number"] == found.open_pull["number"])
        if len(session.people()) > 1:
            reasons.append("group")
        if found.public:
            warned = entry["warnedNames"] if mine and entry["public"] else None
            if warned is None:
                reasons.append("public")
            else:
                new_names = [name for name in publish.names(session) if name not in warned]
                if new_names:
                    reasons.append("public")
        if found.open_pull and not mine:
            reasons.append("other_session")
            existing.update(found.open_pull)
        if found.closed_pull:
            reasons.append("closed_before")
            existing.update(found.closed_pull)
        if found.at_path == "other":
            reasons.append("other_system")
            existing["system"] = _plain(found.other)
        return reasons, new_names, existing

    def _say_first(self, pending):
        name, path, existing = pending["repository"], pending["path"], pending["existing"] or {}
        say = []
        if "group" in pending["reasons"]:
            say.append(f"Tell the participants you are about to open a pull request in {name} "
                       f"that adds the written model at {path}.")
        if "public" in pending["reasons"]:
            warning = (f"Give the public warning: {name} is a public repository, so the pull "
                       "request will be readable by anyone from the moment it is opened, and the "
                       "model names the participants and who decided what.")
            if pending["newNames"]:
                warning += (" Say that you are warning again because the model now also names: "
                            + ", ".join(pending["newNames"]) + ".")
            say.append(warning)
        if "other_session" in pending["reasons"]:
            say.append("Say that a pull request from STRIDEr for this path is already open there, "
                       f"opened from another session: {existing.get('url')} . Ask whether to add "
                       "this model to it.")
        if "closed_before" in pending["reasons"]:
            say.append("Say that the earlier pull request there was closed without being merged: "
                       f"{existing.get('url')} . Ask whether to open a new one.")
        if "other_system" in pending["reasons"]:
            say.append(f"Say that a threat model of \"{existing.get('system')}\" is already at "
                       f"{path}. Ask whether to replace it or to use another path; if they give "
                       "another path, call request_publication with it.")
        ending = UNLESS_OBJECTS if pending["reasons"] == ["group"] else PLAIN_YES
        return ("Pending. Nothing has been written to GitHub. Say all of this now, in one reply. "
                + " ".join(say) + " " + ending)

    def _publish(self, session, repository, path, announced=()):
        """Check, and publish unless something must be said first. Never writes before agreement."""
        try:
            if not self.publishing:
                raise Failed("not_set_up")
            if not session.finished:
                raise Failed("not_finished", detail="in_progress" if session.in_progress else "abandoned")
            name = publish.repository_name(repository, self.publisher.org)
            self.publication = {"outcome": None, "repository": name, "number": None}
            path = publish.check_path(path)
            document = render.written_model(session, rec.load_repositories(self.state), self.today)
            repo = self.publisher.open(name)
            found = publish.survey(repo, path, document, publish.recogniser(session["system"]),
                                   publish.same_model)
            self.publication["repository"] = found.name
            # Reading only: whether a catalog entry goes with the model. Nothing is written
            # yet, and nothing read from the repository's catalog file is said or kept.
            entry = publish.plan_entry(repo, found, session, path, self.today)

            reasons, new_names, existing = self._reasons(session, found, path, entry)
            if set(reasons) - set(announced):
                pending = session.set_pending_publication(
                    found.name, path, found.public, reasons, new_names, existing)
                self.publication["outcome"] = "pending"
                return self._say_first(pending)

            outcome, number, url = publish.carry_out(
                repo, found, path, document, publish.title(session),
                lambda included: publish.description(session, path, included, found.already_there),
                publish.commit_message(session, new=True), publish.commit_message(session, new=False),
                entry=entry, entry_messages=publish.entry_messages(session))
        except Failed as problem:
            self._not_published(problem)

        session.drop_pending_publication()
        about_entry = publish.entry_outcome(found, entry)
        self.publication.update(outcome=outcome, number=number, catalogEntry=about_entry)
        said_of_entry = " " + ENTRY_SAID[about_entry] + (ENTRY_KEPT if entry.kept else "")
        if number is None:
            return (f"Nothing was written: {found.name} already holds this model at {path} on its "
                    "default branch. Say so." + (said_of_entry if about_entry != "included" else ""))
        session.set_publication(found.name, path, publish.BRANCH, number, url, found.public,
                                publish.names(session) if found.public else [],
                                catalog_entry=about_entry, catalog_entry_kept=entry.kept)
        if outcome == publish.OPENED:
            only_entry = " It adds the catalog entry alone; the model itself is unchanged." \
                if found.already_there else ""
            return (f"Published. A pull request is open: {url} . Give the link, and say it awaits "
                    "review by someone with rights on the repository. You have not merged anything."
                    + only_entry + said_of_entry)
        if outcome == publish.ADDED:
            return (f"Published. The change was added to the pull request that was already open: "
                    f"{url} . Give the link and say that you added to the existing pull request."
                    + said_of_entry)
        return (f"Nothing was written: the model has not changed since it was last published. "
                f"The pull request is {url} . Give the link and say so." + said_of_entry)

    @_answers
    @_changes
    def request_publication(self, session, repository: str, path: str = "") -> str:
        """Ask to publish the finished session's written model to a repository, as a pull request. Use only after a participant has agreed to publish and named the repository.

        Args:
            repository: The repository's name, as the participant gave it.
            path: The file's path, only when a participant gave one. Leave empty otherwise.
        """
        session.drop_pending_publication()
        return self._publish(session, repository, path)

    @_answers
    @_changes
    def resolve_publication(self, session, confirmed: bool) -> str:
        """Confirm or drop the publication that was announced. Use on the message after the announcement or warning.

        Args:
            confirmed: True only when the message agrees as you were told it must. False when it objects, asks a question, adds a condition or is about something else.
        """
        pending = session["pendingPublication"]
        if not pending:
            raise Refused("No publication is waiting. If the participants want one, they ask again.")
        if not confirmed:
            session.drop_pending_publication()
            self.publication = {"outcome": "dropped", "repository": pending["repository"], "number": None}
            return ("Dropped. Nothing was written to GitHub. Say so. If they ask again later, "
                    "call request_publication afresh.")
        if pending["announcedOnTurn"] >= session["turn"]:
            raise Refused(
                "It was only just announced. Wait for the next message, and confirm then only "
                "if that message agrees."
            )
        if session["turn"] > pending["announcedOnTurn"] + 1:
            session.drop_pending_publication()
            self.publication = {"outcome": "dropped", "repository": pending["repository"], "number": None}
            return ("Not done. That was announced more than one message ago, so it has been "
                    "dropped and nothing was written. If they still want it, call "
                    "request_publication afresh.")
        return self._publish(session, pending["repository"], pending["path"], pending["reasons"])


def make_tools(turn, extra=None):
    """Return every tool as {name: tool}, bound to one request's Turn.

    extra adds tools kept elsewhere, such as the repository tools, by name.
    """
    tools = {name: tool(getattr(turn, name)) for name in ALL_TOOLS if hasattr(turn, name)}
    for name, function in (extra or {}).items():
        tools[name] = tool(function)
    return tools
