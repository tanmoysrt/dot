import json
import os
import re

from dotkit.chart.canvas import Canvas
from dotkit.chart.model import StateChart

NODE = re.compile(r'^(-?\d+) \[label="((?:[^"\\]|\\.)*)"(.*)\];?$')
EDGE = re.compile(r'^(-?\d+) -> (-?\d+) \[label="((?:[^"\\]|\\.)*)"')
MAX_STATES = 25


class StateGraph:
    """The TLC state graph, projected onto a few variables so that it fits in a chart."""

    def __init__(self, output):
        self.output = output
        self.states, self.initial, self.edges = {}, set(), []
        with open(os.path.join(output, "states.dot")) as file:
            for line in file:
                self.read_line(line.strip())
        self.trace = self.read_trace()

    def read_trace(self):
        """Add the counterexample to the graph. TLC stops at a violation, so the dumped graph can miss it."""
        path = os.path.join(self.output, "result.json")
        if os.path.exists(path):
            with open(path) as file:
                trace = json.load(file).get("trace", [])
        else:
            trace = []
        for index, step in enumerate(trace):
            node = f"trace{index}"
            self.states[node] = step["state"]
            if index == 0:
                self.initial.add(node)
            else:
                self.edges.append((f"trace{index - 1}", node, step["action"]))
        return trace

    def read_line(self, line):
        if match := EDGE.match(line):
            self.edges.append((match.group(1), match.group(2), unescape(match.group(3))))
        elif match := NODE.match(line):
            self.states[match.group(1)] = parse_state(unescape(match.group(2)))
            if "filled" in match.group(3):
                self.initial.add(match.group(1))

    def variables(self):
        return sorted({name for state in self.states.values() for name in state})

    def chart(self, view, direction):
        view = view or (["pc"] if "pc" in self.variables() else self.variables())
        key = lambda node: " ".join(pretty(self.states[node].get(name, "?"), name, len(view)) for name in view)
        names = {}
        lines = ["stateDiagram-v2"]
        for node in self.states:
            label = key(node)
            if label not in names:
                names[label] = f"s{len(names)}"
                lines.append(f"  {names[label]}: {label}")
        if len(names) > MAX_STATES:
            print(f"{len(names)} states in this view. Pick fewer variables with --view, from: {', '.join(self.variables())}")
        seen = set()
        for node in self.initial:
            seen.add(("[*]", names[key(node)], ""))
        for source, target, action in self.edges:
            if source not in self.states or target not in self.states:
                continue
            pair = (names[key(source)], names[key(target)], short_action(action))
            if pair[0] != pair[1]:
                seen.add(pair)
        lines += [f"  {source} --> {target}" + (f": {action}" if action else "") for source, target, action in sorted(seen)]
        lines += self.trace_marks(view, names)
        text = "\n".join(lines) + "\n"
        with open(os.path.join(self.output, "chart.mmd"), "w") as file:
            file.write(text)
        print(Canvas(StateChart.from_mermaid(text), direction).render())
        print(f"\nMermaid: {self.output}/chart.mmd")

    def trace_marks(self, view, names):
        if not self.trace:
            return []
        labels = [" ".join(pretty(step["state"].get(name, "?"), name, len(view)) for name in view) for step in self.trace]
        ids = [names[label] for label in labels if label in names]
        return [f"  class {','.join(dict.fromkeys(ids))} bugPath", f"  class {ids[-1]} breaks"] if ids else []


def parse_state(label):
    state, last_variable = {}, None
    for line in label.split("\n"):
        if line.startswith("/\\ "):
            name, _, value = line[3:].partition(" = ")
            state[name] = value
            last_variable = name
        elif line.strip() and last_variable:
            state[last_variable] += " " + line.strip()
        elif not line.strip():
            last_variable = None
    return state


def pretty(value, name, count):
    text = value.replace('"', "").replace(" |-> ", "=").strip("[]<>")
    return f"{name}={text}" if count > 1 else text


def short_action(action):
    return action.replace('"', "")


def unescape(text):
    return re.sub(r'\\([\\n"])', lambda match: {"\\": "\\", "n": "\n", '"': '"'}[match.group(1)], text)
