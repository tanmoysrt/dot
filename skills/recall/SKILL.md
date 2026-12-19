---
name: recall
description: Find a past Claude Code, Codex or pi session and what was found or decided in it. Use for /dot:recall, "recall", "find the conversation where", "do you remember", "what did we find last time", "the session where we" or "which app was it". Not for the current session.
---

# Recall

Find the past session that holds the answer. Quote what it found. Do not do the work again.

## Non-negotiables

- Follow [principles.md](../../principles.md): **verify**, **short**.
- Search with `dotkit recall`. Do not guess from memory.
- A past answer is true as of its date. Before you act on it, check that the code or the system is still the same.

## Steps

1. Pick 2 to 4 rare words from the request, such as a name, an error, a file, a host or a number. Leave out common words such as "fix" or "check".
2. Run `dotkit recall <words> --days 30`. It shows the newest sessions that contain all the words, with the resume command, the file and the best excerpts.
3. With no result, use fewer or other words, or more `--days`. With too many results, add a word.
4. Open the best session file. Read the messages around the excerpt with `grep -n` and a line range. Find the answer, not only the question.

## Reply

```
Session   2026-12-04, claude --resume 6e329bdb-90b5-49b2-8e13-d1213ebe1da9
Answer    <what the session found or decided, in 1 to 2 lines>
Evidence  "<short quote from the session>"
```

Say what the session did not answer. When you checked the current state, say what changed since then.
