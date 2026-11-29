// Hand-drawn SVG and PNG for a box diagram, from the same cells as the ASCII.
// boxes.mjs calls paint(). A drawing script can add its own shapes with save(name, { draw(kit, at) {...} }).
import { C, diagram } from './kit.mjs'

export const CELL_WIDTH = 10
export const CELL_HEIGHT = 22
const MARGIN = 24
const DASH = '6 6'

export async function paint(boxDiagram, name, draw) {
  const width = boxDiagram.grid.width * CELL_WIDTH + 2 * MARGIN
  const height = boxDiagram.grid.height * CELL_HEIGHT + 2 * MARGIN
  const kit = await diagram(width, height)
  paintNode(boxDiagram.root, kit, '#ffffff')
  paintLinks(boxDiagram.links, kit)
  paintLegend(boxDiagram.legend, boxDiagram.legendTop, kit)
  if (draw) draw(kit, at, C)
  kit.save(name)
}

/** The pixel box of a node, with helpers for its rows and columns, for custom shapes. */
export function at(target) {
  const left = pixelX(target.x) - CELL_WIDTH / 2
  const top = pixelY(target.y) - CELL_HEIGHT / 2
  return {
    x: left,
    y: top,
    w: target.w * CELL_WIDTH,
    h: target.h * CELL_HEIGHT,
    // The center of inner row or column `index`, from 0. An item has one row, its own. A group's row 0 is its first item.
    row: (index) => pixelY(target.y + ({ item: 0, group: 2 }[target.kind] ?? 1) + index),
    column: (index) => pixelX(target.x + (target.kind === 'item' ? 0 : 1) + index),
  }
}

function paintNode(target, kit, background) {
  const style = target.style || {}
  if (target.kind === 'box') {
    paintRectangle(kit, target, style, C.ink)
    if (style.text === false) return
    kit.text(textX(target.x + 2), pixelY(target.y + 1), target.name, { size: 16, anchor: 'start', color: style.color || C.ink })
    if (target.fact) kit.text(textX(target.x + 2), pixelY(target.y + 2), target.fact, { size: 13, anchor: 'start', color: style.factColor || C.gray })
    return
  }
  if (target.kind === 'group') {
    paintRectangle(kit, target, { dash: true, ...style }, C.green)
    paintTitle(kit, target, background, style.color, style.fill)
    paintItems(kit, target)
    return
  }
  if (target.kind === 'site') {
    paintRectangle(kit, target, style, C.ink)
    paintTitle(kit, target, background, style.color, style.fill)
  }
  target.stacks.flat().forEach((child) => paintNode(child, kit, style.fill || background))
}

function paintItems(kit, target) {
  const factColumn = Math.max(0, ...target.items.map((entry) => entry.name.length)) + 2
  for (const entry of target.items) {
    const style = entry.style || {}
    if (style.text === false) continue
    kit.text(textX(entry.x), pixelY(entry.y), entry.name, { size: 15, anchor: 'start', color: style.color || C.ink })
    if (entry.fact) kit.text(textX(entry.x + factColumn), pixelY(entry.y), entry.fact, { size: 13, anchor: 'start', color: style.factColor || C.gray })
  }
}

function paintLinks(links, kit) {
  const heads = new Set()
  for (const each of links) {
    const style = { stroke: each.stroke || C.ink, strokeWidth: each.width || 1.8, ...(each.dash ? { dash: DASH } : {}) }
    const points = each.points.map(([row, column]) => [pixelX(column), pixelY(row)])
    const [axis, size, angle] = each.down ? [1, CELL_HEIGHT, Math.PI / 2] : [0, CELL_WIDTH, 0]
    points[0][axis] -= size / 2
    points[points.length - 1][axis] += size / 2
    if (each.curve && points.length === 4) {
      kit.path(curve(points, each), style)
    } else {
      kit.line(points, style)
    }
    addHead(kit, heads, points[points.length - 1], angle, style.stroke)
    if (each.both) addHead(kit, heads, points[0], angle + Math.PI, style.stroke)
    for (const [text, place] of [[each.label, each.labelAt], [each.below, each.belowAt]]) {
      if (!text) continue
      const background = fillAround(each.container)
      kit.fillRect(textX(place.column) - 3, pixelY(place.row) - CELL_HEIGHT / 2 + 2, text.length * CELL_WIDTH + 6, CELL_HEIGHT - 4, background, { stroke: 'none', roughness: 0 })
      kit.text(textX(place.column), pixelY(place.row), text, { size: 14, anchor: 'start', color: style.stroke })
    }
  }
}

// An S-curve across the link's gap, with straight lines from the source and to the target, so the curve does not cross other boxes.
// All curves in a gap share the same control points in x, so they fan out and do not cross.
function curve(points, each) {
  const [[x1, y1], , , [x2, y2]] = points
  const left = Math.max(x1, pixelX(each.gapStart) - CELL_WIDTH / 2)
  const right = Math.min(x2, pixelX(each.gapEnd) + CELL_WIDTH / 2)
  const middle = (left + right) / 2
  return `M ${x1} ${y1} L ${left} ${y1} C ${middle} ${y1}, ${middle} ${y2}, ${right} ${y2} L ${x2} ${y2}`
}

function paintLegend(legend, top, kit) {
  legend.forEach(([text, style = {}], index) => {
    const y = pixelY(top + index)
    kit.line([[pixelX(0) - CELL_WIDTH / 2, y], [pixelX(2) + CELL_WIDTH / 2, y]], { stroke: style.stroke || C.ink, ...(style.dash ? { dash: DASH } : {}) })
    kit.text(textX(5), y, text, { size: 13, anchor: 'start', color: C.gray })
  })
}

function addHead(kit, heads, [x, y], angle, color) {
  const key = `${x},${y},${angle}`
  if (!heads.has(key)) kit.head(x, y, angle, color)
  heads.add(key)
}

function paintRectangle(kit, target, style, defaultStroke) {
  const options = { stroke: style.stroke || defaultStroke, ...(style.dash ? { dash: DASH } : {}) }
  if (style.fill) options.fill = style.fill
  if (style.fill) options.fillStyle = 'solid'
  kit.rect(pixelX(target.x), pixelY(target.y), (target.w - 1) * CELL_WIDTH, (target.h - 1) * CELL_HEIGHT, options)
}

// The title sits on the top border: its top half is on the outside color, its bottom half on the fill.
function paintTitle(kit, target, outside, color, inside = outside) {
  const left = pixelX(target.x + 2)
  const width = textWidth(target.title, 17) + 2 * CELL_WIDTH
  const top = pixelY(target.y) - CELL_HEIGHT / 2
  const flat = { stroke: 'none', roughness: 0 }
  kit.fillRect(left, top, width, CELL_HEIGHT / 2, outside, flat)
  kit.fillRect(left, top + CELL_HEIGHT / 2, width, CELL_HEIGHT / 2, inside, flat)
  kit.text(left + CELL_WIDTH, pixelY(target.y), target.title, { size: 17, anchor: 'start', color: color || C.ink })
}

function fillAround(container) {
  for (let current = container; current; current = current.parent) if (current.style?.fill) return current.style.fill
  return '#ffffff'
}

// An estimate of the Patrick Hand text width, wide enough for wide letters such as W and M.
function textWidth(text, size) {
  const em = (char) => (/[WMmw@%]/.test(char) ? 0.8 : /[il.,:;'|!·\s]/.test(char) ? 0.3 : /[A-Z0-9]/.test(char) ? 0.58 : 0.5)
  return [...text].reduce((sum, char) => sum + em(char) * size, 0)
}

const pixelX = (column) => MARGIN + column * CELL_WIDTH + CELL_WIDTH / 2
const pixelY = (row) => MARGIN + row * CELL_HEIGHT + CELL_HEIGHT / 2
const textX = (column) => pixelX(column) - CELL_WIDTH / 2
