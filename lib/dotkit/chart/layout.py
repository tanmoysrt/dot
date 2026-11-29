import json
import subprocess

COLUMNS_PER_INCH = 10
ROWS_PER_INCH = 5
POINTS_PER_INCH = 72
BOX_ROWS = 3


class Placement:
    """Graphviz places the boxes, routes each edge with right angles and places each label."""

    def __init__(self, chart, direction):
        self.chart = chart
        self.direction = direction
        self.boxes = {}
        self.labels = {}
        self.paths = {}
        self.graph = self.run_graphviz()
        self.read(self.graph)

    def box_text(self, state):
        if state.key == "__start":
            return "(*)"
        if state.key == "__end":
            return "(@)"
        return f"| {state.label} |"

    def run_graphviz(self):
        lines = [f"digraph {{ rankdir={self.direction}; splines=ortho; nodesep=0.8; ranksep=0.8; forcelabels=true; node [shape=box fixedsize=true];"]
        for key, state in self.chart.states.items():
            width = (len(self.box_text(state)) + 2) / COLUMNS_PER_INCH
            lines.append(f"{quote(key)} [width={width:.2f} height={BOX_ROWS / ROWS_PER_INCH:.2f}];")
        for index, transition in enumerate(self.chart.transitions):
            if transition.source != transition.target:
                label = f" xlabel={quote(transition.label)}" if transition.label else ""
                lines.append(f'{quote(transition.source)} -> {quote(transition.target)} [id="t{index}"{label}];')
        lines.append("}")
        result = subprocess.run(["dot", "-Tjson"], input="\n".join(lines), capture_output=True, text=True, check=True)
        return json.loads(result.stdout)

    def read(self, graph):
        height = float(graph["bb"].split(",")[3])

        def grid(x, y):
            return round(x / POINTS_PER_INCH * COLUMNS_PER_INCH), round((height - y) / POINTS_PER_INCH * ROWS_PER_INCH)

        for node in graph.get("objects", []):
            x, y = map(float, node["pos"].split(","))
            self.boxes[node["name"]] = grid(x, y)
        for edge in graph.get("edges", []):
            transition = self.chart.transitions[int(edge["id"][1:])]
            tip, points = parse_path(edge["pos"])
            self.paths[id(transition)] = [grid(x, y) for x, y in points + ([tip] if tip else [])]
            if "xlp" in edge:
                self.labels[id(transition)] = grid(*map(float, edge["xlp"].split(",")))


def parse_path(position):
    tip, points = None, []
    for part in position.split():
        if part.startswith("e,"):
            tip = tuple(map(float, part[2:].split(",")))
        elif not part.startswith("s,"):
            points.append(tuple(map(float, part.split(","))))
    return tip, points


def quote(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def layout_json(chart, graph):
    """The Graphviz layout in pixels, top-left origin, for renderers that draw their own shapes."""
    height = float(graph["bb"].split(",")[3])
    point = lambda x, y: [round(x, 1), round(height - y, 1)]
    states = []
    for node in graph.get("objects", []):
        state = chart.states[node["name"]]
        x, y = map(float, node["pos"].split(","))
        states.append({"id": state.key, "label": state.label, "classes": sorted(state.classes), "marker": state.is_marker,
                       "center": point(x, y), "width": float(node["width"]) * 72, "height": float(node["height"]) * 72})
    edges = []
    for edge in graph.get("edges", []):
        transition = chart.transitions[int(edge["id"][1:])]
        tip, points = parse_path(edge["pos"])
        label = point(*map(float, edge["xlp"].split(","))) if "xlp" in edge else None
        edges.append({"label": transition.label, "points": [point(x, y) for x, y in points + ([tip] if tip else [])], "label_at": label})
    width = float(graph["bb"].split(",")[2])
    return {"width": width, "height": height, "states": states, "edges": edges}
