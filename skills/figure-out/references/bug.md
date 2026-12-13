# Bug

Find a bug's root cause. Give the user the cause, fix and proof.

## Non-negotiables

- Do not fix before you find the root cause.
- After the fix, search for the same fault in other places.
- Use the smallest clear diff. Do not use a workaround, fallback, retry, broad catch or guard that hides the bug.
- Follow **no-compat**.

## Steps

1. Reproduce the bug with the smallest steps. Log the steps. If you cannot reproduce it, say so and use [investigate.md](investigate.md).
2. Ask "why" until you find a wrong decision in the code. Check if the state that caused the symptom is legitimate. If it is, handle it where the code broke. If not, find what caused that state. Log the cause.
3. Give the cause and planned fix in 5 lines or fewer. When tests are in scope, add the test plan by [test](../../test/SKILL.md). Its first test fails on the old code. Wait for approval unless the user already said "fix it".
4. Fix the root cause.
5. Run the reproduction again. Log the result. If the bug remains, return to step 2.
6. Search the code for the same fault: the same call, pattern or wrong value. Confirm each match has the same cause. Fix each confirmed case in scope. List the rest.

## Reply

- Cause: 1 to 2 lines.
- Fix: the files and what changed.
- Proof: the reproduction before and after.
- Sweep: other places fixed or found.
- Log: the path.
