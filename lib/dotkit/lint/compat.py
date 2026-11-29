import re

from dotkit.lint import CODE, Finding

PATTERNS = [
    ("compat", re.compile(r"backwards?[ _-]?compat|compatib(le|ility) with (old|older|previous)|for compat", re.I)),
    ("legacy", re.compile(r"\blegacy\b|\b\w*_legacy\b|\blegacy_\w+", re.I)),
    ("deprecated", re.compile(r"deprecat", re.I)),
    ("old-path", re.compile(r"\b(old|older|previous) (clients?|hosts?|data|format|versions?|api|behaviou?r|records?)\b", re.I)),
    ("old-name", re.compile(r"\b\w+_old\b|\bold_\w+\b")),
    ("fallback", re.compile(r"fall ?back", re.I)),
    ("shim", re.compile(r"\bshim\b|\balias for\b|\bkept for\b", re.I)),
    ("remove-later", re.compile(r"remove (this )?(after|once|when|later)|TODO.*remov", re.I)),
]
PATCH_FILES = ("patches.txt",)


class CompatLint:
    """Shims, fallbacks, aliases, migrations and comments that exist only for old code or old data."""

    def __init__(self, diff):
        self.diff = diff

    def findings(self):
        for line in self.diff.lines(CODE + (".md", ".json", ".yaml", ".yml", ".toml")):
            for rule, pattern in PATTERNS:
                if pattern.search(line.text):
                    yield Finding(line.path, line.number, rule, line.text.strip()[:90])
                    break
        for line in self.diff.lines(PATCH_FILES):
            if line.text.strip() and not line.text.startswith(("#", "[")):
                yield Finding(line.path, line.number, "patch", f"migration patch: {line.text.strip()}")
