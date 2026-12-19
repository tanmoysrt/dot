// The components an MDX page can use. Markdown covers the rest: lists, tables, code, Pele
// diagrams (```mermaid), images and footnotes. The catalog is in ../../references/components.md.
import { cloneElement, toChildArray } from 'preact'
import { html } from 'htm/preact'
import { chartSource, fillAreas, quadrantSource, stackBars } from './chart.mjs'
import { renderDiagram } from './diagram.mjs'

const TONES = ['ok', 'warn', 'bad', 'info']
const CHART_TYPES = ['bar', 'line', 'hbar', 'area']

export function components(used) {
  return {
    pre: (props) => Pre(props, used),
    img: (props) => Figure({ ...props, used }),
    Stats, Stat, Note, Columns, Card, Timeline, Event, Tag, Chart, Quadrant, Compare, Change, Details, Sources,
    Figure: (props) => Figure({ ...props, used }),
  }
}

function Stats({ children }) {
  return html`<dl class="stats">${children}</dl>`
}

function Stat({ value, label }) {
  return html`<div title=${`${value} ${label}`}><dt>${label}</dt><dd>${value}</dd></div>`
}

function Note({ tone = 'info', title, children }) {
  return html`<aside class=${`note ${tone}`}>${title && html`<p class="note-title">${title}</p>`}${children}</aside>`
}

function Columns({ children }) {
  return html`<div class="columns">${children}</div>`
}

function Card({ title, tone, children }) {
  return html`<section class=${tone ? `card ${tone}` : 'card'}>${title && html`<h4>${title}</h4>`}${children}</section>`
}

// Events in time order. A Timeline inside an Event is a branch, as in a git graph: its events leave
// the main line on a curve, run on their own lane and merge back. Only one level of branches.
function Timeline({ children, nested = false }) {
  const events = toChildArray(children).map((event) => (nested && typeof event === 'object' ? cloneElement(event, { nested }) : event))
  return html`<ol class=${nested ? 'timeline sub' : 'timeline'}>${events}</ol>`
}

function Event({ time, title, tone, children, nested = false }) {
  const parts = toChildArray(children)
  const branch = parts.find((part) => part?.type === Timeline)
  if (branch && nested) throw new Error(`Event "${title || time}": a branch cannot hold another branch`)
  const text = parts.filter((part) => part !== branch && (typeof part !== 'string' || part.trim()))
  const head = nested ? html`<b><time>${time}</time>${title}</b>` : title && html`<b>${title}</b>`
  return html`<li class=${tone || undefined}>
    ${!nested && html`<time>${time}</time>`}<i></i>
    <div class="event">${head}${text.length > 0 && html`<div class="event-text">${text}</div>`}${branch && Branch(branch)}</div>
  </li>`
}

// The 2 curves of a branch. Each one fades from the color of the main line into the color of the
// lane, so the fork and the merge do not show 2 colors on top of each other.
let branches = 0
function Branch(timeline) {
  branches += 1
  const curve = (name, d, from, to) => {
    const id = `branch-${branches}-${name}`
    return `<svg class="curve ${name}" viewBox="0 0 34 32" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(${from})"/><stop offset="1" style="stop-color:var(${to})"/></linearGradient></defs><path d="${d}" stroke="url(#${id})"/></svg>`
  }
  const out = curve('out', 'M1,0 C1,18 33,14 33,32', '--line', '--lane')
  const back = curve('in', 'M33,0 C33,18 1,14 1,32', '--lane', '--line')
  return html`<div class="branch"><span dangerouslySetInnerHTML=${{ __html: out }}></span>${cloneElement(timeline, { nested: true })}<span dangerouslySetInnerHTML=${{ __html: back }}></span></div>`
}

function Tag(props) {
  const tone = props.tone || TONES.find((name) => props[name])
  return html`<span class=${tone ? `tag ${tone}` : 'tag'}>${props.children}</span>`
}

// Before and after values, each with its change in percent. better says which way is good, so the
// change gets the ok or the bad tone.
function Compare({ children }) {
  return html`<div class="compare" role="list">${children}</div>`
}

function Change({ label, before, after, unit = '', better = 'lower' }) {
  const from = Number(before)
  const to = Number(after)
  if (!Number.isFinite(from) || !Number.isFinite(to)) throw new Error(`Change "${label}": before and after must be numbers`)
  if (!['lower', 'higher'].includes(better)) throw new Error(`Change "${label}": better is "lower" or "higher"`)
  const delta = to - from
  const tone = delta === 0 ? '' : (delta < 0) === (better === 'lower') ? 'ok' : 'bad'
  const change = from === 0 ? `${signed(delta)}${unit && ` ${unit}`}` : `${signed(Math.round((delta / from) * 100))}%`
  const value = (number) => `${number.toLocaleString('en-US')}${unit && ` ${unit}`}`
  return html`<div class="change" role="listitem">
    <span class="change-label">${label}</span>
    <span class="change-values"><span class="before">${value(from)}</span><span class="arrow" aria-label="to">→</span><b>${value(to)}</b></span>
    <span class=${tone ? `tag ${tone}` : 'tag'}>${change}</span>
  </div>`
}

function Details({ summary, children }) {
  return html`<details><summary>${summary}</summary>${children}</details>`
}

function Sources({ title = 'Sources', children }) {
  return html`<footer class="end"><h2>${title}</h2>${children}</footer>`
}

// A chart from data. One series of horizontal bars with no negative value is HTML: sharp and
// readable on a phone. The rest is Pele SVG.
// highlight names the labels that get the accent color; the rest stay neutral.
// stacked puts the series of bar, hbar or area on top of each other, for parts of a total.
function Chart({ type = 'bar', labels = [], values, series, unit = '', highlight = [], stacked = false, title, caption }) {
  const lines = series || [{ name: title, values }]
  const marked = new Set([].concat(highlight))
  checkChart({ type, labels, lines, marked, stacked, name: title || caption || type })
  const asBars = type === 'hbar' && !stacked && lines.length === 1 && lines[0].values.every((value) => Number(value) >= 0)
  if (asBars) return BarList({ labels, values: lines[0].values, unit, marked, title, caption })
  if (marked.size) throw new Error(`Chart "${title || caption || type}": highlight works only for one series of hbar with no negative value`)
  const legend = lines.length > 1
    ? html`<ul class="legend">${lines.map((line, i) => html`<li><i class=${`key s${i + 1}`}></i>${line.name}</li>`)}</ul>`
    : null
  const data = { labels, unit, stacked, horizontal: type === 'hbar', series: lines.map((line) => ({ name: line.name || '', values: line.values })) }
  const reshape = (svg) => (type === 'area' ? fillAreas(svg, stacked) : stacked ? stackBars(svg, lines, type === 'hbar') : svg)
  const svg = renderDiagram(chartSource({ type, labels, series: lines, unit, title, stacked }), title || caption || 'Chart', reshape)
  return diagramFigure(svg, caption, legend, data, DataTable({ labels, lines, unit, stacked }))
}

// Points on two axes, split into 4 quadrants, such as effort and value. x and y name the low and
// the high end of each axis. quadrants go in reading order: top left, top right, bottom left,
// bottom right. A point has x and y from 0 to 1, and an optional tone.
function Quadrant({ x, y, quadrants = [], points = [], title, caption }) {
  const name = title || caption || 'Quadrant'
  const fail = (reason) => { throw new Error(`Quadrant "${name}": ${reason}`) }
  if (![x, y].every((axis) => Array.isArray(axis) && axis.length === 2)) fail('x and y each take 2 names: the low end and the high end')
  if (!points.length) fail('it has no points')
  for (const point of points) {
    if (![point.x, point.y].every((value) => Number.isFinite(Number(value)) && value >= 0 && value <= 1)) fail(`the point "${point.label}" needs x and y from 0 to 1`)
    if (point.tone && !TONES.includes(point.tone)) fail(`the point "${point.label}" has the tone "${point.tone}". Use ${TONES.join(', ')}`)
  }
  return diagramFigure(renderDiagram(quadrantSource({ x, y, quadrants, points }), name), caption)
}

// A chart that does not match its labels draws wrong bars with no error, so it stops the build.
function checkChart({ type, labels, lines, marked, stacked, name }) {
  const fail = (reason) => { throw new Error(`Chart "${name}": ${reason}`) }
  if (!CHART_TYPES.includes(type)) fail(`the type "${type}" is not known. Use ${CHART_TYPES.join(', ')}`)
  if (stacked && type === 'line') fail('a line chart cannot be stacked. Use type="area"')
  if (!labels.length) fail('it has no labels')
  for (const line of lines) {
    const count = Array.isArray(line.values) ? line.values.length : 0
    if (count !== labels.length) fail(`${line.name ? `the series "${line.name}" has` : 'it has'} ${count} values for ${labels.length} labels`)
    if (!line.values.every((value) => value !== '' && value !== null && Number.isFinite(Number(value)))) fail(`a value is not a number: ${line.values.join(', ')}`)
  }
  const negative = lines.some((line) => line.values.some((value) => Number(value) < 0))
  if (negative && (stacked || type === 'area')) fail('a stacked or area chart takes no negative value')
  for (const label of marked) if (!labels.includes(label)) fail(`highlight names "${label}", which is not a label`)
}

// The exact values of a Pele chart, folded under it, for a reader who needs a number or uses a
// screen reader.
function DataTable({ labels, lines, unit, stacked }) {
  const cell = (value) => Number(value).toLocaleString('en-US')
  const head = (name) => [name, unit && `(${unit})`].filter(Boolean).join(' ')
  const columns = stacked ? [...lines, { name: 'Total', values: labels.map((_, i) => lines.reduce((sum, line) => sum + Number(line.values[i]), 0)) }] : lines
  return html`<details class="data"><summary>Data</summary><div class="table"><table>
    <thead><tr><th></th>${columns.map((line) => html`<th class="num">${head(line.name || 'Value')}</th>`)}</tr></thead>
    <tbody>${labels.map((label, i) => html`<tr><td>${label}</td>${columns.map((line) => html`<td class="num">${cell(line.values[i])}</td>`)}</tr>`)}</tbody>
  </table></div></details>`
}

function BarList({ labels, values, unit, marked, title, caption }) {
  const max = Math.max(...values.map(Number), 1)
  return html`<figure class="chart">
    ${title && html`<p class="chart-title">${title}</p>`}
    <div class="bars" role="list">${labels.map((label, i) => html`
      <div class=${marked.has(label) ? 'bar on' : 'bar'} role="listitem">
        <span class="bar-label">${label}</span>
        <span class="bar-track"><i style=${`width:${(Number(values[i]) / max) * 100}%`}></i></span>
        <span class="bar-value">${values[i]}${unit && ` ${unit}`}</span>
      </div>`)}</div>
    ${caption && html`<figcaption>${caption}</figcaption>`}
  </figure>`
}

function Figure({ src, alt, caption, title, used }) {
  used.zoom = true
  const text = caption || title
  return html`<figure class="zoom"><img src=${src} alt=${alt} />${text && html`<figcaption>${text}</figcaption>`}</figure>`
}

// Code fences: ```mermaid is a Pele diagram. Other languages get a highlighted code block,
// with an optional title from the fence meta: ```python title="build.py"
function Pre({ children }, used) {
  const code = toChildArray(children)[0]
  const language = (code?.props?.className || '').match(/language-([\w-]+)/)?.[1]
  const meta = parseMeta(code?.props?.['data-meta'])
  const source = textOf(code?.props?.children).replace(/\n$/, '')
  if (language === 'mermaid') return diagramFigure(renderDiagram(source, meta.label || meta.caption || 'Diagram'), meta.caption)
  if (language) used.languages.add(language)
  const block = html`<pre><code class=${language ? `language-${language}` : undefined}>${source}</code></pre>`
  if (!meta.title) return block
  const title = meta.href ? html`<a href=${meta.href}>${meta.title}</a>` : meta.title
  return html`<figure class="code"><div class="code-title">${title}</div>${block}</figure>`
}

// A chart carries its data, so the page script can show the values under the pointer.
function diagramFigure(svg, caption, legend = null, data = null, table = null) {
  return html`<figure class="diagram-figure zoom" data-chart=${data ? JSON.stringify(data) : undefined}><div class="diagram" role="img" aria-label=${svg.label} dangerouslySetInnerHTML=${{ __html: svg.html }}></div>${legend}${caption && html`<figcaption>${caption}</figcaption>`}${table}</figure>`
}

// "+12" or "−55", with a true minus sign.
function signed(number) {
  return number > 0 ? `+${number.toLocaleString('en-US')}` : number < 0 ? `−${Math.abs(number).toLocaleString('en-US')}` : '0'
}

function parseMeta(meta = '') {
  return Object.fromEntries([...String(meta).matchAll(/(\w+)="([^"]*)"/g)].map((match) => [match[1], match[2]]))
}

function textOf(children) {
  return toChildArray(children).map((child) => (typeof child === 'object' ? textOf(child.props?.children) : String(child))).join('')
}
