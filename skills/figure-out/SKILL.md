---
name: figure-out
description: Find the cause of a bug, plan a feature, split a large goal into phases, investigate an unknown or improve a slow path. Use for /dot:figure-out, "figure out", "find the root cause", "investigate", "why is it slow", "build this feature", "architect", "make X HA", "roadmap" or "split into phases".
---

# Figure out

Choose a method for a bug, feature, large goal, unknown cause or slow path. Give the user its cause, plan, roadmap or fix.

## Non-negotiables

- Follow [principles.md](../../principles.md).
- Keep the log append-only. Never edit old entries.
- After an investigation, continue with bug or feature work only after the user approves the fix. Keep the same log and confirmed cause. Do not investigate again.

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
