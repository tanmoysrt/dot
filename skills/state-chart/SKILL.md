---
name: state-chart
description: Draw a system lifecycle, check its rules by hand, and show the shortest path to each bug. Use for "state chart", "state machine", "state diagram", "lifecycle", "FSM", "flow of states" or status field design. Not for TLA+ or PlusCal models: use dot:formal-verify.
---

# State chart

Show a lifecycle in the reader's words and find states where a rule breaks. You get a chart and the shortest path to each bug. You check the rules by hand.

## Non-negotiables

- Name each state with what the reader sees or cares about, such as "Lease held, write pending". Do not use variable names.
- Write each step as the reader sees it happen, such as "the connect fails". Do not use function or event names.
- Never weaken a rule to make it hold. Ask the user for rules you cannot find.
- In chat, show the chart as ASCII from `dotkit chart`. Do not show Mermaid source.
- Aim for 12 states and 20 steps or fewer. Keep every state on a bug path.

## Steps

1. Find the states in the code, plan or user's text. Group them in 2 to 4 phases, such as open and closed.
2. Write the rules as sentences that must be true in each state, such as "No call starts after a person answers".
3. For each state, list every step out of it and check each rule in the next state. Find the shortest path from the start to each broken rule, each non-end state with no way out, and each loop that never ends.
4. Write the chart in `.tmp/charts/<name>.mmd` in this format:

   ```
   stateDiagram-v2
     pending: Pending
     calling: Triggered, calling
     merged: Merged, still calling
     done: Resolved
     [*] --> pending: a check fails
     pending --> calling: the check fails for 2 min
     calling --> merged: a person merges it
     merged --> done: the target resolves
     class calling,merged bugPath
     class merged breaks
   ```

   Use one short lowercase id for each state and its label as `id: Label`. When a step can occur only under some conditions, end its label with the condition in brackets, such as `[while the file loads]`.

   Marks for `class <ids> <mark>`:
   - `breaks`: a rule is false.
   - `mayBreak`: a rule is false in some cases.
   - `bugPath`: on the shortest path to a break.
   - `repeats`: a loop with no end.
   - `changed`: new or changed by a proposal.
   - Phases: `blue`, `teal`, `orange`, `purple`, `yellow`, `tan`, `pink`, `gray`.
5. Run `dotkit chart .tmp/charts/<name>.mmd`. Use `--direction LR` for a long, thin chart.
6. When the chart describes code, test each bug path against the code, one step for each arrow. If the bug does not occur, the chart is wrong until you show it is not.
7. For a page or image, run `node <skill dir>/scripts/render.mjs .tmp/charts/<name>.mmd`. It writes an SVG with light and dark colors. The first run installs Pele into `~/.cache/tanmoy-state-chart`. For a hand-drawn look, only when the user asks, run `dotkit chart .tmp/charts/<name>.mmd --json | node <skill dir>/scripts/rough.mjs .tmp/charts/<name>`. For a page, follow the tanmoy-publish skill.

## Reply

- Show the ASCII chart.
- Give one line for each broken rule: the rule, then the path as numbered states.
- List the steps the chart leaves out and say that you checked the rules by hand.
