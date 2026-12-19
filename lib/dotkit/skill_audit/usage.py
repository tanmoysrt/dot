"""Count how each skill was used in past sessions, in one pass over the session files."""
import collections
import dataclasses
import functools
import os
import re

from dotkit.sessions import REJECTED, events, resume_command, session_cwd

SKILL_CALL = re.compile(r'^Skill .*?"skill":\s*"([^"]+)"')
SLASH = re.compile(r"<command-name>/?([^<\s]+)\s*</command-name>")
CODEX_MENTION = re.compile(r"(?:^|\s)\$([a-z0-9][a-z0-9:_-]*)")
PI_MENTION = re.compile(r"/skill:([a-z0-9][a-z0-9:_-]*)")
PI_EXPANDED = re.compile(r'<skill name="([^"]+)"[^>]*>.*?</skill>', re.S)
MARKDOWN_PATH = re.compile(r"(?:~|/)[\w./@+-]*?\.md")
EDIT_CALL = re.compile(r"^(Edit|Write|MultiEdit|NotebookEdit|edit|write|apply_patch)\b|\*\*\* (Update|Add|Delete) File:|apply_patch")
LOADS_BY_READING = ("codex", "pi")
SYSTEM_TEXT = (
    "Base directory for this skill", "<command-", "<system-reminder", "This session is being continued", "<task-notification",
    "<local-command", "<bash-", "Caveat:", "<artifact-content", "<environment_context>", "# AGENTS.md instructions", "<user_instructions>",
)
INTERRUPT = re.compile(r"^\[Request interrupted")
CORRECTION = re.compile(
    r"^\s*(nah|no\b|not\b|nope|why|wrong|dont|don't|stop|revert\b|undo\b|again|redo|nicer|better|still|isnt|isn't|cant|can't|that's not|thats not)"
    r"|not on point|not clear|looks off|absurd|not working|didn.t work|you missed|you forgot",
    re.I,
)
ACCEPT = re.compile(
    r"^\s*(works|go\b|go ahead|yes|yeah|yup|yea|ok\b|okay|looks good|lgtm|next|do it|kewl|cool|nice|good|approved|fine|perfect|push|commit|raise|ship)",
    re.I,
)


@dataclasses.dataclass
class Use:
    opens: int = 0
    sessions: set = dataclasses.field(default_factory=set)
    by_tool: collections.Counter = dataclasses.field(default_factory=collections.Counter)
    last: float = 0
    corrections: int = 0
    accepts: int = 0
    interrupts: int = 0
    rejections: int = 0
    samples: list = dataclasses.field(default_factory=list)
    reference_reads: collections.Counter = dataclasses.field(default_factory=collections.Counter)


class UsageScan:
    """Maps each open to the skills of the tool that ran the session.

    Claude Code loads a skill by name: a Skill call or a slash command. Codex and pi load a skill by reading its SKILL.md,
    after a $name or /skill:name mention or on their own. One skill name counts once in each turn, so a mention and the
    read of any copy of that skill count as one open.
    """

    def __init__(self, skills, since):
        self.since = since
        self.uses = {skill.id: Use() for skill in skills}
        self.by_name = collections.defaultdict(list)
        self.by_file = collections.defaultdict(list)
        self.by_reference = collections.defaultdict(list)
        for skill in skills:
            for name in skill.names:
                self.by_name[name].append(skill)
            if skill.skill_file:
                self.by_file[skill.skill_file].append(skill)
            for path in skill.references:
                self.by_reference[path].append(skill)
        self.sessions = collections.Counter()
        self.seen = set()

    def scan(self, files):
        for tool, path in files:
            self.sessions[tool] += 1
            self.scan_session(tool, path)
        return self.uses

    def scan_session(self, tool, path):
        turn = {}
        self.cwd = os.path.realpath(session_cwd(path) or "/") + os.sep
        fallback_time = os.path.getmtime(path)
        for kind, text, stamp, repeated in events(path, self.seen):
            when = stamp or fallback_time
            if when < self.since:
                continue
            if kind == "user":
                turn = self.next_turn(turn, text, tool, path, repeated)
            self.count_event(turn, tool, kind, text, path, when, repeated)

    def next_turn(self, turn, text, tool, path, repeated):
        """A real reply rates the open skills and starts a new turn. A slash command starts a new turn without a rating.
        A repeated reply was rated in the session it came from."""
        if not text.lstrip().startswith(SYSTEM_TEXT):
            if not repeated:
                self.rate(turn, text, tool, path)
            return {}
        return {} if SLASH.search(text) else turn

    def count_event(self, turn, tool, kind, text, path, when, repeated):
        """A repeated event only rebuilds the open skills of the turn. Its open and its reads were counted in the session it came from."""
        for skill in self.opened(tool, kind, text):
            already_open = any(
                (skill.names[:1] and skill.names[:1] == open_skill.names[:1]) or skill.id == open_skill.id
                for open_skill in turn.values()
            )
            if not already_open:
                if not repeated:
                    self.count_open(skill, tool, path, when)
                turn[skill.id] = skill
        if kind == "call" and not repeated and not EDIT_CALL.search(text):
            self.count_references(tool, text)

    def count_open(self, skill, tool, path, when):
        use = self.uses[skill.id]
        use.opens += 1
        use.sessions.add(path)
        use.by_tool[tool] += 1
        use.last = max(use.last, when)

    def opened(self, tool, kind, text):
        if kind == "user":
            return self.own(self.mentioned_names(tool, text), tool)
        call = SKILL_CALL.match(text)
        if call:
            return self.own([call.group(1)], tool)
        if tool not in LOADS_BY_READING or EDIT_CALL.search(text):
            return []
        return self.read(markdown_paths(text), tool)

    def mentioned_names(self, tool, text):
        """Skill names that a user message starts: a Claude Code slash command, a Codex $name, or a pi /skill:name or its expanded block."""
        if text.startswith("Base directory for this skill"):
            return []
        if tool == "claude":
            return SLASH.findall(text)
        if tool == "codex":
            return CODEX_MENTION.findall(text)
        expanded = PI_EXPANDED.findall(text)
        return expanded + PI_MENTION.findall(PI_EXPANDED.sub(" ", text))

    def own(self, names, tool):
        """A name only starts a skill that the same tool installed. A project skill counts only in a session inside its project.
        When a personal skill and a project skill share the name, the personal one wins, as in Claude Code."""
        found = []
        for name in names:
            matches = [skill for skill in self.by_name.get(name, []) if skill.tool == tool and self.cwd.startswith(skill.project_root)]
            if matches:
                found.append(min(matches, key=precedence))
        return unique(found)

    def read(self, paths, tool):
        """A read of SKILL.md opens that skill. When only another tool installed the file, the read still counts as use of that copy."""
        skills = [skill for path in paths for skill in self.by_file.get(path, [])]
        own = [skill for skill in skills if skill.tool == tool]
        return unique(own or skills)

    def count_references(self, tool, text):
        for path in markdown_paths(text):
            candidates = self.by_reference.get(path, [])
            own = [skill for skill in candidates if skill.tool == tool]
            for skill in unique(own or candidates):
                self.uses[skill.id].reference_reads[path] += 1

    def rate(self, turn, reply, tool, path):
        """The first real user message after an open tells whether the skill output was taken or corrected."""
        outcome = classify(reply)
        if outcome is None:
            return
        for skill_id in turn:
            use = self.uses[skill_id]
            setattr(use, outcome, getattr(use, outcome) + 1)
            if outcome == "corrections":
                use.samples = (use.samples + [f"{resume_command(tool, path)}: {' '.join(reply.split())[:120]}"])[:5]


def precedence(skill):
    """The copy a tool runs when several share a name: a personal copy first, in inventory order, then the nearest project."""
    return (bool(skill.project_root), -len(skill.project_root))


def classify(reply):
    """The Use field that this reply adds to, or None for a neutral reply."""
    if INTERRUPT.match(reply):
        return "interrupts"
    if reply == REJECTED:
        return "rejections"
    if CORRECTION.search(reply):
        return "corrections"
    if ACCEPT.search(reply):
        return "accepts"
    return None


def unique(skills):
    return list({skill.id: skill for skill in skills}.values())


def markdown_paths(text):
    """Absolute .md paths in a tool call, with ~ expanded and symlinks resolved."""
    found = set()
    for match in MARKDOWN_PATH.findall(text.replace("\\/", "/")):
        found.add(real_path(os.path.expanduser(match)))
    return found


@functools.lru_cache(maxsize=None)
def real_path(path):
    return os.path.realpath(path)
