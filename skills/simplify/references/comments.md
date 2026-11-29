# Comments and docs

## Rules

- Keep a comment only to explain a surprise, an external quirk, an invariant, a business rule or a concurrency rule.
- Use one or two lines for a comment and one line for a docstring.
- Do not add comments about the change, the bug, the old code or what the code already says.
- Do not add a comment at the top of a file.
- In Go, keep one package comment for each package and a doc comment for each exported declaration. Start it with the name.
- Describe current behavior in docs. Link to the source of a fact instead of repeating it.
- Do not cut so much that the meaning is lost.

## Check

Run `dotkit lint comments`. For each finding, delete or shorten the comment, or keep it and explain why. Then read the other added comments. Ask: would a new engineer miss this line?
