"""Measure the route hook: for each dot skill, how often the hook named it, and how often the agent then loaded it in the
same turn. Only Claude Code runs the hook."""
import collections
import re

from dotkit.hook.handback import typed_prompt
from dotkit.sessions import is_seen, read_entries

HINT = "This prompt matches dot:"
HINTED_NAME = re.compile(r'dot:([a-z0-9-]+) \("')


class RouteScan:
    def __init__(self):
        self.hinted = collections.Counter()
        self.loaded = collections.Counter()

    def scan(self, files):
        seen = set()
        for tool, path in files:
            if tool == "claude":
                self.scan_session(path, seen)
        return self

    def scan_session(self, path, seen):
        """A hint stays open until the next typed prompt. A dot: Skill call in that time counts as a load after the hint.
        A forked or resumed session repeats its parent's entries: they rebuild the open hints but are counted once."""
        open_hints = set()
        for entry in read_entries(path):
            repeated = is_seen(entry, seen)
            if is_typed_prompt(entry):
                open_hints = set()
            names = hinted_names(entry) - open_hints
            open_hints |= names
            loads = skill_calls(entry) & open_hints
            open_hints -= loads
            if not repeated:
                self.hinted.update(names)
                self.loaded.update(loads)

    def report(self):
        if not self.hinted:
            print("Route hook: no hints in these sessions. The hook runs in Claude Code from dot 0.5.16.")
            return
        print(f"\nRoute hook: {sum(self.hinted.values())} hints, loaded after the hint {sum(self.loaded.values())}")
        print(f"{'skill':<24} {'hints':>6} {'loaded':>7} {'share':>6}")
        for name, hints in self.hinted.most_common():
            print(f"{name:<24} {hints:>6} {self.loaded[name]:>7} {self.loaded[name] / hints:>6.0%}")


def hinted_names(entry):
    """The dot skills that the route hook named in this entry. Claude Code stores the hook output as an attachment.
    The same words in a tool result or a reply are not a hint."""
    attachment = entry.get("attachment") if entry.get("type") == "attachment" else None
    if not isinstance(attachment, dict) or attachment.get("hookEvent") != "UserPromptSubmit":
        return set()
    text = " ".join(map(str, attachment.get("content") or []))
    if HINT not in text:
        return set()
    return set(HINTED_NAME.findall("dot:" + text.split(HINT, 1)[1].split(". Load", 1)[0]))


def is_typed_prompt(entry):
    """A prompt that a person typed, a slash command included."""
    if entry.get("type") != "user" or entry.get("isMeta"):
        return False
    content = (entry.get("message") or {}).get("content")
    return bool(typed_prompt(content)) or (isinstance(content, str) and "<command-name>" in content)


def skill_calls(entry):
    """Names of the dot skills that one assistant entry loads with the Skill tool."""
    if entry.get("type") != "assistant":
        return set()
    parts = (entry.get("message") or {}).get("content") or []
    return {
        part["input"]["skill"][4:] for part in parts
        if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Skill"
        and str((part.get("input") or {}).get("skill", "")).startswith("dot:")
    }
