---
name: pr-comments
description: Triage pull request review comments from Greptile, other bots or people. Fix valid comments, reply to and resolve the rest, and repeat until no thread is open. Use for /dot:pr-comments, "check greptile", "fix review comments", "reply on the pr" or "until 5/5".
disable-model-invocation: true
---

# Pull request comments

Judge each review comment on its merits. Fix valid comments and answer invalid ones. Repeat until no thread is open.

## Non-negotiables

- Read the code before agreeing with a bot.
- Fix valid comments at the root with the smallest diff. Follow **no-compat** and **no-tests** in [principles.md](../../principles.md).
- Keep replies to 1 to 2 lines in plain English. Do not thank or apologize.
- Do not commit or push without user approval, unless the user asked you to loop on your own.
- Stop after 5 rounds and report open threads.

## Steps

1. Run `dotkit pr threads <number>`. It lists each open thread with its ID, file, line and bot confidence score.
2. For each thread, read the code at that line. Mark it valid or invalid and give a one-line reason.
3. Show the triage as a table. Wait for approval unless the user said "fix all" or "auto fix".
4. Fix valid threads. Commit and push only after user approval or when the user asked you to loop on your own. Reply with `dotkit pr reply <thread> "Fixed in <sha>: <what>"`.
5. Reply to each invalid thread with its reason: `dotkit pr reply <thread> "<reason>"`. For a backward compatibility comment on code not in production, say it is the first version.
6. Resolve each answered thread with `dotkit pr resolve <thread>`.
7. When the user asks for a new bot review, comment `@greptile-apps review` with `gh pr comment <number> --body`.
8. Wait for the new review and checks with `gh pr checks <number>`. Return to step 1 until no thread is open and checks pass.

## Reply

Show the thread, verdict and action in this format:

```
Thread                     Verdict   Action
placement.py:88            valid     fixed in a1b2c3d
api.py:40 (compat)         invalid   replied: first version, no old clients
Score 5/5, 0 open threads, checks green
```
