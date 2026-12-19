#!/usr/bin/env node
// Builds one self-contained HTML page from MDX with the artifact components.
//   node build.mjs build page.mdx [-o index.html] [--crumb "Plans=/plans/"]...
//   node build.mjs check page.mdx
// Local images go into the page as data URLs, so the page is one file.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, extname, resolve } from 'node:path'
import { parseArgs } from 'node:util'
import { check } from './src/check.mjs'
import { highlighter } from './src/code.mjs'
import { compile } from './src/compile.mjs'
import { page } from './src/page.mjs'

const MIME = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.svg': 'image/svg+xml', '.webp': 'image/webp' }

main().catch((error) => {
  console.error(`error: ${error.message}`)
  process.exit(1)
})

async function main() {
  const { positionals, values } = parseArgs({
    allowPositionals: true,
    options: { out: { type: 'string', short: 'o' }, crumb: { type: 'string', multiple: true } },
  })
  const [action, file] = positionals
  if (!['build', 'check'].includes(action) || !file) throw new Error('usage: build.mjs build|check <page.mdx> [-o out.html] [--crumb label=url]')
  if (!/\.mdx?$/i.test(file)) throw new Error(`${file}: the source must be an .mdx or .md file`)

  const source = readFileSync(file, 'utf8')
  const result = await compile(source)
  const { errors, warnings } = check(source, result)
  // "page.mdx:14: text" when the finding has a line, so an editor or an agent can jump to it.
  const where = (finding) => (/^\d+: /.test(finding) ? `${file}:${finding}` : `${file}: ${finding}`)
  for (const warning of warnings) console.warn(`warning: ${where(warning)}`)
  for (const error of errors) console.error(`error: ${where(error)}`)
  if (action === 'check') {
    if (!errors.length && !warnings.length) console.log(`${file}: no findings`)
    process.exit(errors.length ? 1 : 0)
  }
  if (errors.length) process.exit(1)

  const crumbs = (values.crumb || []).map((crumb) => ({ label: crumb.split('=')[0], href: crumb.slice(crumb.indexOf('=') + 1) }))
  let html = page({ ...result, crumbs, code: await highlighter(result.used.languages) })
  html = inlineImages(html, dirname(resolve(file)))
  const out = values.out || file.replace(/\.mdx?$/i, '.html')
  if (resolve(out) === resolve(file)) throw new Error(`${out}: the output would overwrite the source`)
  mkdirSync(dirname(resolve(out)), { recursive: true })
  writeFileSync(out, html)
  console.log(`Wrote ${out}`)
}

// Puts local images into the page as data URLs. A missing or unknown image stops the build.
function inlineImages(html, folder) {
  return html.replace(/(<img\b[^>]*\bsrc=")([^"]+)"/g, (whole, start, src) => {
    if (/^(https?:|data:)/.test(src)) return whole
    const path = resolve(folder, src)
    const mime = MIME[extname(src).toLowerCase()]
    if (!mime) throw new Error(`${src}: not a known image type`)
    if (!existsSync(path)) throw new Error(`${src}: image not found at ${path}`)
    return `${start}data:${mime};base64,${readFileSync(path).toString('base64')}"`
  })
}
