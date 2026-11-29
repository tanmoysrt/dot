---
name: how
description: Explain how code or a system works now, step by step, in plain words with a small ASCII diagram. Use for any question about current behavior, such as "how does X work", "tell me how we do X", "explain with diagram", "walk me through", "what happens when", "do we check X or not". Load it before you search the code for the answer. Not for why a design exists. Use dot:why. Not for a beginner explanation. Use dot:explain.
---

# How

Explain system flow. Give the user its code path and limits.

## Non-negotiables

- Follow [principles.md](../../principles.md): **verify**, **short**, **ste**, **ascii**.
- Do not guess from names. Read each step in the code.
- For a large area, send one read-only Explore agent with the question when one is available.
- Leave out unneeded detail. Use an example when the user asks for a simpler answer.

## Steps

1. If the scope is unclear, choose the most likely meaning, say it and continue.
2. Find the entry point: the API, command, job or event that starts the flow.
3. Follow one real case from start to end in the code.
4. Write the answer.

## Reply

Use this order:

1. **Main idea:** one or two sentences in bold that say what X does and the key fact that explains it.
2. **Diagram:** an ASCII diagram by **ascii** when the flow has 3 or more parts.
3. **Result:** the measured result or the final state, when there is one.
4. **Steps:** one numbered step per hop. Start each step with a short bold phrase. Put its `file:line` at the end of the step.
5. **Limits:** the relevant limits and failure cases, each with a short bold phrase first.
