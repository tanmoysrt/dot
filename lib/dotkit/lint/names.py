import re

from dotkit.lint import CODE, Finding
from dotkit.words import ABBREVIATIONS, split_identifier

DEFINITIONS = {
    ".py": re.compile(r"^\s*(?:def|class)\s+(\w+)|^\s*(\w+)\s*(?::[^=]+)?=(?!=)|\bfor\s+(\w+)\s+in\b"),
    ".go": re.compile(r"^\s*func\s+(?:\([^)]*\)\s*)?(\w+)|^\s*(?:var|const|type)\s+(\w+)|(\w+)\s*:=|^\s+(\w+)\s+[\w.*\[\]]+\s*(?:`|$)"),
    ".js": re.compile(r"\b(?:const|let|var|function|class)\s+(\w+)|^\s*(\w+)\s*\([^)]*\)\s*\{"),
}
IDIOMS = {
    ".py": {"self", "cls", "args", "kwargs", "_", "i", "j", "k", "db", "env"},
    ".go": {"ctx", "err", "ok", "wg", "mu", "i", "j", "k", "_", "t", "b", "db", "id", "tx"},
    ".js": {"i", "j", "k", "_", "e", "el", "db", "id", "props", "emit"},
}
GENERIC = {
    "data", "info", "item", "items", "obj", "object", "thing", "stuff", "value", "values", "result", "results",
    "temp", "tmp", "record", "records", "handle", "handler", "process", "manager", "helper", "helpers", "util",
    "utils", "misc", "do", "run", "execute", "perform", "set", "get", "update", "new", "my", "the",
}


class NameLint:
    """New names that use abbreviations, single letters or only generic words."""

    def __init__(self, diff, allowed):
        self.diff = diff
        self.allowed = set(allowed)

    def findings(self):
        for line in self.diff.lines(CODE):
            family = language(line.path)
            for name in defined_names(DEFINITIONS[family], line.text):
                problem = self.problem(name, family)
                if problem:
                    yield Finding(line.path, line.number, "name", f"{name}: {problem}")

    def problem(self, name, family):
        if name in self.allowed or name in IDIOMS[family] or name.isupper() or name.startswith("__"):
            return None
        words = split_identifier(name)
        if len(name.strip("_")) == 1:
            return "single letter, use a word"
        short = [f"{word} -> {ABBREVIATIONS[word]}" for word in words if word in ABBREVIATIONS and word not in IDIOMS[family]]
        if short:
            return "abbreviation " + ", ".join(short)
        if words and all(word in GENERIC for word in words):
            return "generic name, say what it holds or does"
        return None


def defined_names(pattern, text):
    for match in pattern.finditer(text):
        for name in match.groups():
            if name:
                yield name


def language(path):
    if path.endswith(".py"):
        return ".py"
    if path.endswith(".go"):
        return ".go"
    return ".js"
