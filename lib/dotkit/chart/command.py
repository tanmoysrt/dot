import json
import sys

from dotkit.chart.canvas import Canvas
from dotkit.chart.layout import Placement, layout_json
from dotkit.chart.model import StateChart


def draw_chart(path, direction, as_json=False):
    if path == "-":
        text = sys.stdin.read()
    else:
        with open(path) as file:
            text = file.read()
    chart = StateChart.from_mermaid(text)
    if not chart.transitions:
        print("No transitions found. Write lines such as `pending --> done: it ends`.")
        return 1
    if as_json:
        print(json.dumps(layout_json(chart, Placement(chart, direction).graph)))
        return 0
    print(Canvas(chart, direction).render())
