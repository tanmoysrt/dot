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

test('a chart whose values do not match its labels stops the build, so it cannot draw NaN bars', async () => {
  await assert.rejects(build('<Chart type="hbar" labels={["a", "b"]} values={[1]} />\n'), /has 1 values for 2 labels/)
  await assert.rejects(build('<Chart type="bar" labels={["a"]} values={["many"]} />\n'), /not a number/)
  const { body } = await build('<Chart type="bar" unit="s" labels={["a", "b"]} values={[1200, 3]} />\n')
  assert.match(body, /<details class="data"><summary>Data<\/summary>[\s\S]*Value \(s\)<\/th>[\s\S]*<td>a<\/td><td class="num">1,200<\/td>/, 'a Pele chart folds its exact values')
})

test('a finding gives its source line, and CSS inside a code example is not a finding', async () => {
  const long = `---\ntitle: Test page\nlead: ${'l'.repeat(121)}\n---\n\n`
  assert.match(check(long, await compile(long)).errors.join('\n'), /^3: the lead has 121 characters/m)
  const { findings } = await build('Text.\n\n```html\n<p style="color: red">x</p>\n```\n\nA long dash — here.\n')
  assert.deepEqual(findings.warnings, ['12: an em dash. Use a period or a comma'])
})

test('the status shows first in the meta line with its tone, an unknown status is an error, and the page has link preview tags', async () => {
  const head = '---\ntitle: Test page\nlead: A short lead.\nstatus: done\n---\n\n'
  const result = await compile(head)
  const html = page(result)
  assert.match(html, /<p class="meta"><span class="tag ok">Done<\/span> · /)
  assert.match(html, /<meta property="og:title" content="Test page">/)
  const wrong = head.replace('done', 'shipped')
  assert.match(check(wrong, await compile(wrong)).errors.join('\n'), /status "shipped" is not known/)
})

test('a change gets the ok tone when it goes the better way and the bad tone when it does not', async () => {
  const { body } = await build('<Compare>\n  <Change label="Build" before={290} after={130} unit="s" />\n  <Change label="Builds" before={3000} after={2700} better="higher" />\n</Compare>\n')
  assert.match(body, /290 s<\/span>[\s\S]*?<b>130 s<\/b>[\s\S]*?<span class="tag ok">−55%<\/span>/)
  assert.match(body, /<span class="tag bad">−10%<\/span>/)
})

test('a GitHub permalink alone on a line becomes its lines of code with a link back, and one inside a code block stays text', async () => {
  const link = 'https://github.com/frappe/press/blob/5e1f2c9/press/build.py#L2-L3'
  const asked = []
  const fetchText = async (raw) => { asked.push(raw); return 'one\n    def build():\n        return 1\nfour' }
  const { body } = await compile(`${HEAD}${link}\n\n\`\`\`text\n${link}\n\`\`\`\n`, { fetchText })
  assert.deepEqual(asked, ['https://raw.githubusercontent.com/frappe/press/5e1f2c9/press/build.py'])
  assert.match(body, /<div class="code-title"><a href="https:\/\/github.com\/frappe\/press\/blob\/5e1f2c9\/press\/build.py#L2-L3">press\/press\/build.py#L2-L3<\/a><\/div>/)
  assert.match(body, /<code class="language-py">def build\(\):\n    return 1<\/code>/, 'the lines are dedented')
  assert.match(body, /<code class="language-text">https:\/\/github.com/, 'a link inside a code block is not embedded')
  await assert.rejects(compile(`${HEAD}${link}\n`, { fetchText: async () => { throw new Error('GitHub returned 404') } }), /404/)
})

test('a task list shows to do, in progress and done as read-only marks', async () => {
  const { body } = await build('- [ ] Write the plan\n- [v] Build the kit\n- [x] Ship it\n')
  assert.match(body, /<ul class="contains-task-list">/)
  assert.match(body, /<li class="task-list-item todo"><span class="task todo" role="img" aria-label="To do"><\/span>Write the plan<\/li>/)
  assert.match(body, /<li class="task-list-item doing"><span class="task doing" role="img" aria-label="In progress"><\/span>Build the kit<\/li>/)
  assert.match(body, /<li class="task-list-item done"><span class="task done" role="img" aria-label="Done"><\/span>Ship it<\/li>/)
  assert.doesNotMatch(body, /<input/, 'no checkbox that a reader could think they can tick')
  const nested = await build('- [v] Build the kit\n  - [x] Write the CSS\n  - [ ] Write the tests\n')
  assert.match(nested.body, /aria-label="In progress"><\/span>Build the kit\n<ul class="contains-task-list">\n<li class="task-list-item done"><span class="task done"[^>]*><\/span>Write the CSS<\/li>/)
})

test('a stacked bar splits each bar into its series by share, and the data table adds the total', async () => {
  const { body } = await build('<Chart type="bar" stacked labels={["a", "b"]} series={[{ name: "x", values: [1, 2] }, { name: "y", values: [3, 2] }]} />\n')
  const wide = body.match(/<div class="wide-only">[\s\S]*?<\/svg>/)[0]
  const groups = [...wide.matchAll(/<g class="pele-series pele-bars pele-stack" fill="var\(--pele-series-(\d)\)">([\s\S]*?)<\/g>/g)]
  assert.deepEqual(groups.map((group) => group[1]), ['1', '2'], 'one group for each series, in its color')
  const heights = groups.map((group) => [...group[2].matchAll(/height="([\d.]+)"/g)].map((match) => Number(match[1])))
  assert.ok(Math.abs(heights[1][0] / heights[0][0] - 3) < 0.01, 'label a: y is 3 times x')
  assert.ok(Math.abs(heights[1][1] / heights[0][1] - 1) < 0.01, 'label b: y equals x')
  assert.match(body, /Total<\/th>[\s\S]*<td>a<\/td><td class="num">1<\/td><td class="num">3<\/td><td class="num">4<\/td>/)
  await assert.rejects(build('<Chart type="line" stacked labels={["a"]} values={[1]} />\n'), /Use type="area"/)
  await assert.rejects(build('<Chart type="area" labels={["a"]} values={[-1]} />\n'), /no negative value/)
})

test('an area chart fills under each line from zero, and a stacked one fills between the lines', async () => {
  const { body } = await build('<Chart type="area" stacked labels={["a", "b"]} series={[{ name: "x", values: [10, 20] }, { name: "y", values: [5, 5] }]} />\n')
  const wide = body.match(/<div class="wide-only">[\s\S]*?<\/svg>/)[0]
  assert.equal((wide.match(/<path class="pele-area"/g) || []).length, 2)
  assert.match(wide, /<g class="pele-areas stacked">/)
  assert.match(wide, />0<\/text>/, 'the value axis starts at 0')
})

test('a quadrant puts its quadrants in reading order and colors a point by its tone', async () => {
  const { body } = await build('<Quadrant x={["Low", "High"]} y={["Low", "High"]} quadrants={["TL", "TR", "BL", "BR"]} points={[{ label: "P", x: 0.2, y: 0.9, tone: "ok" }]} />\n')
  const wide = body.match(/<div class="wide-only">[\s\S]*?<\/svg>/)[0]
  const box = (name) => wide.match(new RegExp(`<rect x="([\\d.]+)" y="([\\d.]+)"[^>]*/><text[^>]*>${name}<`)).slice(1).map(Number)
  assert.ok(box('TL')[0] < box('TR')[0] && box('TL')[1] < box('BL')[1], 'TL is top left')
  assert.ok(box('BR')[0] > box('BL')[0] && box('BR')[1] > box('TR')[1], 'BR is bottom right')
  assert.match(wide, /<circle class="pele-point ok"/)
  await assert.rejects(build('<Quadrant x={["a", "b"]} y={["c", "d"]} points={[{ label: "P", x: 2, y: 0 }]} />\n'), /from 0 to 1/)
})

test('a timeline inside an event is a branch with a curve out and a curve back, and a branch cannot hold a branch', async () => {
  const branch = (inner) => `<Timeline>\n  <Event time="10:09" title="Cause" tone="warn">\n    Text.\n    <Timeline>\n      <Event time="10:12" title="Step">Done.${inner}</Event>\n    </Timeline>\n  </Event>\n</Timeline>\n`
  const { body } = await build(branch(''))
  assert.match(body, /<li class="warn"><time>10:09<\/time><i><\/i><div class="event"><b>Cause<\/b><div class="event-text"><p>Text.<\/p><\/div><div class="branch">/)
  assert.match(body, /<svg class="curve out"[\s\S]*<ol class="timeline sub"><li><i><\/i><div class="event"><b><time>10:12<\/time>Step<\/b>[\s\S]*<\/ol><span><svg class="curve in"/)
  const ids = [...body.matchAll(/linearGradient id="([^"]+)"/g)].map((match) => match[1])
  assert.equal(new Set(ids).size, 2, 'each curve has its own gradient id')
  await assert.rejects(build(branch('<Timeline><Event time="1" title="x">y</Event></Timeline>')), /cannot hold another branch/)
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

test('a walkthrough renders the first step of its cells, so the figure reads without the script', async () => {
  const { body } = await build('<Walkthrough>\n<Cells size={3} />\n<Step cells="t0 _ _" pointers="next:1" range="0..0" title="One">a</Step>\n<Step cells="t0 t10 _" pointers="next:2" title="Two">b</Step>\n</Walkthrough>\n')
  assert.match(body, /<div class="cell"><span>t0<\/span><small>0<\/small><\/div><div class="cell empty">/)
  assert.match(body, /data-name="next"[^>]*style="--at:1;--row:0"/)
  assert.match(body, /<li data-cells="t0 t10 _" data-pointers="next:2">/)
})

test('a walkthrough stops the build when a step does not fit its figure', async () => {
  const cells = '<Walkthrough>\n<Cells size={3} />\n<Step cells="t0 _ _">a</Step>\n<Step cells="t0 t10">b</Step>\n</Walkthrough>\n'
  await assert.rejects(build(cells), /Step 2: cells has 2 values, the Cells size is 3/)
  const pointer = '<Walkthrough>\n<Cells size={3} />\n<Step cells="_ _ _">a</Step>\n<Step cells="_ _ _" pointers="next:3">b</Step>\n</Walkthrough>\n'
  await assert.rejects(build(pointer), /pointer "next:3"/)
  await assert.rejects(build(pointer.replace('next:3', 'next:')), /pointer "next:"/)
  await assert.rejects(build(pointer.replace('next:3', 'next:1.5')), /pointer "next:1.5"/)
  await assert.rejects(build(pointer.replace('pointers="next:3"', 'range="..2"')), /range "\.\.2"/)
  await assert.rejects(build(pointer.replace('pointers="next:3"', 'range="0.."')), /range "0\.\."/)
  const hbar = '<Walkthrough>\n<Chart type="hbar" labels={["a", "b"]} values={[1, 2]} />\n<Step range="a">a</Step>\n<Step range="b">b</Step>\n</Walkthrough>\n'
  await assert.rejects(build(hbar), /hbar chart cannot show a step range/)
  await assert.rejects(build('<Walkthrough>\n<Cells size={3} />\n<Step cells="_ _ _">a</Step>\n</Walkthrough>\n'), /2 or more <Step>/)
  await assert.rejects(build('<Quadrant x={["a", "b"]} y={["c", "d"]} points={[{ label: "P", x: "", y: 0.5 }]} />\n'), /from 0 to 1/)
})

test('a step links to its code at the commit of the walkthrough source', async () => {
  const mdx = '<Walkthrough source="https://github.com/o/r/blob/abc">\n<Cells size={2} />\n<Step cells="a _" code="lua/abuse.lua#L156-L170">a</Step>\n<Step cells="a b">b</Step>\n</Walkthrough>\n'
  const { body } = await build(mdx)
  assert.match(body, /<a class="walk-code" href="https:\/\/github.com\/o\/r\/blob\/abc\/lua\/abuse.lua#L156-L170">abuse.lua:156<\/a>/)
  await assert.rejects(build(mdx.replace(' source="https://github.com/o/r/blob/abc"', '')), /code needs a source/)
})
