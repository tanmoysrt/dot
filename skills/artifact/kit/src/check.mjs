// Rules that keep a page short and consistent. An error stops the build. A warning asks for a fix.
import { plain, unfolded } from './page.mjs'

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
}
const LIMITS = { titleCharacters: 50, leadCharacters: 120, paragraphWords: 70, pageWords: 2500, sections: 10 }

export function check(source, { body, frontmatter }) {
  const errors = []
  const warnings = []
  const words = (value) => plain(value).split(/\s+/).filter(Boolean).length

  if (!frontmatter.title) errors.push('no title in the frontmatter')
  if (!frontmatter.lead) errors.push('no lead in the frontmatter. Say what the page is and why it matters, in 1 or 2 sentences')
  else if (frontmatter.lead.length > LIMITS.leadCharacters) errors.push(`the lead has ${frontmatter.lead.length} characters. Keep it to ${LIMITS.leadCharacters}, about 2 lines`)
  if (frontmatter.title?.length > LIMITS.titleCharacters) errors.push(`the title has ${frontmatter.title.length} characters. Keep it to ${LIMITS.titleCharacters}`)
  if (/^#\s/m.test(source.replace(/```[\s\S]*?```/g, ''))) errors.push('a "# " heading in the text. The title comes from the frontmatter')
  for (const image of body.match(/<img\b[^>]*>/g) || []) if (!/\balt="[^"]+"/.test(image)) errors.push('an image has no alt text')

  for (const paragraph of body.match(/<p>[\s\S]*?<\/p>/g) || []) {
    const count = words(paragraph)
    if (count > LIMITS.paragraphWords) warnings.push(`a paragraph has ${count} words. Split it or use a list: "${plain(paragraph).slice(0, 60)}..."`)
  }
  // Folded detail is not read by default, so it does not count toward the page length.
  const total = words(unfolded(body))
  if (total > LIMITS.pageWords) warnings.push(`${total} words outside <Details>. Move detail into <Details> or a second page`)
  // The sources and the notes at the end are not sections of the page.
  const sections = (body.replace(/<footer class="end">[\s\S]*?<\/footer>|<section[^>]*data-footnotes[\s\S]*?<\/section>/g, '').match(/<h2[\s>]/g) || []).length
  if (sections > LIMITS.sections) warnings.push(`${sections} sections. Keep it to ${LIMITS.sections}`)
  if (/<style[\s>]|\sstyle=["{]/.test(source)) warnings.push('own CSS in the source. Use a component')
  for (const diagram of source.matchAll(/```mermaid[^\n]*\n([\s\S]*?)```/g)) warnings.push(...diagramWarnings(diagram[1]))
  if (/—/.test(plain(body))) warnings.push('an em dash. Use a period or a comma')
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
