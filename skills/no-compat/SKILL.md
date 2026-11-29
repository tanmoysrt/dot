---
name: no-compat
description: Remove backward compatibility code such as shims, aliases, fallbacks, migration patches and comments about old behavior. Use for "no backward compat", "remove legacy", "drop old support", "clean old traces" or "fix in place".
disable-model-invocation: true
---

# No compat

Remove code and text kept only for old code, data or clients. The result describes the current design.

## Non-negotiables

- Do this only for code that is not in production. Ask if unsure.
- Change code in place and update each caller. Leave no alias.
- Add no migration patch unless production data needs it.
- Add no comment or doc line about old behavior.
- Do not break a contract used by production clients.

## Steps

1. Run `dotkit lint compat` for the diff, or `dotkit lint compat --all` for the whole repo.
2. For each finding, confirm that it exists only for old code. Use `dotkit why <path>:<line>` when the reason is unclear.
3. Remove the shim, fallback or alias. Update each caller. Search the code, tests and docs.
4. Rewrite related docs and comments to show only current behavior.
5. Run `dotkit lint compat` again. Run the build or type check.

## Reply

- Removed: list each item on one line.
- Kept: list each item and the reason, such as "used by production clients".
