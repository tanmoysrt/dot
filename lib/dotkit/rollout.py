import argparse
import datetime
import fcntl
import json
import os
import re
import sys
import tempfile

DIRECTORY = ".tmp/rollouts"
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
STATUSES = ("pending", "running", "done", "failed", "skipped")


def add_rollout(commands):
    rollout = commands.add_parser("rollout", help="Track a rollout over many targets in batches, with a health gate between batches.")
    actions = rollout.add_subparsers(dest="action", required=True)

    add = actions.add_parser("add", help="Add targets as pending. Targets already in the rollout keep their status.")
    add.add_argument("name", help="Rollout name, such as nginx-proxies.")
    add.add_argument("targets", nargs="+", help="Target names, or - to read one per line from stdin.")
    add.set_defaults(run=lambda args: locked(args.name, lambda rollout: rollout.add(read_targets(args.targets))))

    batch = actions.add_parser("next", help="Start the next batch of pending targets. Refuses while a target is still running.")
    batch.add_argument("name")
    batch.add_argument("--batch", type=positive, default=5, help="Targets in one batch.")
    batch.add_argument("--max-failed", type=int, help="Refuse to start a batch when this many targets failed.")
    batch.set_defaults(run=lambda args: locked(args.name, lambda rollout: rollout.next(args.batch, args.max_failed)))

    mark = actions.add_parser("mark", help="Set the status of targets after their health check.")
    mark.add_argument("name")
    mark.add_argument("status", choices=STATUSES)
    mark.add_argument("targets", nargs="+")
    mark.add_argument("--note", default="", help="Why, such as the error of a failed target.")
    mark.set_defaults(run=lambda args: locked(args.name, lambda rollout: rollout.mark(args.status, args.targets, args.note)))

    status = actions.add_parser("status", help="Print counts, running targets and each failed or skipped target with its note.")
    status.add_argument("name")
    status.set_defaults(run=lambda args: locked(args.name, lambda rollout: rollout.status()))


def locked(name, action):
    """Two agents or shells can run rollout commands at the same time. The lock keeps one from starting the same targets or losing a mark of the other."""
    valid_name(name)
    os.makedirs(DIRECTORY, exist_ok=True)
    with open(os.path.join(DIRECTORY, f"{name}.lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return action(Rollout(name))


class Rollout:
    """The state of one rollout in .tmp/rollouts/<name>.json. Each command reads and writes the whole file, so a rollout continues after a break."""

    def __init__(self, name):
        valid_name(name)
        self.path = os.path.join(DIRECTORY, f"{name}.json")
        self.targets = self.load()

    def add(self, names):
        added = [name for name in dict.fromkeys(names) if name not in self.targets]
        for name in added:
            self.targets[name] = {"status": "pending", "note": "", "updated": now()}
        self.save()
        print(f"Added {len(added)}, {len(self.targets)} in total. {self.path}")

    def next(self, size, max_failed):
        running = self.with_status("running")
        if running:
            print(f"Still running: {', '.join(running)}. Check their health, then mark them done or failed.")
            return 1
        failed = self.with_status("failed")
        if max_failed is not None and len(failed) >= max_failed:
            print(f"Stopped: {len(failed)} failed (limit {max_failed}). Fix or skip them first.")
            return 1
        batch = self.with_status("pending")[:size]
        if not batch:
            print("No pending targets.")
            return self.status()
        self.mark("running", batch, "")
        print("\n".join(batch))

    def mark(self, status, names, note):
        unknown = [name for name in names if name not in self.targets]
        if unknown:
            print(f"Not in the rollout: {', '.join(unknown)}")
            return 1
        for name in names:
            self.targets[name] = {"status": status, "note": note, "updated": now()}
        self.save()

    def status(self):
        if not self.targets:
            print(f"No rollout at {self.path}")
            return 1
        print("  ".join(f"{status} {len(self.with_status(status))}" for status in STATUSES) + f"  total {len(self.targets)}")
        for status in ("running", "failed", "skipped"):
            for name in self.with_status(status):
                note = self.targets[name]["note"]
                print(f"  {status:<8} {name}{'  ' + note if note else ''}")

    def with_status(self, status):
        return [name for name, state in self.targets.items() if state["status"] == status]

    def load(self):
        if not os.path.exists(self.path):
            return {}
        with open(self.path) as file:
            return json.load(file)

    def save(self):
        folder = os.path.dirname(self.path)
        os.makedirs(folder, exist_ok=True)
        descriptor, temp_path = tempfile.mkstemp(dir=folder, prefix=".rollout-", suffix=".tmp")
        try:
            with os.fdopen(descriptor, "w") as file:
                json.dump(self.targets, file, indent=1)
            os.replace(temp_path, self.path)
        except BaseException:
            os.unlink(temp_path)
            raise


def valid_name(name):
    if not NAME.match(name):
        raise SystemExit(f"name {name!r} must be a plain name, such as nginx-proxies")


def read_targets(values):
    if values == ["-"]:
        return [line.strip() for line in sys.stdin if line.strip()]
    return values


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return number


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")
