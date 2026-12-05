---
name: ship-it
description: Clean up, review, commit and ship the current work in one flow, with automatic self and Codex reviews and one approval stop. Use for /dot:ship-it, "ship it", "ship this", "wrap it up", "commit and raise pr" or "release it". Not for "raise pr" alone or "raise pr directly". Use dot:pr. Not for CI, conflicts or review comments after the pull request opens. Use dot:pr-comments.
---

# Ship it

Run simplify, review, blast-radius, commit and pr as one flow. The agent runs each review without a request from the user. The user stops the flow once, before the first commit.

## Non-negotiables

- Follow [principles.md](../../principles.md): **verify**, **no-commit**, **discuss**.
- Do not commit, push or release before the user says "go" to the plan. "ship it" starts the flow. It is not the "go".
- Follow each linked skill, but skip its own approval stop. The plan table here replaces those stops.
- Run the Codex review at every risk level, also for docs and tests. This replaces the low-risk skip in review. When Codex is not available, say so in the plan.
- Do not continue after a failed build, test, lint or valid finding. Fix it and run the check again. Never skip a check to ship.
- Do not merge. Stop at the pull request link or the release.

## Steps

1. Find the change: uncommitted work and the commits on the branch that are not pushed. Read the repo agent file (`AGENTS.md` or `CLAUDE.md`) for its test, commit and release rules.
2. **Clean up** by [simplify](../simplify/SKILL.md). Make the changes without its approval stop. Keep the behavior the same.
3. **Review** by [review](../review/SKILL.md). For an API, data or wire contract, a migration, a lock, a background job, permissions or secrets, also run [blast-radius](../blast-radius/SKILL.md). Run `dotkit review` with `--focus`, or `--text` for docs and skills, at each risk level. Fix the valid findings. Stop at "No findings". When valid findings remain after 3 rounds, stop the flow and report them.
4. Plan the commits by [commit](../commit/SKILL.md). Choose the next step:
   - On a branch in a `gh stack`: one pull request for each branch by [pr](../pr/SKILL.md), bottom first. Review each branch alone with `dotkit review --base <branch below>`.
   - On a feature branch: a pull request by [pr](../pr/SKILL.md). Write its title and description now.
   - On the main or develop branch of a repo whose agent file gives a release step: that release.
   - Otherwise: push only.
5. Show the plan and wait for "go".
6. Make each planned commit. Before each one, run `dotkit lint commit` on its message.
7. **Review again** after the commits: `dotkit review --base <base>` for the whole branch. Fix a valid finding in a new commit and review again. When valid findings remain after 3 rounds, do not push. Report them. Show the user each new commit.
8. Push. For a stack, run `gh stack submit`. On a feature branch, open the pull request with `gh pr create`. On the main or develop branch, run the release step when the agent file gives one.

## Reply

The plan, before "go":

```
Cleanup     inline parse_options, mem_mib -> memory_mib
Review      risk medium. self: 2 fixed. Codex round 2: No findings
Blast       skipped (no contract change)
Commits     1 fix(placement): Save the host after the SSH call
            2 refactor(placement): Use full names
Next        pull request "fix(placement): Save the host after the SSH call"
Diff        4 files, +62 -31 (git diff --shortstat <base>)
```

After shipping, report the commits, the diff size from `git diff --shortstat <base>...HEAD`, the final review result and the pull request link or the release version.
