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
    Stats, Stat, Note, Columns, Card, Timeline, Event, Tag, Chart, Quadrant, Compare, Change, Details, Sources, Walkthrough, Step, Cells,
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

// One figure told in steps: a diagram, a chart or a row of cells. The page script plays the steps
// when the figure comes into view. A diagram step lights its nodes, or the messages of a sequence
// diagram, and runs dots along the lit edges. A chart step lights a range of labels. A cells step
// sets the values, the pointers and the range of the cells. Without the script, the steps are a
// numbered list.
function Walkthrough({ source, children }) {
  const parts = toChildArray(children)
  const steps = parts.filter((part) => part?.type === Step).map((step) => cloneElement(step, { source }))
  if (steps.length < 2) throw new Error('Walkthrough: give 2 or more <Step> children')
  const figures = parts.filter((part) => part?.type !== Step && (typeof part !== 'string' || part.trim()))
  if (figures.length !== 1) throw new Error('Walkthrough: give one diagram, chart or <Cells> before the steps')
  let [figure] = figures
  if (figure?.type === Chart && figure.props.type === 'hbar') throw new Error('Walkthrough: an hbar chart cannot show a step range. Use bar or line.')
  if (figure?.type === Cells) {
    for (const [i, { props }] of steps.entries()) {
      cellValues(props.cells, figure.props.size, `Step ${i + 1}`)
      cellPointers(props.pointers, figure.props.size)
      cellRange(props.range, figure.props.size)
    }
    figure = cloneElement(figure, { first: steps[0].props })
  }
  return html`<div class="walk">${figure}<ol class="walk-steps">${steps}</ol></div>`
}

// show: the node ids of a diagram, such as "sampler store", or the numbers of the messages and the
// notes of a sequence diagram, from 1 at the top. range: the first and the last label of a chart,
// such as "30..90", or the first and the last cell, from 0. cells and pointers: see Cells. value:
// a short value that the step shows next to its title, such as "average 520". code: the file and
// the line of the step, such as "nginx/lua/abuse.lua#L156", under the source of the Walkthrough: a
// GitHub link at one commit, such as "https://github.com/frappe/atlas/blob/1d4c71f/".
function Step({ show, range, cells, pointers, value, code, source, title, children }) {
  if (!show && !range && !cells) throw new Error(`Step "${title || ''}": give show, range or cells`)
  if (code && !source) throw new Error(`Step "${title || ''}": code needs a source on the Walkthrough`)
  return html`<li data-show=${show} data-range=${range} data-cells=${cells} data-pointers=${pointers}>
    ${(title || value) && html`<p class="walk-head">${title && html`<b>${title}</b>`}${value && html`<code class="walk-value">${value}</code>`}</p>`}<span>${children}</span>${code && html` <a class="walk-code" href=${source.replace(/\/?$/, '/') + code}>${codeLabel(code)}</a>`}</li>`
}

// "nginx/lua/abuse.lua#L156-L170" reads as "abuse.lua:156".
function codeLabel(code) {
  const [path, lines = ''] = code.split('#')
  const line = lines.match(/^L(\d+)/)?.[1]
  return line ? `${path.split('/').pop()}:${line}` : path.split('/').pop()
}

// A row of size cells, such as a ring buffer or a window over samples. Each step gives the values
// ("t0 t10 _ _", where _ is an empty cell), the pointers ("next:2 oldest:0") and a range ("0..1").
// The build renders the first step, so the figure also reads without the script.
function Cells({ size, caption, first = {} }) {
  if (!Number.isInteger(size) || size < 2 || size > 16) throw new Error('Cells: size must be a whole number from 2 to 16')
  const values = first.cells ? cellValues(first.cells, size, 'Step 1') : Array(size).fill('')
  const pointers = cellPointers(first.pointers, size)
  const [from, to] = cellRange(first.range, size)
  const band = from < 0 ? 'display:none' : `--from:${from};--count:${to - from + 1}`
  return html`<figure class="cells-figure" style=${`--size:${size}`}>
    <div class="cells">
      <span class="cells-range" style=${band}></span>
      ${values.map((value, i) => html`<div class=${value ? 'cell' : 'cell empty'}><span>${value}</span><small>${i}</small></div>`)}
    </div>
    <div class="cells-pointers" style=${`--rows:${stackDepth(pointers)}`}>${pointers.map(([name, at], i) => {
      const row = pointers.slice(0, i).filter(([, other]) => other === at).length
      return html`<span data-name=${name} class=${row ? 'stacked' : undefined} style=${`--at:${at};--row:${row}`}>${name}</span>`
    })}</div>
    ${caption && html`<figcaption>${caption}</figcaption>`}
  </figure>`
}

function stackDepth(pointers) {
  const counts = pointers.reduce((count, [, at]) => count.set(at, (count.get(at) || 0) + 1), new Map())
  return Math.max(1, ...counts.values())
}

function cellValues(cells, size, where) {
  const values = String(cells || '').trim().split(/\s+/).map((value) => (value === '_' ? '' : value))
  if (values.length !== size) throw new Error(`${where}: cells has ${values.length} values, the Cells size is ${size}`)
  return values
}

function cellPointers(pointers, size) {
  return String(pointers || '').trim().split(/\s+/).filter(Boolean).map((pointer) => {
    const parts = pointer.split(':')
    const [name, at] = parts
    const cell = Number(at)
    if (parts.length !== 2 || !name || !at || !Number.isInteger(cell) || cell < 0 || cell >= size) {
      throw new Error(`pointer "${pointer}": give name:cell, with a cell from 0 to ${size - 1}`)
    }
    return [name, cell]
  })
}

function cellRange(range, size) {
  if (range === undefined || range === null || range === '') return [-1, -1]
  const parts = String(range).split('..')
  const [fromText, toText = fromText] = parts
  const [from, to] = [Number(fromText), Number(toText)]
  if (parts.length > 2 || !fromText || !toText || !Number.isInteger(from) || !Number.isInteger(to) || from < 0 || to < from || to >= size) {
    throw new Error(`range "${range}": give first..last cells from 0 to ${size - 1}`)
  }
  return [from, to]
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
    if (![point.x, point.y].every((value) => isFiniteNumber(value) && Number(value) >= 0 && Number(value) <= 1)) fail(`the point "${point.label}" needs x and y from 0 to 1`)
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
    if (!line.values.every(isFiniteNumber)) fail(`a value is not a number: ${line.values.join(', ')}`)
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

function isFiniteNumber(value) {
  return value !== '' && value !== null && typeof value !== 'boolean' && Number.isFinite(Number(value))
}

function parseMeta(meta = '') {
  return Object.fromEntries([...String(meta).matchAll(/(\w+)="([^"]*)"/g)].map((match) => [match[1], match[2]]))
}

function textOf(children) {
  return toChildArray(children).map((child) => (typeof child === 'object' ? textOf(child.props?.children) : String(child))).join('')
}
