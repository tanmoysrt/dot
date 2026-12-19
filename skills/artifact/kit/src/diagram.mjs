// Mermaid to SVG with Pele. A wide diagram also gets a narrow render for a phone.
import { render } from 'pele'

const WIDE = 640
const NARROW = 334
const CHART_HEIGHT = 280
let count = 0

export function renderDiagram(source, label) {
  count += 1
  const wide = fit(source.trim(), `d${count}w-`, WIDE)
  let html = frame(wide, WIDE, '')
  if (wide.width > NARROW + 40) {
    const narrow = fit(source.trim(), `d${count}n-`, NARROW)
    html = frame(wide, WIDE, 'wide-only') + frame(narrow.width < wide.width * 0.9 ? narrow : wide, NARROW, 'narrow')
  }
  return { html, label }
}

// Builds the Pele text for a chart: bar, line, or hbar (horizontal bars) with one or more series.
export function chartSource({ type, title, labels, series, unit }) {
  const quote = (value) => `"${String(value).replace(/"/g, "'")}"`
  // A fixed height keeps a chart about as tall as a paragraph block, not a full screen.
  const lines = ['---', 'config:', '  xyChart:', `    height: ${CHART_HEIGHT}`, '---', type === 'hbar' ? 'xychart horizontal' : 'xychart']
  if (title) lines.push(`  title ${quote(title)}`)
  lines.push(`  x-axis [${labels.map(quote).join(', ')}]`)
  if (unit) lines.push(`  y-axis ${quote(unit)}`)
  for (const line of series) lines.push(`  ${type === 'line' ? 'line' : 'bar'} [${line.values.join(', ')}]`)
  return lines.join('\n')
}

function frame(result, target, className) {
  const scroll = result.width > target * 1.4 ? ` scroll" style="--w:${Math.ceil(result.width)}px` : ''
  return `<div class="${`${className}${scroll}`.trim()}">${result.svg}</div>`
}

// Pele turns a wide LR flowchart into a vertical one, but not every type. When LR is still much
// too wide, try TB and keep the one that fits better.
function fit(text, idPrefix, maxWidth) {
  const first = draw(text, idPrefix, maxWidth)
  if (first.width <= maxWidth * 1.4 || !/direction\s+LR|^(flowchart|graph)\s+LR/m.test(text)) return first
  const vertical = draw(text.replace(/direction\s+LR/, 'direction TB').replace(/^(flowchart|graph)\s+LR/m, '$1 TB'), idPrefix, maxWidth)
  return vertical.width < first.width ? vertical : first
}

function draw(text, idPrefix, maxWidth) {
  try {
    return render(text, { idPrefix, maxWidth, fontSize: 14, fontFamily: 'system-ui, sans-serif', limit: 1_000_000, outputLimit: 8_000_000 })
  } catch (error) {
    throw new Error(`diagram ${idPrefix.slice(0, -2)}: ${error.message}\n${text}`)
  }
}
