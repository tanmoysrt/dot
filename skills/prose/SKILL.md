---
name: prose
description: Write or fix text in Simplified Technical English (ASD-STE100), such as docs, READMEs, plans, replies, messages, pull request and commit text. Use for "STE", "simplified English", "update the docs", "write docs", "document this", "craft a reply", "rewrite this", "too wordy", "long paragraphs" or "no em dash". Also to audit a whole docs tree and make it a small, correct set of pages, for "refactor the docs", "clean up the docs", "docs are messy", "consolidate the docs", "docs drift" or "docs debt". Not for code or identifiers.
---

# Prose

Write text a new reader understands on first read. Give them clear Simplified Technical English.

## Non-negotiables

- Use short, common words and active voice. Put one idea in each sentence. Keep instructions to 20 words or fewer.
- Use no em dash, semicolon, exclamation mark or emoji.
- Use no marketing words or filler, such as "robust", "seamless", "very" or "it is important to note".
- Use one name for each thing.
- Give each number its unit and scope, by **numbers** in [principles.md](../../principles.md).
- In Markdown, put each paragraph on one line. Do not hard-wrap.
- Describe current behavior only.
- Use no preamble or closing summary.

## Steps

For a whole docs tree, read [docs-tree.md](references/docs-tree.md) and use its steps and reply. For one text:

1. Decide the one point of the text before writing.
2. Write the text. Follow [rules.md](references/rules.md). For a README or a page in a docs folder, read [docs.md](references/docs.md) before you write.
3. Run `dotkit lint prose <file>`, or `dotkit lint prose --stdin` for text outside a file.
4. Fix each finding. Read each sentence again and cut words that do no work.
5. For a long or important text, ask Codex Luna after your own pass: `dotkit review --text <files>`. It skips when Codex is not available.

## Reply

The text, or for a file its path and a short list of what changed. Then the `dotkit lint prose` result.
