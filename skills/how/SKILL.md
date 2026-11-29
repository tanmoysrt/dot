---
name: how
description: "Explain how code or a system works now, step by step, in simple words with a small ASCII diagram. Use for 'how does X work', 'explain', 'walk me through', 'what happens when', or before a change in an unknown area. Not for the reason behind a design: use dot:why."
---

# How

Follow [principles.md](../../principles.md): **verify**, **short**, **ste**, **ascii**.

1. If the scope is unclear, pick the most likely meaning, say it, and go on.
2. Find the entry point: the API, command, job or event that starts the flow.
3. Follow one real case from start to end. Read each step in the code. Do not guess from names. For a large area, send one read-only Explore agent with the question, when one is available.
4. Write the answer.

## Reply

- One sentence: what X does.
- A small ASCII diagram of the flow, when there are 3 or more parts.
- Numbered steps. One step for each hop. Each step has a `file:line`.
- Limits and failure cases that change the answer, if any.

Use plain words, as for a new engineer. Leave out internal detail that the question does not need. When the user asks for a simpler answer, explain with an example.
