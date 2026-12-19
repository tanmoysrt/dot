---
name: simplify
description: Make code smaller, clearer and better named without changing its behavior, keep useless comments out and remove backward compatibility code. Use for "simplify", "looks complex", "reduce lines", "over-engineered", "YAGNI", "better name", "rename", "no abbreviation", "weird name", "remove useless comments", "don't add useless comments", "trim", or before a commit or pull request. Also to remove backward compatibility code, such as shims, aliases, fallbacks and migration patches, for "no backward compat", "remove legacy", "drop old support", "clean old traces" or "fix in place". Load it before you write code when the user asks for full names or few comments.
---

# Simplify

Write code that a new engineer can read and change. Keep its behavior the same.

## Non-negotiables

- Follow [principles.md](../../principles.md): **code-shape**, **oop**, **yagni**, **comments**, **names**.
- Do not change behavior.
- To remove backward compatibility code, read [no-compat.md](references/no-compat.md) and use its steps and reply.
- When the user asks for one part (structure, names or comments), change only that part. For a general cleanup before a commit or pull request, do all three.
- Follow the repo rules, then the patterns already in the code.
- Do not add an abstraction, helper or file for one use. A function that moves a business rule away from side effects is the exception, by **smallest-diff**.
- In a function, put a blank line between blocks that do different steps, such as load, check, change and save. The blank line is enough. Do not add a comment to name a block.
- Keep each function's complexity at 8 or less.
- Use full words and one name for each concept. Read [naming.md](references/naming.md) before you rename or name anything.
- Comment only what the code cannot say, such as a strange case or an external quirk. Follow [comments.md](references/comments.md).
- Propose a public API, field, route or DocType rename before changing it.
- Sometimes code cannot run in a test without patches of its own methods. Then move the decision into a function or class with no database, network or framework code. Keep a thin wrapper for the side effects. Then use [test](../test/SKILL.md) for the tests, when tests are in scope.

## Steps

1. Run `dotkit lint complexity`, `dotkit lint names` and `dotkit lint comments` for the parts you work on. Add `--base main` for a branch.
2. Read the diff. Check for:
   - parameters, options and branches that are not used
   - wrappers and helpers with one caller that do not separate a rule from side effects
   - repeated code
   - deep nesting that an early return can remove
   - constant tables used once
   - files longer than 500 lines
   - low-level helpers above the public functions that use them
   - names that are short, generic or different from the name used elsewhere
   - comments that repeat the code or describe the change
   - in tests: checks of copied constants, checks of mock calls that the stored state can replace, and repeated cases. Run `dotkit lint tests`.
3. List each removal and rename. Wait for approval unless the user said "do it".
4. Make the changes. Search for each old name.
5. Run the checks again, then run the build, tests or type check. For changed Markdown, follow [prose](../prose/SKILL.md).

## Reply

```
Change                                      Effect
inline parse_options (one caller)           -14 lines
early return in sync_vm                     nesting 4 to 2
mem_mib -> memory_mib                       full word
drop "now uses the new client" comment      history, not behavior
```
