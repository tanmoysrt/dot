"""Replay past Claude Code prompts through the route hook and compare each match with the dot skill the agent loaded.
Run it before and after a change to trigger phrases, to see what the change does."""
import dataclasses
import re

from dotkit.hook.handback import typed_prompt
from dotkit.hook.route import SLASH_NAME, Router
from dotkit.sessions import is_seen, read_entries, session_files
from dotkit.skill_audit.routes import is_typed_prompt, skill_calls


@dataclasses.dataclass
class Turn:
    prompt: str
    slash: bool
    loaded_before: set
    loaded: list = dataclasses.field(default_factory=list)
    repeated: bool = False


class RouteReplay:
    """A first load is the turn in which the agent loads a dot skill for the first time in its session. The router should
    match it. A hint with no load is a match for a skill that the session never loaded before or in that turn."""

    def __init__(self, root):
        self.router = Router(root)
        self.prompts = 0
        self.sessions = 0
        self.first_loads = {"same": 0, "other": 0, "none": 0}
        self.misses = []
        self.unanswered = []

    def replay_days(self, days, show):
        files = [path for _, path in session_files(days, ["claude"])]
        seen = set()
        for path in files:
            self.replay_session(path, seen)
        self.report(days, show)

    def replay_session(self, path, seen):
        self.sessions += 1
        turn, loaded_so_far = None, set()
        for entry in read_entries(path):
            repeated = is_seen(entry, seen)
            if entry.get("type") == "system" and entry.get("subtype") == "compact_boundary":
                if turn:
                    self.count(turn)
                    turn = None
                loaded_so_far = set()
            elif is_typed_prompt(entry):
                if turn:
                    loaded_so_far |= self.count(turn)
                turn = new_turn(entry, loaded_so_far, repeated)
            elif turn:
                turn.loaded += sorted(skill_calls(entry))
        if turn:
            self.count(turn)

    def count(self, turn):
        """Count one finished turn and return the dot skills it loaded. A repeated turn from a fork only adds context."""
        if turn.repeated or turn.slash:
            return set(turn.loaded)
        self.prompts += 1
        matched = {name for name, _ in self.router.matches(turn.prompt)}
        self.count_first_load(turn, matched)
        unloaded = matched - turn.loaded_before
        if unloaded and not turn.loaded:
            self.unanswered.append((", ".join(sorted(unloaded)), turn.prompt))
        return set(turn.loaded)

    def count_first_load(self, turn, matched):
        first = next((name for name in turn.loaded if name not in turn.loaded_before), None)
        if not first:
            return
        outcome = "same" if first in matched else "other" if matched else "none"
        self.first_loads[outcome] += 1
        if outcome == "none":
            self.misses.append((first, turn.prompt))

    def report(self, days, show):
        first_total = sum(self.first_loads.values())
        print(f"Replayed {self.prompts} typed prompts from {self.sessions} Claude Code sessions of the last {days} days.")
        if first_total:
            same, other, none = (self.first_loads[outcome] for outcome in ("same", "other", "none"))
            print(f"First loads of a dot skill: {first_total}. The router matched the same skill in {same} ({same / first_total:.0%}), "
                  f"another skill in {other} and no skill in {none}.")
        print(f"Hints for a skill that the agent did not load: {len(self.unanswered)}.")
        print_samples("First loads with no match (the skill, then the prompt)", self.misses, show)
        print_samples("Hints with no load (the hint, then the prompt)", self.unanswered, show)


def new_turn(entry, loaded_before, repeated):
    """A slash command is a turn too. Its skill counts as loaded, but the router has nothing to match in it."""
    content = (entry.get("message") or {}).get("content")
    prompt = typed_prompt(content)
    slash = SLASH_NAME.findall(content) if isinstance(content, str) else []
    return Turn(prompt, slash=not prompt, loaded_before=set(loaded_before), loaded=slash, repeated=repeated)


def print_samples(title, samples, show):
    if not samples or not show:
        return
    print(f"\n{title}, the newest {min(show, len(samples))} of {len(samples)}:")
    for label, prompt in samples[:show]:
        one_line = re.sub(r"\s+", " ", prompt)
        print(f"  {label:<20} {one_line[:110]}")
