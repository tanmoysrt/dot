---
name: mockup
description: "Mock up a new or changed screen before any UI code: ASCII layout first, then several HTML variants. Use for a new page, a UI change, a redesign, or 'mockup', 'show me the layout', 'design options'."
---

# Mockup

Follow [principles.md](../../principles.md): **propose-first**, **short**, **ste**. Do not change the real app until the user picks a variant.

1. **Layout.** Draw the screen as ASCII in chat: regions, main actions, and what is on screen at the first look. Wait for approval of the layout before you make variants.
2. **Variants.** Make 3 to 5 HTML variants of the approved layout. Each variant changes one main idea, such as density, navigation or grouping.
   - When the moki MCP server is connected, use moki. In each new chat, read the moki guide and design skill first. Then follow the moki rules and the moki-design skill.
   - Otherwise, write `.tmp/mockups/<name>/<variant>.html` and an `index.html` that links them. Open the index for the user.
3. **Review.** Before you show a variant, take a screenshot of it and fix what is wrong: alignment, padding, overflow, contrast, dark mode.
4. **Pick.** The user picks a variant or mixes parts of several. Make one more round only on what the user asked to change.

## Taste

- Minimal. Use the product's components, such as frappe-ui, and its spacing.
- One primary button on a screen.
- No eyebrow text above titles, no box inside a box, no gradient, no emoji, no dramatic copy.
- Copy in Simplified Technical English. Labels are short and plain.
- Use real-looking data, not "Lorem ipsum" or "Item 1".
