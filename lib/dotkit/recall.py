import datetime
import os
import re

from dotkit.sessions import TOOLS, cwd_of, message_of, read_entries, resume_command, session_files, session_id, text_of

NOISE = re.compile(r"<(system-reminder|ide_[a-z_]+|local-command-[a-z]+|command-[a-z]+)>.*?</\1>", re.S)
EXCERPT = 160


def add_recall(commands):
    recall = commands.add_parser("recall", help="Find past Claude Code, Codex and pi sessions whose messages contain all the words.")
    recall.add_argument("words", nargs="+", help="Words that must all appear in the session, case ignored.")
    recall.add_argument("--days", type=int, default=30, help="Look back this many days.")
    recall.add_argument("--limit", type=int, default=8, help="Most sessions to show.")
    recall.add_argument("--tool", choices=TOOLS, help="Search one tool only.")
    recall.set_defaults(run=lambda args: Recall(args.days, args.tool).report(args.words, args.limit))


class Recall:
    """Searches the session files that each agent keeps on disk, newest first."""

    def __init__(self, days, tool):
        self.days = days
        self.tools = [tool] if tool else TOOLS

    def report(self, words, limit):
        words = [word.lower() for word in words]
        found = 0
        for tool, path in session_files(self.days, self.tools, skip_scratch=False):
            session = Session(tool, path)
            if not session.matches(words):
                continue
            found += 1
            stamp = datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M")
            print(f"{stamp}  {resume_command(tool, path)}  {session.cwd}")
            print(f"  file: {path}")
            print(f"  first: {clip(session.first_request())}")
            for role, excerpt in session.excerpts(words, 3):
                print(f"  {role}: {excerpt}")
            print()
            if found == limit:
                break
        if not found:
            print("No session has all the words. Try fewer words, other words or more --days.")
            return 1

class Session:
    """The user and assistant text of one session file, in one shape for all three tools."""

    def __init__(self, tool, path):
        self.id = session_id(tool, path)
        entries = list(read_entries(path))
        self.cwd = next(filter(None, map(cwd_of, entries)), "")
        self.messages = [message for message in map(read_message, entries) if message]

    def matches(self, words):
        text = " ".join(text for _, text in self.messages).lower()
        return all(word in text for word in words)

    def first_request(self):
        return next((text for role, text in self.messages if role == "user"), "")

    def excerpts(self, words, count):
        found = []
        for role, text in self.messages:
            lower = text.lower()
            hits = [lower.find(word) for word in words if word in lower]
            if hits:
                start = max(0, min(hits) - EXCERPT // 3)
                found.append((len(hits), role, clip(text[start:start + EXCERPT])))
        found.sort(key=lambda item: -item[0])
        return [(role, excerpt) for _, role, excerpt in found[:count]]


def read_message(entry):
    """Return (role, text) for a user or assistant message of Claude Code, Codex or pi, else None."""
    message = message_of(entry)
    if message.get("role") not in ("user", "assistant") or entry.get("isMeta"):
        return None
    text = NOISE.sub(" ", text_of(message.get("content"))).strip()
    if not text or text.startswith(("<environment_context>", "# AGENTS.md instructions", "This session is being continued", "Base directory for this skill")):
        return None
    return message["role"], text


def clip(text):
    text = " ".join(text.split())
    return text if len(text) <= EXCERPT else text[: EXCERPT - 3] + "..."
