# Components

Write the page in MDX. Use Markdown first. Use one of 9 components only when it shows the content better than a paragraph, a list or a table. `kit/examples/components.mdx` shows each structure and component with its MDX source, and `kit/examples/gallery.mdx` uses them in a real plan. Build them to see them.

## Frontmatter

```mdx
---
title: One port for each VM migration
lead: Each migration gets its own port, so up to 100 migrations can copy at the same time.
kind: Plan            # Plan, Guide, Research, Report, Incident or Demo
date: 2026-12-17
links:
  - label: "Pull request #826"   # quote a value with # or :
    href: https://github.com/frappe/atlas/pull/826
---
```

The title, the lead and the meta line make the title block. Do not write a `# ` heading. The title has at most 50 characters. The lead gives the result or the recommendation in at most 120 characters, about 2 lines.

## Markdown

| Write | Use it for |
| --- | --- |
| `## Section`, `### Part` | Sections show in the contents. Use at most 10. |
| Paragraphs, `-` lists | Explanation. A paragraph has at most 70 words. |
| `1.` lists | Steps in order |
| A GFM table | Exact comparisons and status. It scrolls on a phone with the first column in view. Number columns align right. |
| ```` ```python title="build.py" ```` | Code, colored by microlighter. The title is optional. |
| ```` ```mermaid caption="..." ```` | A Pele diagram, drawn as SVG in the kit colors. No page loads mermaid.js. See [Diagrams](#diagrams). |
| `![alt](file.png "caption")` | An image. It opens in the zoom viewer. Local images go into the page. |
| `text[^1]` and `[^1]: source` | A citation beside a claim. The notes show at the end. |

## Diagrams

Pick the type by what the reader must see:

| Type | Shows |
|---|---|
| `flowchart` | a path, a decision or the parts of a system |
| `sequenceDiagram` | messages between actors in time order |
| `stateDiagram-v2` | a lifecycle |
| `architecture-beta` | an infrastructure map with icons, such as `server`, `database`, `disk`, `internet` and `cloud` |
| `gantt` | a rollout or a project plan in dates |
| `sankey` | where requests, cost or time go |
| `pie` | shares of one total, with 5 slices or fewer |
| `quadrantChart` | priority, such as effort against value |
| `classDiagram`, `erDiagram` | code classes or tables |

**Tones.** Give a node or a subgraph a tone class to show what it means. `ok` is the new or fixed path. `warn` is a risk or a slow step. `bad` is a failure or a part to remove. `info` is the focus or the entry point. `muted` is an old or out-of-scope part. Give color to only the nodes that matter. An edge cannot take a tone, so draw an old or optional path as a dashed edge `-.->`.

```mermaid
flowchart LR
  press[Press]:::info --> warm[Build on the warm server]:::ok
  warm --> proxy[Old proxy buffer]:::bad
```

`class warm ok` also works, and so does `Running --> Failure:::bad` in a state diagram. The check warns about `style`, `classDef` and `linkStyle`, because a fixed color breaks dark mode. It also warns about `treemap-beta`, `journey`, `packet`, `gitGraph` and `timeline`. Use a table, a `Chart` or `<Timeline>` for those.

In text, write `\{` for a literal `{` and `&lt;` for a literal `<`. Leave a blank line before and after a component whose children are Markdown.

## Components

**Stats.** 2 to 4 headline numbers, only in the first screen.

```mdx
<Stats>
  <Stat value="356 s" label="build, on average" />
  <Stat value="2,750" label="builds each day" />
</Stats>
```

**Note.** One callout: a risk, a rule or a fact that the reader must not miss. `tone`: info (default), ok, warn or bad. `title` is optional.

```mdx
<Note tone="warn" title="Port 9100">
node_exporter also uses this port.
</Note>
```

**Columns and Card.** 2 to 4 groups or options side by side, such as today and new. They stack on a phone. `tone` adds a small colored dot to the title: ok, warn, bad or info. Use a table for 5 or more options, or when the options share fields.

```mdx
<Columns>
<Card title="Today">
- One layer for all apps
</Card>
<Card title="New" tone="ok">
- One layer for each app
</Card>
</Columns>
```

**Timeline and Event.** Events in time order, for an incident or a rollout. `tone`: ok, warn or bad colors the dot.

```mdx
<Timeline>
  <Event time="10:02" title="Alert">Build queue over 200.</Event>
  <Event time="10:31" title="Disk full" tone="bad">Pushes failed.</Event>
</Timeline>
```

**Chart.** Numbers as a picture. `type`: hbar, bar or line. One series of `hbar` with no negative value is HTML bars, sharp on a phone. The rest is Pele SVG. One series takes `values`. More series take `series`, and get a legend. In one series of `hbar`, `highlight` gives one or more labels the accent color, and the rest stay neutral. Other charts do not take `highlight`. A Pele chart shows the values of a label on hover, on a tap or with the arrow keys. Its expand button opens it full screen.

```mdx
<Chart type="hbar" unit="s" title="Median build time"
  labels={["On another server", "On the same server"]} values={[290, 159]}
  highlight="On another server" />
<Chart type="bar" unit="seconds" labels={["1 app", "3 apps", "8 apps"]}
  series={[{ name: "Today", values: [140, 290, 470] }, { name: "Plan", values: [90, 130, 180] }]}
  caption="The plan is an estimate." />
```

**Tag.** A status word in a table cell or a line: `<Tag ok>Low</Tag>`, `<Tag warn>Medium</Tag>`, `<Tag bad>High</Tag>`, `<Tag info>New</Tag>`, `<Tag>Unknown</Tag>`. Use the same word with the same tone on the whole page.

**Details.** Detail that most readers skip, folded. Do not put a conclusion or a required step in it.

```mdx
<Details summary="Raw numbers for each app">

| App | Hours a day |
| --- | --- |
| frappe | 29 |

</Details>
```

**Figure.** The same as a Markdown image, for a caption that differs from the title: `<Figure src="assets/layers.png" alt="..." caption="..." />`. `alt` is required.

**Sources.** The links at the end of the page, in small text. It is not a section.

```mdx
<Sources>
- [Migration guide](https://github.com/frappe/atlas/blob/develop/docs/compute/migration.md)
</Sources>
```

## Composition

- **First screen:** title, lead, meta, then at most one `Stats`. The first section starts after it.
- **Section:** text first, then at most one main visual: a diagram, a chart, a table or `Columns`. At most one `Note`.
- **No stacked blocks:** put a sentence between two blocks. The check warns when a note or columns come right after another block.
- **Pick by content:** steps in order are a `1.` list. Exact values are a table. A pattern or a size compare is a `Chart`. Options are `Columns`. Dated events are a `Timeline`.
- **Color is meaning:** use a tone only for ok, warn, bad or info. Keep the same tone for the same word on the whole page.
- **End:** footnotes, then `Sources`.
