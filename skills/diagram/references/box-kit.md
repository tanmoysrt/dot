# Box kit

`scripts/boxes.mjs` in the diagram skill lays out boxes on a character grid. The ASCII for chat and the hand-drawn PNG use the same layout. Colors and fills change only the PNG and SVG. A curve also makes its gap wider in the ASCII.

Do not draw boxes by hand. Write the spec, run it and paste the ASCII that it prints.

## Steps

1. Write `.tmp/diagrams/<name>/draw.mjs`. Import from `<diagram skill dir>/scripts/boxes.mjs`:

   ```js
   import { boxes, site, box, group, item, link, C, L } from '<diagram skill dir>/scripts/boxes.mjs'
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
   await drawing.save('.tmp/diagrams/<name>/diagram') // diagram.txt, .svg and .png, only when an image is needed
   ```

2. Run `node .tmp/diagrams/<name>/draw.mjs`. When it stops with an error or a width warning, change the spec and run it again.
3. Read the output. Make sure that each line connects and that each fact is correct. In chat, paste it in a `text` code block, exactly as it prints. Do not edit it by hand. When it is too big, change the spec and run it again.

## Rules for the spec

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

## Functions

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

## Custom shapes

Boxes cannot show some shapes, such as disk squares, fans or RAM sticks. Give the box room with `width` and `rows`, then draw the shapes with a hook. `at(node)` gives `x`, `y`, `w` and `h` in pixels. Its `row(i)` and `column(i)` give the center of inner row or column `i`, from 0. The ASCII does not show these shapes.

```js
await drawing.save('.tmp/diagrams/<name>/diagram', {
  draw(kit, at, C) {
    const ram = at(ramBox) // ramBox = box('RAM', '512 GB', { width: 22, rows: 4 })
    for (let stick = 0; stick < 8; stick++) kit.fillRect(ram.column(9) + stick * 12, ram.row(0) - 8, 8, 60, '#7048e855', { stroke: C.violet })
  },
})
```

## Layout

The layout puts lines between boxes, joins links that go to the same box, and sizes the gaps to fit labels. Sites in one column get the same width. It stops with an error when a link goes to the left or up, crosses a box or crosses another link. Then change the order of the columns. It warns when the drawing, with its legend, is 90 columns or wider. Then use shorter names, or put fewer boxes in a row, until the warning stops.
