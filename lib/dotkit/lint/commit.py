import re

from dotkit.lint import Finding

TYPES = "feat|fix|refactor|perf|docs|test|chore|build|ci|revert|style"
SUBJECT = re.compile(rf"^({TYPES})(\(([a-z0-9-]+)\))?!?: (.+)$")
# Attribution forms only: a co-author or session trailer, a "generated with" line, the robot mark or a session link.
# Words such as "session" or "claude" in a subject are normal text.
TRAILERS = re.compile(
    r"^\s*(co-authored-by|[\w-]*session[\w-]*)\s*:|\b(generated|made|written|created) (with|by)\b|🤖|claude\.ai/code",
    re.I,
)
MAX_SUBJECT = 72


class CommitLint:
    """Conventional commit subject in sentence case, and no AI or co-author lines."""

    def __init__(self, message, scopes, max_subject=MAX_SUBJECT):
        self.lines = message.strip().splitlines() or [""]
        self.scopes = scopes
        self.max_subject = max_subject

    def findings(self):
        subject = self.lines[0]
        match = SUBJECT.match(subject)
        if not match:
            yield Finding("message", 1, "format", f"use '<type>(<scope>): <Subject>', types: {TYPES}")
        else:
            yield from self.subject_findings(match)
        if len(subject) > self.max_subject:
            yield Finding("message", 1, "length", f"{len(subject)} characters, keep {self.max_subject} or fewer")
        for number, line in enumerate(self.lines, 1):
            if TRAILERS.search(line):
                yield Finding("message", number, "attribution", f"remove: {line.strip()}")

    def subject_findings(self, match):
        scope, text = match.group(3), match.group(4)
        if self.scopes and scope not in self.scopes:
            yield Finding("message", 1, "scope", f"scope {scope!r} is not one of {', '.join(self.scopes)}")
        if not text[:1].isupper():
            yield Finding("message", 1, "case", "start the subject with a capital letter")
        if text.endswith("."):
            yield Finding("message", 1, "period", "no period at the end of the subject")
