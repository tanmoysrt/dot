---
name: rollout
description: Roll out one change over many servers, VMs, hosts or sites in batches, with a health check after each batch and a status table. Use for /dot:rollout, "roll out", "rollout plan", "upgrade all servers", "trigger for all proxies", "in batches of 5", "how many pending", "update me every 15s", "status every minute", "queue another 50", "wake 100 more" or "skip failed, report later". Not for a deploy that a repo pipeline already runs.
---

# Rollout

Change many targets in small batches. Do not start a batch until the last batch is healthy. Keep the state in `dotkit rollout`, not in the chat.

## Non-negotiables

- Follow [principles.md](../../principles.md): **verify**, **idempotent**, **numbers**, **reply**.
- Change production only after the user says "go" to the plan in this chat. Then run each batch yourself, by **act-on-approval**. Reading production to build the target list needs no approval.
- Do the action with one script that takes a target name and is safe to run twice. Keep it in `.tmp/rollouts/<name>/`.
- The health check reads a real signal from the target. Examples: a ping from its namespace, an HTTP 200, `systemctl is-active` or the new version string. The exit code of the trigger is not a health check.
- Start each batch with `dotkit rollout next`. It refuses while a target of the last batch is not marked.
- When a target fails, mark it `failed` with the error and continue. Stop only when the failures in the whole rollout reach the limit in the plan. Report the failed targets at the end, unless the user asks for each one.
- To wait for a batch, use Monitor or a background job. Do not run `sleep` in a loop.
- When the action causes downtime, measure it for each target with a probe, and report it.
- For 3 targets or fewer, also offer to change each target by hand, in place, and run its health check after each one. Wait for the user to choose.

## Steps

1. **Targets.** Get the list from the real source, such as the Desk, the API or the `fr` CLI. Apply the user's filters, such as "not self hosted" or "agent update not disabled". Count what you excluded and say why. Run `dotkit rollout add <name> -` with one target on each line.
2. **Plan.** Show the plan and wait for "go":
   ```
   Targets     32 proxies (excluded: 3 self hosted, 2 agent update off)
   Action      install_nginx on Proxy Server, script .tmp/rollouts/nginx/run.py
   Health      HTTP 200 on 3 sites behind the proxy, nginx -v shows 1.31.10
   Order       canary n2-sydney, then by time zone, lowest traffic first
   Batch       5. Stop after 2 failures in total
   Downtime    probe every 0.2 s on each target
   Rollback    reinstall the old package with the same script and --version
   Updates     every 15 s, as the user asked
   ```
3. **Canary.** Run the first batch with one target: `dotkit rollout next <name> --batch 1`. Check its health by hand and show the result.
4. **Batches.** Repeat until no target is pending:
   1. `dotkit rollout next <name> --batch <n> --max-failed <stop>`.
   2. Run the script for each target in the batch.
   3. Run the health check for each target.
   4. `dotkit rollout mark <name> done <targets>`, or `mark <name> failed <target> --note "<error>"`.
   5. At each update, send the `dotkit rollout status <name>` line and what changed since the last update.
5. **End.** Run `dotkit rollout status <name>`. Report the counts, each failed or skipped target with its note, and the measured numbers, such as the downtime for each target.

## Reply

Each update:

```
pending 12  running 5  done 14  failed 1  skipped 0  total 32
Batch 4: n2-london, n2-virginia ... started 14:02. n1-falkenstein failed: ping timeout after 60 s.
```

At the end, the final status, a table of failed targets with the error and the next step for each, and the measured numbers.
