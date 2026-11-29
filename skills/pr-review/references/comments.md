# Review comments

Write each comment so that the author can act on it without asking back.

## Rules

- Put one problem in each comment, on the line where it happens.
- Give the problem and its effect first, then the fix.
- Use 1 to 3 short lines in plain, direct words, as a teammate talks.
- Show the proof: a `file:line`, a rule of the repo or the output of a run.
- For a small, exact fix, add a GitHub `suggestion` block.
- Start a comment that does not block the merge with `Nit:` or `Optional:`. A comment without a label must be fixed before merge.
- Ask a question only when you do not know the answer. Do not ask a question to hint at a fix.
- Talk about the code, not the person.
- Do not praise, thank, hedge or apologize. Do not add an AI signature.
- Do not comment on what a formatter or a CI linter already catches.

## Summary

The review body gives the verdict and the blocking problems, most severe first, in 3 lines or fewer.

## Examples

```
save() runs after the SSH call, so a parallel status update is lost. Reload the document inside the lock.
```

```
This timestamp is internal and only coma uses it. Do not expose it in the API.
```

```
No patch needed here. Re-enroll from Central instead.
```

```
Nit: name it `is_operation_running`, like the other checks.
```

## Sources

[Google: how to write code review comments](https://google.github.io/eng-practices/review/reviewer/comments.html), [Conventional Comments](https://conventionalcomments.org).
