"""Point the agent to the dot skill whose trigger words a prompt uses, when the session has not loaded that skill yet."""
import json
import re
import sys

from dotkit.skills import SkillIndex

QUOTED = re.compile(r'"([^"]+)"')
SLASH_NAME = re.compile(r"<command-name>/dot:([a-z0-9-]+)")
# Text that a compaction line holds. is_compaction checks the parsed entry, since a message can also hold this text.
COMPACTED = '"compact_boundary"'
PASTED = re.compile(r"<pasted_content[^>]*>.*?</pasted_content[^>]*>", re.S)
# Trigger words that past prompts also used for other kinds of requests, such as "show me changes per group", "keep doing"
# to mean "continue", or "what is MT/s" as a quick question. They stay in the descriptions for the model to read.
NOISY = {"show me", "show it", "rename", "better name", "next", "go", "commit", "keep doing", "trim", "preview", "what is x", "tell me how we do x"}
NEGATIONS = {"no", "dont", "don't", "not", "without", "bypass", "skip", "remove", "never"}
PLACEHOLDERS = {"x", "<link>"}
GAP_WORDS = 2
SENTENCE_WORD = r"[^\s.!?]+"


def route_hook(root):
    request = json.load(sys.stdin)
    hint = Router(root).hint(request.get("prompt") or "", loaded_skills(request.get("transcript_path")))
    if hint:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": hint}}))


class Router:
    def __init__(self, root):
        self.triggers = {skill.name: triggers(skill.description) for skill in SkillIndex(root).skills if not skill.slash_only}
        self.patterns = {name: [(phrase, phrase_pattern(phrase)) for phrase in phrases] for name, phrases in self.triggers.items()}

    def hint(self, prompt, loaded):
        found = [(name, phrase) for name, phrase in self.matches(prompt) if name not in loaded]
        if not found:
            return ""
        names = ", ".join(f'dot:{name} ("{phrase}")' for name, phrase in found)
        return (f"This prompt matches {names}. Load it with the Skill tool before you act, unless it does not fit the request. "
                "Use it instead of any other skill that also fits, including built-in and Anthropic skills.")

    def matches(self, prompt):
        """The first trigger phrase of each skill that the prompt contains. Pasted text does not count."""
        text = " ".join(PASTED.sub(" ", prompt).lower().split())
        found = []
        for name, patterns in self.patterns.items():
            phrase = next((phrase for phrase, pattern in patterns if is_asked(text, phrase, pattern)), None)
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


def phrase_pattern(phrase):
    """The words in order, with up to 2 other words between them and an optional plural s. A placeholder such as x
    stands for 1 to 6 words, with no gap next to it. A gap or a placeholder does not cross the end of a sentence."""
    words = phrase.split()
    pattern = ""
    for index, word in enumerate(words):
        if index:
            next_to_placeholder = word in PLACEHOLDERS or words[index - 1] in PLACEHOLDERS
            pattern += r"\s+" if next_to_placeholder else r"\s+(?:%s\s+){0,%d}" % (SENTENCE_WORD, GAP_WORDS)
        pattern += r"(?:%s\s+){0,5}%s" % (SENTENCE_WORD, SENTENCE_WORD) if word in PLACEHOLDERS else re.escape(word) + "s?"
    return re.compile(r"(?<![\w-])" + pattern + r"(?![\w-])")


def is_asked(text, phrase, pattern):
    """True when one match of the phrase is not negated. A negation counts in the 3 words before the match, inside the
    same clause, and in the words between the phrase words: "do not make a mockup", "raise no pr", but not "dont wait, raise pr"."""
    phrase_words = set(phrase.split())
    for match in pattern.finditer(text):
        clause = re.split(r"[,.;:!?]", text[:match.start()])[-1]
        around = set(clause.split()[-3:]) | (set(match.group(0).split()) - phrase_words)
        if not around & NEGATIONS:
            return True
    return False


def loaded_skills(transcript_path):
    """dot skills whose text is in the context: loaded by a Skill call or a slash command since the last compaction. Only
    lines that can hold one are parsed."""
    if not transcript_path:
        return set()
    loaded = set()
    try:
        with open(transcript_path, errors="ignore") as file:
            for line in file:
                loaded = set() if is_compaction(line) else loaded | set(skill_names(line))
    except OSError:
        return set()
    return loaded


def is_compaction(line):
    """True for the transcript line that a compaction writes. Skill text from the lines above it is not in the context."""
    if COMPACTED not in line:
        return False
    entry = parse(line)
    return entry.get("type") == "system" and entry.get("subtype") == "compact_boundary"


def parse(line):
    """The entry of a transcript line, or {} for a line that is cut, such as the last line while it is written."""
    try:
        return json.loads(line)
    except ValueError:
        return {}


def skill_names(line):
    """Only dot: names from Skill calls or user slash commands count. Tool results and quoted text do not."""
    if '"Skill"' not in line and "<command-name>/dot:" not in line:
        return []
    entry = parse(line)
    content = (entry.get("message") or {}).get("content")
    if entry.get("type") == "assistant" and isinstance(content, list):
        names = [
            (part.get("input") or {}).get("skill", "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Skill"
        ]
        return [skill[4:] for skill in names if isinstance(skill, str) and skill.startswith("dot:")]
    if entry.get("type") == "user":
        if isinstance(content, str):
            return SLASH_NAME.findall(content)
        if isinstance(content, list):
            texts = [part.get("text", "") for part in content if isinstance(part, dict) and part.get("type") == "text"]
            return SLASH_NAME.findall(" ".join(texts))
    return []
