// Wraps the article in the full page: head, top bar, title block, contents, styles and scripts.
import { readFileSync } from 'node:fs'

const KIT = new URL('..', import.meta.url)
const CSS = readFileSync(new URL('page.css', KIT), 'utf8')
const CLIENT = readFileSync(new URL('client/page.js', KIT), 'utf8')
const WORDS_PER_MINUTE = 220
const MIN_SECTIONS_FOR_CONTENTS = 3
// The status of a page, shown first in the meta line: its label and its tone.
export const STATUSES = {
  draft: ['Draft', ''], review: ['In review', 'warn'], approved: ['Approved', 'info'], done: ['Done', 'ok'], replaced: ['Replaced', 'bad'],
}
// Runs before the first paint, so a page in the chosen mode does not flash in the other one.
const THEME = "try{const t=localStorage.getItem('theme');if(t)document.documentElement.classList.add(t)}catch(e){}"
const ICON = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
const SUN = `<svg class="sun" ${ICON}><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>`
const MOON = `<svg class="moon" ${ICON}><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>`

export function page({ body, frontmatter, crumbs = [], code = { script: '', css: '' } }) {
  const { title = 'Untitled', lead = '' } = frontmatter
  const sections = headings(body)
  const article = sourcesLast(body)
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escape(title)}</title>
<meta name="description" content="${escape(plain(lead))}">
${preview(frontmatter, crumbs)}
<script>${THEME}</script>
<style>
${code.css}${CSS}</style>
</head>
<body${code.script ? ' data-syntax-theme="github"' : ''}>
${topBar(crumbs)}<div class="layout">
<article>
<header class="head">
<h1>${escape(title)}</h1>
${lead ? `<p class="lead">${escape(lead)}</p>` : ''}
<p class="meta">${meta(frontmatter, body)}</p>
</header>
${article}
</article>
${contents(sections)}</div>
<script>${CLIENT}</script>${code.script ? `\n<script>${code.script}</script>` : ''}
</body>
</html>
`
}

function meta({ kind, date, status, replacedBy, links = [] }, body) {
  const minutes = Math.max(1, Math.round(plain(unfolded(body)).split(/\s+/).length / WORDS_PER_MINUTE))
  const parts = [kind, date && formatDate(date), `${minutes} min read`].filter(Boolean).map(escape)
  if (STATUSES[status]) parts.unshift(statusTag(status, replacedBy))
  for (const link of links) parts.push(`<a href="${escape(link.href)}">${escape(link.label)}</a>`)
  return parts.join(' · ')
}

// The sections of the page, for the contents. The sources and the footnotes are not sections.
function headings(body) {
  const main = body.replace(/<footer[\s\S]*?<\/footer>/g, '').replace(/<section[^>]*data-footnotes[\s\S]*?<\/section>/g, '')
  return [...main.matchAll(/<h2 id="([^"]+)"[^>]*>([\s\S]*?)<\/h2>/g)].map((match) => [match[1], plain(match[2])])
}

// MDX puts footnotes at the very end. The sources list goes after them, as the last block.
function sourcesLast(body) {
  const sources = body.match(/<footer class="end">[\s\S]*?<\/footer>/)
  return sources ? body.replace(sources[0], '') + sources[0] : body
}

// The floating contents at the bottom left. The page script opens it on a wide screen.
function contents(sections) {
  if (sections.length < MIN_SECTIONS_FOR_CONTENTS) return ''
  const items = sections.map(([id, label]) => `<li><a href="#${id}">${escape(label)}</a></li>`).join('')
  return `<nav class="toc" aria-label="On this page"><details><summary><svg ${ICON}><path d="M4 6h16M4 12h16M4 18h10"/></svg>Contents<span></span></summary><ol>${items}</ol></details></nav>\n`
}

// A replaced page links to the page that replaces it.
function statusTag(status, replacedBy) {
  const [label, tone] = STATUSES[status]
  const tag = `<span class="${tone ? `tag ${tone}` : 'tag'}">${label}</span>`
  return status === 'replaced' && replacedBy ? `${tag} by <a href="${escape(replacedBy)}">${escape(replacedBy)}</a>` : tag
}

// The card that chat apps and social sites show for a link: the title, the lead and the site name.
function preview({ title = 'Untitled', lead = '' }, crumbs) {
  const site = crumbs[0]?.label
  return [
    `<meta property="og:type" content="article">`,
    `<meta property="og:title" content="${escape(title)}">`,
    `<meta property="og:description" content="${escape(plain(lead))}">`,
    site && `<meta property="og:site_name" content="${escape(site)}">`,
    `<meta name="twitter:card" content="summary">`,
  ].filter(Boolean).join('\n')
}

function topBar(crumbs) {
  const links = crumbs.map(({ label, href }) => `<a href="${escape(href)}">${escape(label)}</a>`).join('<span>/</span>')
  return `<nav class="top">${links}<button class="theme" type="button" aria-label="Switch light and dark mode">${SUN}${MOON}</button></nav>\n`
}

function formatDate(value) {
  const date = value instanceof Date ? value : new Date(`${value}T00:00:00Z`)
  if (Number.isNaN(date.getTime())) return String(value)
  return date.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
}

export function plain(html) {
  return String(html).replace(/<(script|style|svg)[\s\S]*?<\/\1>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim()
}

function escape(value) {
  return String(value).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
}

// The page without its folded <details> blocks: what a reader reads by default.
export function unfolded(body) {
  return body.replace(/<details[\s>][\s\S]*?<\/details>/g, '')
}
