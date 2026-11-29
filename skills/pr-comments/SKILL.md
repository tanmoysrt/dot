---
name: pr-comments
description: Triage review comments on a pull request, from Greptile, other bots or people. Fix the valid ones, reply to and resolve the rest, and repeat until the review is clean. Use for /dot:pr-comments, "check greptile", "fix review comments", "reply on the pr", "until 5/5".
disable-model-invocation: true
---

# Pull request comments

Judge each review comment on its merits. Fix what is right. Answer what is wrong. Repeat until no thread is open.

## Non-negotiables

- A bot is not always right. Read the code before you agree.
- Fix a valid comment at the root, with the smallest diff. Follow **no-compat** and **no-tests** in [principles.md](../../principles.md).
- Replies are 1 to 2 lines, in plain English. No thanks, no apology.
- Do not commit or push without the user's approval, unless the user said to loop on their own.
- Stop after 5 rounds and report what is still open.

## Steps

1. Run `dotkit pr threads <number>`. It lists each open thread with its ID, file, line and the bot confidence score.
2. For each thread, read the code at that line. Mark it valid or invalid, with a one-line reason.
3. Show the triage as a table. Wait for approval, unless the user said "fix all" or "auto fix".
4. Fix the valid threads. Commit and push only after the user approves, or when the user said to loop on their own. Reply with `dotkit pr reply <thread> "Fixed in <sha>: <what>"`.
5. Reply to each invalid thread with the reason: `dotkit pr reply <thread> "<reason>"`. For a backward compatibility comment on code not in production, say it is the first version.
6. Resolve each answered thread: `dotkit pr resolve <thread>`.
7. When the user asks for a new bot review, comment `@greptile-apps review` with `gh pr comment <number> --body`.
8. Wait for the new review and the checks (`gh pr checks <number>`). Go back to step 1 until no thread is open and the checks pass.

## Reply

```
Thread                     Verdict   Action
placement.py:88            valid     fixed in a1b2c3d
api.py:40 (compat)         invalid   replied: first version, no old clients
Score 5/5, 0 open threads, checks green
```
