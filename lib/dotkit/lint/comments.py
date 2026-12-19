import re

from dotkit.lint import CODE, Finding
from dotkit.words import split_identifier

HASH = (".py",)
HISTORY = re.compile(
    r"\b(previously|used to|no longer|now we|we now|changed to|instead of the old|old (code|way|behaviou?r|version)"
    r"|legacy|backward|for compat|fix(ed)? for|hack|was added|we added|added to)\b", re.I)
CODE_LIKE = re.compile(r"(^\s*(return|import|from|if|for|def|func|const|let|var)\b.*)|[;{}]\s*$|^\s*[\w.]+\([^)]*\)\s*$|^\s*\w+(\.\w+)* = ")
STOP_WORDS = {"the", "and", "for", "with", "this", "that", "from", "into", "then", "when", "of", "to", "a", "an", "is", "it"}
LARGE_BLOCK = 3
OPENS_BLOCK = ("{", ":", "(", "[")


class CommentLint:
    """Comments that narrate the change, repeat the code or are not set apart from the code above."""

    def __init__(self, diff):
        self.diff = diff

    def findings(self):
        for line in self.diff.lines(CODE):
            text = comment_text(line.path, line.text)
            if text is None:
                continue
            yield from self.check(line, text)
        yield from self.crowded_blocks()

    def check(self, line, text):
        if HISTORY.search(text):
            yield Finding(line.path, line.number, "history", f"explains the change or old code: {text[:60]}")
        if CODE_LIKE.search(text):
            yield Finding(line.path, line.number, "dead-code", "commented-out code")
        elif self.repeats_code(line, text):
            yield Finding(line.path, line.number, "obvious", f"repeats the next line: {text[:60]}")

    def repeats_code(self, line, text):
        words = {word for word in re.findall(r"[a-z]+", text.lower()) if len(word) > 2 and word not in STOP_WORDS}
        following = next_code_line(self.diff.file_lines(line.path), line.number)
        if len(words) < 2 or not following:
            return False
        code_words = {word for token in re.findall(r"\w+", following) for word in split_identifier(token)}
        return len(words & code_words) / len(words) >= 0.7

    def crowded_blocks(self):
        block = []
        for line in self.diff.lines(CODE):
            is_comment = comment_text(line.path, line.text) is not None
            if is_comment and block and block[-1].path == line.path and block[-1].number == line.number - 1:
                block.append(line)
                continue
            yield from self.spacing_finding(block)
            block = [line] if is_comment else []
        yield from self.spacing_finding(block)

    def spacing_finding(self, block):
        if len(block) < LARGE_BLOCK or block[0].number < 2:
            return
        above = self.diff.file_lines(block[0].path)[block[0].number - 2].strip()
        if above and not above.startswith("#!") and not above.endswith(OPENS_BLOCK) and comment_text(block[0].path, above) is None:
            yield Finding(block[0].path, block[0].number, "spacing", "add a blank line above this comment")


def comment_text(path, text):
    stripped = text.strip()
    marker = "#" if path.endswith(HASH) else "//"
    if stripped.startswith(marker):
        return stripped[len(marker):].strip()
    if not path.endswith(HASH) and stripped.startswith(("/*", "* ")):
        return stripped.lstrip("/* ").strip()
    return None


def next_code_line(lines, number):
    for text in lines[number:number + 5]:
        stripped = text.strip()
        if stripped and not stripped.startswith(("#", "//", "*", "/*")):
            return stripped
    return ""
