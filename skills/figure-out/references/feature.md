# Feature

Understand the need, design, propose and build. A simple design lasts longer and costs less to keep.

## Non-negotiables

- Do not build before the user approves the proposal.
- Follow **one-pattern** when you read the code.
- Choose the simplest design that meets the need and scale (**yagni**). Prefer the smallest diff.
- Put business logic apart from database, network and framework code (**separate-logic**).
- Use classes with clear jobs where they fit the existing code (**oop**).
- Model a lifecycle or status as a finite-state machine (**fsm**).
- Follow **tests** in [principles.md](../../../principles.md).

## Steps

1. Restate the need in 2 to 4 lines: who needs what and expected scale. Ask only design-changing questions. When you recommend a different shape from the one the user asked for, say so in the bottom line, with the reason.
2. Find touched code and its patterns. Use [how](../../how/SKILL.md) for unknown areas.
3. Find 2 or 3 correct designs. Include the simplest design that meets the need, even when it does less than the user asked. Give each shape, size and main risk. Recommend the simplest.
4. For a lifecycle or status change, show states and transitions with [state-chart](../../state-chart/SKILL.md).
5. For a table or DocType change, show the model with [erd](../../erd/SKILL.md).
6. For a DocType form change, also use [doctype-design](../../doctype-design/SKILL.md).
7. For a screen change, use [mockup](../../mockup/SKILL.md). Get the ASCII layout approved, then make several HTML variants. Write UI code only after the user picks one.
8. Before you send, check the proposal against the template below. Add a state chart for a lifecycle, such as a role, a failover or a job. Add an ERD when tables change. List the files in the plan, in order. Then send it and wait for approval.
9. Build the approved design with the smallest diff. Before handover, check the diff with [simplify](../../simplify/SKILL.md). For a change to an API, lock, job or stored data, check it with [blast-radius](../../blast-radius/SKILL.md).

## Proposal

```
Requirement   <2 to 4 lines>
Options       A (recommended): <shape>, <size>, <risk>
              B: <shape>, <size>, <risk>
Data          <ERD, if tables change>
States        <state chart, if there is a lifecycle>
Screens       <layout, if UI changes>
Plan          <files to change, in order>
```
