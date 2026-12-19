import re
import subprocess

PULL_NUMBER = re.compile(r"\(#(\d+)\)|Merge pull request #(\d+)")


class History:
    """The commits and pull requests that made a file or a line range what it is."""

    def __init__(self, target, limit):
        self.path, self.lines = parse_target(target)
        self.limit = limit

    def report(self):
        shas = self.blamed_shas() if self.lines else self.logged_shas()
        if not shas:
            print(f"No history for {self.path}")
            return 1
        commits = sorted((Commit(sha) for sha in shas[: self.limit]), key=lambda commit: commit.time)
        for commit in commits:
            pull = commit.pull_number()
            suffix = f"  PR #{pull}" if pull else ""
            print(f"{commit.summary}{suffix}")
        print("\nNext: `git show <sha>` for the diff, `gh pr view <n> --comments` for the discussion.")

    def blamed_shas(self):
        output = git("blame", "--line-porcelain", "-L", self.lines, "--", self.path)
        shas = [
            line.split()[0]
            for line in output.splitlines()
            if re.match(r"^[0-9a-f]{40} ", line) and not line.startswith("0" * 40 + " ")
        ]
        return unique(shas)

    def logged_shas(self):
        return git("log", "--follow", "--format=%H", "--", self.path).split()


class Commit:
    def __init__(self, sha):
        self.sha = sha
        time, _, self.summary = git("show", "-s", "--date=short", "--format=%at %h %ad %an  %s", sha).strip().partition(" ")
        self.time = int(time or 0)
        self.subject = self.summary.split("  ", 1)[-1]

    def pull_number(self):
        match = PULL_NUMBER.search(self.subject)
        if match:
            return match.group(1) or match.group(2)
        found = run(["gh", "api", f"repos/{{owner}}/{{repo}}/commits/{self.sha}/pulls", "--jq", ".[0].number"])
        return found.strip() or None


def parse_target(target):
    path, _, lines = target.partition(":")
    if lines and "-" not in lines and "," not in lines:
        lines = f"{lines},{lines}"
    return path, lines.replace("-", ",")


def git(*args):
    return run(["git", *args])


def run(command):
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def unique(items):
    return list(dict.fromkeys(items))
