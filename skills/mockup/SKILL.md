---
name: mockup
description: Make a mockup before writing UI code for a new or changed screen. Use for a new page, UI change, redesign, "mockup", "show me the layout" or "design options".
---

# Mockup

Show screen options before UI code changes. The user gets an ASCII layout, then HTML variants to review.

## Non-negotiables

- Follow [principles.md](../../principles.md): **propose-first**, **short**, **ste**.
- Do not change the real app until the user picks a variant.
- Use minimal design and the product's components, such as frappe-ui, and its spacing.
- Use one primary button on a screen.
- Use no eyebrow text above titles, box inside a box, gradient, emoji or dramatic copy.
- Write copy in Simplified Technical English. Keep labels short and plain.
- Remove taglines, helper text and secondary labels. If a screen needs them to make sense, fix the layout.
- Use real-looking data, not "Lorem ipsum" or "Item 1".

## Steps

1. Draw the screen in ASCII in chat. Show regions, main actions and what appears first. Wait for approval of the layout before making variants.
2. Make 3 to 5 HTML variants of the approved layout. Change one main idea in each, such as density, navigation or grouping.
   - If the moki MCP server is connected, use moki. In each new chat, read the moki guide and design skill first. Then follow the moki rules and the moki-design skill.
   - Otherwise, write `.tmp/mockups/<name>/<variant>.html` and an `index.html` that links them. Open the index for the user.
3. Before showing a variant, take a screenshot and fix alignment, padding, overflow, contrast and dark mode. When the user asks to see a screenshot, open it with [show](../show/SKILL.md).
4. Let the user pick a variant or mix parts of several. Make one more round only on requested changes.

## Reply

First the ASCII layout and one question: approve it, or what to change. After approval, the link to the variants, such as the moki viewer URL, and one line for each variant with its main idea.
