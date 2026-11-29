import datetime
import os
import subprocess

RUBRIC = """Review a code change as a strict staff engineer. Read the change, then read the code around it.
Report only real problems: bugs, races, data loss, security holes, broken contracts, wrong error handling, and code that does not follow the existing pattern.
For each finding give: priority (P0 to P3), file:line, the problem, the fix. 3 lines or fewer each. Most severe first.
Do not report style nits, missing tests or missing comments. If there are no problems, say "No findings."
Do not edit files."""
TIMEOUT = 1800


class CodexReview:
    """Runs `codex exec` read-only, with stdin closed so it never waits for input, and saves the final answer."""

    def __init__(self, model, effort, directory=".tmp/reviews"):
        self.model = model
        self.effort = effort
        self.directory = directory

    def run(self, base, commit, focus):
        os.makedirs(self.directory, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        path = os.path.join(self.directory, f"{stamp}-{os.getpid()}-{self.model}.md")
        prompt = f"{RUBRIC}\n\nThe change: {target(base, commit)}" + (f"\nFocus: {focus}" if focus else "")
        command = [
            "codex", "exec", "-m", self.model, "-c", f"model_reasoning_effort={self.effort}",
            "-s", "read-only", "--skip-git-repo-check", "--ephemeral", "--color", "never", "-o", path, prompt,
        ]
        print(f"Reviewing with {self.model} ({self.effort}): {target(base, commit)}", flush=True)
        try:
            result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            print(f"Codex did not finish in {TIMEOUT // 60} minutes.")
            return 1
        if result.returncode != 0 or not os.path.exists(path):
            print(result.stderr[-3000:] or result.stdout[-3000:])
            return result.returncode or 1
        with open(path) as file:
            print(file.read().strip())
        print(f"\nSaved to {path}")


def target(base, commit):
    if base:
        return f"the branch diff, from `git diff $(git merge-base {base} HEAD)` (includes uncommitted work)."
    if commit:
        return f"one commit, from `git show {commit}`."
    return "the uncommitted work, from `git diff HEAD` and the untracked files in `git status --short`."
