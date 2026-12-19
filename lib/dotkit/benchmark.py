"""Record benchmark numbers from any tool, outside the repo, and compare two results with an honest noise rule."""
import datetime
import json
import math
import os
import re
import statistics
import sys
import uuid

SCHEMA = 1
REQUIRED = ("label", "host", "metric", "unit", "better", "scope", "method", "samples")
TEXT_FIELDS = ("label", "host", "metric", "unit")
TOPIC = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
# Two results with a different metric, unit or direction never compare. A difference in the setup parts makes them measure
# different things too, unless the user changed that part on purpose.
FIXED = ("metric", "unit", "better")
SETUP = ("scope", "method", "environment")


def add_benchmark(commands):
    benchmark = commands.add_parser("benchmark", help="Record system benchmark results outside the repo, and compare them.")
    actions = benchmark.add_subparsers(dest="action", required=True)
    save = actions.add_parser("record", help="Check and save one result: one metric, one setup, all its samples.")
    save.add_argument("topic", help="Group of results, such as cpu-sha256 or vm-network.")
    save.add_argument("--file", default="-", help="The result as JSON, or - for stdin.")
    save.set_defaults(run=lambda args: ResultStore(args.topic).save(read_json(args.file)))
    show = actions.add_parser("show", help="List the saved results of a topic.")
    show.add_argument("topic")
    show.add_argument("--host")
    show.add_argument("--metric")
    show.set_defaults(run=lambda args: ResultStore(args.topic).show(args.host, args.metric))
    compare = actions.add_parser("compare", help="Compare two saved results and give a verdict.")
    compare.add_argument("topic")
    compare.add_argument("--before", required=True, help="Result ID.")
    compare.add_argument("--after", required=True, help="Result ID.")
    compare.add_argument("--changed", nargs="*", default=[], help="Fields changed on purpose, such as environment.bios_mode.")
    compare.set_defaults(run=lambda args: ResultStore(args.topic).compare(args.before, args.after, args.changed))


class ResultStore:
    """One JSONL file per topic in ${XDG_DATA_HOME:-~/.local/share}/dot/bench. It is outside every repo on purpose:
    results name hosts, and later sessions on any repo must find them."""

    def __init__(self, topic):
        if not TOPIC.match(topic):
            raise SystemExit(f"topic {topic!r} must be a plain name, such as cpu-sha256")
        root = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
        self.path = os.path.join(root, "dot", "bench", f"{topic}.jsonl")
        self.topic = topic

    def save(self, measurement):
        problems = measurement_problems(measurement)
        if problems:
            print("Not saved:\n" + "\n".join(f"  {problem}" for problem in problems))
            return 1
        measurement = {**measurement, "schema": SCHEMA, "id": uuid.uuid4().hex[:8], "time": utc_now(), "topic": self.topic}
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "a") as file:
            file.write(json.dumps(measurement) + "\n")
        print(f"Saved {measurement['id']} to {self.path}")

    def show(self, host=None, metric=None):
        measurements = [measurement for measurement in self.saved() if (not host or measurement["host"] == host) and (not metric or measurement["metric"] == metric)]
        if not measurements:
            print(f"No results at {self.path}")
            return 1
        print(f"{'id':<9} {'time':<17} {'host':<14} {'label':<20} {'metric':<22} {'median [range]':>24}  scope")
        for measurement in measurements:
            print(f"{measurement['id']:<9} {measurement['time'][:16]:<17} {measurement['host'][:14]:<14} {measurement['label'][:20]:<20} "
                  f"{measurement['metric'][:22]:<22} {summary(measurement):>24}  {json.dumps(measurement['scope'], sort_keys=True)}")

    def compare(self, before_id, after_id, changed):
        before, after = self.find(before_id), self.find(after_id)
        if not before or not after:
            print(f"No result {before_id if not before else after_id} in {self.path}")
            return 1
        differences = [field for field in differing_fields(before, after) if field in FIXED or not is_declared(field, changed)]
        print(f"{'':<8} {'median [range]':>26}")
        print(f"{'before':<8} {summary(before):>26}  {before['label']}")
        print(f"{'after':<8} {summary(after):>26}  {after['label']}")
        print(f"difference  {difference(before, after)}")
        print(f"verdict     {verdict(before, after, differences)}")
        for field in differences:
            print(f"  not the same: {field}")

    def find(self, measurement_id):
        return next((measurement for measurement in self.saved() if measurement["id"] == measurement_id), None)

    def saved(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path) as file:
            return [json.loads(line) for line in file if line.strip()]


def measurement_problems(measurement):
    """What makes a result unusable for a later comparison."""
    if not isinstance(measurement, dict):
        return ["result must be a JSON object"]
    method = measurement.get("method")
    checks = {
        "samples must be a list of finite numbers, one for each measured run": has_samples(measurement),
        'better must be "higher" or "lower"': measurement.get("better") in ("higher", "lower"),
        "label, host, metric and unit must be text": all(isinstance(measurement.get(field), str) and measurement[field] for field in TEXT_FIELDS),
        "method.commands must list the exact commands on each endpoint": isinstance(method, dict) and bool(method.get("commands")),
        "scope must say what one number covers, such as workers, clients and load": bool(measurement.get("scope")),
    }
    return [f"missing {field}" for field in REQUIRED if field not in measurement] + [problem for problem, passed in checks.items() if not passed]


def has_samples(measurement):
    samples = measurement.get("samples")
    return isinstance(samples, list) and bool(samples) and all(is_number(sample) for sample in samples)


def verdict(before, after, differences):
    """The noise limit is the larger run-to-run spread of the two results. It is not a statistical test."""
    if differences:
        return "not comparable: the results differ in more than the declared change"
    change = statistics.median(after["samples"]) - statistics.median(before["samples"])
    noise = max(spread(before["samples"]), spread(after["samples"]))
    if abs(change) <= noise:
        return "no change detected (the difference is inside the run-to-run spread)"
    if ranges_overlap(before["samples"], after["samples"]):
        return "inconclusive (the ranges overlap). Plan more runs before you decide"
    is_gain = change > 0 if after["better"] == "higher" else change < 0
    return "gain" if is_gain else "loss"


def differing_fields(before, after):
    """Dotted names of the compared fields whose values differ, such as environment.bios_mode."""
    return sorted(field for part in FIXED + SETUP for field in diff_paths(part, before.get(part), after.get(part)))


def diff_paths(path, first, second):
    if isinstance(first, dict) and isinstance(second, dict):
        return [field for key in sorted(set(first) | set(second)) for field in diff_paths(f"{path}.{key}", first.get(key), second.get(key))]
    return [] if first == second else [path]


def is_declared(field, changed):
    return any(field == name or field.startswith(name + ".") for name in changed)


def difference(before, after):
    first, second = statistics.median(before["samples"]), statistics.median(after["samples"])
    percent = f" ({(second - first) / first * 100:+.1f}%)" if first else ""
    return f"{second - first:+g} {after['unit']}{percent}"


def summary(measurement):
    samples = measurement["samples"]
    return f"{statistics.median(samples):g} [{min(samples):g}-{max(samples):g}] {measurement['unit']} n={len(samples)}"


def spread(samples):
    return max(samples) - min(samples)


def ranges_overlap(first, second):
    return max(min(first), min(second)) <= min(max(first), max(second))


def is_number(sample):
    return isinstance(sample, (int, float)) and not isinstance(sample, bool) and math.isfinite(sample)


def read_json(path):
    with (sys.stdin if path == "-" else open(path)) as file:
        return json.load(file)


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
