import json
import textwrap

from dotkit.doctype_lint import LayoutLint

BREAKS = {"Tab Break", "Section Break", "Column Break"}
WIDTH = 100


class Field:
    def __init__(self, data):
        self.data = data
        self.name = data.get("fieldname", "")
        self.type = data.get("fieldtype", "Data")
        self.label = data.get("label") or ""
        self.description = (data.get("description") or "").strip()
        self.hidden = bool(data.get("hidden"))
        self.required = bool(data.get("reqd"))
        self.conditional = bool(data.get("depends_on"))
        self.read_only = bool(data.get("read_only"))

    def lines(self, width):
        description = textwrap.wrap(self.description, width - 2)
        return [fit(self.cell(), width)] + ["  " + line for line in description]

    @property
    def is_check(self):
        return self.type == "Check"

    def cell(self):
        marks = ("*" if self.required else "") + ("?" if self.conditional else "") + ("~" if self.read_only else "")
        label = (self.label or f"<{self.name}>") + marks
        if self.is_check:
            return f"[ ] {label}"
        options = self.data.get("options") or ""
        kind = f"{self.type} {options}".strip() if self.type in ("Link", "Table", "Table MultiSelect") else self.type
        return f"{label}  [{kind}]"


class Section:
    def __init__(self, label):
        self.label = label
        self.columns = [[]]

    def visible_columns(self):
        return [[field for field in column if not field.hidden] for column in self.columns]

    def is_empty(self):
        return not any(self.visible_columns())


class Tab:
    def __init__(self, label):
        self.label = label
        self.sections = [Section("")]


class Layout:
    """The desk form of a DocType: tabs, then sections, then columns, then fields."""

    def __init__(self, path):
        with open(path) as file:
            data = json.load(file)
        self.name = data.get("name", path)
        by_name = {field.get("fieldname"): Field(field) for field in data.get("fields", [])}
        order = data.get("field_order") or list(by_name)
        self.fields = [by_name[name] for name in order if name in by_name]
        self.tabs = [Tab("")]
        for field in self.fields:
            self.place(field)

    def place(self, field):
        tab = self.tabs[-1]
        if field.type == "Tab Break":
            self.tabs.append(Tab(field.label))
        elif field.type == "Section Break":
            tab.sections.append(Section(field.label))
        elif field.type == "Column Break":
            tab.sections[-1].columns.append([])
        else:
            tab.sections[-1].columns[-1].append(field)

    def render(self):
        lines = [f"DocType: {self.name}"]
        for tab in self.tabs:
            if tab.label:
                lines.append(f"\n== Tab: {tab.label} " + "=" * (WIDTH - len(tab.label) - 10))
            for section in tab.sections:
                if not section.is_empty():
                    lines += render_section(section)
        hidden = sum(1 for field in self.fields if field.hidden and field.type not in BREAKS)
        lines.append(f"\n* required  ? depends on  ~ read only  | {hidden} hidden fields not shown")
        return "\n".join(lines)

    def report(self):
        print(self.render())
        findings = LayoutLint(self).findings()
        print(f"\n{len(findings)} findings")
        for finding in findings:
            print(f"- {finding}")
        return 1 if findings else 0


def render_section(section):
    title = f"-- {section.label} " if section.label else "--"
    lines = [title + "-" * (WIDTH - len(title))]
    columns = [column for column in section.visible_columns() if column]
    width = (WIDTH - 3 * (len(columns) - 1)) // len(columns)
    cells = [column_lines(column, width) for column in columns]
    for row in range(max(len(cell) for cell in cells)):
        parts = [(cell[row] if row < len(cell) else "").ljust(width) for cell in cells]
        lines.append(" | ".join(parts).rstrip())
    return lines


def column_lines(column, width):
    return [line for field in column for line in field.lines(width)]


def fit(text, width):
    return text if len(text) <= width else text[: width - 3] + "..."
