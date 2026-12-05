---
name: explain
description: Explain a part of the codebase to a novice, from the idea to the code, in plain words with an example and a small ASCII diagram. Use for "explain like I am new", "ELI5", "explain simply", "I am new to this codebase", "teach me X", "what is X" or "explain for a beginner". Not for an expert code path with file and line. Use dot:how.
---

# Explain

Teach one idea of the codebase to a reader who does not know it yet.

## Non-negotiables

- Follow [principles.md](../../principles.md): **verify**, **hold-scope**, **numbers**, **ste**, **reply**, **ascii**, **discuss**.
- Read the code before you explain it. Do not guess from names.
- Assume the reader knows general programming, but not this codebase, its domain or its framework.
- Define each project term the first time you use it. Use at most 5 new terms.
- Use one real example from this codebase, not a made-up one.
- Use an everyday comparison only when it is correct. Say where it stops being correct.
- Do not show more than 10 lines of code at a time.

## Steps

1. Find the one idea the user wants to know. If the scope is unclear, choose the most likely one, say it and continue.
2. Read the code, the docs and the DocType or table definitions for that idea.
3. Find the problem the idea solves, the main parts and one real case from start to end.
4. Write the answer from simple to detailed. Stop when the reader can do the next task alone.

## Reply

1. **In one sentence:** what X is and why it exists, in bold.
2. **Words to know:** a short list of terms, one plain line each.
3. **The picture:** an ASCII diagram of the parts and how they connect. Make it with the box kit, as in the Diagram section of [how](../how/SKILL.md), and paste the ASCII that it prints. Do not draw boxes by hand.
4. **One real example:** follow one real case step by step, in plain words.
5. **Where it lives:** 3 to 5 `file:line` links to read next, in reading order.
6. **Watch out:** 1 to 3 things that often confuse new people.
