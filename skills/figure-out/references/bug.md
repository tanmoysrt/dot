# Bug

Find the root cause first. Fix only after that.

1. **Reproduce.** Find the smallest steps that show the bug. Log them. If you cannot reproduce it, say so and use [investigate.md](investigate.md).
2. **Find the root cause.** Ask "why" until the answer is a wrong decision in the code. Check if the state that caused the symptom is legitimate. If it is, handle it where the code broke. If it is not, find what made that state. Log the cause.
3. **Propose.** Give the cause and the planned fix in 5 lines or fewer. Wait for approval, unless the user already said "fix it".
4. **Fix at the root.** Use the smallest clear diff. No workaround, no fallback, no retry, no broad catch, no guard that hides the bug. Follow **no-compat**.
5. **Verify.** Run the reproduction again. Log the result. If the bug is still there, the cause was wrong. Go back to step 2.
6. **Sweep.** Search the code for the same fault: the same call, the same pattern or the same wrong value. Confirm each match has the same cause. Fix each confirmed case in scope. List the rest.

## Reply

- Cause: 1 to 2 lines.
- Fix: the files and what changed.
- Proof: the reproduction before and after.
- Sweep: other places fixed or found.
- Log: the path.
