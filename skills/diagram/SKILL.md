---
name: diagram
description: Draw a hand-drawn Excalidraw-style diagram as a PNG and SVG file with roughjs, and box diagrams as aligned ASCII from the same layout. Use for "required diagrams", "draw the architecture", "draw a diagram", "make a diagram", "infra diagram", "rack diagram", "diagram for the gp post" or "make an image of this flow". Not for a sketch inside a chat answer. Use dot:how. Not for an image in a social media post. Use social.
---

# Diagram

Draw a hand-drawn diagram with roughjs, inspect it and fix it until it is clean. You get a PNG and an SVG.

## Non-negotiables

- Look at the PNG after each render. Do not hand over an image you have not looked at.
- Give each box one short name and at most one short grey line below it, such as `128 vCPU · 512 GB RAM`.
- Do not add explanation panels, numbered callouts or long notes.
- Keep text clear of lines and box edges. Give each box at least 20 px of padding.
- Do not cross lines. Place boxes so each link goes straight across.
- Do not use Unicode arrows in text. The font does not have them. Use words or `|`.
- Keep the canvas as small as the content allows.
- Use upright Patrick Hand, with box titles at 16 to 22 and sub-labels at 12 to 15.
- Do not draw a title or subtitle on the canvas. The chat or post gives the context.
- Use orange outlines for a datacenter or site. Use black for racks, servers and chassis.
- Use blue for the private network and switches. Use green for links between sites or racks.
- Use grey dashed (`{ dash: '6 6' }`) for the management network and red for power.
- Use orange fill for disks and violet for RAM.
- Use the names "Private Network", "Management Network", "Main Power Delivery Unit", "UPS Power Delivery Unit" and "Core Switch" with a second line "redundant".
- Put the speed on the link, such as "2x 40G private link". Add a small legend only when there are more than 2 line types.
- Use straight lines and arrows. Use curves only when lines fan out.

## Steps

1. List the boxes, their contents, their links, and each link's speed or label. Ask for missing details.
2. Write `.tmp/diagrams/<name>/draw.mjs`:

   ```js
   import { diagram, C } from '<skill dir>/scripts/kit.mjs'
   const drawing = await diagram(1400, 560)
   drawing.rect(40, 40, 300, 160, { stroke: C.orange })
   drawing.text(190, 70, 'Site name', { size: 20 })
   drawing.arrow([340, 120], [600, 120], { stroke: C.green })
   drawing.save('.tmp/diagrams/<name>/diagram')
   ```

   The kit has `rect`, `fillRect`, `line`, `path`, `circle`, `text`, `head`, `arrow` and `save`. The first run installs roughjs, resvg and the Patrick Hand font into `~/.cache/dot-diagram`.

   For hosts, parts and left-to-right links, use the box kit. It gives the ASCII, the SVG and the PNG from one layout. See [Box diagrams](#box-diagrams).
3. Run `node .tmp/diagrams/<name>/draw.mjs`.
4. Open and inspect the PNG. Fix overlaps, clipped text, crossing lines and empty space. Render again and repeat until the diagram is clean.

## Box diagrams

`scripts/boxes.mjs` lays out boxes on a character grid. The ASCII for chat and the hand-drawn PNG use the same layout. Colors and fills change only the PNG and SVG. A curve also makes its gap wider in the ASCII.

```js
import { boxes, site, box, group, item, link, C, L } from '<skill dir>/scripts/boxes.mjs'
const vm = box('VM flows', 'eBPF hash%N')
const tunnels = [item('wg1', 'own CPU'), item('wg2', 'own CPU'), '...', item('wg16', 'own CPU')]
const all = group('tunnels', tunnels)
const bondA = box('bond0', 'l3+4'), bondB = box('bond0'), wgB = box('wg1..16', '16 CPUs')
const drawing = boxes([
  site('Host A', [vm, all, bondA]),
  site('Host B', [bondB, wgB]),
], [
  link(vm, all),
  ...tunnels.filter((entry) => typeof entry !== 'string').map((entry) => link(entry, bondA)),
  link(bondA, bondB, { label: '2x 25G', below: '45-49G' }),
  link(bondB, wgB),
])
drawing.print()                                    // ASCII only, for chat
await drawing.save('.tmp/diagrams/<name>/diagram') // diagram.txt, .svg and .png
```

| Function | Draws |
|---|---|
| `box(name, fact, style)` | A part, with at most one fact line |
| `group(title, items, style)` | A dashed box of repeated parts. A string item, such as `'...'`, is text only. |
| `item(name, fact, style)` | One line in a group. A link can start or end at it. |
| `site(title, columns, style)` | An outer box for a machine or site. `[a, b]` puts a and b side by side. `[[a, b]]` stacks them. A part beside a linked part can block the link. |
| `link(from, to, options)` | An arrow from left to right. It can also go down to a box under the source in the same column, such as for replication between stacked sites. A link down takes only `label`, `stroke`, `width`, `dash` and `both`. Options: `label` (above the link, or below a curve that goes down when there is no `below`), `below`, `stroke`, `width` (line width, default 1.8), `dash: true`, `curve: true` (an S-curve in the PNG, good for a fan-out. Give all bent links in the same gap a curve, or none), `both: true` (a head at each end). |
| `boxes(columns, links, { legend })` | The diagram. Top-level columns go from left to right. `legend` is a list of `[text, { stroke, dash }]`. |

Styles take colors from `C` (lines and text) and `L` (light fills), which `boxes.mjs` exports. Each has `blue`, `green`, `red`, `orange`, `violet`, `teal`, `pink`, `yellow`, `gray` and `ink`. Give a box the same color for its stroke and fill, such as `{ stroke: C.blue, fill: L.blue }`, and give its links that stroke.

Styles:

- `box`: `stroke`, `fill`, `color` (name), `factColor`, `dash: true`, `width` and `rows` (inner size in cells, to make room for custom shapes), `text: false`.
- `group`: `stroke`, `fill`, `color`, `dash: false` (a solid border).
- `item`: `color`, `factColor`, `text: false`.
- `site`: `stroke`, `fill`, `color`, `dash: true`.

Boxes cannot show some shapes, such as disk squares, fans or RAM sticks. Give the box room with `width` and `rows`, then draw the shapes with a hook. `at(node)` gives `x`, `y`, `w` and `h` in pixels. Its `row(i)` and `column(i)` give the center of inner row or column `i`, from 0. The ASCII does not show these shapes.

```js
await drawing.save('.tmp/diagrams/<name>/diagram', {
  draw(kit, at, C) {
    const ram = at(ramBox) // ramBox = box('RAM', '512 GB', { width: 22, rows: 4 })
    for (let stick = 0; stick < 8; stick++) kit.fillRect(ram.column(9) + stick * 12, ram.row(0) - 8, 8, 60, '#7048e855', { stroke: C.violet })
  },
})
```

The layout puts lines between boxes, joins links that go to the same box, and sizes the gaps to fit labels. Sites in one column get the same width. It stops with an error when a link goes to the left or up, crosses a box or crosses another link. Then change the order of the columns. It warns when the drawing, with its legend, is 90 columns or wider. Then use shorter names, or put fewer boxes in a row, until the warning stops.

## Reply

Show an ASCII sketch of the final diagram in chat, so the user can check it without opening the image. Follow **ascii** in [principles.md](../../principles.md). Then give the PNG and SVG paths and the assumptions that change what the diagram means. When the user asks to see the image, open it with [show](../show/SKILL.md).
