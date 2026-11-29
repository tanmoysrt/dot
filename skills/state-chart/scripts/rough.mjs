// Draws a state chart by hand, in the diagram skill's style.
// Usage: dotkit chart chart.mmd --json | node rough.mjs out/chart
import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const { diagram, C } = await import(join(here, '..', '..', 'diagram', 'scripts', 'kit.mjs'))

const SCALE = 1.8
const PAD = 40
const layout = JSON.parse(readFileSync(0, 'utf8'))
const output = process.argv[2] || 'chart'
const at = ([x, y]) => [x * SCALE + PAD, y * SCALE + PAD]
const d = await diagram(Math.ceil(layout.width * SCALE + 2 * PAD), Math.ceil(layout.height * SCALE + 2 * PAD))

const labels = []
for (const edge of layout.edges) {
  const points = edge.points.map(at)
  d.line(points, { stroke: C.gray, strokeWidth: 1.4 })
  const [last, before] = [points.at(-1), points.at(-2) || points.at(-1)]
  d.head(last[0], last[1], Math.atan2(last[1] - before[1], last[0] - before[0]), C.gray)
  if (edge.label && edge.label_at) labels.push(edge)
}

for (const edge of labels) {
  const [x, y] = at(edge.label_at)
  const width = edge.label.length * 8 + 10
  d.fillRect(x - width / 2, y - 11, width, 22, '#ffffff', { stroke: 'none' })
  d.text(x, y, edge.label, { size: 13, color: C.gray })
}

for (const state of layout.states) {
  const [x, y] = at(state.center)
  if (state.marker) {
    d.circle(x, y, 18, state.id === '__start' ? { fill: C.ink, fillStyle: 'solid' } : { strokeWidth: 2 })
    continue
  }
  const width = state.width * SCALE, height = state.height * SCALE
  const style = state.classes.includes('breaks') ? { stroke: C.red, strokeWidth: 2.2 }
    : state.classes.includes('mayBreak') ? { stroke: C.orange, strokeWidth: 2 }
    : state.classes.includes('bugPath') ? { stroke: C.blue, strokeWidth: 2 }
    : {}
  d.fillRect(x - width / 2, y - height / 2, width, height, '#ffffff', style)
  d.text(x, y, state.label, { size: 16, color: style.stroke || C.ink })
}

d.save(output)
