import glob
import json
import os

KEY_TYPES = ("Link", "Dynamic Link", "Table", "Table MultiSelect")


class DocType:
    def __init__(self, path):
        with open(path) as file:
            data = json.load(file)
        self.name = data.get("name", "")
        self.is_child = bool(data.get("istable"))
        self.fields = [field for field in data.get("fields", []) if field.get("fieldtype") in KEY_TYPES]

    def relations(self):
        for field in self.fields:
            kind = field["fieldtype"]
            target = field.get("options") or "?"
            if kind == "Link":
                yield f"{self.name}.{field['fieldname']}  N --- 1  {target}"
            elif kind == "Dynamic Link":
                yield f"{self.name}.{field['fieldname']}  N --- 1  (type in {target})"
            else:
                yield f"{self.name}.{field['fieldname']}  1 --- N  {target} (child)"

    def box(self):
        title = self.name + (" (child)" if self.is_child else "")
        rows = [f"{field['fieldname']} -> {field.get('options') or '?'}" for field in self.fields] or ["(no links)"]
        width = max(len(row) for row in [title, *rows])
        border = "+" + "-" * (width + 2) + "+"
        body = [f"| {row.ljust(width)} |" for row in rows]
        return [border, f"| {title.ljust(width)} |", border, *body, border]


class Diagram:
    """An ASCII ERD of the given DocTypes: boxes with their links, then each relation."""

    def __init__(self, paths, only):
        files = sorted({file for path in paths for file in find_doctype_files(path)})
        doctypes = [DocType(file) for file in files]
        self.doctypes = [doctype for doctype in doctypes if not only or doctype.name in only]

    def report(self, per_row=2):
        if not self.doctypes:
            print("No DocType JSON found")
            return 1
        for start in range(0, len(self.doctypes), per_row):
            boxes = [doctype.box() for doctype in self.doctypes[start : start + per_row]]
            height = max(len(box) for box in boxes)
            for row in range(height):
                print("  ".join((box[row] if row < len(box) else "").ljust(len(box[0])) for box in boxes).rstrip())
            print()
        print("Relations")
        for doctype in self.doctypes:
            for relation in doctype.relations():
                print(f"  {relation}")


def find_doctype_files(path):
    if path.endswith(".json"):
        return [path]
    patterns = (
        os.path.join(path, "**", "doctype", "*", "*.json"),
        os.path.join(path, "*", "*.json"),
        os.path.join(path, "*.json"),
    )
    return sorted({file for pattern in patterns for file in glob.glob(pattern, recursive=True) if is_doctype_file(file)})


def is_doctype_file(file):
    folder = os.path.basename(os.path.dirname(file))
    return os.path.basename(file) == f"{folder}.json"

