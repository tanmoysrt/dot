import datetime
import os
import re

KINDS = ("hypothesis", "test", "result", "change", "decision", "note")
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


class AppendLog:
    """A Markdown log that only grows. Earlier entries are never changed."""

    def __init__(self, name, directory=".tmp/logs"):
        if not NAME.match(name):
            raise SystemExit(f"log name {name!r} must be a plain name, such as build-slowdown")
        self.path = os.path.join(directory, f"{name}.md")

    def run(self, entry, kind):
        if entry is None:
            return self.show()
        return self.append(entry, kind)

    def show(self):
        if not os.path.exists(self.path):
            print(f"No log at {self.path}")
            return 1
        with open(self.path) as file:
            print(file.read(), end="")

    def append(self, entry, kind):
        if kind not in KINDS:
            print(f"Unknown kind {kind!r}. Use one of: {', '.join(KINDS)}")
            return 2
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(self.path, "a") as file:
            file.write(f"- {stamp} **{kind}**: {entry.strip()}\n")
        print(self.path)
