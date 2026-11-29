---
name: simplify
description: Make code smaller and clearer without changing its behavior. Use for "simplify", "looks complex", "make it simpler", "reduce lines", "over-engineered" or "YAGNI", in any language. Load it together with any code style skill.
---

# Simplify

Make a change smaller and easier to read. Keep its behavior the same.

## Non-negotiables

- Do not change behavior.
- Do not add an abstraction, helper or file for one use.
- Use the pattern already in the code.
- Use fewer lines, but do not make the code dense. Keep a blank line between logical blocks.
- Keep each function under complexity 8.

## Steps

1. Run `dotkit lint complexity`. Use `--base main` for a branch.
2. Read the diff. Look for:
   - unused parameters, options and branches
   - wrappers and helpers with one caller
   - repeated code
   - deep nesting that an early return removes
   - constant tables used once
   - files over 400 lines
3. List each cut and the lines it saves. Wait for approval unless the user said "do it".
4. Make the cuts. Run `dotkit lint complexity` again, then the build or type check.

## Reply

```
Cut                                   Lines
inline parse_options (one caller)     -14
early return in sync_vm               -6 (nesting 4 to 2)
```
