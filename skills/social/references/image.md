# Image

## Sizes

| Size | Page | File | Use |
|---|---|---|---|
| `x` | 1200x675 | 1600x900, 16:9 | X, and LinkedIn when one image serves both |
| `linkedin` | 1080x1350 | 1080x1350, 4:5 | LinkedIn, where it fills more of a phone screen |
| `square` | 1080x1080 | 1080x1080 | Either network |

A page can serve two sizes with `@media (max-aspect-ratio: 1/1)`, as `templates/pass.css` does. In the tall layout, make the text larger, not only the box.

## Text size

A phone shows a post image at about a third of its size. `dotkit social render` fails when visible text is smaller than 1/75 of the page width: 16 px on `x`, 14 px on `linkedin`.

- Make the main word or number large: 60 px or more on `x`, 100 px or more on `linkedin`.
- Keep an SVG `viewBox` equal to the page size, so the check reads real sizes.

## Consistency

- Give each text role one size, weight and color: label, main value, value, note. Use the same style for each label.
- Line up the first row of each column. A pill or an icon must not push one row lower than the row beside it.
- Use one kind of divider in a card. Do not mix a solid rule and a dashed one.
- Put equal gaps between the groups in a card. Use a grid for a row of fields, so the columns have equal width.
- Make a cut-out, such as a ticket notch, look the same at each place. Zoom in on each one after the render.
- Keep the key content in the center 80%. X crops the edges in some feeds.

## Style

- Use a light grey page (`#f3f4f6`), white cards, a hairline edge and one soft shadow.
- Use Inter for text and JetBrains Mono for code.
- Use one accent color for the point of the image, such as green for "live" or the new number. Use grey for everything else.
- Show one idea. Use no headline on the image when the post text or the image already says it. A chart keeps its title.
- Use no eyebrows: no small uppercase or letterspaced text above a title or a value. Write the brand as a normal word. Give a field a plain grey label in sentence case only when the value needs a name, such as "From" on a ticket.
- For a theme, such as a flight, use real objects of that theme: a boarding pass, a departure board. Keep the facts on them true.

## Code

- Show at most 15 lines. Mark the one line that matters with a tinted row and a bar on the left.
- Turn off font ligatures (`font-variant-ligatures: none`), so `->` and `!=` show as typed.
- Use code that is valid for the tool and version you name. `dotkit social check` asks Sol to verify it.
- Use example values, such as `10.0.0.1`, never real hosts or keys.

## Diagram

- Use at most 4 boxes. Give each box a role tag, a name and one fact.
- Draw an arrow only in the direction the data goes.
- Write each label so it is true in all cases, not only the usual case.

## Chart

- Give the title, the unit and the direction, such as "Gbit/s, higher is better".
- Start bars at 0. Give the scale and the change, such as "+53%".
- Show a range as one rounded bar. Fill it solid up to the low value. Then leave a white gap of 3 px, and fill a lighter tint up to the high value.
- Do not use stripes for a range, and do not round each part on its own. Say what the lighter part means.
