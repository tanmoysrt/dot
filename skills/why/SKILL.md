---
name: why
description: Explain why code has its current design from commits, blame and pull request discussion. Use for "why did we do this", "why is this here", "trace the commit", "who added this" or a regression hunt. Not for how code runs now. Use dot:how.
---

# Why

Explain code's history. Give its reason and evidence.

## Non-negotiables

- Answer from the record, not the code.
- Follow [principles.md](../../principles.md): **verify**, **hold-scope**, **short**.

## Steps

1. Find the target file, lines or symbol. Find a symbol's file and lines first.
2. Run `dotkit why <path>:<start>-<end>`. It lists the commits that wrote those lines, oldest first, with the pull request number.
3. Read relevant commits with `git show <sha>` and `gh pr view <n> --comments`. For a deleted line, use `git log -S '<text>'`.
4. For a regression, find the first bad commit. Compare behavior before and after it. Use `git bisect` when the range is large and an existing check can identify good and bad commits.

## Reply

- Give the reason in 1 to 3 sentences.
- Give proof: the commit, pull request number if available, and a short quote from the author.
- Mark each inference as an inference. Say what the record does not answer.
