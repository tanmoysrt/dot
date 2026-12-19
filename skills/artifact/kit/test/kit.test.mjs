// Each test names the defect it catches. Run: node --test test/
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import { check } from '../src/check.mjs'
import { compile } from '../src/compile.mjs'
import { page } from '../src/page.mjs'

const BUILD = new URL('../build.mjs', import.meta.url).pathname
const HEAD = '---\ntitle: Test page\nlead: A short lead that says what the page is about.\n---\n\n'

async function build(mdx) {
  const result = await compile(HEAD + mdx)
  return { ...result, html: page(result), findings: check(HEAD + mdx, result) }
}

test('a table of 4 or more columns scrolls with its first column in view, and number columns align right', async () => {
  const { body } = await build('| A | B | C | D |\n| --- | --- | --- | --- |\n| x | y | 12 s | 3,405 |\n')
  assert.match(body, /<div class="table wide"><table>/)
  assert.equal((body.match(/class="num"/g) || []).length, 4, 'header and cell of the two number columns')
})

test('a narrow table is wrapped but not wide', async () => {
  const { body } = await build('| A | B |\n| --- | --- |\n| x | 1 |\n')
  assert.match(body, /<div class="table"><table>/)
})

test('footnotes and sources are not sections in the contents, and sources come last', async () => {
  const { html } = await build('## One\n\nText.[^a]\n\n## Two\n\nText.\n\n## Three\n\nText.\n\n<Sources>\n- [Link](https://example.com)\n</Sources>\n\n[^a]: A note.\n')
  const toc = html.match(/<nav class="toc"[\s\S]*?<\/nav>/)[0]
  assert.doesNotMatch(toc, /Notes|Sources/)
  assert.ok(html.indexOf('class="footnotes"') < html.indexOf('<footer class="end">'))
})

test('a heading with < shows once escaped in the contents', async () => {
  const { html } = await build('## A &lt; B\n\nText.\n\n## Two\n\nText.\n\n## Three\n\nText.\n')
  assert.match(html, /<a href="#a--b">A &lt; B<\/a>/)
  assert.doesNotMatch(html, /&amp;lt;/)
})

test('highlight on a chart that is not one series of hbar stops the build', async () => {
  await assert.rejects(build('<Chart type="bar" labels={["a", "b"]} values={[1, 2]} highlight="a" />\n'), /highlight works only/)
})

test('one series of hbar with a negative value is drawn by Pele, not as HTML bars with a negative width', async () => {
  const { body } = await build('<Chart type="hbar" labels={["a", "b"]} values={[-5, 10]} />\n')
  assert.doesNotMatch(body, /bar-track/)
  assert.match(body, /<svg/)
})

test('a Markdown image alone in a paragraph becomes a figure that is not inside a <p>', async () => {
  const { body } = await build('![A test image.](https://example.com/a.png "A caption")\n')
  assert.match(body, /<figure class="zoom"><img src="https:\/\/example.com\/a.png" alt="A test image."\/?><figcaption>A caption<\/figcaption><\/figure>/)
  assert.doesNotMatch(body, /<p><figure/)
})

test('cards inside one Columns are not reported as blocks in a row, but a note after columns is', async () => {
  const columns = '<Columns>\n<Card title="A">\n- x\n</Card>\n<Card title="B">\n- y\n</Card>\n</Columns>\n\n'
  const clean = await build(columns + 'Text.\n')
  assert.deepEqual(clean.findings.warnings, [])
  const stacked = await build(columns + '<Note>Read this.</Note>\n')
  assert.match(stacked.findings.warnings.join('\n'), /right after another block/)
})

test('Sources and footnotes do not count toward the limit of 10 sections', async () => {
  const sections = Array.from({ length: 10 }, (_, i) => `## Part ${i + 1}\n\nText.`).join('\n\n')
  const { findings } = await build(`${sections}[^a]\n\n<Sources>\n- [Link](https://example.com)\n</Sources>\n\n[^a]: A note.\n`)
  assert.deepEqual(findings.warnings, [])
})

test('words inside Details do not count toward the page length, because the check tells the writer to move detail there', async () => {
  const long = Array.from({ length: 30 }, () => 'Text with ten words in it for the length check here.').join('\n\n')
  const { findings } = await build(`Short text.\n\n<Details summary="More">\n\n${long}\n\n</Details>\n`)
  assert.deepEqual(findings.warnings, [])
})

test('a Pele chart keeps the axis path that the chart tooltips read, so a Pele update cannot turn them off without notice', async () => {
  const axis = /^M([\d.]+),([\d.]+)V([\d.]+)M[\d.]+,[\d.]+H([\d.]+)/ // the same pattern as chartValues in client/page.js
  for (const type of ['bar', 'line', 'hbar']) {
    const { body } = await build(`<Chart type="${type}" labels={["a", "b"]} series={[{ name: "x", values: [1, -2] }, { name: "y", values: [3, 4] }]} />\n`)
    assert.match(body, /data-chart="\{&quot;labels&quot;:\[&quot;a&quot;,&quot;b&quot;\]/, `${type}: the chart data is on the figure`)
    const path = body.match(/class="pele-axis" d="([^"]+)"/)[1]
    assert.match(path, axis, `${type}: the axis path starts with the plot area`)
  }
})

test('a diagram with a fixed color or a class that is not a tone gets a warning, and a tone class does not', async () => {
  const colored = await build('```mermaid\nflowchart LR\n  a[Agent]:::hot --> b\n  style b fill:#f00\n```\n')
  const warnings = colored.findings.warnings.join('\n')
  assert.match(warnings, /fixed color in a diagram/)
  assert.match(warnings, /class "hot" is not a tone/)
  const toned = await build('```mermaid\nflowchart LR\n  a[Agent]:::ok --> b\n  class b bad\n```\n')
  assert.doesNotMatch(toned.findings.warnings.join('\n'), /diagram/)
  assert.match(toned.body, /class="pele-node pele-shape-rect ok"/, 'Pele keeps the tone class on the node')
})

test('a title over 50 characters or a lead over 120 characters is an error, and the limits pass', async () => {
  const fit = await compile(HEAD)
  assert.deepEqual(check(HEAD, fit).errors, [])
  const long = `---\ntitle: ${'t'.repeat(51)}\nlead: ${'l'.repeat(121)}\n---\n\n`
  const errors = check(long, await compile(long)).errors.join('\n')
  assert.match(errors, /title has 51 characters/)
  assert.match(errors, /lead has 121 characters/)
})

test('a page without a lead is an error', async () => {
  const result = await compile('---\ntitle: Test\n---\n\nText.\n')
  assert.match(check('', result).errors.join('\n'), /no lead/)
})

test('the build refuses to write its output over the source', () => {
  const folder = mkdtempSync(join(tmpdir(), 'kit-'))
  const source = join(folder, 'page.MDX')
  writeFileSync(source, HEAD + 'Text.\n')
  assert.throws(() => execFileSync('node', [BUILD, 'build', source, '-o', source], { stdio: 'pipe' }), /overwrite the source/)
})

test('the build stops when a local image is missing, so a page never ships a broken image', () => {
  const folder = mkdtempSync(join(tmpdir(), 'kit-'))
  const source = join(folder, 'page.mdx')
  writeFileSync(source, HEAD + '![Missing.](missing.png)\n')
  assert.throws(() => execFileSync('node', [BUILD, 'build', source], { stdio: 'pipe' }), /image not found/)
})
