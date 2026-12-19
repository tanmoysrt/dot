---
name: pr-comments
description: Keep an open pull request green. Triage review comments from Greptile, other bots or people, fix failed CI checks and merge conflicts, and repeat until no thread is open and checks pass. Use for /dot:pr-comments, "check greptile", "fix review comments", "reply on the pr", "until 5/5", "ci failing", "fix the ci", "fix the merge conflict", "fix the conflict", "ci failure", "greptile review", "actions/runs" or "make it green".
---

# Pull request comments

Judge each review comment on its merits. Fix valid comments and answer invalid ones. Fix failed checks and conflicts at the root. Repeat until no thread is open and checks pass, or for 5 rounds of the steps below.

## Non-negotiables

- Read the code before agreeing with a bot.
- Fix valid comments at the root with the smallest diff. Follow **no-compat** and **tests** in [principles.md](../../principles.md).
- Keep replies to 1 to 2 lines in plain English. Do not thank or apologize.
- Do not commit or push without user approval, unless the user asked you to loop on your own.
- Fix a failed check at its cause. Do not skip, retry or mark a test flaky until the log proves that the failure is not in this change.
- Update a branch in conflict by rebase on the base branch. Keep the intent of both sides. Never merge the base branch or the remote branch into a feature branch. This holds even when the repo merges pull requests with merge commits. A merge commit in a branch breaks cherry-pick backports, such as Mergify's. Pull with `git pull --rebase`.
- Push a rebased branch only with `git push --force-with-lease`, and only after approval or when the user asked you to loop on your own.
- Stop after 5 rounds. Report the open threads, failed checks and conflicts.

## Steps

1. Run `dotkit pr status <number>`. It shows the merge state and each failed check with the end of its log. Then run `dotkit pr threads <number>`. It lists each open thread with its ID, file, line and bot confidence score.
2. For each failed check, find the cause in the log. Run the same check on your machine when you can. For a conflict, list the files and what each side changed.
3. For each thread, read the code at that line. Mark it valid or invalid and give a one-line reason.
4. Show the triage of threads, checks and conflicts as one table. Wait for approval unless the user said "fix all", "auto fix", "fix the ci", "fix the conflict" or "make it green".
5. Fix valid threads and failed checks. Update the branch for a conflict and run the tests of the touched area. Commit and push only after user approval. The phrases in step 4 and a request to loop on your own approve commits and pushes too. Reply with `dotkit pr reply <thread> "Fixed in <sha>: <what>"`.
6. Reply to each invalid thread with its reason: `dotkit pr reply <thread> "<reason>"`. For a backward compatibility comment on code not in production, say it is the first version.
7. Resolve each answered thread with `dotkit pr resolve <thread>`.
8. When the user asks for a new bot review, comment `@greptile-apps review` with `gh pr comment <number> --body`.
9. Wait for the new review and checks with `gh pr checks <number> --watch` in a background job. Return to step 1 until no thread is open and checks pass.

## Reply

Show the thread, verdict and action in this format:

```
Thread                     Verdict   Action
placement.py:88            valid     fixed in a1b2c3d
api.py:40 (compat)         invalid   replied: first version, no old clients
check: unit-tests          valid     fixed in d4e5f6a: wrong fixture path
conflict with develop      valid     rebased, kept both changes in api.py
Score 5/5, 0 open threads, checks green
```
