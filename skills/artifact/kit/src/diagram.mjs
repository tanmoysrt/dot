// Mermaid to SVG with Pele. A wide diagram also gets a narrow render for a phone.
import { render } from 'pele'

const WIDE = 640
const NARROW = 334
let count = 0

// source is the Mermaid text, or a function of the width for a diagram that takes its size from
// its text, such as a quadrant chart. reshape changes the SVG of each render.
export function renderDiagram(source, label, reshape = (svg) => svg) {
  count += 1
  const text = (width) => (typeof source === 'function' ? source(width) : source).trim()
  const wide = reshaped(fit(text(WIDE), `d${count}w-`, WIDE), reshape)
  let html = frame(wide, WIDE, '')
  if (wide.width > NARROW + 40) {
    const narrow = reshaped(fit(text(NARROW), `d${count}n-`, NARROW), reshape)
    const mobile = narrow.width < wide.width * 0.9 ? narrow : { ...wide, svg: wide.svg.replaceAll(`d${count}w-`, `d${count}n-`) }
    html = frame(wide, WIDE, 'wide-only') + frame(mobile, NARROW, 'narrow')
  }
  return { html, label }
}

function reshaped(result, reshape) {
  return { ...result, svg: reshape(result.svg) }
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
