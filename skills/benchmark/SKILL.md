---
name: benchmark
description: Measure CPU, memory, network, disk or object store speed on one or more machines, with a plan first, a fair method, an honest noise rule and results saved for later comparison. Use for /dot:benchmark, "run a benchmark", "benchmark it", "max cpu perf", "max networking speed", "compare to previous server", "previous server", "compare with previous tests", "recall the cpu", "is it 1 core or all core" or "is the change worth it". Not for one slow code path. Use figure-out.
---

# Benchmark

Answer one question with numbers that a later session can trust and compare. A number without its method and scope is not a result.

## Non-negotiables

- Follow [principles.md](../../principles.md): **numbers**, **verify**, **act-on-approval**, **hold-scope**.
- Show the plan before you run anything. On a shared or production host, wait for "go". The approval covers only the commands, limits, preparation and cleanup in the plan.
- Do not change BIOS settings, CPU governors, cpusets, caches or tenant work outside the approved plan. Restore each temporary setting.
- Give each number its unit and scope. Examples: 1 logical CPU, 1 physical core or all cores. 1 client or N clients. Idle or under load.
- Keep every sample. Report the median and the range. Do not drop a run without saying why.
- Fix the number of runs before you start. Do not run again until the result looks good.
- Compare only records with the same method and scope. Declare the one setting you changed on purpose.
- Save results only with `dotkit benchmark`, outside the repo. Never quote an earlier result that is not in the store or in a session you read.

## Steps

1. Read the saved results: `dotkit benchmark show <topic>`. Use [recall](../recall/SKILL.md) for older sessions. Check that their method and scope fit the question.
2. Write the question, the metric, its direction and the gain that makes a change worth it.
3. Read both endpoints: CPU model and topology, kernel, BIOS power mode, governor and the load now. Find what the test shares with other work, such as tenant VMs.
4. Show the plan by [method.md](references/method.md). Wait for "go" on a shared host.
5. Run the warm-up, then the measured runs. Watch the load generator, the clock, the temperature and errors on both ends.
6. Save each setup as one record: `dotkit benchmark record <topic> --file <record.json>`. Fill the fields in [method.md](references/method.md). Write `unknown` for a value you could not read.
7. Compare: `dotkit benchmark compare <topic> --before <id> --after <id> --changed <field>`. It gives gain, loss, no change detected, inconclusive or not comparable.
8. When the verdict is inconclusive and the decision depends on it, plan more runs with a fixed count, and ask again on a shared host.

## Reply

Lead with the verdict and the numbers with unit and scope. Then give the table, the saved record IDs and what was not measured. Use the report format in [method.md](references/method.md).
