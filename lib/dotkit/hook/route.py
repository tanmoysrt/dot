"""Point the agent to the dot skill whose trigger words a prompt uses, when the session has not loaded that skill yet."""
import json
import re
import sys

from dotkit.skills import SkillIndex

QUOTED = re.compile(r'"([^"]+)"')
SKILL_NAME = re.compile(r'"skill":\s*"(?:dot:)?([a-z0-9-]+)"')
SLASH_NAME = re.compile(r"<command-name>/dot:([a-z0-9-]+)")
PASTED = re.compile(r"<pasted_content[^>]*>.*?</pasted_content[^>]*>", re.S)
# Trigger words that past prompts also used for other kinds of requests, such as "show me changes per group" or "keep doing"
# to mean "continue".
NOISY = {"show me", "show it", "rename", "better name", "next", "go", "commit", "keep doing", "trim", "preview"}


def route_hook(root):
    request = json.load(sys.stdin)
    hint = Router(root).hint(request.get("prompt") or "", loaded_skills(request.get("transcript_path")))
    if hint:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": hint}}))


class Router:
    def __init__(self, root):
        self.triggers = {skill.name: triggers(skill.description) for skill in SkillIndex(root).skills if not skill.slash_only}

    def hint(self, prompt, loaded):
        found = [(name, phrase) for name, phrase in self.matches(prompt) if name not in loaded]
        if not found:
            return ""
        names = ", ".join(f'dot:{name} ("{phrase}")' for name, phrase in found)
        return f"This prompt matches {names}. Load it with the Skill tool before you act, unless it does not fit the request."

    def matches(self, prompt):
        """The first trigger phrase of each skill that the prompt contains, as a whole phrase. Pasted text does not count."""
        text = " ".join(PASTED.sub(" ", prompt).lower().split())
        found = []
        for name, phrases in self.triggers.items():
            phrase = next((phrase for phrase in phrases if contains(text, phrase)), None)
            if phrase:
                found.append((name, phrase))
        return found


def triggers(description):
    """The quoted phrases after "Use for" in a skill description, without slash commands and noisy phrases."""
    if "Use for" not in description:
        return []
    use = description.split("Use for", 1)[1].split(" Not for ")[0]
    phrases = [phrase.lower() for phrase in QUOTED.findall(use)]
    return [phrase for phrase in phrases if not phrase.startswith("/") and phrase not in NOISY]


def contains(text, phrase):
    return re.search(r"(?<![\w-])" + re.escape(phrase) + r"(?![\w-])", text) is not None


def loaded_skills(transcript_path):
    """dot skills that the session loaded, by a Skill call or a slash command. Only lines that can hold one are parsed."""
    if not transcript_path:
        return set()
    try:
        with open(transcript_path, errors="ignore") as file:
            return {name for line in file for name in skill_names(line)}
    except OSError:
        return set()


def skill_names(line):
    names = SKILL_NAME.findall(line) if '"Skill"' in line else []
    return names + (SLASH_NAME.findall(line) if "<command-name>/dot:" in line else [])
