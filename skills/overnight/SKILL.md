---
name: overnight
description: Run long, multi-phase work while the user is away, such as an overnight audit or feature build, and keep going until every item is done and checked. Use for /dot:overnight, "dont wait for me", "going to sleep", "by morning" or "keep doing".
disable-model-invocation: true
---

# Overnight

Work through a list of items without the user, check each one for real, and leave a short handover for the morning.

## Non-negotiables

- Follow [principles.md](../../principles.md): **verify**, **root-cause**, **smallest-diff**, **no-commit**, **reply**, **short**.
- Do not ask the user a question and do not wait. Take the default that fits the brief, write it in the decisions list, and continue.
- When a step is blocked, such as by a permission denial or a missing access, do not work around it. Write it down and go to the next item.
- Do not say the run is done while an item is open and time is left. Keep the state in the file, not in the chat.
- Run at most 2 agents or jobs at the same time. Do the main work yourself.
- Check each claim by running it. Open each page you publish and look at it before you give the link.
- Keep each item small. Split an item that grows past about 300 changed lines, or mark it for the morning.

## Steps

1. **Brief.** Before the user leaves, confirm in one short message:
   - the goal and a "done" check that you can measure, such as "all 52 checks have a rule" or "CI is green"
   - what you may change, which servers you may use, and the push, pull request and branch policy
   - the stop time
2. **State file.** Write `.tmp/overnight/<slug>/state.md`. Put in it the brief word for word, the decisions list and the metric at the start. Add the item list with a state for each item: `todo`, `doing`, `done`, `blocked` or `morning`. Use `dotkit log <slug>` for the log. If the user wants a page, publish the state file and give the link first.
3. **Heartbeat.** With CronCreate, schedule a prompt every 20 minutes, off the :00 and :30 marks. Use this text: "Overnight <slug>: if no work is running, read `.tmp/overnight/<slug>/state.md` and continue with the next open item." It starts the run again after a usage limit or an idle stop.
4. **Each item:**
   1. Set it to `doing`.
   2. Read the code and make the change.
   3. Run the tests, lint and a real check, such as a request to the test server or a screenshot.
   4. Commit it alone, if the brief allows commits, on a branch stacked on the one before.
   5. Set it to `done` with the commit and the proof, and add a log line.
5. **Spare time.** When all items are `done` or `blocked`, use the time left:
   1. Review the full diff with [review](../review/SKILL.md) and fix what it finds.
   2. Check the "done" check again.
   3. Look for gaps in the coverage and add them as items.
6. **End.** At the stop time, or when nothing useful is left, delete the heartbeat with CronDelete, update the metric and write the handover.

## Reply

Use SBAR, at most 10 lines, and link the state file or page:

```
Situation: 11 of 13 items done, CI green. Lines 8,925 -> 7,410.
Background: brief in state.md, 9 commits on feat/x stacked, not pushed.
Assessment: #4 blocked (no SSH to host-2). #9 left for you (UI choice).
Recommendation: review the stack one commit at a time, start with #1.
```
