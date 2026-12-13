---
name: how
description: Explain how code or a system works now, step by step, in plain words with a small ASCII diagram. Use for any question about current behavior, such as "how does X work", "tell me how we do X", "explain how", "explain with diagram", "walk me through", "what happens when", "do we check X or not", or "how did we avoid or reach X". Load it before you search the code for the answer. Not for why a design exists. Use dot:why. Not for a beginner explanation. Use dot:explain.
---

# How

Answer the question the user asked about how a system works. Give the key idea, a diagram, the code path and the limits.

## Non-negotiables

- Follow [principles.md](../../principles.md): **verify**, **hold-scope**, **numbers**, **short**, **ste**, **ascii**, **discuss**.
- Do not guess from names. Read each step in the code.
- Before you say that something is not built, search the other branches and the merged pull requests, such as with `git log --all --grep`.
- For a large area, send one read-only Explore agent with the question when one is available.
- Keep only the facts that answer the question. Leave out failed attempts, history and side issues unless the user asks.
- Write at most 2 sentences for the main idea, 6 steps and 3 limits.

## Steps

1. If the scope is unclear, choose the most likely meaning, say it and continue.
2. Choose the answer shape:
   - **Flow**: the user asks what happens when X runs. Follow one real case hop by hop.
   - **Solution**: the user asks how a problem was solved, or how a limit or a number was reached. Find the problem, its number and the 1 to 3 ideas that fix it.
3. Find the entry point: the API, command, job or event that starts the flow.
4. Read the code for each hop or idea.
5. Write the answer.

## Diagram

Do not draw boxes by hand. Write the diagram with the box kit, run it, and paste the ASCII that it prints:

1. Write `.tmp/diagrams/<name>/draw.mjs`. Import from `<this skill dir>/../diagram/scripts/boxes.mjs`:

   ```js
   import { boxes, site, box, group, item, link } from '<this skill dir>/../diagram/scripts/boxes.mjs'
   const vm = box('VM flows', 'eBPF hash%N')
   const tunnels = [item('wg1', 'own CPU'), item('wg2', 'own CPU'), '...', item('wg16', 'own CPU')]
   const all = group('tunnels', tunnels), bondA = box('bond0', 'l3+4'), bondB = box('bond0')
   boxes([site('Host A', [vm, all, bondA]), site('Host B', [bondB])], [
     link(vm, all),
     ...tunnels.filter((entry) => typeof entry !== 'string').map((entry) => link(entry, bondA)),
     link(bondA, bondB, { label: '2x 25G', below: '45-49G' }),
   ]).print()
   ```

2. Run `node .tmp/diagrams/<name>/draw.mjs`. When it stops with an error or a width warning, change the spec and run it again.
3. Read the output. Make sure that each line connects and that each fact is correct. Then paste it in a `text` code block, exactly as it prints. Do not edit it by hand. When it is too big, change the spec and run it again.

Rules for the spec:

- Put each machine or site in a `site` and each part in a `box`.
- `site(title, [a, b])` puts a and b side by side. `site(title, [[a, b]])` stacks them. A part beside a linked part can block the link. When 2 or more parts link to another machine, stack them:

  ```js
  const agentA = box('agent', 'active'), dbA = box('MariaDB', 'primary')
  const agentB = box('agent', 'standby'), dbB = box('MariaDB', 'replica')
  boxes([site('metal-1', [[agentA, dbA]]), site('metal-2', [[agentB, dbB]])], [
    link(agentA, agentB, { label: 'votes' }),
    link(dbA, dbB, { label: 'binlog' }),
  ]).print()
  ```

- Put repeated parts in a `group`. Show the first 2 or 3, `'...'` and the last.
- For many machines that have the same parts, draw one machine for each role, such as one active and one standby. Put the count in the title, such as `metal-2..3 / standby`.
- For a link between machines in one column, such as replication, link a node to the node under it. The kit draws it down.
- Give each box a name and at most one short fact, such as `16 CPUs`.
- Put the facts that matter on the links, such as speed, count or protocol.
- When a change explains the result, draw a small "before" diagram first, with a second `boxes` call.

## Reply

Skip a section that has nothing to say.

For a **flow**:

1. **Main idea** in bold: what X does.
2. **Diagram**, when the flow has 3 or more parts.
3. **Steps**: one numbered step per hop. Start each step with a short bold phrase and end it with its `file:line`.
4. **Limits**: the relevant limits and failure cases.

For a **solution**:

1. **Main idea** in bold, in at most 2 sentences: the fix and the key fact that explains it.
2. **Problem**: one line with its number, such as "one tunnel stops near 10 Gbit/s because one peer uses one CPU".
3. **Key ideas**: 1 to 3 bullets. Start each with a short bold phrase, then 1 or 2 sentences.
4. **Diagram**.
5. **Result**: the measured number, with where and when it was measured.
6. **Where in code**: one `file:line` for each key idea, with a few words each. Do not add more.
7. **Limits**.

When the user asks for a nicer diagram, a PNG or an image, do not draw a new one. Save the same `draw.mjs` spec as a PNG by [diagram](../diagram/SKILL.md) (`await drawing.save(...)`), and open it with `dotkit show` by [show](../show/SKILL.md) in the same turn.

Before you send, count. The main idea has at most 2 sentences, and the problem has 1 sentence. **Where in code** has one `file:line` for each key idea. Cut what is over.
