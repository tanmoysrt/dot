---
name: figure-out
description: "Figure out a bug, a feature, an unknown cause or a slow path, with the right method for each. Use for /dot:figure-out, 'figure out', 'find the root cause', 'investigate', 'why is it slow', 'build this feature'."
disable-model-invocation: true
---

# Figure out

Follow [principles.md](../../principles.md). They apply to each step.

## 1. Pick the category

| Category | When | Read |
|---|---|---|
| bug | Known wrong behavior, fix it | [bug.md](references/bug.md) |
| feature | New or changed behavior | [feature.md](references/feature.md) |
| investigate | Cause unknown, or "investigate", "find out", "check why" | [investigate.md](references/investigate.md) |
| perf | Slow, high CPU, high memory, latency | [perf.md](references/perf.md) |

Say the category in one line. When the cause of a bug is unknown, start with investigate. Read the file for the category, and the skills it links when a step needs them.

## 2. Keep a log

For bug, investigate and perf, write each hypothesis, test, result and change to an append-only log:

```
dotkit log <slug> "<what and the result>" --kind hypothesis|test|result|change|decision
```

The log is in `.tmp/logs/<slug>.md`. Read it with `dotkit log <slug>` before you continue after a break or a compaction. Never edit old entries.

## 3. Continue after investigate

Investigate ends with a cause and a proposed fix. When the user approves the fix, continue with bug or feature. Keep the same log and the confirmed cause. Do not reproduce or investigate again.
