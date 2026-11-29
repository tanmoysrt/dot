# Investigate

Read first, make hypotheses, test them in order, report. Do not fix unless the user asks.

1. **Frame.** Write the symptom, where it occurs and since when. Log it.
2. **Read.** Follow the code path of the symptom (see [how](../../how/SKILL.md)). Collect facts: logs, errors, metrics, config. For "since when", check recent changes with `git log` and [why](../../why/SKILL.md).
3. **Hypotheses.** List 3 to 5 possible causes. Rank them by likelihood, then by how cheap the test is. Log each one.
4. **Test in order.** For each hypothesis, say what result confirms it and what result rejects it. Run the test. Log the result. Stop when one cause is confirmed by a reproduction or by direct evidence. Call a cause probable only when no available test can confirm it, and say which evidence is missing.
5. **Real systems.** Read before you write. On a shared host, ask before each change. Make a change only if you can undo it. Never change production.

## Reply

- Cause: confirmed or probable, in 1 to 2 lines.
- Evidence: the test that proved it.
- Rejected: each hypothesis that failed, with the reason, in one line each.
- Fix: the proposed fix, and its category (bug or feature).
- Log: the path.
