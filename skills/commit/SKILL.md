---
name: commit
description: Plan the diff as small conventional commits, then stage and show one commit at a time. Use for /dot:commit, "plan the commits", "commit message", "stage and commit", "split into commits".
disable-model-invocation: true
---

# Commit

Split the work into small commits that each do one thing. The user reviews each commit before it is made.

## Non-negotiables

- Do not commit or push until the user says so for this commit.
- Use `<type>(<scope>): <Subject in sentence case>`. Types: feat, fix, refactor, perf, docs, test, chore, build, ci.
- Use only the scopes the repo allows. Find them in the repo `CLAUDE.md` or `AGENTS.md`. If there are none, use the service or top folder name, and ask.
- Do not add a co-author, session or "generated with" line.
- Add a body only when the subject cannot carry the reason. Keep it to 1 to 3 lines.
- Do not reveal a security fix in the message.
- Do not stage another person's work or files outside the plan.

## Steps

1. Read `git status` and `git diff`. Read the repo rules in `CLAUDE.md`.
2. Plan the commits. Each commit builds and does one thing. Show the plan as a table: number, files or hunks, message.
3. Wait for approval of the plan.
4. Stage the first commit only. Use `git add -p` or path lists. Show `git diff --cached --stat` and the message.
5. Run `dotkit lint commit --message "<message>" --scopes atlas,metal` with the allowed scopes, comma separated. Fix each finding.
6. Commit when the user says "next" or "commit". Then stage the next one. Repeat.

## Reply

```
#  Files                          Message
1  vm/placement.py                fix(atlas): Skip full hosts during placement
2  vm/doctype/virtual_machine/*   feat(atlas): Add zone to virtual machine
```
