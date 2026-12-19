# ERD

Use this for a change to tables, DocTypes, links or child tables, or for "show the erd", "data model" or "schema".

Draw the current model and proposed changes. Show only touched tables and direct links.

## Rules

- Follow [principles.md](../../../principles.md): **ascii**, **names**, **yagni**.
- Store each fact in one place.
- Give each link a clear owner and cardinality.
- A child table holds only rows that cannot live without the parent.
- Model a status field as a finite-state machine (FSM). List its states.
- Use full names that match the names in code.

## Steps

1. Draw the current model.
   - Frappe: `dotkit erd <app folder> --only "<DocType>" ...`. It prints a box for each DocType with its links, then each relation.
   - Other model code: draw it by hand in the same format.
2. If a change is planned, draw the proposed model. Mark a new table or field with `+` and a removed one with `-`.

## Reply

The current model, then the proposed model when a change is planned, in this format:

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
