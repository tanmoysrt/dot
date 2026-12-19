# Feature

Understand the need, design, propose and build. A simple design lasts longer and costs less to keep.

## Non-negotiables

- Do not build before the user approves the proposal.
- Follow **one-pattern** when you read the code.
- Choose the simplest design that meets the need and scale (**yagni**). Prefer the smallest diff.
- Put business logic apart from database, network and framework code (**separate-logic**).
- Use classes with clear jobs where they fit the existing code (**oop**).
- Model a lifecycle or status as a finite-state machine (**fsm**).
- Follow **tests** and **discuss** in [principles.md](../../../principles.md).

## Steps

1. Restate the need in 2 to 4 lines: who needs what and expected scale. Show how the user will use it, such as the API call, the Desk steps or the command. Ask only design-changing questions. When you recommend a different shape from the one the user asked for, say so in the bottom line, with the reason.
2. Find touched code and its patterns. Use [how](../../how/SKILL.md) for unknown areas. Find an existing path that can carry the change. Examples: a route, a map, data that the control plane already sends, or a similar feature and its API.
3. Write the rules that must stay true, such as "no committed write is lost", and the assumptions they need. Do this before you list failure cases.
4. Recommend the smallest design that solves most of the problem. When an existing path can carry the change, that design reuses it. Give its shape, size and main risk. Give at most 2 other designs, one line each.
5. For a lifecycle or status change, show states and transitions with the state chart of [diagram](../../diagram/references/state-chart.md).
6. For a table or DocType change, show the model with the ERD of [diagram](../../diagram/references/erd.md).
7. For a DocType form change, also use [doctype-design](../../doctype-design/SKILL.md).
8. For a screen change, use [mockup](../../mockup/SKILL.md). Get the ASCII layout approved, then make several HTML variants. Write UI code only after the user picks one.
9. Before you send, check the proposal against the template below. Add a state chart for a lifecycle, such as a role, a failover or a job. Add an ERD when tables change. Fill the shape table, so the user sees each new name and its job before the build. Give each hard part one real failure path. Give the build order in the plan. Then send it and wait for approval.
10. Build the approved design with the smallest diff. Write the code by **comments** and **names** in [principles.md](../../../principles.md) from the first line, and run `dotkit lint comments` and `dotkit lint names` on the diff. Before handover, check the diff with [simplify](../../simplify/SKILL.md). For a change to an API, lock, job or stored data, check it with [blast-radius](../../blast-radius/SKILL.md).
11. Before handover, run the real entry point once, as the user does: the page, API call, command or job. Follow the result to its end, such as the redirect, the stored record or the final status. Show what you ran and what you saw. Tests alone are not this check.

## Proposal

```
Requirement   <2 to 4 lines, with the problem as a number>
Usage         <the API call, Desk steps or command that the user runs>
Rules         <what must stay true, and the assumptions it needs>
Build-up      <2 to 4 steps from the simplest form to the design. Each step names the failure that the next step fixes>
Options       A (recommended): <shape>, <size>, <risk>
              B: <shape>, <size>, <risk>
Data          <ERD, if tables change>
States        <state chart, if there is a lifecycle>
Screens       <layout, if UI changes>
Shape         | Change | Kind | Symbol | Job | Trigger |
              New and changed classes, public methods with their signature, API routes, jobs, hooks and settings fields.
              Kind is model, service, API, job, hook, setting, Desk or Go. Leave out private helpers and plain getters.
Tests         <the plan by test/references/plan.md, when tests are in scope. Approval of the proposal approves it>
Hard parts    <each with one real failure path>
Not for       <what the design does not solve>
Plan          <build order, one line for each step>
Questions     <the hard question, answered honestly, then open questions>
```
