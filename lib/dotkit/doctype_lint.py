from dotkit.words import ABBREVIATIONS

LONG_DESCRIPTION = 90
BUSY_COLUMN = 10
UNEVEN_ROWS = 3
COLUMN_WIDTH = 48
LAYOUT_TYPES = {"Table", "Table MultiSelect", "Text Editor", "Code", "HTML", "Long Text", "JSON", "Small Text", "Text"}


class LayoutLint:
    """Checks that make a form look heavy, uneven or hard to read."""

    def __init__(self, layout):
        self.layout = layout

    def findings(self):
        found = []
        for field in self.layout.fields:
            if field.hidden or field.type in ("Tab Break", "Section Break", "Column Break"):
                continue
            found += self.field_findings(field)
        for tab in self.layout.tabs:
            for section in tab.sections:
                found += self.section_findings(section)
        found += self.description_weight()
        return found

    def field_findings(self, field):
        found = []
        if not field.label:
            found.append(f"{field.name}: no label")
        if len(field.description) > LONG_DESCRIPTION or field.description.count(". ") >= 1:
            found.append(f"{field.name}: description is longer than one short line")
        for word in field.label.split():
            full = ABBREVIATIONS.get(word.lower().strip("()."))
            if full:
                found.append(f"{field.name}: label word {word!r} is short for {full!r}")
        return found

    def section_findings(self, section):
        name = section.label or "(no label)"
        columns = [column for column in section.visible_columns() if column]
        found = []
        for column in columns:
            found += lonely_checks(column)
            if len(column) > BUSY_COLUMN:
                found.append(f"section {name}: a column has {len(column)} fields, split the section")
        heights = [sum(len(field.lines(COLUMN_WIDTH)) for field in column) for column in columns]
        if len(heights) > 1 and max(heights) - min(heights) > UNEVEN_ROWS:
            found.append(f"section {name}: columns are uneven, {heights} rows")
        visible = [field for column in columns for field in column]
        if len(visible) == 1 and visible[0].type not in LAYOUT_TYPES and section.label:
            found.append(f"section {name}: only one field, merge it with a nearby section")
        return found

    def description_weight(self):
        visible = [
            field for field in self.layout.fields
            if not field.hidden and field.label and field.type not in ("Tab Break", "Section Break", "Column Break")
        ]
        described = [field for field in visible if field.description]
        if len(visible) >= 6 and len(described) * 2 > len(visible):
            return [f"{len(described)} of {len(visible)} fields have a description, keep them for unclear labels only"]
        return []


def lonely_checks(column):
    found = []
    for index, field in enumerate(column):
        if not field.is_check or index == 0 or index == len(column) - 1:
            continue
        before, after = column[index - 1], column[index + 1]
        if not before.is_check and not after.is_check:
            found.append(f"{field.name}: one checkbox between {before.name} and {after.name}, group checkboxes together")
    return found

