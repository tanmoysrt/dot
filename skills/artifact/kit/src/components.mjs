// The components an MDX page can use. Markdown covers the rest: lists, tables, code, Pele
// diagrams (```mermaid), images and footnotes. The catalog is in ../../references/components.md.
import { toChildArray } from 'preact'
import { html } from 'htm/preact'
import { chartSource, renderDiagram } from './diagram.mjs'

const TONES = ['ok', 'warn', 'bad', 'info']

export function components(used) {
  return {
    pre: (props) => Pre(props, used),
    img: (props) => Figure({ ...props, used }),
    Stats, Stat, Note, Columns, Card, Timeline, Event, Tag, Chart, Details, Sources,
    Figure: (props) => Figure({ ...props, used }),
  }
}

function Stats({ children }) {
  return html`<dl class="stats">${children}</dl>`
}

function Stat({ value, label }) {
  return html`<div><dt>${label}</dt><dd>${value}</dd></div>`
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

function Timeline({ children }) {
  return html`<ol class="timeline">${children}</ol>`
}

function Event({ time, title, tone, children }) {
  return html`<li class=${tone || undefined}><time>${time}</time><div>${title && html`<b>${title}</b>`}${children}</div></li>`
}

function Tag(props) {
  const tone = props.tone || TONES.find((name) => props[name])
  return html`<span class=${tone ? `tag ${tone}` : 'tag'}>${props.children}</span>`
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
function Chart({ type = 'bar', labels = [], values, series, unit = '', highlight = [], title, caption }) {
  const lines = series || [{ name: title, values }]
  const marked = new Set([].concat(highlight))
  const asBars = type === 'hbar' && lines.length === 1 && lines[0].values.every((value) => Number(value) >= 0)
  if (asBars) return BarList({ labels, values: lines[0].values, unit, marked, title, caption })
  if (marked.size) throw new Error(`Chart "${title || caption || type}": highlight works only for one series of hbar with no negative value`)
  const legend = lines.length > 1
    ? html`<ul class="legend">${lines.map((line, i) => html`<li><i class=${`key s${i + 1}`}></i>${line.name}</li>`)}</ul>`
    : null
  const data = { labels, unit, horizontal: type === 'hbar', series: lines.map((line) => ({ name: line.name || '', values: line.values })) }
  return diagramFigure(renderDiagram(chartSource({ type, labels, series: lines, unit, title }), title || caption || 'Chart'), caption, legend, data)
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
  return meta.title ? html`<figure class="code"><div class="code-title">${meta.title}</div>${block}</figure>` : block
}

// A chart carries its data, so the page script can show the values under the pointer.
function diagramFigure(svg, caption, legend = null, data = null) {
  return html`<figure class="diagram-figure zoom" data-chart=${data ? JSON.stringify(data) : undefined}><div class="diagram" role="img" aria-label=${svg.label} dangerouslySetInnerHTML=${{ __html: svg.html }}></div>${legend}${caption && html`<figcaption>${caption}</figcaption>`}</figure>`
}

function parseMeta(meta = '') {
  return Object.fromEntries([...String(meta).matchAll(/(\w+)="([^"]*)"/g)].map((match) => [match[1], match[2]]))
}

function textOf(children) {
  return toChildArray(children).map((child) => (typeof child === 'object' ? textOf(child.props?.children) : String(child))).join('')
}
