---
name: refactor-docs
description: Audit a whole docs tree and make it a small, correct set of pages with one place for each fact. Find repeated, old and low-value text, orphan pages and broken links, then merge, move, rewrite or remove with approval. Use for /dot:refactor-docs, "refactor the docs", "clean up the docs", "docs are messy", "consolidate the docs", "docs drift" or "docs debt". Not for one page or one change. Use prose.
---

# Refactor docs

Make the docs describe the system as it is now, in the fewest pages that a reader can navigate. Measure the result in useful facts, not in lines.

## Non-negotiables

- Follow [principles.md](../../principles.md): **propose-first**, **verify**, **hold-scope**, **markdown**.
- Write by [prose](../prose/SKILL.md) and its [docs.md](../prose/references/docs.md).
- Show the audit table and wait for approval before you change a page.
- Lose no fact. Each removed fact gets a new place or a reason in the audit table.
- Keep contracts, limits, failure modes, data-loss risks, security rules and warnings.
- Do not rewrite records of the past, such as decision records, incident reports and changelogs, as current state.
- When a page and the code disagree, check the code, a test or the config. Report the facts you cannot settle. Do not guess.
- Change docs only. Do not change code, and do not add an audit report to the repo.
- Do not move repeated text to an archive folder. Merge it or delete it.

## Steps

1. Take stock: `dotkit docs <folder> --list`. Read the entry pages and the site navigation, if the repo has one. Find the readers, such as a new developer, a maintainer or an operator.
2. Read each page and mark each problem. Problems: repeated, old or low-value text, and two pages that contradict. Also a fact in the wrong page or split over pages, and a note about old behavior. Also a fact that a reader needs and no page has.
3. Check each "old" or contradicting claim against the code before you mark it.
4. Choose one action for each page or section: keep, rewrite, merge, move, remove or keep as a record. Choose the target structure: one job for each page and one page for each fact. Keep the current layout where it works. Split a page when it does 2 jobs.
5. Show the audit table and the target structure. Wait for approval.
6. Apply the approved rows, one page or merge at a time. Update each link to a moved or removed page.
7. Run `dotkit docs <folder>` and the docs build, if the repo has one. Compare the result with step 1. Read the full diff, and find each removed fact in its new place.
8. Stop when the approved rows are done. Do not rewrite good pages for style.

## Reply

The audit, before the change:

```
Docs: 78 pages, 7942 lines, 2 orphan pages, 0 broken links

| Page or section | Problem | Action | Facts go to |
|---|---|---|---|
| networking/overview.md, Bridges | same 3 paragraphs as networking/bridges.md | merge | networking/bridges.md, linked from overview |
| reference/glossary.md | orphan | link | index.md, Reference |
| compute/snapshots.md, Restore | describes the old polling flow | rewrite | the reason goes to decisions/0007-pidfd.md |
| incidents/* | records of the past | keep | none |

Not settled: <claims that the code does not answer>
```

The result, after the change: pages and lines before and after, the rows done, the facts that moved, the `dotkit docs` result and the open questions.
