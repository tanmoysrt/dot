# Components

Write the page in MDX. Use Markdown first. Use one of 13 components only when it shows the content better than a paragraph, a list or a table. `kit/examples/components.mdx` shows each structure and component with its MDX source, and `kit/examples/gallery.mdx` uses them in a real plan. Build them to see them.

## Frontmatter

```mdx
---
title: One port for each VM migration
lead: Each migration gets its own port, so up to 100 migrations can copy at the same time.
kind: Plan            # Plan, Guide, Research, Report, Incident or Demo
date: 2026-12-17
status: approved      # draft, review, approved, done or replaced
links:
  - label: "Pull request #826"   # quote a value with # or :
    href: https://github.com/frappe/atlas/pull/826
---
```

`status` shows first in the meta line as a colored tag, so a reader knows if the page is current. A replaced page adds `replacedBy: /plans/new-page/`. The title, the lead and the meta line make the title block. Do not write a `# ` heading. The title has at most 50 characters. The lead gives the result or the recommendation in at most 120 characters, about 2 lines.

## Markdown

| Write | Use it for |
| --- | --- |
| `## Section`, `### Part` | A `##` section shows in the contents. Use at most 10. A `###` part splits a long section and does not show in the contents. |
| Paragraphs, `-` lists | Explanation. A paragraph has at most 70 words. |
| `1.` lists | Steps in order |
| A GFM table | Exact comparisons and status. It scrolls on a phone with the first column in view. Number columns align right. |
| ```` ```python title="build.py" ```` | Code, colored by microlighter. The title is optional. |
| A GitHub permalink alone on a line | The lines it points to, as code with a link back, such as `https://github.com/frappe/press/blob/5e1f2c9/press/build.py#L10-L24`. It must name a commit, at most 60 lines. The build reads it without a token, so only a public repository works. |
| `- [ ]`, `- [v]`, `- [x]` | A task list: to do, in progress and done. The writer updates the marks. A reader cannot tick them. |
| ```` ```mermaid caption="..." ```` | A Pele diagram, drawn as SVG in the kit colors. No page loads mermaid.js. See [Diagrams](#diagrams). |
| `![alt](file.png "caption")` | An image. It opens in the zoom viewer. Local images go into the page. |
| `text[^1]` and `[^1]: source` | A citation beside a claim. The notes show at the end. |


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

**Timeline and Event.** Events in time order, for an incident or a rollout. `tone`: ok, warn, bad or info colors the dot. A `Timeline` inside an `Event` is a branch, as in a git graph. Its events leave the main line on a curve, run on a lane in the tone of the event and merge back. Use it for the steps of one event. A branch cannot hold another branch.

```mdx
<Timeline>
  <Event time="10:02" title="Alert">Build queue over 200.</Event>
  <Event time="10:09" title="Cause found" tone="warn">
    The proxy buffers each push on its own disk.
    <Timeline>
      <Event time="10:12" title="Checked the registry">Its disk had 4 GB free.</Event>
    </Timeline>
  </Event>
  <Event time="10:31" title="Disk full" tone="bad">Pushes failed.</Event>
</Timeline>
```

**Chart.** Numbers as a picture. `type`: hbar, bar, line or area. `stacked` puts the series of a bar, hbar or area chart on top of each other, for the parts of a total. Its tooltip and its table add the total. One series of `hbar` with no negative value is HTML bars, sharp on a phone. The rest is Pele SVG. One series takes `values`. More series take `series`, and get a legend. In one series of `hbar`, `highlight` gives one or more labels the accent color, and the rest stay neutral. Other charts do not take `highlight`. A Pele chart shows the values of a label on hover, on a tap or with the arrow keys. Two buttons at its top right show the exact values as a table in the same place, and open it full screen. The build stops when the values do not match the labels or a value is not a number.

```mdx
<Chart type="hbar" unit="s" title="Median build time"
  labels={["On another server", "On the same server"]} values={[290, 159]}
  highlight="On another server" />
<Chart type="bar" unit="seconds" labels={["1 app", "3 apps", "8 apps"]}
  series={[{ name: "Today", values: [140, 290, 470] }, { name: "Plan", values: [90, 130, 180] }]}
  caption="The plan is an estimate." />
<Chart type="area" stacked unit="GB" labels={["Jan", "Feb", "Mar"]}
  series={[{ name: "Images", values: [120, 140, 170] }, { name: "Cache", values: [40, 60, 70] }]} />
```

**Quadrant.** Items on 2 axes, such as effort and value. `x` and `y` name the low end and the high end. `quadrants` go in reading order: top left, top right, bottom left, bottom right. A point has `x` and `y` from 0 to 1, and an optional `tone`.

```mdx
<Quadrant x={["Low effort", "High effort"]} y={["Low value", "High value"]}
  quadrants={["Do now", "Plan", "Skip", "Later"]}
  points={[{ label: "Warm servers", x: 0.25, y: 0.85, tone: "ok" }, { label: "New proxy", x: 0.8, y: 0.3 }]} />
```

**Compare and Change.** Before and after values, each with its change in percent. `better` is `lower` (default) or `higher`, so a good change gets the ok tone and a bad one the bad tone. Use it for a result, such as a perf change. Use a `Chart` for more than 2 values of one thing.

```mdx
<Compare>
  <Change label="Median build time" before={290} after={130} unit="s" />
  <Change label="Builds each day" before={2750} after={3100} better="higher" />
</Compare>
```

**Walkthrough and Step.** One figure, told in steps that play when the figure comes into view. Use it to explain a flow or an algorithm with little text. The figure is one diagram, one `bar`, `line` or `area` chart, or `Cells`. Each `Step` has a `title`, an optional `value` that shows next to the title, and one short sentence. To link each step to its code, set `source` on the `Walkthrough` to a GitHub link at one commit, such as `https://github.com/frappe/atlas/blob/1d4c71f/`. Then set `code` on each step, such as `nginx/lua/abuse.lua#L156`. The step shows `abuse.lua:156` as a link. A reader can pause, play or tap a step. With reduced motion, the steps do not play by themselves.

| Figure | Step attribute | Lights |
| --- | --- | --- |
| `flowchart`, `stateDiagram-v2` | `show="sampler store"` | The nodes, and the edges between them, with moving dots |
| `flowchart`, `stateDiagram-v2` | `show="Full>Limited"` | Only the edge from one node to the other |
| `sequenceDiagram` | `show="1 2"` | The messages and the notes, counted from 1 at the top |
| Chart | `range="30..90"` | The labels from the first to the last |
| `Cells` | `cells`, `pointers`, `range` | The values, the pointers and a range of cells |

~~~mdx
<Walkthrough>

```mermaid
stateDiagram-v2
  [*] --> Full
  Full --> Limited: average above 500
  Limited --> Full: average at or below 450
```

<Step show="Full>Limited" title="Limit" value="average 520">Above 500. metald sets the quota to 500.</Step>
<Step show="Limited" title="Stay limited" value="average 480">Not down to 450. No change.</Step>

</Walkthrough>
~~~

**Cells.** A row of 2 to 16 slots inside a `Walkthrough`, such as a ring buffer, a queue or a window over samples. Each step gives the values in `cells`, with `_` for an empty cell, the `pointers` as `name:cell`, and a `range` of cells from 0. A changed cell flashes, and the pointers and the range move.

```mdx
<Walkthrough>
<Cells size={4} />
<Step cells="t0 t10 _ _" pointers="oldest:0 next:2" title="Fill">A new sample goes in at next.</Step>
<Step cells="t40 t10 t20 t30" pointers="oldest:1 next:1" title="Wrap">t40 takes the place of t0.</Step>
</Walkthrough>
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
| `classDiagram`, `erDiagram` | code classes or tables |

**Tones.** Give a node or a subgraph a tone class to show what it means. `ok` is the new or fixed path. `warn` is a risk or a slow step. `bad` is a failure or a part to remove. `info` is the focus or the entry point. `muted` is an old or out-of-scope part. Give color to only the nodes that matter. An edge cannot take a tone, so draw an old or optional path as a dashed edge `-.->`.

```mermaid
flowchart LR
  press[Press]:::info --> warm[Build on the warm server]:::ok
  warm --> proxy[Old proxy buffer]:::bad
```

`class warm ok` also works, and so does `Running --> Failure:::bad` in a state diagram. The check warns about `style`, `classDef` and `linkStyle`, because a fixed color breaks dark mode. It also warns about `treemap-beta`, `journey`, `packet`, `gitGraph`, `timeline` and `quadrantChart`. Use a table, a `Chart`, `<Timeline>` or `<Quadrant>` for those.

## Composition

- **First screen:** title, lead, meta, then at most one `Stats`. The first section starts after it.
- **Section:** text first, then at most one main visual: a diagram, a chart, a table or `Columns`. At most one `Note`.
- **No stacked blocks:** put a sentence between two blocks. The check warns when a note or columns come right after another block.
- **Pick by content:** a flow or an algorithm that the reader must follow is a `Walkthrough`. Steps in order are a `1.` list. Exact values are a table. Before and after values are `Compare`. A pattern or a size compare is a `Chart`. Options are `Columns`. Dated events are a `Timeline`.
- **Color is meaning:** use a tone only for ok, warn, bad or info. Keep the same tone for the same word on the whole page.
- **End:** footnotes, then `Sources`.
