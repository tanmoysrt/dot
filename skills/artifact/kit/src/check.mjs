// Rules that keep a page short and consistent. An error stops the build. A warning asks for a fix.
// A finding starts with its source line, such as "14: the lead has ...", when the rule can find it.
import { plain, STATUSES, unfolded } from './page.mjs'

// The end of a note, a figure or a columns group, then a note or columns at once.
const BLOCKS_IN_A_ROW = /(<\/aside>|<\/figure>|<\/section><\/div>)\s*<(aside class="note|div class="columns)/
const TONES = ['ok', 'warn', 'bad', 'info', 'muted']
// Pele types that do not fit a page: the reason, or the component to use instead.
const DIAGRAM_TYPES_TO_AVOID = {
  'treemap-beta': 'it draws heavy solid blocks. Use a Chart or a table',
  journey: 'it draws emoji faces. Use a table or a Chart',
  packet: 'it is cut off at the right edge. Use a table',
  'packet-beta': 'it is cut off at the right edge. Use a table',
  gitGraph: 'it prints random commit ids. Use a flowchart',
  timeline: 'use <Timeline>',
  quadrantChart: 'use <Quadrant>, which fits a phone',
}
const LIMITS = { titleCharacters: 50, leadCharacters: 120, paragraphWords: 70, pageWords: 2500, sections: 10 }

export function check(source, { body, frontmatter }) {
  const errors = []
  const warnings = []
  const words = (value) => plain(value).split(/\s+/).filter(Boolean).length
  const text = withoutCode(source)
  const at = (pattern) => lineOf(text, pattern)

  if (!frontmatter.title) errors.push('no title in the frontmatter')
  if (!frontmatter.lead) errors.push('no lead in the frontmatter. Say what the page is and why it matters, in 1 or 2 sentences')
  else if (frontmatter.lead.length > LIMITS.leadCharacters) errors.push(`${at(/^lead:/m)}the lead has ${frontmatter.lead.length} characters. Keep it to ${LIMITS.leadCharacters}, about 2 lines`)
  if (frontmatter.title?.length > LIMITS.titleCharacters) errors.push(`${at(/^title:/m)}the title has ${frontmatter.title.length} characters. Keep it to ${LIMITS.titleCharacters}`)
  if (frontmatter.status && !STATUSES[frontmatter.status]) errors.push(`${at(/^status:/m)}the status "${frontmatter.status}" is not known. Use ${Object.keys(STATUSES).join(', ')}`)
  if (/^#\s/m.test(text)) errors.push(`${at(/^#\s/m)}a "# " heading in the text. The title comes from the frontmatter`)
  for (const image of body.match(/<img\b[^>]*>/g) || []) if (!/\balt="[^"]+"/.test(image)) errors.push('an image has no alt text')

  for (const paragraph of body.match(/<p>[\s\S]*?<\/p>/g) || []) {
    const count = words(paragraph)
    if (count > LIMITS.paragraphWords) warnings.push(`${lineOfWords(text, plain(paragraph))}a paragraph has ${count} words. Split it or use a list: "${plain(paragraph).slice(0, 60)}..."`)
  }
  // Folded detail is not read by default, so it does not count toward the page length.
  const total = words(unfolded(body))
  if (total > LIMITS.pageWords) warnings.push(`${total} words outside <Details>. Move detail into <Details> or a second page`)
  // The sources and the notes at the end are not sections of the page.
  const sections = (body.replace(/<footer class="end">[\s\S]*?<\/footer>|<section[^>]*data-footnotes[\s\S]*?<\/section>/g, '').match(/<h2[\s>]/g) || []).length
  if (sections > LIMITS.sections) warnings.push(`${sections} sections. Keep it to ${LIMITS.sections}`)
  if (/<style[\s>]|\sstyle=["{]/.test(text)) warnings.push(`${at(/<style[\s>]|\sstyle=["{]/)}own CSS in the source. Use a component`)
  for (const diagram of source.matchAll(/^```mermaid[^\n]*\n([\s\S]*?)^```/gm)) {
    const line = `${source.slice(0, diagram.index).split('\n').length}: `
    warnings.push(...diagramWarnings(diagram[1]).map((warning) => line + warning))
  }
  if (/—/.test(plain(body))) warnings.push(`${at(/—/)}an em dash. Use a period or a comma`)
  if (BLOCKS_IN_A_ROW.test(body)) warnings.push('a note or columns right after another block. Put text between them')
  return { errors, warnings }
}

// A fixed color breaks dark mode and the one palette, so a diagram uses tone classes only.
function diagramWarnings(diagram) {
  const warnings = []
  const type = diagram.trim().split(/\s/)[0]
  if (DIAGRAM_TYPES_TO_AVOID[type]) warnings.push(`a ${type} diagram: ${DIAGRAM_TYPES_TO_AVOID[type]}`)
  if (/^\s*(style|classDef|linkStyle)\b/m.test(diagram)) warnings.push(`a fixed color in a diagram. Give the node a tone class instead: ${TONES.join(', ')}`)
  const classes = [...diagram.matchAll(/:::([\w-]+)/g), ...diagram.matchAll(/^\s*class\s+\S+\s+([\w-]+)\s*$/gm)].map((match) => match[1])
  for (const name of new Set(classes)) if (!TONES.includes(name)) warnings.push(`the diagram class "${name}" is not a tone. Use ${TONES.join(', ')}`)
  return warnings
}

// The source with each fenced code block blanked line by line, so a rule does not match an example
// and the line numbers stay true. A fence of 4 backticks can hold one of 3.
function withoutCode(source) {
  return source.replace(/^(`{3,})[^\n]*\n[\s\S]*?^\1[ \t]*$/gm, (block) => block.replace(/[^\n]/g, ''))
}

// "14: " for the first line that matches, or "" when no line matches.
function lineOf(text, pattern) {
  const index = typeof pattern === 'string' ? text.indexOf(pattern) : (text.match(pattern)?.index ?? -1)
  return index < 0 ? '' : `${text.slice(0, index).split('\n').length}: `
}

// Finds a paragraph by its first words. Markdown marks, such as ** or a link, can stop a long
// match, so it tries 6 words, then fewer, down to 3.
function lineOfWords(text, paragraph) {
  const first = paragraph.split(' ')
  for (let count = 6; count >= 3; count -= 1) {
    const needle = first.slice(0, count).join(' ')
    if (text.includes(needle)) return lineOf(text, needle)
  }
  return ''
}
