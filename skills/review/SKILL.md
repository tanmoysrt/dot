---
name: review
description: Get a Codex review of your work and fix valid findings, review someone else's pull request and report, or review text with Codex Luna. Use for /dot:review, "review with codex", "take review from codex", "review this pr", "any security hole" or "review the content".
disable-model-invocation: true
---

# Review

Get a second opinion from Codex, check each finding and act on valid ones. Codex runs with stdin closed, so it never waits for input.

## Non-negotiables

- Use the model and effort the user names. Defaults: `gpt-6.1-sol` medium for code and `gpt-6-luna` medium for text.
- Check each finding in the code before acting. Codex is not always right.
- For another person's pull request, report only. Do not edit, commit or comment unless the user asks.
- Stop after 3 rounds and report open findings.

## Steps

1. Pick the target and run the matching command:
   - Your uncommitted work: `dotkit review`
   - Your branch: `dotkit review --base main`
   - One commit: `dotkit review --commit <sha>`
   - Another person's pull request: `dotkit review --pr <number>`
   - Text such as docs or skills: `dotkit review --text <files>`
   Add `--model`, `--effort high` or `--focus "<area>"` when the user asks.
2. For each finding, read the code and mark it valid or invalid with a one-line reason.
3. For your own work, fix valid findings with the smallest diff and run the review again. Repeat until it says "No findings", for at most 3 rounds.
4. For another person's pull request, write the report. Do not fix it.

## Reply

Show each finding, verdict and action in this format:

```
Finding                                  Verdict   Action
P1 pull.py:66 newest score not picked    valid     fixed
P3 review.py:20 name clash               invalid   pid in name already
Round 2: No findings
```
