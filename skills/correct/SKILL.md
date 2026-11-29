---
name: correct
description: Find the mistakes that keep coming back in a repo and stop each one with structure, a type, a check or a test. Use for /dot:correct, "same mistake again", "stop agents doing this" or "make this rule enforced".
disable-model-invocation: true
---

# Correct

Written rules are advice. Change the repo so the next engineer or agent cannot repeat the mistake.

## Non-negotiables

- A mistake counts as a pattern after it happens twice. Show evidence for both times.
- Fix each class at the highest level that works.
  1. Structure: Give each piece of state one owner and each job one way to run. Delete the old way an agent might copy.
  2. Types: Make it impossible to write the wrong state.
  3. Lint or CI check: Name the correct choice in its error message.
  4. Test: Make it fail when behavior breaks.
  5. Rule in the agent file: Use this only for judgments no check can make.
- Use an existing tool, such as ruff or golangci-lint, before writing a check.
- If old code already fails a new check, make the check fail only on new violations.
- Show that each new check catches a real past mistake.
- Follow **propose-first** and **no-commit** in [principles.md](../../principles.md).

## Steps

1. Collect evidence from fix and revert commits (`git log -i --grep='^fix' --grep='^revert' --since='3 months ago' --stat`), review comments (`gh`), agent file rules and warnings, and user corrections.
2. Group the mistakes into classes. Count each one.
3. For the most common classes, pick a level. Explain why the next higher level will not work.
4. Show the table and wait for approval.
5. Fix one class at a time. Run the check on the old faulty code, then on the current code. Use the same command locally and in CI.
6. In the agent file, keep a table that maps each rule to its enforcement. Remove a rule when its mistake cannot happen again.

## Reply

```
Mistake           Evidence              Level      Enforced by                Proof
saved stale doc   4: 3f2a91c, 91be04d   structure  only update_status() saves  fails on 3f2a91c
```
