// Pele text for the Chart and Quadrant components, and the shapes that Pele does not draw itself:
// stacked bars and areas. Both reshape Pele's own SVG, so they keep its axes, grid and colors.
const CHART_HEIGHT = 280
const QUADRANT_HEIGHT = 400
const AXIS = /class="pele-axis" d="M([\d.]+),([\d.]+)V([\d.]+)M[\d.]+,[\d.]+H([\d.]+)/

// A stacked chart draws the total of each label, then splits each bar into the series. An area
// chart draws the lines, of running totals when stacked, and fills under them.
export function chartSource({ type, title, labels, series, unit, stacked }) {
  const quote = (value) => `"${String(value).replace(/"/g, "'")}"`
  const drawn = stacked ? runningTotals(series) : series
  // A fixed height keeps a chart about as tall as a paragraph block, not a full screen.
  const lines = ['---', 'config:', '  xyChart:', `    height: ${CHART_HEIGHT}`, '---', type === 'hbar' ? 'xychart horizontal' : 'xychart']
  if (title) lines.push(`  title ${quote(title)}`)
  lines.push(`  x-axis [${labels.map(quote).join(', ')}]`)
  // An area must stand on zero, or its size would lie.
  const top = Math.max(...drawn.flatMap((line) => line.values.map(Number)))
  if (type === 'area') lines.push(`  y-axis ${quote(unit || ' ')} 0 --> ${niceCeiling(top)}`)
  else if (unit) lines.push(`  y-axis ${quote(unit)}`)
  if (stacked && type !== 'area') lines.push(`  bar [${drawn.at(-1).values.join(', ')}]`)
  else for (const line of drawn) lines.push(`  ${type === 'line' || type === 'area' ? 'line' : 'bar'} [${line.values.join(', ')}]`)
  return lines.join('\n')
}

// Reading order: the top-left quadrant first. Pele numbers them top-right first.
export function quadrantSource({ x, y, quadrants = [], points }) {
  return (width) => {
    const lines = ['---', 'config:', '  quadrantChart:', `    chartWidth: ${width}`, `    chartHeight: ${Math.min(QUADRANT_HEIGHT, width)}`, '---', 'quadrantChart']
    lines.push(`  x-axis ${x[0]} --> ${x[1]}`, `  y-axis ${y[0]} --> ${y[1]}`)
    ;[1, 0, 2, 3].forEach((at, i) => { if (quadrants[at]) lines.push(`  quadrant-${i + 1} ${quadrants[at]}`) })
    for (const point of points) lines.push(`  ${point.label.replace(/[:[\]]/g, ' ')}${point.tone ? `:::${point.tone}` : ''}: [${point.x}, ${point.y}]`)
    return lines.join('\n')
  }
}

// Splits the one bar of each label into a segment for each series, from the axis out.
export function stackBars(svg, series, horizontal) {
  return svg.replace(/<g class="pele-series pele-bars"[^>]*>([\s\S]*?)<\/g>/, (whole, inner) => {
    const bars = [...inner.matchAll(/<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"\/>/g)].map((bar) => bar.slice(1).map(Number))
    return series.map((line, n) => {
      const segments = bars.map(([x, y, width, height], i) => {
        const total = series.reduce((sum, each) => sum + Number(each.values[i]), 0)
        if (!total) return ''
        const before = series.slice(0, n).reduce((sum, each) => sum + Number(each.values[i]), 0) / total
        const share = Number(line.values[i]) / total
        const box = horizontal
          ? [x + width * before, y, width * share, height]
          : [x, y + height * (1 - before - share), width, height * share]
        return `<rect x="${round(box[0])}" y="${round(box[1])}" width="${round(box[2])}" height="${round(box[3])}"/>`
      }).join('')
      return `<g class="pele-series pele-bars pele-stack" fill="var(--pele-series-${n + 1})">${segments}</g>`
    }).join('')
  })
}

// Fills under each line down to the axis, or down to the line below it when stacked.
export function fillAreas(svg, stacked) {
  const bottom = Number(svg.match(AXIS)?.[3])
  const lines = [...svg.matchAll(/<g class="pele-series pele-line"[^>]*><path d="([^"]+)"/g)].map((line) => line[1].slice(1).split('L').map((point) => point.split(',').map(Number)))
  if (!lines.length || !Number.isFinite(bottom)) return svg
  const areas = lines.map((points, n) => {
    const floor = stacked && n > 0 ? [...lines[n - 1]].reverse() : [[points.at(-1)[0], bottom], [points[0][0], bottom]]
    const d = `M${[...points, ...floor].map(([x, y]) => `${round(x)},${round(y)}`).join('L')}Z`
    return `<path class="pele-area" d="${d}" fill="var(--pele-series-${n + 1})" stroke="none"/>`
  })
  return svg.replace('<g class="pele-series pele-line"', `<g class="pele-areas${stacked ? ' stacked' : ''}">${areas.join('')}</g><g class="pele-series pele-line"`)
}

// Each series as the sum of itself and the series before it.
function runningTotals(series) {
  return series.map((line, n) => ({ ...line, values: line.values.map((_, i) => series.slice(0, n + 1).reduce((sum, each) => sum + Number(each.values[i]), 0)) }))
}

// The next round number at or above the value: 1, 2, 2.5 or 5 times a power of 10.
function niceCeiling(value) {
  if (value <= 0) return 1
  const power = 10 ** Math.floor(Math.log10(value))
  return [1, 2, 2.5, 5, 10].map((step) => step * power).find((nice) => nice >= value)
}

function round(value) {
  return Math.round(value * 100) / 100
}
