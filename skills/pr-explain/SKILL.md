---
name: pr-explain
description: Explain a pull request as a visual page, with animated walkthroughs of its flow and its algorithm and little text, so a reader understands the change fast. Use for /dot:pr-explain, "explain this pr", "pr explain", "make this pr easy to understand", "visualize the pr" or "pr to artifact". Not for a review of a pull request. Use dot:pr-review.
---

# PR explain

Turn a pull request into one page that shows what the change does and how it works. Pictures and animation carry the explanation. Text only connects them.

## Non-negotiables

- Follow [principles.md](../../principles.md): **verify**, **numbers**, **short**, **ste**.
- Build the page with [artifact](../artifact/SKILL.md) and its kit. Read its [components](../artifact/references/components.md) first, mostly `Walkthrough`, `Step` and `Cells`.
- Explain the change, not the work on it. Leave out the review threads, the commit list, line counts and CI.
- Explain the code at one revision: the merge commit of a merged pull request, or the head of an open one. Do not trust the description alone. Report a later change of behavior apart, in a note.
- Trace each number to the code, the docs or a measurement. Compute each derived value in a chart or in `Cells` again from the inputs and the rule, and check its label, unit, boundary and rounding. Mark a computed value as computed, not measured. Leave out a value that you cannot check.
- Animate only what changes from step to step. A fact that does not change is a table, a comparison or one still diagram.
- Keep text short: a section starts with at most 2 sentences, and each step has one sentence.
- Keep the page local. Publish it only when the user asks, with the user's own publishing rules.

## Steps

1. Read the pull request: `gh pr view <pr> --json title,body,state,baseRefName,headRefOid,mergeCommit,files,commits` and `gh pr diff <pr>`.
2. Find a local checkout of the repo, or ask for one. Read the changed files at the revision with `git show <sha>:<path>`, without a checkout. Read the docs that the change added.
3. For a merged pull request, find later changes: `git log --oneline <merge sha>..origin/<base> -- <main files>`. Read each one that changes the behavior.
4. Pick 2 to 4 ideas: the main question of the reader, the changed behavior, and each rule or edge case that the reader needs. Combine ideas that share one flow. Do not show one fact in 2 figures.
5. Pick one figure for each idea:

   | Idea | Figure |
   | --- | --- |
   | One real case that crosses machines or services | `Walkthrough` with a `swimlane-beta LR`: one lane for each machine, steps that `show` the nodes of each hop |
   | Stages inside one machine or service, or a refactor of a call path | `Walkthrough` with a `flowchart`, steps that `show` the nodes of each stage. Use `a>b` for a path that skips a direct edge. |
   | A buffer, a queue or a window | `Walkthrough` with `Cells`, steps that set the values, the pointers and the range |
   | A rule with states or thresholds | `Walkthrough` with a `stateDiagram-v2`, steps such as `show="Full>Limited"` with a `value` |
   | Behavior over time | `Walkthrough` with a `line` chart, steps with a `range` of labels |
   | The order of calls between parts, such as a retry or a fallback | `Walkthrough` with a `sequenceDiagram`, steps that `show` message numbers: messages and notes from 1, in source order |
   | A data migration | `Walkthrough` with `Cells` or a `flowchart`: the data before, during and after |
   | A UI change | Screenshots before and after, in `Columns` |
   | A bug fix | The failing path and the fixed path, as 2 steps of one `Walkthrough` |
   | A performance change | `Compare`, or a `Chart`, of results measured under the same conditions. Without such results, show the changed path, not numbers. |

6. Write `.tmp/artifacts/pr-<number>/page.mdx` with `kind: PR explain` and a link to the pull request. Use this outline:
   - **The idea:** `Columns` with a Before card and an After card.
   - **How it flows:** when the change has a flow that crosses machines or services. Follow the rules for a flow in [how](../how/SKILL.md): follow one real case with real values, such as one client and its address, hop by hop. Start with the main idea in bold, in at most 2 sentences. Draw it as a `swimlane-beta LR`, with one lane (`subgraph`) for each machine or service. Use at most 4 lanes: merge the machines that act the same, such as every other node. Time goes left to right, and on a phone the lanes turn into columns and time goes down. Label each node with the real value at that hop, such as `404` or `31 > 30`, not with the part name. Put a hop that has no node of its own, such as a leader, on the edge label. Use at most 6 steps. Give each step a short title and its code. Set `source` on the `Walkthrough` to the GitHub folder link at the revision, such as `.../blob/<sha>/services/proxy/`. Set `code` on each step to the path from that folder and the lines, such as `lua/abuse.lua#L44-L49`.
   - One section for each other idea, with the figure from the table in step 5.
   - **Settings:** only when the change adds or changes fields, an API or options. Give the defaults and the limits.
   - **Watch out:** only for a checked risk, a rollout order, a limit or a later change of behavior. At most 4 points. Put each later change in a warning note with its pull request.
   - Put code in `Details` as a GitHub permalink at the revision.
7. Run `dotkit artifact check` and `dotkit artifact build`, as in [artifact](../artifact/SKILL.md).
8. Check each walkthrough step against the source: its values, labels, units and lit parts. Then look at each step at 390 px and at 1280 px, each in light and in dark.
9. Open the page for the user, beside the chat when the terminal can show it.

## Reply

```
Page      .tmp/artifacts/pr-622/index.html (self-contained)
Source    .tmp/artifacts/pr-622/page.mdx
Revision  917360fb, merge commit of a merged pull request
Ideas     flow, ring buffer, sliding average, limit rule, reset
Later     #681 changed the average (in a warning note)
Check     passed: each step against the code, 390 px and 1280 px, light and dark
Not done  none
```
