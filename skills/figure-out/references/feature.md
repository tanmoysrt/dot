# Feature

Understand the requirement, design like a staff engineer, propose, then build. A simple design lasts longer and costs less to keep.

1. **Requirement.** Restate it in 2 to 4 lines: who needs what, and the expected scale. Ask only the questions that change the design.
2. **Read the code.** Find the code it touches and the patterns it must follow (**one-pattern**). Use [how](../../how/SKILL.md) for an unknown area.
3. **Designs.** Find 2 or 3 correct ways to do it. For each, give the shape, the size of the change and the main risk. Recommend the simplest one that meets the requirement and the scale (**yagni**). Prefer the one with the smallest diff.
4. **Backend.**
   - Classes with clear jobs where they fit the existing code (**oop**). Business logic apart from the database, network and framework code (**separate-logic**).
   - A lifecycle or status is a finite-state machine (**fsm**). Show its states and transitions with [state-chart](../../state-chart/SKILL.md).
   - A new or changed table or DocType: show the data model with [erd](../../erd/SKILL.md).
   - A new or changed DocType form: also use [doctype-design](../../doctype-design/SKILL.md).
5. **Frontend.** A new or changed screen: use [mockup](../../mockup/SKILL.md). Get the ASCII layout approved, then several HTML variants. Write UI code only after the user picks one.
6. **Propose.** Send the proposal and wait for approval.
7. **Build.** Do the approved design with the smallest diff. No tests unless asked. Before handover, check the diff with [trim](../../trim/SKILL.md) and [naming](../../naming/SKILL.md).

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
