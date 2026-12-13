---
name: audit-installed-skills
description: Audit the installed Claude Code, Codex and pi skills against past sessions. Find which skills are used, unused, never loaded, costing context without help, or followed by corrections. Use for /dot:audit-installed-skills, "audit my skills", "which skills do I use", "unused skills", "skill bloat", "prune skills" or "which skill makes things worse".
---

# Audit installed skills

Score each installed skill from what happened in past sessions. Propose removals and fixes. Change nothing until the user approves.

## Non-negotiables

- Follow [principles.md](../../principles.md): **verify**, **numbers**, **hold-scope**, **reply**.
- Before the scan, ask the user to confirm the window: 30 days by default. Skip the question when the user already gave a window.
- Take the numbers from `dotkit skill-audit`. Do not count by hand.
- A "worse" verdict is a signal from the next user message, not proof. Read the session around each sample before you blame the skill.
- An unused skill can be a routing problem. Before you propose a removal, check with `dotkit recall` whether its kind of request came up in the window. If such a request came up, propose a description fix, not a removal.
- Do not remove a managed skill, such as the claude.ai synced skills or the Codex `.system` skills.
- Some skills come from a source repo, such as a plugin read from a folder or a symlink. Change the source, not the installed copy.
- Make each removal reversible, and give its undo command:
  - local folder: `mv <folder> ~/.claude/skill-audit/<date>/removed/<tool>/<name>`. Undo: move it back to `<folder>`.
  - symlink: `rm <link>`, which keeps the target. Undo: `ln -s <target> <link>`.
  - plugin: `claude plugin uninstall <id>`. Undo: `claude plugin install <id>`.

## Steps

1. Ask: "Audit the last 30 days of sessions? Give another number of days if you want." Wait for the answer.
2. Run `dotkit skill-audit --days <days>`. It finds every installed skill, reads the Claude Code, Codex and pi session files once, and prints the scorecard. Add `--all` to see the skills that need no action. The full data is in `.tmp/skill-audit.json`.
3. Read the verdicts:
   - **worse**: 3 or more rated replies, and 40% or more of them corrections. Open each sample with its resume command or `grep -n` in the session file. Say whether the skill caused the correction. A rejected tool call is counted apart, as `rej`, and is not a correction. Copies of one session, such as a fork or a resume, count once.
   - **unused**: enabled and older than 14 days, with 0 opens. Check the requests with `dotkit recall`.
   - **specialist**: 1 or 2 opens with no correction. It loads when its kind of request comes. Keep it.
   - **rare**: 1 or 2 opens with a correction, and its description is in the model's skill list in each session. Read the sample. When the skill loaded for a request that does not fit it, propose a narrower description or slash-only (`disable-model-invocation: true`).
   - **heavy**: a body of 2000 tokens or more, opened 3 or more times, and never accepted. An accept is a user reply such as "ok" or "looks good" after an open. Propose a split into references.
   - **unreachable**: the files exist, but the tool never loads them, such as a skill folder one level too deep.
   - **duplicate**: two enabled skills with the same short name in one tool.
   - **disabled**: a plugin that is installed but disabled in `claude plugin list`. It costs no context. Propose to uninstall it only when the user does not plan to use it.
   - **references never read**: a reference file of a used skill that no session read. Before you propose to merge it or delete it, `grep` the skills for links to it.
4. Show the scorecard and the proposals. Wait for approval.
5. Apply the approved changes. Run the audit again and show the new counts.

## Reply

```
Window    30 days, 1367 sessions (claude 574, codex 529, pi 264)
Context   Claude Code skill list: about 6400 tokens in each session (estimate)

Verdict      Skill                        Opens  Evidence                  Proposal               Undo
unreachable  ~/.claude/skills/impl/* (14)  0      folder one level too deep  move to removed/      mv back
rare         claude:ui-design             2      51 list tokens x 574       slash-only             remove the line
worse        claude:example               9      4 of 6 replies corrected   fix step 3 (sample)    git revert
```

Then the counts before and after, and each undo command.
