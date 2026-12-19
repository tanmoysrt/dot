"""Measure the handback stop hook: how often it stopped a reply, what the agent did next, and what the user said next.
Only Claude Code runs the hook."""
import re

from dotkit.hook.handback import REASON, typed_prompt
from dotkit.sessions import is_seen, read_entries
from dotkit.skill_audit.routes import is_typed_prompt

STOP_FEEDBACK = "Stop hook feedback"
SAMPLES = 5


class HandbackScan:
    def __init__(self):
        self.stops = 0
        self.sessions = set()
        self.ran_tool = 0
        self.replied_only = 0
        self.next_prompts = []

    def scan(self, files):
        seen = set()
        for tool, path in files:
            if tool == "claude":
                self.scan_session(path, seen)
        return self

    def scan_session(self, path, seen):
        """After a stop, the assistant turn shows what the agent did. The next typed prompt shows what the user said."""
        waiting, replied = set(), False
        for entry in read_entries(path):
            repeated = is_seen(entry, seen)
            waiting, replied = self.follow(entry, path, waiting, replied, repeated)
        if "agent" in waiting and replied:
            self.replied_only += 1

    def follow(self, entry, path, waiting, replied, repeated):
        """Track one entry, and return (waiting, replied_without_tool)."""
        if is_handback_stop(entry):
            if "agent" in waiting and replied:
                self.replied_only += 1
            if not repeated:
                self.stops += 1
                self.sessions.add(path)
            return {"agent", "user"}, False
        if "agent" in waiting and entry.get("type") == "assistant":
            if has_tool_call(entry):
                if not repeated:
                    self.ran_tool += 1
                return waiting - {"agent"}, False
            return waiting, replied or not repeated
        if is_typed_prompt(entry):
            if "agent" in waiting and replied:
                self.replied_only += 1
            if "user" in waiting and not repeated:
                text = typed_prompt((entry.get("message") or {}).get("content"))
                if text:
                    self.next_prompts.append(text)
            return set(), False
        return waiting, replied

    def report(self):
        if not self.stops:
            print("\nStop hook: no stops in these sessions. The hook runs in Claude Code from dot 0.5.16.")
            return
        print(f"\nStop hook: {self.stops} stops in {len(self.sessions)} sessions. After the stop the agent ran a tool "
              f"{self.ran_tool} times and only replied {self.replied_only} times.")
        for prompt in self.next_prompts[-SAMPLES:]:
            one_line = re.sub(r"\s+", " ", prompt)
            print(f"  next prompt: {one_line[:110]}")


def is_handback_stop(entry):
    """Claude Code stores a stop as a meta user entry. Other stop hooks write the same header, so the reason must be ours."""
    content = (entry.get("message") or {}).get("content")
    text = content if isinstance(content, str) else ""
    return entry.get("type") == "user" and STOP_FEEDBACK in text and REASON[:40] in text


def has_tool_call(entry):
    parts = (entry.get("message") or {}).get("content") or []
    return any(isinstance(part, dict) and part.get("type") == "tool_use" for part in parts)
