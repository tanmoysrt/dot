# Architect

Turn a large goal into a roadmap of phases. Each phase ships alone. Build nothing here. Give one feature at a time to [feature.md](feature.md).

## Non-negotiables

- Follow **discuss**, **verify** and **migrate-then-delete** in [principles.md](../../../principles.md).
- Do not write code. The output is a roadmap and the first feature to build.
- Never plan the goal as one change. Split it into phases, and each phase into features.
- Each phase ships alone, gives value alone and has a rollback. After each phase, the system is in a valid state, not half done.
- Each feature lands as one pull request that builds and passes its tests alone. When features ship in one flow, put them in one `gh stack`, in the order of the roadmap.
- Plan the next phase in detail. Keep later phases to a goal and a feature list.
- A non-critical part can share a machine with a critical part, such as the primary database. Then limit its CPU and memory in the first phase. Use systemd `CPUQuota` and `MemoryMax`, or move the part to its own machine. Its load can make health checks fail while the critical part is healthy, and that can start a failover.

## Steps

1. **Goal.** Write the goal as rules that must stay true, such as "no committed write is lost". Add a target number where one applies, such as "writes stop for 30 s or less". Ask only the questions that change the roadmap, and ask them before the inventory.
2. **Inventory.** List every part that runs in the deployment, also the parts that the docs do not show. Look at the setup stages, systemd units, containers, cron jobs and open ports. When you have access to a live host, check it with `systemctl list-units --type=service` and `ss -ltnp`. Use the docs only to explain a part. For each part, write:
   - What it does now, what it must do for the goal and what must change.
   - **owns**: the data, keys and files it keeps outside the main database, such as a SQLite file.
   - **load**: its CPU, memory, disk and network use, and the other parts on the same machine.
3. **Dependencies.** Find which part must change before which. Draw them with the box kit in [how](../../how/SKILL.md).
4. **Phases.** Order the phases so that each one gives value and the riskiest part comes early. Start with the smallest end-to-end version that uses the real parts, then add the parts you left out in later phases. Give each phase a goal, its features, an exit check and a rollback. For a data or contract change, move the callers to the new version first. Delete the old code in a later phase.
5. **Limits.** Say what the roadmap does not solve. Name the main risk or the question a reviewer will ask first, and answer it honestly.
6. Save the roadmap to `.tmp/plans/<slug>.md`. Show it to the user and wait for approval.
7. After approval, run [feature.md](feature.md) for the first feature only. At the end of each phase, update the roadmap file with what you learned, then plan the next phase.

## Roadmap

```
Goal          <claim in one sentence, the rules and the target numbers>
Inventory     part | now | needed for the goal | change | owns | load and machine
Dependencies  <box-kit diagram>
Phases        1 <goal> | features | exit check | rollback | value alone
              2 ...
Stack         <the pull requests of the next phase, bottom first>
Not for       <what the roadmap does not solve>
Questions     <the hard question, answered honestly, then open questions>
```
