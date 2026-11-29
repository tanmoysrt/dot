"""Keep the ./.tmp scratch folder of the dot skills out of git, for this clone only."""
import os
import subprocess

PATTERN = ".tmp/"


def exclude_scratch():
    """Add .tmp/ to .git/info/exclude of the current repo. Outside a repo, do nothing."""
    git_directory = subprocess.run(["git", "rev-parse", "--git-common-dir"], capture_output=True, text=True)
    if git_directory.returncode != 0:
        return 0

    path = os.path.join(git_directory.stdout.strip(), "info", "exclude")
    content = read_text(path)
    if PATTERN in {line.rstrip("\r") for line in content.split("\n")}:
        return 0

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", newline="") as exclude:
        exclude.write(("" if content.endswith("\n") or not content else "\n") + PATTERN + "\n")
    return 0


def read_text(path):
    try:
        with open(path, newline="") as exclude:
            return exclude.read()
    except FileNotFoundError:
        return ""
