---
name: review
description: Review your own work before handover, first by yourself, then with a focused Codex second opinion when Codex is available. Use for /dot:review, "review your work", "review with codex", "take review from codex", "any security hole", "review the changes", "review current changes", "codex review" or "review the content". For another person's pull request, use dot:pr-review.
---

# Review

Review the change yourself and fix what you find. Then ask Codex about the parts where a second opinion helps, and fix again before handover. The review works without Codex.

## Non-negotiables

- Finish your own review and fixes before you call Codex.
- Ask Codex only about selected parts. Name them with `--focus`.
- Use `gpt-6.1-sol` for code and logic, and `gpt-6-luna` for prose and text. `dotkit review` picks them: Sol by default, Luna with `--text`. Use medium effort unless the user names another.
- When `dotkit review` prints "Codex review skipped", finish with your own review and say that Codex did not run.
- Check each Codex finding in the code. Codex is not always right.
- Set the risk level from what the change touches, not from its size. Use the highest level that fits. The level sets how deep the review goes:
  - **low**: docs, tests, text, or a local change that tests cover. Do your own review only. Skip Codex unless the user asks for it.
  - **medium**: a behavior change inside one module. Do your own review and one Codex round.
  - **high**: an API, wire or data contract, a migration, a lock, a background job, permissions, secrets or money. Run [blast-radius](../blast-radius/SKILL.md), then up to 3 Codex rounds.
- Stop after 3 Codex rounds and report the open findings. If the same finding comes back each round, propose a different approach.

## Steps

1. Find the change: uncommitted work, the branch (`--base main`) or one commit (`--commit <sha>`).
2. Set the risk level. Read the repo rules: the agent file (`AGENTS.md` or `CLAUDE.md`), `.greptile/rules.md` and any review checklist.
3. Review the change yourself. Check:
   - wrong behavior, edge cases and error handling
   - races, locks, retries and partial failure
   - API, data and wire contracts
   - security: permissions, input and secrets
   - the existing pattern, names and comments, by [simplify](../simplify/SKILL.md)
   - tests, by **tests** in [principles.md](../../principles.md)
4. Run `dotkit lint complexity`, `dotkit lint names` and `dotkit lint comments`. For text, run `dotkit lint prose`.
5. Fix the valid findings with the smallest diff. Run the build and tests.
6. For medium and high risk, pick the parts that need a second opinion, such as a lock order, a state change or a public contract. Run `dotkit review --focus "<parts>" --rules <rule files>` with the same target flag. For docs and skills, run `dotkit review --text <files>`.
7. Check each finding. Fix the valid ones, then ask Codex again about what you changed. Stop at "No findings" or after 3 rounds.
8. Save each valid finding that shows a repeated kind of mistake by **lessons** in [principles.md](../../principles.md).

## Reply

```
Risk: high (lock order in placement)
Finding                                  Source  Verdict   Action
P1 placement.py:66 save after SSH call   self    valid     fixed
P2 pull.py:66 newest score not picked    Codex   valid     fixed
P3 review.py:20 name clash               Codex   invalid   pid in name already
Codex round 2: No findings
```
