import re

from dotkit.lint import Finding

WORDS = {
    "utilize": "use", "utilise": "use", "leverage": "use", "facilitate": "help", "ensure": "make sure",
    "additionally": "also", "furthermore": "also", "moreover": "also", "commence": "start", "initiate": "start",
    "subsequently": "then", "prior to": "before", "in order to": "to", "due to the fact that": "because",
    "seamless": "", "seamlessly": "", "robust": "", "powerful": "", "cutting-edge": "", "comprehensive": "",
    "crucial": "", "delve": "", "streamline": "", "effortless": "", "very": "", "quite": "", "really": "",
    "basically": "", "simply": "", "just": "", "actually": "", "it is important to note": "",
}
WORD_PATTERN = re.compile(r"\b(" + "|".join(re.escape(word) for word in WORDS) + r")\b", re.I)
CONTRACTION = re.compile(r"\b\w+n't\b|\b(it|that|there|what|he|she|we|they|you|i)'(s|re|ll|ve|d|m)\b", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
SENTENCE = re.compile(r"[^.!?]+[.!?]")
MAX_WORDS = 25


class ProseLint:
    """Simplified Technical English checks for Markdown files and plain text."""

    def __init__(self, sources):
        self.sources = sources  # list of (path, lines, wanted line numbers or None)

    def findings(self):
        for path, lines, wanted in self.sources:
            yield from self.check_file(path, lines, wanted)

    def check_file(self, path, lines, wanted):
        in_code = False
        skip_until = frontmatter_end(lines)
        for number, text in enumerate(lines, 1):
            if number <= skip_until:
                continue
            if text.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code or (wanted is not None and number not in wanted):
                continue
            prose = re.sub(r"`[^`]*`|\"[^\"]*\"|\[([^\]]*)\]\([^)]*\)", r"\1", text)
            yield from line_findings(path, number, prose)
            if (path.endswith(".md") or path == "stdin") and is_wrapped(lines, number):
                yield Finding(path, number, "hard-wrap", "paragraph is split over lines, keep one paragraph on one line")


def line_findings(path, number, text):
    if "—" in text or " -- " in text:
        yield Finding(path, number, "em-dash", "use a period or a comma")
    if ";" in text and not text.lstrip().startswith(("|", "<")):
        yield Finding(path, number, "semicolon", "write two sentences")
    if "!" in re.sub(r"!\[", "", text):
        yield Finding(path, number, "exclamation", "remove it")
    if EMOJI.search(text):
        yield Finding(path, number, "emoji", "remove it")
    for match in WORD_PATTERN.finditer(text):
        better = WORDS[match.group(1).lower()]
        yield Finding(path, number, "word", f"{match.group(1)} -> {better or 'remove'}")
    for match in CONTRACTION.finditer(text):
        yield Finding(path, number, "contraction", match.group(0))
    for sentence in SENTENCE.findall(text):
        count = len(sentence.split())
        if count > MAX_WORDS:
            yield Finding(path, number, "long-sentence", f"{count} words, split it")


def frontmatter_end(lines):
    if not lines or lines[0].strip() != "---":
        return 0
    for number, text in enumerate(lines[1:], 2):
        if text.strip() == "---":
            return number
    return 0


def is_wrapped(lines, number):
    """True when this line and the next are both plain paragraph text."""
    if number >= len(lines):
        return False
    return is_paragraph(lines[number - 1]) and is_paragraph(lines[number])


def is_paragraph(text):
    stripped = text.strip()
    return bool(stripped) and not re.match(r"^([#>|*+-]|\d+\.|<|```|\s{4})", text) and not stripped.startswith(("- ", "|"))
