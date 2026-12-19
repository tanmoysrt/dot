---
name: figure-out
description: Find the cause of a bug, plan a feature, split a large goal into phases, investigate an unknown or improve a slow path. Use for /dot:figure-out, "figure out", "find the root cause", "investigate", "check why", "debug the issue", "why is it slow", "build this feature", "architect", "make X HA", "roadmap" or "split into phases".
---

# Figure out

Choose a method for a bug, feature, large goal, unknown cause or slow path. Give the user its cause, plan, roadmap or fix.

## Non-negotiables

- Follow [principles.md](../../principles.md).
- Keep the log append-only. Never edit old entries.
- After an investigation, continue with bug or feature work only after the user approves the fix. Keep the same log and confirmed cause. Do not investigate again.
- Before the research, find what the request is about. Its main word can name 2 things in the repo, such as a VM or the host that runs it. In that case, ask which one first.
- Take the numbers and decisions the user gives as facts. Do not argue against them. Measure only to compare before and after a change.
- Read the latest upstream code (`git fetch`) before you say that a feature or tool does not exist.
- Follow **act-on-approval** and **hold-scope**.
- A plan for the user, in chat or published, shows the final plan only. Leave out the findings, rejected ideas and review notes, such as what Codex said. Put a link to the log after the plan.

## Steps

1. Choose a category and say it in one line:
   | Category | When | Read |
   |---|---|---|
   | bug | Known wrong behavior, fix it | [bug.md](references/bug.md) |
   | feature | New or changed behavior | [feature.md](references/feature.md) |
   | architect | A large goal across many parts, such as "make X HA", "design the system for", "roadmap" or "phases" | [architect.md](references/architect.md) |
   | investigate | Cause unknown, or "investigate", "find out", "check why" | [investigate.md](references/investigate.md) |
   | perf | Slow, high CPU, high memory, latency | [perf.md](references/perf.md) |
2. If a bug's cause is unknown, start with investigate. Read the category file and any linked skill needed for a step.
3. For bug, investigate and perf, write each hypothesis, test, result and change to an append-only log:
   ```
   dotkit log <slug> "<what and the result>" --kind hypothesis|test|result|change|decision
   ```
   The log is in `.tmp/logs/<slug>.md`. Read it with `dotkit log <slug>` after a break or compaction.
4. When a fix or a check must run on many servers, VMs or sites, switch to [rollout](../rollout/SKILL.md). This includes requests such as "queue another 50" or "status every minute".

## Reply

One line with the category. Then the reply that the category file gives. End with the path to the log for bug, investigate and perf.
