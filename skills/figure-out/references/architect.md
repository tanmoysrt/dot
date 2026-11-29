# Architect

Turn a large goal into a roadmap of phases. Each phase ships alone. Build nothing here. Give one feature at a time to [feature.md](feature.md).

## Non-negotiables

- Follow **discuss**, **verify** and **migrate-then-delete** in [principles.md](../../../principles.md).
- Do not write code. The output is a roadmap and the first feature to build.
- Never plan the goal as one change. Split it into phases, and each phase into features.
- Each phase ships alone, gives value alone and has a rollback. After each phase, the system is in a valid state, not half done.
- Each feature lands as one pull request that builds and passes its tests alone. When features ship in one flow, put them in one `gh stack`, in the order of the roadmap.
- Plan the next phase in detail. Keep later phases to a goal and a feature list.

## Steps

1. **Goal.** Write the goal as rules that must stay true, such as "no committed write is lost". Add a target number where one applies, such as "writes stop for 30 s or less". Ask only the questions that change the roadmap.
2. **Inventory.** Read the code and list each part that the goal touches, such as each service, store, job, secret, address and certificate. Do not list a part from its name only. For each part, write what it does now, what it must do for the goal and what must change.
3. **Dependencies.** Find which part must change before which. Draw them with the box kit in [how](../../how/SKILL.md).
4. **Phases.** Order the phases so that each one gives value and the riskiest part comes early. Start with the smallest end-to-end version that uses the real parts, then add the parts you left out in later phases. Give each phase a goal, its features, an exit check and a rollback. For a data or contract change, move the callers first and delete the old code in a later phase.
5. **Limits.** Say what the roadmap does not solve. Name the main risk or the question a reviewer will ask first, and answer it honestly.
6. Save the roadmap to `.tmp/plans/<slug>.md`. Show it to the user and wait for approval.
7. After approval, run [feature.md](feature.md) for the first feature only. At the end of each phase, update the roadmap file with what you learned, then plan the next phase.

## Roadmap

```
Goal          <claim in one sentence, the rules and the target numbers>
Inventory     part | now | needed for the goal | change
Dependencies  <box-kit diagram>
Phases        1 <goal> | features | exit check | rollback | value alone
              2 ...
Stack         <the pull requests of the next phase, bottom first>
Not for       <what the roadmap does not solve>
Questions     <the hard question, answered honestly, then open questions>
```
