---
name: formal-verify
description: Model a system in PlusCal, check it with TLC, show it as a state chart, and link it to code with property tests (Hypothesis, rapid). Use for /dot:formal-verify, "formal verification", "TLA+", "PlusCal", "model check" or "prove this race cannot happen".
disable-model-invocation: true
---

# Formal verify

Write a small model and let TLC check every state. Turn the model into property tests that run against the real code. You get a checked model, a state chart, the shortest path to each bug, and tests.

## Non-negotiables

- Write PlusCal. Use raw TLA+ only when the user gives TLA+.
- One PlusCal label is one atomic code step. Name the label after its method when one exists.
- Name each invariant. Never weaken an invariant to make it pass.
- Keep the model small: 2 or 3 processes and small constants. A pass holds only for these bounds. State the bounds.
- In chat, show charts as ASCII from `dotkit tla chart`. Do not show Mermaid or TLA+ output as a chart.
- Tests must drive the real code, not the model. `to_model` maps the code state to the model variables.
- Add tests to the repo only after the user approves the model.

## Steps

1. Find the processes, shared state, steps and rules to check. Ask for rules you cannot find.
2. Write `<Name>.tla` with the PlusCal algorithm and invariants, and `<Name>.cfg` with constants and `INVARIANT` lines. See [pluscal.md](references/pluscal.md).
3. Run `dotkit tla check <Name>.tla`. It translates PlusCal, runs TLC and prints the shortest trace when an invariant breaks.
4. For each trace, decide whether the model is wrong or there is a real bug. Follow the trace in the code, one step for each action.
5. Run `dotkit tla chart <Name>.tla --view <variables>`. Pick variables the reader cares about so the chart has 25 states or fewer.
6. Show the model, chart and bug paths. Wait for approval.
7. Run `dotkit tla scaffold <Name>.tla --lang py` (Hypothesis) or `--lang go` (`pgregory.net/rapid`). Move the file to the test folder. Fill in the setup, one real call for each rule, `to_model` and each invariant. For TypeScript, write `fast-check` commands by hand in the same shape.
8. Run the tests. A failure is a bug in the code or in `to_model`. Check which one before you fix it.
9. For pure Python functions with contracts, optionally run CrossHair (`crosshair check <module>.<function>`).
10. For a page, render the chart with `node ../state-chart/scripts/render.mjs .tmp/tla/<Name>/chart.mmd` and follow the tanmoy-publish skill.

## Reply

- Give the model's processes, variables, invariants and bounds.
- Give TLC's state count and say whether it passed or name the broken invariant.
- Show the ASCII chart and each bug path as numbered steps.
- Give the test file and result.
- Say what the model leaves out.
