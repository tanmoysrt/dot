---
name: why
description: "Explain why code is the way it is, from the git record: commits, blame and pull request discussion. Use for 'why did we do this', 'why is this here', 'trace the commit', 'who added this', or a regression hunt. Not for how code runs now: use dot:how."
---

# Why

Answer from the record, not from the code. Follow [principles.md](../../principles.md): **verify**, **short**.

1. Find the target: a file, a line range or a symbol. For a symbol, find its file and lines first.
2. Run `dotkit why <path>:<start>-<end>`. It lists the commits that wrote those lines, oldest first, with the pull request number.
3. Read only the commits that matter: `git show <sha>` and `gh pr view <n> --comments`. For a deleted line, use `git log -S '<text>'`.
4. For a regression, find the first bad commit. Compare the behavior before and after it. Use `git bisect` when the range is large and an existing check can tell good from bad.

## Reply

- The reason, in 1 to 3 sentences.
- The proof: the commit, the pull request number when there is one, and a short quote from the author.
- Mark each inference as an inference. Say what the record does not answer.
