// Shapes the HTML tree before the components render it: code meta, heading ids and tables.
import GithubSlugger from 'github-slugger'
import { visit } from 'unist-util-visit'

const WIDE_COLUMNS = 4
const NUMBER = /^[~≈<>+−-]?\s*[\d.,]+\s*(%|[A-Za-z/]{1,8}(\/s)?)?$/

export function rehypeArtifact() {
  return (tree) => {
    const slugger = new GithubSlugger()
    visit(tree, 'element', (node, index, parent) => {
      if (node.tagName === 'code' && node.data?.meta) node.properties.dataMeta = node.data.meta
      if (/^h[23]$/.test(node.tagName) && !node.properties.id) node.properties.id = slugger.slug(text(node))
      // A Markdown image alone in a paragraph becomes a figure, so it must not stay inside a <p>.
      if (node.tagName === 'p' && parent && index !== undefined && elements(node).length === 1 && elements(node)[0].tagName === 'img' && !text(node).trim()) {
        parent.children[index] = elements(node)[0]
        return 'skip'
      }
      if (node.tagName === 'li') taskItem(node, parent)
      if (node.tagName === 'table' && parent && index !== undefined) {
        parent.children[index] = wrapTable(node)
        return 'skip'
      }
    })
  }
}

// A task list item: "- [ ]" to do, "- [v]" in progress, "- [x]" done. GFM knows only the first and
// the last, so "[v] " is read here from the start of the text. The mark is a read-only icon: the
// writer of the page updates it, not the reader.
const TASKS = { todo: 'To do', doing: 'In progress', done: 'Done' }

function taskItem(item, list) {
  const box = item.children.find((child) => child.tagName === 'input') || elements(item)[0]?.children?.find((child) => child.tagName === 'input')
  let state = box ? (box.properties.checked ? 'done' : 'todo') : null
  const first = firstText(item)
  if (!state && first && /^\[[vV]\]\s/.test(first.value)) {
    state = 'doing'
    first.value = first.value.replace(/^\[[vV]\]\s+/, '')
  }
  if (!state) return
  removeNode(item, box)
  addClass(item, 'task-list-item')
  addClass(item, state)
  if (list) addClass(list, 'contains-task-list')
  const mark = { type: 'element', tagName: 'span', properties: { className: ['task', state], role: 'img', ariaLabel: TASKS[state] }, children: [] }
  const holder = item.children.find((child) => child.tagName === 'p') || item
  while (holder.children[0]?.type === 'text' && !holder.children[0].value.trim()) holder.children.shift()
  if (holder.children[0]?.type === 'text') holder.children[0].value = holder.children[0].value.replace(/^\s+/, '')
  holder.children.unshift(mark)
}

function firstText(node) {
  for (const child of node.children || []) {
    if (child.type === 'text' && child.value.trim()) return child
    const found = child.type === 'element' && child.tagName !== 'input' ? firstText(child) : null
    if (found) return found
  }
  return null
}

function removeNode(node, target) {
  if (!target) return
  node.children = (node.children || []).filter((child) => child !== target)
  for (const child of node.children) if (child.type === 'element') removeNode(child, target)
}

// A table scrolls inside its own box. A table of 4 or more columns gets "wide": on a phone its
// first column stays in view. A column where each cell is a number is right-aligned.
function wrapTable(table) {
  const rows = elements(table).flatMap((part) => (part.tagName === 'tr' ? [part] : elements(part)))
  const cells = rows.map((row) => elements(row).filter((cell) => cell.tagName === 'td' || cell.tagName === 'th'))
  const columns = Math.max(0, ...cells.map((row) => row.length))
  const body = cells.filter((row) => row.every((cell) => cell.tagName === 'td'))
  for (let column = 0; column < columns; column++) {
    const values = body.map((row) => row[column]).filter(Boolean).map((cell) => text(cell).trim())
    if (values.length && values.every((value) => NUMBER.test(value))) {
      for (const row of cells) if (row[column]) addClass(row[column], 'num')
    }
  }
  const className = columns >= WIDE_COLUMNS ? ['table', 'wide'] : ['table']
  return { type: 'element', tagName: 'div', properties: { className }, children: [table] }
}

function elements(node) {
  return (node.children || []).filter((child) => child.type === 'element')
}

function addClass(node, name) {
  const current = node.properties.className || []
  node.properties.className = [...new Set([...(Array.isArray(current) ? current : [current]), name])]
  delete node.properties.align
}

function text(node) {
  if (node.type === 'text') return node.value
  return (node.children || []).map(text).join('')
}
