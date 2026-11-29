import json
import textwrap
from pathlib import Path

from dotkit.condition import Condition

TALL = {"Code", "JSON", "Small Text", "Text", "Long Text", "Text Editor", "Markdown Editor", "HTML Editor"}
TABLES = {"Table", "Table MultiSelect"}
ALWAYS_SHOWN = {"Attachment Gallery", "HTML", "Image", "Button", "Geolocation"}
MAX_ROWS = 5
MAX_TALL = 8


class Record(dict):
    """A document's values, read as `doc.field` the way Frappe conditions read them."""

    def __getattr__(self, name):
        return self.get(name)


class ChildTables:
    """Finds child DocType JSON files in the same app to draw table columns."""

    def __init__(self, path):
        path = Path(path).resolve()
        in_app = len(path.parents) > 3 and path.parents[1].name == "doctype"
        self.root = path.parents[3] if in_app else Path.cwd()

    def columns(self, doctype):
        snake = doctype.lower().replace(" ", "_").replace("-", "_")
        for path in self.root.glob(f"**/doctype/{snake}/{snake}.json"):
            fields = json.loads(path.read_text()).get("fields", [])
            return [field for field in fields if field.get("in_list_view")]
        return []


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
        self.read_only = bool(data.get("read_only")) or self.type == "Read Only"
        self.description_on_click = bool(data.get("show_description_on_click")) and self.type not in TABLES
        self.options = data.get("options") or ""

    @property
    def is_check(self):
        return self.type == "Check"

    def visible(self, doc=None):
        if self.hidden or self.dependency(doc) is False:
            return False
        empty = doc is not None and doc.get(self.name) in (None, "", [])
        return not (empty and self.read_only_in(doc) and self.type not in ALWAYS_SHOWN)

    def required_in(self, doc):
        return self.required or self.applies("mandatory_depends_on", doc)

    def read_only_in(self, doc):
        return self.read_only or self.applies("read_only_depends_on", doc)

    def applies(self, key, doc):
        expression = self.data.get(key)
        return bool(doc is not None and expression and Condition(expression).holds(doc))

    def dependency(self, doc):
        return Condition(self.data.get("depends_on")).holds(doc)

    def title(self, doc=None):
        info = " (i)" if self.description and self.description_on_click else ""
        return (self.label or f"<{self.name}>") + self.marks(doc) + info

    def marks(self, doc):
        marks = "*" if self.required_in(doc) else ""
        if doc is None:
            return marks + ("?" if self.conditional else "") + ("~" if self.read_only else "")
        return marks + ("?" if self.dependency(doc) is None else "")

    def lines(self, width, doc=None, tables=None):
        value = doc.get(self.name) if doc else None
        if self.type in TABLES:
            return textwrap.wrap(self.title(doc), width) + self.help(width) + self.grid(width, value, tables)
        return self.body(width, value, doc) + self.help(width)

    def body(self, width, value, doc):
        if self.is_check:
            return [fit(f"[{'x' if value else ' '}] {self.title(doc)}", width)]
        if self.type == "Heading":
            return [fit(f"## {self.label}", width)]
        if self.type == "Button":
            return [fit(f"( {self.label} )", width)]
        return textwrap.wrap(self.title(doc), width) + self.box(width, value, doc)

    def help(self, width):
        if not self.description or self.description_on_click:
            return []
        return textwrap.wrap(self.description, width)

    def box(self, width, value, doc=None):
        inner = width - 4
        if value in (None, ""):
            text = self.blank("" if doc is not None else self.placeholder())
        elif self.type in TALL:
            text = (str(value).splitlines() or [""])[:MAX_TALL]
        else:
            text = self.single_value(value, inner, self.read_only_in(doc))
        return ["[ " + fit(line, inner).ljust(inner) + " ]" for line in text]

    def blank(self, hint):
        return [hint, "", ""] if self.type in TALL else [hint]

    def single_value(self, value, width, read_only):
        if self.type == "Password":
            return ["*" * 12]
        if self.type == "Datetime":
            return [str(value).split(".")[0]]
        if read_only:
            return textwrap.wrap(str(value), width, break_on_hyphens=False)[:3]
        return str(value).splitlines()[:1]

    def placeholder(self):
        if self.type == "Link":
            return f"Link: {self.options}"
        if self.type == "Select":
            return "Select: " + ", ".join(option for option in self.options.split("\n") if option)
        return self.type

    def grid(self, width, rows, tables):
        columns = tables.columns(self.options) if tables else []
        if not columns:
            return [fit(f"[ Table: {self.options} ]", width)]
        labels = [column.get("label", "") + ("*" if column.get("reqd") else "") for column in columns]
        cell = max(4, (width - 7) // len(labels) - 3)
        header = grid_row("No.", labels, cell)
        return [fit(line, width) for line in [header] + grid_body(columns, rows or [], cell, len(header))]


def grid_body(columns, rows, cell, length):
    if not rows:
        return [f"| {'No rows'.ljust(length - 4)} |"]
    body = []
    for number, row in enumerate(rows[:MAX_ROWS], 1):
        body.append(grid_row(str(number), [cell_text(row.get(column["fieldname"])) for column in columns], cell))
    if len(rows) > MAX_ROWS:
        body.append(f"| +{len(rows) - MAX_ROWS} more rows")
    return body


def cell_text(value):
    return "" if value is None else str(value)


def grid_row(number, cells, width):
    return f"| {number:<3} | " + " | ".join(fit(cell, width).ljust(width) for cell in cells) + " |"


def fit(text, width):
    return text if len(text) <= width else text[: width - 3] + "..."
