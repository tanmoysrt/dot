import re

TRANSITION = re.compile(r"^(\S+)\s*-->\s*(\S+?)(?:\s*:\s*(.*))?$")
STATE_AS = re.compile(r'^state\s+"([^"]+)"\s+as\s+(\w+)')
LABEL = re.compile(r"^(\w+)\s*:\s*(.+)$")
CLASS = re.compile(r"^class\s+([\w,]+)\s+(\w+)")
SKIP = ("stateDiagram", "direction", "classDef", "style", "%%", "note", "--")


class State:
    def __init__(self, key, label=None):
        self.key = key
        self.label = label or key
        self.classes = set()

    @property
    def is_marker(self):
        return self.key in ("__start", "__end")


class Transition:
    def __init__(self, source, target, label):
        self.source = source
        self.target = target
        self.label = (label or "").strip()


class StateChart:
    """A state chart read from the subset of Mermaid stateDiagram-v2 that dot skills write."""

    def __init__(self):
        self.states = {}
        self.transitions = []

    @classmethod
    def from_mermaid(cls, text):
        chart = cls()
        skip_depth = 0
        for raw in text.splitlines():
            line = raw.strip()
            if skip_depth:
                skip_depth += line.count("{") - line.count("}")
                continue
            if line.startswith('state "Legend"') or line.startswith("state Legend"):
                skip_depth = line.count("{") - line.count("}")
                continue
            chart.read_line(line)
        return chart

    def read_line(self, line):
        if not line or line.startswith(SKIP) or line in ("{", "}") or line.endswith("{"):
            if line.endswith("{") and (match := STATE_AS.match(line)):
                self.state(match.group(2), match.group(1))
            return
        if match := TRANSITION.match(line):
            source = "__start" if match.group(1) == "[*]" else match.group(1)
            target = "__end" if match.group(2) == "[*]" else match.group(2)
            self.state(source)
            self.state(target)
            self.transitions.append(Transition(source, target, match.group(3)))
        elif match := CLASS.match(line):
            for key in match.group(1).split(","):
                self.state(key).classes.add(match.group(2))
        elif match := STATE_AS.match(line):
            self.state(match.group(2), match.group(1))
        elif match := LABEL.match(line):
            self.state(match.group(1), match.group(2).strip())

    def state(self, key, label=None):
        if key not in self.states:
            self.states[key] = State(key, label)
        elif label:
            self.states[key].label = label
        return self.states[key]
