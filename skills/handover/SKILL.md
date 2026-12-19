---
name: handover
description: Write a compact prompt so another agent or session can continue without the chat history. Use for /dot:handover, "write a handover", "make a handover", "save handover", "prompt for another agent", "prepare context for next session" or "compact this".
---

# Handover

Write only what the next agent needs to continue. The next agent cannot see this chat.

## Non-negotiables

- Include facts only: what is done, what is open and what was decided. Do not tell the story of how you got there.
- Give exact paths, branches, commit hashes, commands and IDs. The next agent cannot guess them.
- State each user decision and its reason so the next agent does not ask again.
- Name the rules that apply: skills, `CLAUDE.md` and the user's preferences from this chat.
- Keep it under 60 lines.

## Steps

1. Run `git status`, `git log --oneline -10` and `git stash list`. Note the branch and uncommitted files.
2. Read any work logs with `dotkit log <slug>`.
3. Write the handover to `.tmp/handover/<slug>.md` in this format:

   ```
   # <task in one line>

   Goal: <what done looks like>
   Repo: <path>  Branch: <branch>  Last commit: <sha subject>

   Done
   - <fact with path or sha>

   Open
   1. <next step, with the command or file>

   Decisions
   - <decision>: <reason>

   Rules
   - <skill, CLAUDE.md or user preference that applies>

   Context
   - <logs, plans, pull requests, hosts>
   ```

4. Show the path and first 5 lines.

## Reply

Give the handover path and its first 5 lines.
