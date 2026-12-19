import datetime
import os
import re
import shutil
import subprocess

RUBRIC = """Review a code change as a strict staff engineer. Read the change, then read the code around it.
Report only real problems: bugs, races, data loss, security holes, broken contracts, wrong error handling, and code that does not follow the existing pattern.
For each finding give: priority (P0 to P3), file:line, the problem, the fix. 3 lines or fewer each. Most severe first.
Do not report style nits, missing tests or missing comments. If there are no problems, say "No findings."
Do not edit files."""
TEXT_RUBRIC = """Review the text of these files for a reader who wants very short, plain text in Simplified Technical English.
Report only concrete problems, most important first, as "file:line: problem -> rewrite":
unclear or wordy lines, rules that contradict each other, steps a reader would misread, missing facts.
No praise. If there are no problems, say "No findings."
Do not edit files."""
TIMEOUT = 1800
UNAVAILABLE = 3
LIMIT = re.compile(r"usage limit|rate limit|quota exceeded|401 unauthorized|not logged in", re.I)


def codex_problem():
    """Why Codex cannot run now, or None when it can."""
    if not shutil.which("codex"):
        return "codex is not installed"
    if os.environ.get("CODEX_API_KEY"):
        return None
    try:
        status = subprocess.run(["codex", "login", "status"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired:
        return "codex login status did not answer"
    return None if status.returncode == 0 else "codex is not logged in"


def skip(reason):
    print(f"Codex review skipped: {reason}. Finish with your own review and say that Codex did not run.")
    return UNAVAILABLE


class CodexReview:
    """Runs `codex exec` read-only, with stdin closed so it never waits for input, and saves the final answer."""

    def __init__(self, model, effort, directory=".tmp/reviews"):
        self.model = model
        self.effort = effort
        self.directory = directory

    def review(self, base, commit, focus, pull=None, text=None, rules=None):
        problem = codex_problem()
        if problem:
            return skip(problem)
        subject = f"the files {', '.join(text)}." if text else target(base, commit, pull)
        prompt = f"{TEXT_RUBRIC if text else RUBRIC}\n\nReview: {subject}"
        prompt += f"\nApply the rules in: {', '.join(rules)}" if rules else ""
        prompt += f"\nFocus only on: {focus}" if focus else ""
        print(f"Reviewing with {self.model} ({self.effort}): {subject}", flush=True)
        return self.ask(prompt)

    def ask(self, prompt):
        os.makedirs(self.directory, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        path = os.path.join(self.directory, f"{stamp}-{os.getpid()}-{self.model}.md")
        command = [
            "codex", "exec", "-m", self.model, "-c", f"model_reasoning_effort={self.effort}",
            "-s", "read-only", "--skip-git-repo-check", "--ephemeral", "--color", "never", "-o", path, prompt,
        ]
        try:
            finished = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            print(f"Codex did not finish in {TIMEOUT // 60} minutes.")
            return 1
        if finished.returncode == 0 and os.path.exists(path):
            with open(path) as file:
                print(file.read().strip())
            print(f"\nSaved to {path}")
            return 0
        return failure(finished)


def failure(finished):
    output = "\n".join(stream.strip() for stream in (finished.stderr, finished.stdout) if stream.strip())[-3000:]
    print(output)
    limit = LIMIT.search("\n".join(output.splitlines()[-5:]))
    return skip(limit.group(0)) if limit else finished.returncode or 1


def target(base, commit, pull):
    if pull:
        return f"pull request {pull}, from `gh pr view {pull}` and `gh pr diff {pull}`. Read the files at the head of the pull request with `gh api` if you need context."
    if base:
        return f"the branch diff, from `git diff $(git merge-base {base} HEAD)` (includes uncommitted work)."
    if commit:
        return f"one commit, from `git show {commit}`."
    return "the uncommitted work, from `git diff HEAD` and the untracked files in `git status --short`."
