// Box diagrams from one spec: an aligned ASCII drawing for chat, and the same layout as a hand-drawn SVG and PNG.
// Usage in a drawing script:
//   import { boxes, site, box, group, link } from '<skill dir>/scripts/boxes.mjs'
//   const vm = box('VM flows', 'eBPF hash%N'), bond = box('bond0', 'l3+4')
//   const drawing = boxes([site('Host A', [vm, bond])], [link(vm, bond)])
//   drawing.print()                              // ASCII only
//   await drawing.save('.tmp/diagrams/x/diagram') // diagram.txt, .svg and .png
// Styles change only the PNG and SVG. The ASCII keeps the same layout.
import { writeFileSync, mkdirSync } from 'node:fs'
import { dirname } from 'node:path'
import { paint } from './paint.mjs'

export { C, L } from './kit.mjs'

const MAX_WIDTH = 90

let nextId = 1
const node = (kind, props) => ({ id: nextId++, kind, ...props })

/** A part: a name and at most one short fact line. Style: stroke, fill, color, factColor, dash, width, rows, text. */
export const box = (name, fact = '', style = {}) => node('box', { name, fact, style })
/** A dashed box of repeated parts, one line each. A string item is text that links cannot use, such as '...'. Style: stroke, fill, color, dash. */
export const group = (title, items, style = {}) => node('group', { title, items: items.map((entry) => (typeof entry === 'string' ? item(entry) : entry)), style })
/** One line in a group, such as item('wg1', 'own CPU'). Style: color, factColor, text. */
export const item = (name, fact = '', style = {}) => node('item', { name, fact, style })
/** An outer box for a machine or site. `[a, b]` puts a and b side by side. `[[a, b]]` stacks them. Style: stroke, fill, color, dash. */
export const site = (title, columns, style = {}) => node('site', { title, columns, style })
/** An arrow from left to right, or down to a node below it in the same column. Options: label, below, stroke, width, dash, curve, both. */
export const link = (from, to, options = {}) => ({ from, to, ...options })

/** Options: legend, a list of [text, { stroke, dash }]. */
export function boxes(columns, links = [], options = {}) {
  return new BoxDiagram(columns, links, options.legend || [])
}

class BoxDiagram {
  constructor(columns, links, legend) {
    this.root = node('root', { columns })
    this.links = links
    this.legend = legend
    connect(this.root)
    this.links.forEach(findPath)
    const across = this.links.filter((each) => !each.down)
    across.forEach((each) => plan(each, across))
    across.forEach((each) => reserveGap(each, across))
    measure(this.root)
    place(this.root, 0, 0)
    this.legendTop = this.root.h + 1
    const legendWidth = Math.max(0, ...legend.map(([text]) => text.length + 5))
    this.grid = new Grid(Math.max(this.root.w, legendWidth), this.root.h + (legend.length ? legend.length + 1 : 0))
    drawNode(this.root, this.grid)
    // Route from the top down, so parallel links take their bend columns in the same order each time.
    ;[...across].sort((a, b) => a.from.y - b.from.y).forEach((each) => route(each, this.grid))
    this.links.filter((each) => each.down).forEach((each) => routeDown(each, this.grid))
    across.forEach((each) => drawLabels(each, this.grid))
    this.links.filter((each) => each.down).forEach((each) => drawDownLabel(each, this.grid))
    this.links.forEach((each) => checkCurve(each, this.links))
    legend.forEach(([text, style = {}], index) => this.grid.write(this.legendTop + index, 0, `${style.dash ? '╌╌╌' : '───'}  ${text}`))
    if (this.grid.width >= MAX_WIDTH) console.error(`Warning: the diagram is ${this.grid.width} columns wide. Keep it under ${MAX_WIDTH}.`)
  }

  ascii() {
    return this.grid.text()
  }

  print() {
    console.log(this.ascii())
  }

  /** Writes .txt, .svg and .png. options.draw(kit, at) adds custom shapes: at(node) gives its pixel box. */
  async save(name, options = {}) {
    mkdirSync(dirname(name) || '.', { recursive: true })
    writeFileSync(`${name}.txt`, this.ascii() + '\n')
    this.print()
    await paint(this, name, options.draw)
    console.log(`Wrote ${name}.txt`)
  }
}

// Structure: parents, columns and the gap each link runs through.

function connect(container) {
  const columns = container.kind === 'group' ? [container.items] : container.columns.map((column) => (Array.isArray(column) ? column : [column]))
  container.stacks = columns
  container.gapNeeds = []
  columns.forEach((stack, column) => stack.forEach((child, index) => {
    child.parent = container
    child.column = column
    child.stackIndex = index
    if (child.kind === 'site' || child.kind === 'group') connect(child)
  }))
}

// The container both ends share, and the child of it that holds each end. A link down joins two nodes in one stack.
function findPath(each) {
  const sourcePath = ancestors(each.from)
  const targetPath = ancestors(each.to)
  const common = sourcePath.find((container) => targetPath.includes(container) && container !== each.from && container !== each.to)
  each.container = common
  each.sourceChild = sourcePath[sourcePath.indexOf(common) - 1]
  each.targetChild = targetPath[targetPath.indexOf(common) - 1]
  const { sourceChild, targetChild } = each
  each.down = Boolean(sourceChild && targetChild && sourceChild.column === targetChild.column && sourceChild.stackIndex < targetChild.stackIndex)
  if (each.down) checkDown(each)
}

function plan(each, links) {
  const { sourceChild, targetChild } = each
  if (!sourceChild || !targetChild || sourceChild.column >= targetChild.column) {
    throw new Error(`link ${label(each.from)} -> ${label(each.to)}: put the target in a column to the right of the source, or under it in the same column`)
  }
  each.fanIn = each.to.kind === 'box' && links.filter((other) => other.to === each.to).length > 1
  each.fanOut = links.filter((other) => other.from === each.from).length > 1
  each.gap = each.fanIn ? targetChild.column - 1 : sourceChild.column
}

// Widen the gap so it fits the labels, and one bend column for each parallel link.
function reserveGap(each, links) {
  const text = Math.max((each.label || '').length, (each.below || '').length)
  const need = Math.max(text ? text + 4 + (each.both ? 2 : 0) : 4, each.curve ? 10 : 0)
  each.bundle = links.filter((other) => other.container === each.container && other.gap === each.gap && !other.fanIn && !other.fanOut).length
  const needs = each.container.gapNeeds
  needs[each.gap] = Math.max(needs[each.gap] || 0, need, each.bundle + 3)
}

function ancestors(start) {
  const path = []
  for (let current = start; current; current = current.parent) path.push(current)
  return path
}

// Size and position, in character cells.

function measure(target) {
  if (target.kind === 'box') {
    target.w = Math.max(target.name.length + 4, target.fact.length + 4, target.style.width || 0)
    target.h = 2 + Math.max(target.fact ? 2 : 1, target.style.rows || 0)
    return
  }
  if (target.kind === 'group') {
    const nameWidth = Math.max(0, ...target.items.map((entry) => entry.name.length))
    target.items.forEach((entry) => { entry.text = entry.fact ? entry.name.padEnd(nameWidth + 2) + entry.fact : entry.name })
    target.w = Math.max(target.title.length + 6, target.style.width || 0, ...target.items.map((entry) => entry.text.length + 4))
    target.h = Math.max(target.items.length, 1) + 3
    return
  }
  target.stacks.flat().forEach(measure)
  const padding = target.kind === 'site' ? 2 : 0
  const minimumGap = target.kind === 'site' ? 3 : 6
  target.columnWidths = target.stacks.map((stack) => Math.max(0, ...stack.map((child) => child.w)))
  target.stacks.forEach((stack, column) => stack.forEach((child) => { if (child.kind === 'box' || child.kind === 'site') child.w = target.columnWidths[column] }))
  target.columnHeights = target.stacks.map((stack) => (stack.length ? stack.reduce((sum, child) => sum + child.h, 0) + stack.length - 1 : 0))
  target.gaps = target.stacks.slice(1).map((_, index) => Math.max(minimumGap, target.gapNeeds[index] || 0))
  const contentWidth = target.columnWidths.reduce((sum, width) => sum + width, 0) + target.gaps.reduce((sum, width) => sum + width, 0)
  target.contentHeight = Math.max(0, ...target.columnHeights)
  target.w = Math.max(contentWidth + 2 * padding, target.kind === 'site' ? target.title.length + 6 : 0)
  target.h = target.contentHeight + 2 * padding
}

function place(target, x, y) {
  Object.assign(target, { x, y })
  if (target.kind === 'box') return
  if (target.kind === 'group') {
    target.items.forEach((entry, index) => Object.assign(entry, { x: x + 2, y: y + 2 + index, w: target.w - 4, h: 1 }))
    return
  }
  const padding = target.kind === 'site' ? 2 : 0
  let left = x + padding
  target.columnLefts = []
  target.stacks.forEach((stack, column) => {
    target.columnLefts.push(left)
    let top = y + padding + Math.floor((target.contentHeight - target.columnHeights[column]) / 2)
    stack.forEach((child) => {
      place(child, left, top)
      top += child.h + 1
    })
    left += target.columnWidths[column] + (target.gaps[column] || 0)
  })
}

// Character grid. Lines are stored as direction bits, so crossings and joins get the right glyph.

const UP = 1, RIGHT = 2, DOWN = 4, LEFT = 8
const GLYPHS = { 2: '─', 8: '─', 10: '─', 1: '│', 4: '│', 5: '│', 6: '┌', 12: '┐', 3: '└', 9: '┘', 7: '├', 13: '┤', 14: '┬', 11: '┴', 15: '┼' }

class Grid {
  constructor(width, height) {
    this.width = width
    this.height = height
    this.cells = Array.from({ length: height }, () => Array.from({ length: width }, () => ({ bits: 0, char: '', dashed: false, solid: false, owners: [], blocked: null })))
  }

  cell(row, column) {
    return this.cells[row]?.[column]
  }

  segment(row1, column1, row2, column2, options = {}) {
    for (const [row, column, bits] of segmentCells(row1, column1, row2, column2)) {
      const cell = this.cell(row, column)
      cell.bits |= bits
      if (options.dashed) cell.dashed = true
      else cell.solid = true
      if (options.owner) cell.owners.push(options.owner)
    }
  }

  write(row, column, text) {
    ;[...text].forEach((char, offset) => { this.cell(row, column + offset).char = char })
  }

  block(target) {
    for (let row = target.y; row < target.y + target.h; row++) {
      for (let column = target.x; column < target.x + target.w; column++) this.cell(row, column).blocked = target
    }
  }

  text() {
    return this.cells.map((row) => row.map(glyph).join('').trimEnd()).join('\n')
  }
}

function glyph(cell) {
  if (cell.char) return cell.char
  if (!cell.bits) return ' '
  const dashed = cell.dashed && !cell.solid
  if (dashed && (cell.bits & (UP | DOWN)) === 0) return '╌'
  if (dashed && (cell.bits & (LEFT | RIGHT)) === 0) return '╎'
  return GLYPHS[cell.bits]
}

function segmentCells(row1, column1, row2, column2) {
  const cells = []
  if (row1 === row2) {
    const [start, end] = [Math.min(column1, column2), Math.max(column1, column2)]
    for (let column = start; column <= end; column++) cells.push([row1, column, (column > start ? LEFT : 0) | (column < end ? RIGHT : 0)])
  } else {
    const [start, end] = [Math.min(row1, row2), Math.max(row1, row2)]
    for (let row = start; row <= end; row++) cells.push([row, column1, (row > start ? UP : 0) | (row < end ? DOWN : 0)])
  }
  return cells
}

function rectangle(grid, target, dashed) {
  const right = target.x + target.w - 1
  const bottom = target.y + target.h - 1
  grid.segment(target.y, target.x, target.y, right, { dashed })
  grid.segment(bottom, target.x, bottom, right, { dashed })
  grid.segment(target.y, target.x, bottom, target.x, { dashed })
  grid.segment(target.y, right, bottom, right, { dashed })
}

function drawNode(target, grid) {
  if (target.kind === 'box') {
    rectangle(grid, target, Boolean(target.style.dash))
    grid.write(target.y + 1, target.x + 2, target.name)
    if (target.fact) grid.write(target.y + 2, target.x + 2, target.fact)
    grid.block(target)
    return
  }
  if (target.kind === 'group') {
    rectangle(grid, target, target.style.dash !== false)
    grid.write(target.y, target.x + 2, ` ${target.title} `)
    target.items.forEach((entry) => grid.write(entry.y, entry.x, entry.text))
    grid.block(target)
    return
  }
  if (target.kind === 'site') {
    rectangle(grid, target, Boolean(target.style.dash))
    grid.write(target.y, target.x + 2, ` ${target.title} `)
  }
  target.stacks.flat().forEach((child) => drawNode(child, grid))
}

// Links: right out of the source, one bend in the planned gap, right into the target.

function route(each, grid) {
  const source = endpoint(each.from)
  const target = endpoint(each.to)
  const [sourceRow, targetRow] = rows(each, source, target)
  const start = source.x + source.w
  const end = target.x - 1
  const container = each.container
  const gapStart = container.columnLefts[each.gap] + container.columnWidths[each.gap]
  const gapEnd = container.columnLefts[each.gap + 1] - 1
  const owner = { from: each.from, to: each.to }
  for (const bend of bendColumns(each, gapStart, gapEnd, sourceRow === targetRow ? 0 : Math.sign(targetRow - sourceRow))) {
    const points = sourceRow === targetRow ? [[sourceRow, start], [targetRow, end]] : [[sourceRow, start], [sourceRow, bend], [targetRow, bend], [targetRow, end]]
    const problem = pathProblem(grid, points, owner)
    if (problem) {
      Object.assign(each, { problem, failedPoints: points })
      continue
    }
    for (let index = 1; index < points.length; index++) grid.segment(...points[index - 1], ...points[index], { owner, dashed: each.dash })
    grid.cell(targetRow, end).char = '►'
    if (each.both) grid.cell(sourceRow, start).char = '◄'
    Object.assign(each, { points, bend, gapStart, gapEnd, targetRow })
    return
  }
  throw new Error(`link ${label(each.from)} -> ${label(each.to)}: ${each.problem}${blockAdvice(each, firstBlocker(grid, each.failedPoints))}`)
}

// A flat list in a site puts its parts side by side, so a part beside a linked part can block the link on its way in or out.
function blockAdvice(each, blocker) {
  if (!blocker) return ''
  const site = blocker.parent
  const besideEnd = site && site.kind === 'site' && site !== each.container && [each.from, each.to].some((end) => ancestors(end).includes(site))
  if (besideEnd) return `. Stack the parts of "${site.title}" in one column: site(title, [[a, b, c]])`
  return '. Put the linked boxes next to each other'
}

function firstBlocker(grid, points) {
  for (let index = 1; index < points.length; index++) {
    for (const [row, column] of segmentCells(...points[index - 1], ...points[index])) {
      const cell = grid.cell(row, column)
      if (cell?.blocked) return cell.blocked
    }
  }
  return null
}

function endpoint(target) {
  return target.kind === 'item' ? { ...target.parent, rows: [target.y] } : { ...target, rows: interiorRows(target) }
}

function interiorRows(target) {
  return Array.from({ length: target.h - 2 }, (_, index) => target.y + 1 + index)
}

function rows(each, source, target) {
  const middle = (list) => list[Math.floor((list.length - 1) / 2)]
  if (each.fanIn) return [source.rows.includes(middle(target.rows)) ? middle(target.rows) : middle(source.rows), middle(target.rows)]
  if (each.fanOut) return [middle(source.rows), target.rows.includes(middle(source.rows)) ? middle(source.rows) : middle(target.rows)]
  const shared = source.rows.filter((row) => target.rows.includes(row))
  if (!shared.length) return [middle(source.rows), middle(target.rows)]
  const row = shared.includes(middle(source.rows)) ? middle(source.rows) : shared.includes(middle(target.rows)) ? middle(target.rows) : middle(shared)
  return [row, row]
}

// Bend columns to try, best first. Parallel links that go down bend from right to left, and links that go up from left to right, so they do not cross.
function bendColumns(each, gapStart, gapEnd, direction) {
  if (!direction) return [null]
  const all = Array.from({ length: gapEnd - gapStart - 1 }, (_, index) => gapStart + 1 + index)
  // A head at the start needs a straight run before the bend.
  if (each.both) all.push(...all.splice(0, 2))
  if (each.fanIn || each.fanOut || each.label || each.below) return all
  const middle = gapStart + Math.floor((gapEnd - gapStart) / 2)
  if (each.bundle < 2) return all.sort((a, b) => Math.abs(a - middle) - Math.abs(b - middle))
  const first = middle + direction * Math.floor((each.bundle - 1) / 2)
  const rank = (column) => (direction * (first - column) >= 0 ? direction * (first - column) : all.length + Math.abs(column - first))
  return all.sort((a, b) => rank(a) - rank(b))
}

function pathProblem(grid, points, owner) {
  for (let index = 1; index < points.length; index++) {
    for (const [row, column] of segmentCells(...points[index - 1], ...points[index])) {
      const cell = grid.cell(row, column)
      if (!cell) return 'the line leaves the diagram'
      if (cell.blocked) return `the line crosses "${label(cell.blocked)}"`
      const sharedHead = cell.char === '►' && cell.owners.every((other) => other.to === owner.to)
      const sharedTail = cell.char === '◄' && cell.owners.every((other) => other.from === owner.from)
      if (cell.char && !sharedHead && !sharedTail) return 'the line crosses a label'
      const stranger = cell.owners.find((other) => other.from !== owner.from && other.to !== owner.to)
      if (stranger) return `the line crosses the link ${label(stranger.from)} -> ${label(stranger.to)}. Change the order of the boxes`
    }
  }
  return ''
}

function drawLabels(each, grid) {
  const straight = each.points.length === 2
  const left = straight ? each.gapStart + 1 : each.bend + 2
  const right = each.gapEnd - 1
  const place = (text, direction) => {
    const column = left + Math.max(0, Math.floor((right - left + 1 - text.length) / 2))
    for (let distance = 1; distance <= 3; distance++) {
      const row = each.targetRow + direction * distance
      if (row < 0 || row >= grid.height) continue
      const cells = [...text].map((_, offset) => grid.cell(row, column + offset))
      if (cells.every((cell) => cell && !cell.bits && !cell.char && !cell.blocked)) {
        grid.write(row, column, text)
        return { row, column }
      }
    }
    throw new Error(`link ${label(each.from)} -> ${label(each.to)}: no room for the label "${text}"`)
  }
  // A curve comes in from the source side, so a lone label goes on the other side.
  const awayFromCurve = each.curve && !each.below && each.points[0][0] < each.targetRow ? 1 : -1
  if (each.label) each.labelAt = place(each.label, awayFromCurve)
  if (each.below) each.belowAt = place(each.below, 1)
}

// Links down: straight down from the bottom of the source to the top of the target, in a column both nodes cover.

function checkDown(each) {
  if (each.from.kind === 'item' || each.to.kind === 'item') throw new Error(`link ${label(each.from)} -> ${label(each.to)}: a link down cannot start or end at an item`)
  if (each.curve || each.below) throw new Error(`link ${label(each.from)} -> ${label(each.to)}: a link down takes no curve or below`)
}

function routeDown(each, grid) {
  const left = Math.max(each.from.x, each.to.x) + 1
  const right = Math.min(each.from.x + each.from.w, each.to.x + each.to.w) - 2
  if (left > right) throw new Error(`link ${label(each.from)} -> ${label(each.to)}: put the target under the source, so a straight line joins them`)
  const column = left + Math.floor((right - left) / 2)
  const points = [[each.from.y + each.from.h, column], [each.to.y - 1, column]]
  const owner = { from: each.from, to: each.to }
  const problem = pathProblem(grid, points, owner)
  if (problem) throw new Error(`link ${label(each.from)} -> ${label(each.to)}: ${problem}`)
  grid.segment(...points[0], ...points[1], { owner, dashed: each.dash })
  grid.cell(...points[1]).char = '▼'
  if (each.both) grid.cell(...points[0]).char = '▲'
  each.points = points
}

// The label goes on the free side of the line, as near to the middle as it can.
function drawDownLabel(each, grid) {
  if (!each.label) return
  const [[top, column], [bottom]] = each.points
  const middle = Math.floor((top + bottom) / 2)
  const rowsToTry = Array.from({ length: bottom - top + 1 }, (_, index) => top + index).sort((a, b) => Math.abs(a - middle) - Math.abs(b - middle))
  for (const row of rowsToTry) {
    for (const start of [column + 2, column - 1 - each.label.length]) {
      const cells = [...each.label].map((_, offset) => grid.cell(row, start + offset))
      if (cells.every((cell) => cell && !cell.bits && !cell.char && !cell.blocked)) {
        grid.write(row, start, each.label)
        each.labelAt = { row, column: start }
        return
      }
    }
  }
  throw new Error(`link ${label(each.from)} -> ${label(each.to)}: no room for the label "${each.label}"`)
}

// A curve leaves the bend column of its route, so it can cross a bent link in the same gap.
function checkCurve(each, links) {
  if (!each.curve) return
  const bent = links.find((other) => !other.curve && other.container === each.container && other.gap === each.gap && other.points.length === 4)
  if (bent) throw new Error(`link ${label(each.from)} -> ${label(each.to)}: a curve shares its gap with the bent link ${label(bent.from)} -> ${label(bent.to)}. Give both links curve: true, or neither`)
}

const label = (target) => target.name || target.title || target.kind

