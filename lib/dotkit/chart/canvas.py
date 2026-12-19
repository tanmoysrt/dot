from dotkit.chart.layout import Placement

BORDERS = {"breaks": "#", "mayBreak": "~", "bugPath": "=", "repeats": "%", "changed": "*"}
MARKS = {"#": "breaks a rule", "~": "may break a rule", "=": "on the path to a bug", "%": "loops without an end", "*": "new or changed"}
ARROWS = {(0, 1): "v", (0, -1): "^", (1, 0): ">", (-1, 0): "<"}


class Canvas:
    """Draws a state chart on a character grid from the Graphviz placement."""

    def __init__(self, chart, direction="TB"):
        self.chart = chart
        self.placement = Placement(chart, direction)
        self.cells = {}
        self.boxes = set()
        self.label_cells = set()
        self.notes = []
        self.used_marks = set()

    def render(self):
        for key, state in self.chart.states.items():
            self.draw_box(state, *self.placement.boxes[key])
        for transition in self.chart.transitions:
            if transition.source == transition.target:
                self.notes.append(f"{self.chart.states[transition.source].label} repeats: {transition.label or 'no label'}")
            else:
                self.draw_edge(transition)
        for transition in self.chart.transitions:
            self.draw_label(transition)
        return self.text()

    def draw_box(self, state, center_x, center_y):
        text = self.placement.box_text(state)
        left = center_x - len(text) // 2
        if state.is_marker:
            self.write(left, center_y, text, box=True)
            return
        mark = next((BORDERS[name] for name in BORDERS if name in state.classes), "-")
        if mark != "-":
            self.used_marks.add(mark)
        border = "+" + mark * (len(text) - 2) + "+"
        self.write(left, center_y - 1, border, box=True)
        self.write(left, center_y, text, box=True)
        self.write(left, center_y + 1, border, box=True)

    def draw_edge(self, transition):
        corners = dedupe(self.placement.paths.get(id(transition), []))
        if not corners:
            return
        corners = self.snap(corners, transition.source, transition.target)
        cells = [cell for cell in orthogonal(corners) if cell not in self.boxes]
        if not cells:
            return
        for index, cell in enumerate(cells[:-1]):
            before = cells[index - 1] if index else cell
            after = cells[index + 1]
            if before[1] == cell[1] == after[1]:
                self.put(cell, "-")
            elif before[0] == cell[0] == after[0]:
                self.put(cell, "|")
            else:
                self.cells[cell] = "+"
        last = cells[-1]
        before = cells[-2] if len(cells) > 1 else last
        self.cells[last] = ARROWS.get((sign(last[0] - before[0]), sign(last[1] - before[1])), "v")

    def draw_label(self, transition):
        position = self.placement.labels.get(id(transition))
        if not position or not transition.label:
            return
        x, y = position
        text = f" {transition.label} "
        left = x - len(text) // 2
        candidates = [[(left + dx + i, y + dy) for i in range(len(text))] for dx, dy in [(0, 0), (0, -1), (0, 1), (0, -2), (0, 2), (len(text) // 2, 0), (-len(text) // 2, 0)]]
        chosen = next(
            (cells for cells in candidates if not any(cell in self.boxes or cell in self.label_cells or self.cells.get(cell, " ") in "<>^v+" for cell in cells)),
            None,
        )
        if chosen is None:
            chosen = min(candidates, key=lambda cells: sum(1 for cell in cells if cell in self.boxes or cell in self.label_cells))
            if any(cell in self.boxes for cell in chosen):
                return
        self.write(chosen[0][0], chosen[0][1], text)
        self.label_cells.update(chosen)

    def snap(self, corners, source, target):
        """Moves the straight ends of an edge into the span of their boxes, so the edge leaves and enters through a border, not beside it."""
        source_axis = 0 if len(corners) < 2 or corners[0][0] == corners[1][0] else 1
        if all(point[source_axis] == corners[0][source_axis] for point in corners):
            low = max(self.span(source, source_axis)[0], self.span(target, source_axis)[0])
            high = min(self.span(source, source_axis)[1], self.span(target, source_axis)[1])
            if low <= high:
                return [replace_axis(point, source_axis, clamp(point[source_axis], low, high)) for point in corners]
            return bend(corners, source_axis, self.span(source, source_axis), self.span(target, source_axis))
        target_axis = 0 if len(corners) < 2 or corners[-1][0] == corners[-2][0] else 1
        corners = snap_end(corners, source_axis, self.span(source, source_axis))
        return snap_end(corners[::-1], target_axis, self.span(target, target_axis))[::-1]

    def span(self, key, axis):
        """The cells of a box border that an edge can cross, on one axis."""
        center_x, center_y = self.placement.boxes[key]
        if axis == 1:
            return center_y, center_y
        width = len(self.placement.box_text(self.chart.states[key]))
        left = center_x - width // 2
        return (left + 1, left + width - 2) if width > 2 else (center_x, center_x)

    def put(self, cell, char):
        existing = self.cells.get(cell)
        if existing and existing != char and existing in "-|/\\":
            char = "+"
        self.cells[cell] = char

    def write(self, x, y, text, box=False):
        for offset, char in enumerate(text):
            self.cells[(x + offset, y)] = char
            if box:
                self.boxes.add((x + offset, y))

    def text(self):
        if not self.cells:
            return ""
        left = min(x for x, _ in self.cells)
        top = min(y for _, y in self.cells)
        right = max(x for x, _ in self.cells)
        bottom = max(y for _, y in self.cells)
        rows = ["".join(self.cells.get((x, y), " ") for x in range(left, right + 1)).rstrip() for y in range(top, bottom + 1)]
        rows = [row for index, row in enumerate(rows) if row or (index and rows[index - 1])]
        legend = [f"{mark} border: {MARKS[mark]}" for mark in sorted(self.used_marks)]
        return "\n".join(rows + ([""] + legend if legend else []) + ([""] + self.notes if self.notes else []))


def orthogonal(corners):
    """Cells along straight lines between corners. A slanted step after rounding becomes an L."""
    cells = corners[:1]
    for end in corners[1:]:
        x, y = cells[-1]
        while x != end[0]:
            x += sign(end[0] - x)
            cells.append((x, y))
        while y != end[1]:
            y += sign(end[1] - y)
            cells.append((x, y))
    return cells


def snap_end(corners, axis, span):
    """Moves the first straight run of corners into span."""
    position = corners[0][axis]
    moved = clamp(position, *span)
    run_length = 1
    while run_length < len(corners) and corners[run_length][axis] == position:
        run_length += 1
    return [replace_axis(point, axis, moved) for point in corners[:run_length]] + corners[run_length:]


def bend(corners, axis, source_span, target_span):
    """A straight edge between boxes that share no span: leave the source, turn one step before the target, and enter it."""
    first, last = corners[0], corners[-1]
    other = 1 - axis
    turn = last[other] - (1 if last[other] > first[other] else -1)
    start = clamp(first[axis], *source_span)
    end = clamp(last[axis], *target_span)
    return [replace_axis(first, axis, start), replace_axis(replace_axis(first, other, turn), axis, start), replace_axis(replace_axis(first, other, turn), axis, end), replace_axis(last, axis, end)]


def clamp(value, low, high):
    return min(max(value, low), high)


def replace_axis(point, axis, value):
    return (value, point[1]) if axis == 0 else (point[0], value)


def dedupe(points):
    return [point for index, point in enumerate(points) if not index or point != points[index - 1]]


def sign(value):
    return (value > 0) - (value < 0)
