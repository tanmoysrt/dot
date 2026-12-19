// A GitHub permalink alone on a line becomes the code it points to, as GitHub shows it in an issue:
//   https://github.com/frappe/press/blob/5e1f2c9/press/build.py#L10-L24
// The build reads the lines from raw.githubusercontent.com with no token, so only a public
// repository works. A private repository fails the build, so its code cannot reach a public page.
const PERMALINK = /^(https:\/\/github\.com\/([\w.-]+)\/([\w.-]+)\/blob\/([0-9a-f]{7,40})\/([^#\s]+)#L(\d+)(?:-L(\d+))?)[ \t]*$/gm
const FENCE = /^(`{3,})[^\n]*\n[\s\S]*?^\1[ \t]*$/gm
const MAX_LINES = 60

export async function embedPermalinks(source, fetchText = fetchRaw) {
  const fences = [...source.matchAll(FENCE)].map((fence) => [fence.index, fence.index + fence[0].length])
  const links = [...source.matchAll(PERMALINK)].filter((link) => !fences.some(([start, end]) => link.index >= start && link.index < end))
  let result = source
  for (const link of links.reverse()) {
    const block = await snippet(link, fetchText)
    result = result.slice(0, link.index) + block + result.slice(link.index + link[0].length)
  }
  return result
}

async function snippet([, url, owner, repository, commit, path, first, last = first], fetchText) {
  const [start, end] = [Number(first), Number(last)]
  if (end < start || end - start + 1 > MAX_LINES) throw new Error(`${url}: embed 1 to ${MAX_LINES} lines`)
  const file = await fetchText(`https://raw.githubusercontent.com/${owner}/${repository}/${commit}/${path}`, url)
  const lines = dedent(file.split('\n').slice(start - 1, end))
  if (!lines.length) throw new Error(`${url}: the file has no line ${start}`)
  const fence = '`'.repeat(Math.max(3, ...(lines.join('\n').match(/`{3,}/g) || []).map((ticks) => ticks.length + 1)))
  const language = path.split('/').pop().split('.').pop().toLowerCase()
  const range = start === end ? `L${start}` : `L${start}-L${end}`
  return `${fence}${language} title="${repository}/${path}#${range}" href="${url}"\n${lines.join('\n')}\n${fence}`
}

async function fetchRaw(raw, url) {
  const response = await fetch(raw, { signal: AbortSignal.timeout(10_000) })
  if (!response.ok) throw new Error(`${url}: GitHub returned ${response.status}. Only a public repository can be embedded`)
  return response.text()
}

function dedent(lines) {
  const indent = Math.min(...lines.filter((line) => line.trim()).map((line) => line.match(/^\s*/)[0].length))
  return lines.map((line) => line.slice(Number.isFinite(indent) ? indent : 0))
}
