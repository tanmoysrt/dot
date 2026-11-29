---
name: commit
description: Plan small conventional commits, then stage and show one commit at a time. Use for /dot:commit, "plan the commits", "commit message", "stage and commit" or "split into commits".
disable-model-invocation: true
---

# Commit

Split the work into small commits, each with one purpose. The user reviews each commit before it is made.

## Non-negotiables

- Do not commit or push until the user approves that commit.
- Use `<type>(<scope>): <Subject in sentence case>`. Types: feat, fix, refactor, perf, docs, test, chore, build, ci, revert, style.
- Use only scopes allowed by the repo. Find them in the repo's `CLAUDE.md` or `AGENTS.md`. If neither lists scopes, use the service or top folder name and ask.
- Do not add a co-author, session or "generated with" line.
- Add a body only when the subject cannot explain the reason. Keep it to 1 to 3 lines.
- Do not reveal a security fix in the message.
- Do not stage another person's work or files outside the plan.

## Steps

1. Read `git status` and `git diff`. Read repo rules in `CLAUDE.md`.
2. Plan commits so each builds and does one thing. Show a table with number, files or hunks, and message.
3. Wait for approval of the plan.
4. Stage only the first commit with `git add -p` or path lists. Show `git diff --cached --stat` and the message. When the user wants to read the full diff, open it with [show](../show/SKILL.md): `dotkit show --diff -- --staged`.
5. Run `dotkit lint commit --message "<message>" --scopes atlas,metal` with the allowed scopes, comma separated. Fix each finding.
6. Commit when the user says "next" or "commit", then stage the next one. Repeat.

## Reply

Show the commit plan as a table:

```
#  Files                          Message
1  vm/placement.py                fix(atlas): Skip full hosts during placement
2  vm/doctype/virtual_machine/*   feat(atlas): Add zone to virtual machine
```
