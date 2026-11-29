import json
import textwrap

from dotkit.condition import Condition
from dotkit.doctype_field import ChildTables, Field, Record, fit
from dotkit.doctype_lint import LayoutLint

BREAKS = {"Tab Break", "Section Break", "Column Break"}
WIDTH = 100


class Column:
    def __init__(self, label=""):
        self.label = label
        self.fields = []


class Section:
    def __init__(self, data=None):
        data = data or {}
        self.data = data
        self.label = data.get("label") or ""
        self.description = (data.get("description") or "").strip()
        self.collapsible = bool(data.get("collapsible"))
        self.columns = [Column()]

    def visible_columns(self, doc=None):
        if Condition(self.data.get("depends_on")).holds(doc) is False:
            return []
        return [[field for field in column.fields if field.visible(doc)] for column in self.columns]

    def is_empty(self, doc=None):
        return not any(self.visible_columns(doc))

    def collapsed(self, doc):
        if not self.collapsible or doc is None:
            return False
        if Condition(self.data.get("collapsible_depends_on") or "eval:false").holds(doc):
            return False
        fields = [field for column in self.columns for field in column.fields]
        return not any(field.required_in(doc) and doc.get(field.name) in (None, "") for field in fields)


class Tab:
    def __init__(self, label):
        self.label = label
        self.sections = [Section()]


class Layout:
    """The desk form of a DocType, drawn with the rules Frappe uses to show it."""

    def __init__(self, path, doc_path=None):
        with open(path) as file:
            data = json.load(file)
        self.name = data.get("name", path)
        self.doc = load_record(doc_path) if doc_path else None
        self.tables = ChildTables(path)
        by_name = {field.get("fieldname"): Field(field) for field in data.get("fields", [])}
        order = data.get("field_order") or list(by_name)
        self.fields = [by_name[name] for name in order if name in by_name]
        self.tabs = [Tab("Details" if any(field.type == "Tab Break" for field in self.fields) else "")]
        for field in self.fields:
            self.place(field)

    def place(self, field):
        tab = self.tabs[-1]
        if field.type == "Tab Break":
            if not any(not section.is_empty() for section in tab.sections) and len(self.tabs) == 1:
                self.tabs.pop()
            self.tabs.append(Tab(field.label))
        elif field.type == "Section Break":
            tab.sections.append(Section(field.data))
        elif field.type == "Column Break":
            tab.sections[-1].columns.append(Column(field.label))
        else:
            tab.sections[-1].columns[-1].fields.append(field)

    def render(self):
        lines = [f"DocType: {self.name}" + (f" / {self.doc.get('name')}" if self.doc else "")]
        for tab in self.tabs:
            sections = [section for section in tab.sections if not section.is_empty(self.doc)]
            if not sections:
                continue
            if tab.label:
                lines.append(f"\n== Tab: {tab.label} " + "=" * (WIDTH - len(tab.label) - 10))
            for section in sections:
                lines += self.render_section(section)
        lines.append("\n" + self.legend())
        return "\n".join(lines)

    def legend(self):
        if self.doc:
            return "* required  ? condition not checked  (i) description on click  [+] collapsed  | values from the record"
        hidden = sum(1 for field in self.fields if field.hidden and field.type not in BREAKS)
        return f"* required  ? depends on  ~ read only  (i) description on click  | {hidden} hidden fields not shown"

    def render_section(self, section):
        collapsed = section.collapsed(self.doc)
        mark = " [+]" if collapsed else (" [-]" if section.collapsible else "")
        title = f"-- {section.label}{mark} " if section.label else "--"
        lines = [title + "-" * (WIDTH - len(title))]
        if collapsed:
            return lines
        lines += textwrap.wrap(section.description, WIDTH)
        pairs = [(column, fields) for column, fields in zip(section.columns, section.visible_columns(self.doc)) if fields]
        width = (WIDTH - 3 * (len(pairs) - 1)) // len(pairs)
        cells = [self.column_lines(column, fields, width) for column, fields in pairs]
        for row in range(max(len(cell) for cell in cells)):
            parts = [(cell[row] if row < len(cell) else "").ljust(width) for cell in cells]
            lines.append(" | ".join(parts).rstrip())
        return lines

    def column_lines(self, column, fields, width):
        lines = [fit(f"## {column.label}", width)] if column.label else []
        for field in fields:
            lines += field.lines(width, self.doc, self.tables)
        return lines

    def report(self):
        print(self.render())
        findings = LayoutLint(self).findings()
        print(f"\n{len(findings)} findings")
        for finding in findings:
            print(f"- {finding}")
        return 1 if findings else 0


def load_record(path):
    with open(path) as file:
        data = json.load(file)
    record = data.get("data", data) if isinstance(data, dict) else None
    if not isinstance(record, dict) or "exception" in record:
        raise SystemExit(f"{path}: not a record, expected the JSON of one document")
    return Record(record)
