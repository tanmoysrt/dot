---
name: trim
description: Cut needless code comments and docstrings, and keep new ones out. Use for "remove useless comments", "don't add useless comments", "verbose docstrings", "trim", or before a commit or pull request. Load it before you write code when the user asks for few comments.
---

# Trim

Cut comments, docstrings and docs that readers do not need. Keep code behavior the same.

## Non-negotiables

- Do not change code behavior.
- Keep a comment only when it explains a surprise or external quirk. Use one or two lines.
- Keep each docstring to one line.
- Add no comment at the top of a file.
- Add no comment that explains the change, bug, old code or obvious behavior.
- Describe current behavior in docs.
- Do not cut so much that the meaning is lost.

## Steps

1. Run `dotkit lint comments`. Use `--base main` for a branch, or give paths.
2. For each finding, delete the comment, shorten it or keep it and say why.
3. Read the other added comments. Ask: would a new engineer miss this line? If not, delete it.
4. For changed Markdown, run `dotkit lint prose` and follow [prose](../prose/SKILL.md).
5. Run `dotkit lint comments` again.

## Reply

Give one line for each item: removed, shortened or kept with the reason.
