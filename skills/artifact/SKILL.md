---
name: artifact
description: Write any artifact for people to read, such as a plan, report, guide, research note, incident report or status page, as MDX and build it into one beautiful, consistent, self-contained HTML page with the dot kit. Use for "make an artifact", "write a plan page", "make a report page", "html page", "publish a page", "make it a page", "write it up as a page", "artifact design" or "rebuild the artifact". Not for a slide deck, a UI mockup or a social media post.
---

# Artifact

Write the content in MDX with a few components. The kit builds one self-contained HTML page with one design: calm, minimal, readable on a phone, in light and dark. Do not write page CSS or HTML by hand.

## Non-negotiables

- Follow [principles.md](../../principles.md): **ste**, **short**, **verify**, **numbers**.
- Use the kit for each artifact page. Do not write custom CSS, inline styles or a custom page layout. When the kit cannot show something, add a component to the kit, not to the page.
- Read [references/components.md](references/components.md) before you write the page. Use Markdown first, then a component only when it shows the content better.
- Follow the composition rules in the catalog: one first screen, one main visual for each section, text between blocks, color only for meaning.
- The lead gives the result or the recommendation in at most 120 characters. The title has at most 50. A reader who stops after the first screen must know the answer.
- Keep facts true. Mark a number that you did not measure or read as an estimate. Cite a claim with a footnote or a link.
- Never put secrets, tokens or private personal data in a page.
- Look at the built page on a phone width and a desktop width, in light and dark, before you hand it over.

## Steps

1. Find the reader and the one thing the page must answer. Pick the kind: Plan, Guide, Research, Report, Incident or Demo.
2. Start from the outline of the kind in [references/outlines.md](references/outlines.md). Use `##` headings, at most 10. Put the answer in the lead. Set `status` for a plan.
3. Write `page.mdx`. Put local images next to it.
4. Run `dotkit artifact check page.mdx`. Fix each error and warning. A finding gives its line, such as `page.mdx:14:`.
5. Run `dotkit artifact build page.mdx -o index.html`. Add `--crumb "label=url"` for a top bar.
6. Open the page in a browser at 390 px and 1280 px wide, in light and dark. Fix what looks wrong, then build again.
7. Give the user the path of the page and of `page.mdx`. To publish, follow the user's own publishing skill or rules.

## Reply

```
Page    .tmp/artifacts/migration-ports/index.html (152 KB, self-contained)
Source  .tmp/artifacts/migration-ports/page.mdx
Check   no findings
Seen    390 px and 1280 px, light and dark
```
