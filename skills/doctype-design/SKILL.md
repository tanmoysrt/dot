---
name: doctype-design
description: "Design or review a Frappe DocType form so it is lean and balanced: field groups, columns, labels, checkboxes and descriptions. Use when you create or change a DocType, or for 'doctype layout', 'form looks heavy', 'review the doctype'."
---

# DocType design

Follow [principles.md](../../principles.md): **propose-first**, **names**, **short**.

1. List the fields the requirement needs. Remove each field that no user reads or sets.
2. Group the fields. One section is one subject the user thinks about, such as "Network". Put the state and the main identity at the top. Put technical and rarely used fields in a later tab.
3. Write the draft DocType JSON in `.tmp/`.
4. Run `dotkit doctype <file.json>`. It draws the form as ASCII and lists findings:
   - long descriptions
   - one checkbox between two text fields
   - uneven columns
   - busy or one-field sections
   - abbreviated labels
5. Fix each finding or say why it stays. Run the command again.
6. Show the ASCII form to the user and wait for approval. Then apply the draft to the real DocType JSON.

## Rules

- Label: full words, the user's words, no unit in brackets when the field type shows it.
- Description: only when the label is not clear. One short line.
- Checkboxes: keep them together, at the end of a column or in their own column.
- Columns: about the same height. Two columns for short fields. One column for tables, code and long text.
- Required fields come first in a section.
- Read-only fields that only code sets go in a section the user can skip.
