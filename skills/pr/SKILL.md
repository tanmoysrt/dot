---
name: pr
description: Write a pull request title and description for a bug fix, a feature or a performance change, and raise the pull request when asked. Use for /dot:pr, "raise pr", "raise pr directly", "pr description", "update the pr", "better pr subject", "draft pr", "add backport label", "manual backport", "raise an issue" or "create issues".
---

# Pull request

Write a pull request that a reviewer understands from the title alone, and fully from the description. Raise it only when the user asks.

## Non-negotiables

- The title uses the commit format `<type>(<scope>): <Subject>`, 80 characters or fewer. It says what changed and where, so a reader knows the pull request without opening it.
- Pick the description by the kind of change: [bug.md](references/bug.md), [feature.md](references/feature.md) or [perf.md](references/perf.md).
- Link the issue on the first line when one exists: `Fixes #<n>` for a bug, `Closes #<n>` for a feature.
- Each section is 1 to 3 lines. Explain the result, not each changed file.
- For a frontend change, take the screenshots yourself with the browser when the app runs. When you cannot, leave the section out. Do not ask the user for them. A performance change always has numbers before and after.
- Describe the final state of the change. Do not list the fixes made during the work.
- For a security fix, use a neutral title and description. Do not name the attack, the exploit or the affected input.
- Do not add an AI signature, "generated with" line or co-author.
- Do not push or create the pull request until the user asks.
- "raise pr" does not start [simplify](../simplify/SKILL.md) or [review](../review/SKILL.md). Run them only when the user asks, or use [ship-it](../ship-it/SKILL.md) for the full flow.
- To raise an issue, use [bug.md](references/bug.md) or [feature.md](references/feature.md), and leave out the test and screenshot sections. Run `gh issue create`. Leave out production data: host names, IP addresses, customer, site and team names, and secrets. Describe the fault in general words.
- When the change needs pull requests in more than one repo, link them to each other under `Depends on`. Give the merge and deploy order.

## Steps

1. Read the branch: `git log --oneline <base>..HEAD` and `git diff <base>...HEAD --stat`. Find the linked issue, if any. Work may not be committed yet, or may be on the base branch. Then, to raise a pull request, first plan the commits by [commit](../commit/SKILL.md) on a new branch.
2. Pick the kind: bug, feature or perf. Read its template.
3. Write the title and the description. Fill each section the template asks for: the state chart and the pseudocode for a feature, the `dotkit bench` results for a performance change.
4. Run `dotkit lint commit --message "<title>" --max-length 80`. Run `printf '%s' "<description>" | dotkit lint prose --stdin`. Fix each finding.
5. Show the title and the description. Wait for approval.
6. When asked, push the branch and run `gh pr create --title "<title>" --body "<body>"`. Add `--draft` or `--label <label>` when the user asks.
7. For a fix, run `gh label list --search backport`. When the repo has backport labels, ask which branches need it, unless the user already said. For a failed automatic backport or a stack, follow [backport.md](references/backport.md).

## Reply

The title, then the description in its template, then the diff size from `git diff --shortstat <base>...HEAD`. After the pull request is open, give its link.
