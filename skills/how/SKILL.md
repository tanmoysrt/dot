---
name: how
description: Explain how code or a system works now, or why it has its current design, step by step, in plain words with a small ASCII diagram, for an expert or for a beginner. Use for any question about current behavior, such as "how does X work", "tell me how we do X", "explain how", "explain with diagram", "walk me through", "what happens when", "do we check X or not", "how did we avoid or reach X", "explain like I am new", "ELI5", "explain simply", "I am new to this codebase", "teach me X", "what is X" or "explain for a beginner". Also why code has its current design, from commits, blame and pull request discussion, such as "why did we do this", "why is this here", "trace the commit", "who added this" or a regression hunt. Load it before you search the code for the answer.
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
   - **Beginner**: the user is new to the codebase, or asks for a simple explanation. Read [beginner.md](references/beginner.md) and use its rules and reply.
   - **Why**: the user asks why the code has its current design, or which change broke it. Read [why.md](references/why.md) and use its steps and reply.
3. Find the entry point: the API, command, job or event that starts the flow.
4. Read the code for each hop or idea.
5. Write the answer.

## Diagram

Do not draw boxes by hand. Read [box-kit.md](../diagram/references/box-kit.md) before you draw. Write the spec, run it, and paste the ASCII that it prints. Follow its rules for the spec.

## Reply

Skip a section that has nothing to say. For a **beginner**, use the reply in [beginner.md](references/beginner.md).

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
