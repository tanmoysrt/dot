---
name: pr
description: Write a pull request title and description for a bug fix, a feature or a performance change, and raise the pull request when asked. Use for /dot:pr, "raise pr", "pr description", "better pr subject" or "draft pr".
disable-model-invocation: true
---

# Pull request

Write a pull request that a reviewer understands from the title alone, and fully from the description. Raise it only when the user asks.

## Non-negotiables

- The title uses the commit format `<type>(<scope>): <Subject>`, 80 characters or fewer. It says what changed and where, so a reader knows the pull request without opening it.
- Pick the description by the kind of change: [bug.md](references/bug.md), [feature.md](references/feature.md) or [perf.md](references/perf.md).
- Link the issue on the first line when one exists: `Fixes #<n>` for a bug, `Closes #<n>` for a feature.
- Each section is 1 to 3 lines. Explain the result, not each changed file.
- A frontend change always has screenshots. A performance change always has numbers before and after.
- Do not add an AI signature, "generated with" line or co-author.
- Do not push or create the pull request until the user asks.

## Steps

1. Read the branch: `git log --oneline <base>..HEAD` and `git diff <base>...HEAD --stat`. Find the linked issue, if any.
2. Pick the kind: bug, feature or perf. Read its template.
3. Write the title and the description. Fill each section the template asks for: the state chart and the pseudocode for a feature, the `dotkit bench` results for a performance change.
4. Run `dotkit lint commit --message "<title>" --max-length 80`. Run `printf '%s' "<description>" | dotkit lint prose --stdin`. Fix each finding.
5. Show the title and the description. Wait for approval.
6. When asked, push the branch and run `gh pr create --title "<title>" --body "<body>"`. Add `--draft` or `--label <label>` when the user asks.

## Reply

The title, then the description in its template.
