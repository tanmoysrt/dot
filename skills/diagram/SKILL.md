---
name: diagram
description: Draw a hand-drawn image, an ASCII ERD of tables or a state chart of a lifecycle. A hand-drawn Excalidraw-style image as a PNG and SVG file with roughjs, with aligned ASCII from the same layout. An ASCII entity relationship diagram (ERD) of tables or DocTypes. A state chart of a lifecycle, with the rules checked by hand and the shortest path to each bug. Use for "required diagrams", "draw the architecture", "draw a diagram", "make a diagram", "infra diagram", "rack diagram", "diagram for the gp post", "make an image of this flow", "show the erd", "data model", "schema", a change to tables, DocTypes, links or child tables, "state chart", "state machine", "state diagram", "lifecycle", "FSM", "flow of states" or status field design. Not for a sketch inside a chat answer. Use dot:how. Not for TLA+ or PlusCal models. Use dot:formal-verify. Not for an image in a social media post. Use social.
---

# Diagram

Pick the kind of diagram:

| Kind | When | Follow |
|---|---|---|
| Image | An architecture, infra, rack or flow picture | This file |
| ERD | A change to tables, DocTypes, links or child tables | [erd.md](references/erd.md) |
| State chart | A lifecycle or a status field | [state-chart.md](references/state-chart.md) |

For an ERD or a state chart, read its file and use its rules, steps and reply. The rest of this file is for an image: draw it with roughjs, inspect it and fix it until it is clean. You get a PNG and an SVG.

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

   For hosts, parts and left-to-right links, use the box kit. It gives the ASCII, the SVG and the PNG from one layout. Read [box-kit.md](references/box-kit.md) before you write it.
3. Run `node .tmp/diagrams/<name>/draw.mjs`.
4. Open and inspect the PNG. Fix overlaps, clipped text, crossing lines and empty space. Render again and repeat until the diagram is clean.

## Reply

Show an ASCII sketch of the final diagram in chat, so the user can check it without opening the image. Follow **ascii** in [principles.md](../../principles.md). Then give the PNG and SVG paths and the assumptions that change what the diagram means. When the user asks to see the image, open it with [show](../show/SKILL.md).
