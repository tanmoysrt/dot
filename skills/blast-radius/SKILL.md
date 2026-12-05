---
name: blast-radius
description: Find what a change can break outside its diff, and prove the fact that makes it safe by running code. Use for "blast radius", "what could this break", "is this safe to merge", "will old clients still work", or a change to an API, lock, background job, stored data or wire format.
---

# Blast radius

A caller list is not enough. Find breakage that a text search cannot show. Prove why the change is safe.

## Non-negotiables

- Do not change the code under review. Follow **hold-scope** in [principles.md](../../principles.md).
- Find the one or two facts that make the change safe. Spend most of your time proving them.
- Prove each fact by running code. Do not rely on your own explanation.
- State how far each proof got: run in a script or seen in the running app. If you could not run it, write "unproven" and show the `file:line` you rely on.
- Do not make up a caller, API or result.
- Do not change the code under review. Do not write to staging or production.

## Steps

1. Read the diff and its pull request. List every behavior change, including changes the diff does not state.
2. State the safety fact, such as "a second delivery of this job does nothing".
3. Check beyond the text search:
   - API responses, webhooks, generated clients and other languages that read the same bytes
   - stored data, column types and old records
   - retries, job queues, locks, timeouts and event order
   - hosts and clients that run an older version
   - the source code of the library you call, at its pinned version
4. Write a small script or test in `.tmp/`. It must call the real code and fail loudly if the fact is false. Run it.
5. Estimate each risk's chance and cost. Keep confirmed risks separate from cleared risks.
6. For a large or risky change, after your own proof, ask Codex with `dotkit review --focus "<safety fact>"`. It skips when Codex is not available. Check its findings yourself.

## Reply

- **Changes:** what behaves differently.
- **Safety fact:** the fact, the level of proof and the output.
- **Risks:** how it breaks, `file:line`, chance, cost and how to check.
- **Cleared:** what you checked and why it is fine.
- **Before merge:** the cheapest test that catches the worst risk.
