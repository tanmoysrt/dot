# Investigate

Test possible causes in order. Give the user a confirmed or probable cause and proposed fix.

## Non-negotiables

- Do not fix unless the user asks. Follow **hold-scope** in [principles.md](../../../principles.md).
- Read before you write.
- On a shared host, ask before each change.
- Read production freely: logs, queries, metrics and status. Change production only after the user approves that change in this chat. Show the exact command in the proposal. After approval, run it yourself, and make only changes you can undo. A dev or test machine that the user names is not production.
- Call a cause probable only when no available test can confirm it. Say what evidence is missing.

## Steps

1. Write the symptom, where it occurs and since when. Log it.
2. Follow the symptom's code path (see [how](../../how/SKILL.md)). Collect facts: logs, errors, metrics and config. For "since when", check recent changes with `git log` and [why](../../how/references/why.md).
3. List 3 to 5 possible causes. Rank them by likelihood, then by test cost. Log each one.
4. For each cause, state what result confirms it and what result rejects it. Run the test and log its result.
5. Stop when a reproduction or direct evidence confirms one cause.

## Reply

- Cause: confirmed or probable, in 1 to 2 lines.
- Evidence: the test that proved it.
- Rejected: each failed hypothesis and why, one line each.
- Fix: the smallest fix that solves most of the problem, and its category (bug or feature). Other fixes get one line each.
- Log: the path.
