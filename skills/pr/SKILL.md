---
name: pr
description: Write a short pull request title and description, and raise the pull request when asked. Use for /dot:pr, "raise pr", "pr description", "better pr subject", "draft pr".
disable-model-invocation: true
---

# Pull request

Write a pull request that a reviewer understands in 30 seconds. Raise it only when the user asks.

## Non-negotiables

- The title follows the commit format: `<type>(<scope>): <Subject>`.
- The description has two sections, Problem and Solution. 4 to 6 lines in total.
- Explain what was wrong and what the fix does. Do not list each changed file or internal step.
- No AI signature, no "generated with" line, no co-author.
- Do not push or create the pull request until the user asks.

## Steps

1. Read the branch diff: `git log --oneline <base>..HEAD` and `git diff <base>...HEAD --stat`.
2. Write the title and the description.
3. Run `dotkit lint commit --message "<title>"`. Run `printf '%s' "<description>" | dotkit lint prose --stdin`. Fix each finding.
4. Show the title and the description. Wait for approval.
5. When asked, push the branch and run `gh pr create --title "<title>" --body "<body>"`. Add `--draft` or `--label <label>` when the user asks.

## Format

```
## Problem
<what was wrong or missing, 1 to 3 lines>

## Solution
<what the change does, 1 to 3 lines>
```
