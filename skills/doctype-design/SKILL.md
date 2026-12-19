---
name: doctype-design
description: Design or review a lean, balanced Frappe DocType form. Use for creating or changing a DocType, "doctype layout", "doctype structure", "form looks heavy" or "review the doctype".
---

# DocType design

Design Frappe DocType forms. Review the layout before changing the real DocType JSON.

## Non-negotiables

- Follow [principles.md](../../principles.md): **propose-first**, **names**, **short**.
- Use full words and the user's words for labels. Do not add a unit in brackets when the field type shows it.
- Add a description only when the label is unclear. Keep it to one short line.
- Keep checkboxes together at the end of a column or in their own column.
- Keep columns about the same height. Use two columns for short fields and one for tables, code and long text.
- Put required fields first in a section.
- Put read-only fields set only by code in a section the user can skip.

## Steps

1. List the fields the requirement needs. Remove fields that no user reads or sets.
2. Group fields by subject, such as "Network". Put state and identity first. Put technical and rare fields in a later tab.
3. Write the draft DocType JSON in `.tmp/`.
4. Run `dotkit doctype <file.json>`. It draws the form as the browser shows it. To compare with a real record, save its JSON from `/api/resource/<DocType>/<name>` and add `--doc <record.json>`. It also lists findings:
   - long descriptions
   - one checkbox between two text fields
   - uneven columns
   - busy or one-field sections
   - abbreviated labels
5. Fix each finding or say why it stays. Run the command again.
6. Show the ASCII form to the user and wait for approval. Then apply the draft to the real DocType JSON.

## Reply

The ASCII form from `dotkit doctype`. Then each finding with "fixed" or the reason it stays. End with one question: approve the form, or which part to change.
