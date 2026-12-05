# Backport

Bring a merged fix to a release branch, such as `version-15` or `master`, when the automatic backport fails or cannot run.

## Labels

- Use the labels the repo already has. Find them with `gh label list --search backport`. Do not make a new label.
- Add a label with `gh pr edit <number> --add-label "<label>"`. A bot such as Mergify opens the backport pull request after the merge.

## Manual backport

Do this when the bot reports a conflict, or the user asks for a manual backport.

1. `git fetch upstream` and `git switch -c backport/<number>-<branch> upstream/<branch>`.
2. `git cherry-pick -x <merge or squash commit>`. For a merge commit, add `-m 1`.
3. Fix each conflict for the release branch. Keep the intent of the fix. Do not bring in code that the release branch does not have. When the fix needs an earlier change, stop and name that change.
4. Run the tests of the touched area on the release branch.
5. Open the pull request against `<branch>` with the title of the original and the suffix ` (backport #<number>)`. The body is `Backport of #<number>`, then one line for each conflict you fixed and how.

## Stack

When stacked pull requests need a backport, the bot opens one backport for each merge. The later ones conflict, because an earlier one is not merged yet.

- Do not add the backport label to the pull requests of the stack.
- After the whole stack merges, make one manual backport branch, and cherry-pick the commits in the order they merged, bottom first.
