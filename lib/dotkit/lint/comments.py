import re

from dotkit.lint import CODE, Finding
from dotkit.words import split_identifier

HASH = (".py",)
TOP_ALLOWED = re.compile(r"^(#!|# -\*-|//go:build|// \+build|# type:|// @ts-)|copyright|license|spdx", re.I)
HISTORY = re.compile(
    r"\b(previously|used to|no longer|now we|we now|changed to|instead of the old|old (code|way|behaviou?r|version)"
    r"|legacy|backward|for compat|fix(ed)? for|workaround|hack|was added|we added|added to)\b", re.I)
CODE_LIKE = re.compile(r"(^\s*(return|import|from|if|for|def|func|const|let|var)\b.*)|[;{}]\s*$|\)\s*$|^\s*\w+(\.\w+)* = ")
STOP_WORDS = {"the", "and", "for", "with", "this", "that", "from", "into", "then", "when", "of", "to", "a", "an", "is", "it"}
LONG_BLOCK = 2


class CommentLint:
    """Comments that narrate the change, repeat the code, sit at the top of a file or run too long."""

    def __init__(self, diff):
        self.diff = diff

    def findings(self):
        for line in self.diff.lines(CODE):
            text = comment_text(line.path, line.text)
            if text is None:
                continue
            yield from self.check(line, text)
        yield from self.long_blocks()
        yield from self.long_docstrings()

    def check(self, line, text):
        if line.number <= 3 and not TOP_ALLOWED.search(line.text):
            yield Finding(line.path, line.number, "top-comment", "comment at the top of the file")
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

    def long_blocks(self):
        run = []
        for line in self.diff.lines(CODE):
            is_comment = comment_text(line.path, line.text) is not None
            if is_comment and run and run[-1].path == line.path and run[-1].number == line.number - 1:
                run.append(line)
                continue
            yield from block_finding(run)
            run = [line] if is_comment else []
        yield from block_finding(run)

    def long_docstrings(self):
        for line in self.diff.lines(HASH):
            stripped = line.text.strip()
            if stripped.startswith(('"""', "'''")) and not (len(stripped) > 3 and stripped.endswith(stripped[:3])):
                yield Finding(line.path, line.number, "docstring", "docstring longer than one line")


def block_finding(run):
    if len(run) > LONG_BLOCK:
        yield Finding(run[0].path, run[0].number, "long", f"{len(run)}-line comment, keep 1 to 2 lines")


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
