---
name: erd
description: "Draw an ASCII entity relationship diagram (ERD) of tables or DocTypes, and of the proposed change if there is one. Use when a change adds or changes tables, DocTypes, links or child tables, or for 'show the erd', 'data model', 'schema'."
---

# ERD

Follow [principles.md](../../principles.md): **ascii**, **names**, **yagni**.

1. Draw the current model.
   - Frappe: `dotkit erd <app folder> --only "<DocType>" ...`. It prints a box for each DocType with its links, then each relation.
   - Other model code: draw it by hand in the same format.
2. If there is a planned change, draw the proposed model. Mark a new table or field with `+` and a removed one with `-`.
3. Check the model:
   - Each fact is stored in one place.
   - Each link has a clear owner and cardinality.
   - A child table holds only rows that cannot live without the parent.
   - A status field is a finite-state machine (FSM). List its states.
   - Names use full words and match the names in code.

## Format

```
+--------------------------+  +--------------------+
| Virtual Machine          |  | Metal Server       |
+--------------------------+  +--------------------+
| server -> Metal Server   |  | + zone -> Zone     |
| tags -> Atlas Tag        |  +--------------------+
+--------------------------+

Relations
  Virtual Machine.server  N --- 1  Metal Server
+ Metal Server.zone  N --- 1  Zone
```

Show only the tables the change touches and their direct links.
