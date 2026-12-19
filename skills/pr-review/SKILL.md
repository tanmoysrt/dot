---
name: pr-review
description: Review another person's pull request from a link or number against the repo's own rules, and draft review comments. Use for /dot:pr-review, "review this pr", "review the pr", "review pr <link>" or "check this pull request". Not to explain a pull request as a page. Use dot:pr-explain.
---

# Pull request review

Review a pull request the way the team does. Report the findings and draft the comments. Post them only when the user says so.

## Non-negotiables

- Report only. Do not edit, commit, push or comment until the user says "post".
- When the user asks a question about the pull request, such as "any conflict?" or "is this needed?", answer it in the first line with the reason. Do a full review only when the user asks for one. Accept the risk the user says is acceptable.
- Review it yourself first. Then ask Codex about selected parts: `gpt-6.1-sol` for code and logic, `gpt-6-luna` for docs and text. When Codex review is skipped, say so.
- Apply the repo's own rules. Name the rule behind each finding that comes from one.
- Report a finding only after you check it in the code at the head of the pull request. Prove a finding about an API, lock, job or stored data with [blast-radius](../blast-radius/SKILL.md).
- Set the risk level from what the pull request touches, not from its size. Use the levels in [review](../review/SKILL.md). For low, skip Codex. For high, use blast-radius on each risky part.
- When the threads show 3 or more review rounds on the same problem, say that the approach needs a rethink, not one more fix.
- Do not repeat what a bot or person already said in the threads.
- Report "needs a rebase" only when `gh pr view <pr> --json mergeStateStatus` gives `BEHIND` or `DIRTY`, or when the base branch changed the same files since the merge base. A branch that is only many commits behind is not a finding.
- Write each comment by [comments.md](references/comments.md).

## Steps

1. Read the pull request. A link or a number both work:
   - `gh pr view <pr> --json title,body,author,baseRefName,headRefOid,files`
   - `gh pr diff <pr>`
   - `dotkit pr threads <pr> --all`
2. Read the repo rules: the agent file (`AGENTS.md` or `CLAUDE.md`), `.greptile/rules.md` and any review checklist. Use the local checkout when it is the same repo. Otherwise use `gh api repos/<owner>/<repo>/contents/<path>?ref=<head sha>`.
3. Set the risk level. Read the code around each change at the head commit. Find what the pull request says it does, then check that it does that.
4. Review it yourself. Check:
   - wrong behavior, edge cases and error handling
   - races, locks, retries and partial failure
   - API, data and wire contracts, and old clients and hosts
   - security: permissions, input and secrets
   - the existing pattern, names and comments, by [simplify](../simplify/SKILL.md)
   - tests and docs, by the repo rules
5. For medium and high risk, pick the risky parts and run `dotkit review --pr <pr> --rules <rule files> --focus "<parts>"`. Check each Codex finding in the code.
6. Write the report and one comment for each finding. Show them and wait.
7. When the user says "post", write `.tmp/review.json` and post it as a pending review:

   ```
   {"commit_id": "<head sha>", "body": "<summary>", "comments": [{"path": "a.py", "line": 12, "side": "RIGHT", "body": "<comment>"}]}
   ```

   Run `gh api repos/<owner>/<repo>/pulls/<number>/reviews --method POST --input .tmp/review.json`. Without an `event`, the review stays pending. The user submits it on GitHub.

## Reply

```
Verdict: Request changes. Risk: high. The status update can lose a parallel write.

P   Where                 Finding                                   Source
P1  provisioning.py:88    save() after SSH call loses an update     self, proven
P2  api/models.py:40      internal timestamp exposed in the API     rule: contracts
Nit vm.py:12              mem_mib -> memory_mib                     self
```

Then each drafted comment with its `file:line`.
