---
name: work-log
description: Summarize the user's work during a period from GitHub and Frappe sites as a short weekly or monthly log or Gameplan post. Use for /dot:work-log, "weekly log", "what did I do this week", "monthly summary", "what shipped" or "draft gp post".
---

# Work log

List what the user shipped, did beyond plan and still has pending, grouped by project. The user gets a short log to paste.

## Non-negotiables

- Use facts from the sources only. Link each item to its pull request or issue.
- Group items by project and put each item in one group only.
- Give each item one line in plain words about the result, not the code.
- Leave out internal noise: small fixes, CI changes and reverts, unless the user asks.
- Ask for the period if it is unclear. Use dates, not "last week".
- The one-line rule is for the log. For a Gameplan post, write each item as a short paragraph that tells a story: the problem, what changed and the result. Give a number when one was measured. Do not use "Why" or "What" headings. Link a reference as `<org>/<repo>#<number>`.

## Steps

1. Get GitHub activity for the period:
   - Merged: `gh search prs --author @me --merged-at ">=<start>" --limit 100 --json title,url,repository,closedAt`
   - Open: `gh search prs --author @me --state open --json title,url,repository`
   - Reviewed: `gh search prs --reviewed-by @me --updated ">=<start>" --json title,url,repository`
2. Get other work from Frappe sites when the user names one: `fr doc list <DocType>` with filters for the user and period. Run `fr guide` first if you are unsure of the syntax.
3. Group items as Done, Extra (not in plan) or Pending. Group each section by project.
4. Write the log in this format and run `dotkit lint prose --stdin` on it:

   ```
   Week of 24 Nov 2026

   Done
   - Atlas: VM migration with memory snapshot (#412)
   - Pilot: GitHub app install flow (#88)

   Extra
   - Ops: fixed DNS on bom-2 hosts

   Pending
   - Atlas: zone-aware placement (#430, in review)
   ```

## Reply

Give the short log the user can paste.
