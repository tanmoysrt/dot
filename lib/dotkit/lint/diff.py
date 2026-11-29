import os
import re
import subprocess

SKIP = re.compile(r"(^|/)(vendor|node_modules|dist|build|\.git)/|\.min\.(js|css)$|_pb2\.py$|\.pb\.go$|(^|/)package-lock\.json$")
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


class ChangedLine:
    def __init__(self, path, number, text):
        self.path = path
        self.number = number
        self.text = text


class Diff:
    """The lines to check: added lines of the diff, or every line of the given files."""

    def __init__(self, base=None, all_files=False, paths=None):
        self.cache = {}
        if paths:
            self.changed = {path: None for path in paths}
        elif all_files:
            self.changed = {path: None for path in git("ls-files").splitlines()}
        else:
            self.changed = self.read_diff(base)

    def lines(self, suffixes):
        for path, numbers in self.changed.items():
            if not path.endswith(suffixes) or SKIP.search(path) or not os.path.isfile(path):
                continue
            content = self.file_lines(path)
            wanted = numbers if numbers is not None else range(1, len(content) + 1)
            for number in sorted(wanted):
                if number <= len(content):
                    yield ChangedLine(path, number, content[number - 1])

    def paths(self, suffixes):
        return [path for path in self.changed if path.endswith(suffixes) and not SKIP.search(path) and os.path.isfile(path)]

    def file_lines(self, path):
        if path not in self.cache:
            with open(path, errors="replace") as file:
                self.cache[path] = file.read().splitlines()
        return self.cache[path]

    def read_diff(self, base):
        has_head = bool(git("rev-parse", "--verify", "--quiet", "HEAD").strip())
        if not has_head:
            files = git("ls-files").splitlines() + untracked()
            return {path: None for path in files}
        reference = git("merge-base", base, "HEAD").strip() if base else "HEAD"
        changed = parse_diff(git("diff", "-U0", "--no-color", "--no-ext-diff", reference))
        for path in untracked():
            changed[path] = None
        return changed


def parse_diff(text):
    changed, path = {}, None
    for line in text.splitlines():
        if line.startswith("+++ "):
            path = None if line.endswith("/dev/null") else line[6:]
            if path:
                changed.setdefault(path, set())
        elif path and (match := HUNK.match(line)):
            start, count = int(match.group(1)), int(match.group(2) or 1)
            changed[path].update(range(start, start + count))
    return changed


def untracked():
    return git("ls-files", "--others", "--exclude-standard").splitlines()


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout
