---
name: show
description: Show a file to the user in a kitty overlay or split pane, not in the chat. Use for "show it", "show me", "open the diagram", "preview", "let me see", "open in split", "show the diff side by side" or "let me edit it". Not for a small ASCII sketch in chat.
---

# Show

Open an image, PDF, Markdown file, code, a diff or an editor in kitty, so the chat stays short.

## Non-negotiables

- Follow [principles.md](../../principles.md): **short**, **ste**.
- Show a file only when the user asks, or when a skill offers it and the user agrees.
- Use the overlay by default. Use `--split` when the user wants the file next to the chat, or asks for a split.
- When `dotkit show` exits with 3, kitty is not running. Give the path in chat.
- After `--edit`, read the file again before you use it.

## Commands

| Command | Shows |
|---|---|
| `dotkit show <file>` | An image, PDF (`--page N`), Markdown in glow, or code and logs in bat |
| `dotkit show <left> <right>` | Two files side by side |
| `dotkit show --diff [-- <git diff arguments>]` | The git diff side by side, such as `-- --staged` or `-- main...HEAD` |
| `dotkit show --edit <file>` | The file in hx. The command waits until the user closes it. Run it in the background. |
| `dotkit show --split <...>` | Any of the above in a pane on the right. A new file replaces the old one in that pane. |
| `dotkit show --close` | Closes the overlay or pane |

The user closes an overlay with `q` or any key. For SVG, the command shows the PNG next to it.

## Reply

One line: what is open, and where.
