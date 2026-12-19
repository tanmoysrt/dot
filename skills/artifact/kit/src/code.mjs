// Code highlighting with microlighter (CSS Custom Highlight API). The page gets one inline script
// with only the grammars it uses, so it stays self-contained.
import { build } from 'esbuild'
import { existsSync, readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join } from 'node:path'

const require = createRequire(import.meta.url)
const DIST = dirname(require.resolve('microlighter'))
const ALIASES = { docker: 'dockerfile', gql: 'graphql', js: 'javascript', jsx: 'javascript', md: 'markdown', mdx: 'markdown', py: 'python', rb: 'ruby', sass: 'scss', sh: 'bash', shell: 'bash', console: 'bash', ts: 'typescript', yml: 'yaml', zsh: 'bash', diff: 'git-diff' }

export async function highlighter(languages) {
  const grammars = await withIncludes([...languages].map((language) => ALIASES[language] || language))
  if (!grammars.length) return { script: '', css: '' }
  const imports = grammars.map((name, i) => `import g${i} from ${JSON.stringify(`${DIST}/grammars/${name}.js`)}`).join('\n')
  const table = `{${grammars.map((name, i) => `${JSON.stringify(name)}: g${i}`).join(', ')}}`
  const result = await build({
    stdin: { contents: `import { highlightAll } from ${JSON.stringify(`${DIST}/highlight.js`)}\nhighlightAll({ languageAliases: ${JSON.stringify(ALIASES)} })`, resolveDir: DIST },
    bundle: true, minify: true, format: 'iife', write: false, logLevel: 'silent',
    plugins: [onlyGrammars(imports, table)],
  })
  return { script: result.outputFiles[0].text, css: readFileSync(`${DIST}/themes/github.css`, 'utf8') }
}

// Replaces the dynamic grammar import with a table of the grammars this page needs.
function onlyGrammars(imports, table) {
  return {
    name: 'only-grammars',
    setup(builder) {
      builder.onLoad({ filter: /grammar-dependencies\.js$/ }, (args) => {
        const source = readFileSync(args.path, 'utf8').replace(/import\(`\.\/grammars\/\$\{language\}\.js`\)/, 'Promise.resolve({ default: GRAMMARS[language] })')
        return { contents: `${imports}\nconst GRAMMARS = ${table}\n${source}`, loader: 'js' }
      })
    },
  }
}

// A grammar can include another, such as html with css and javascript. Load those too.
async function withIncludes(names) {
  const found = new Set()
  const queue = names.filter((name) => existsSync(join(DIST, 'grammars', `${name}.js`)))
  while (queue.length) {
    const name = queue.shift()
    if (found.has(name)) continue
    found.add(name)
    const grammar = (await import(join(DIST, 'grammars', `${name}.js`))).default
    for (const match of JSON.stringify(grammar).matchAll(/"include":"(?:source|text)\.([a-z0-9_-]+)/g)) {
      if (existsSync(join(DIST, 'grammars', `${match[1]}.js`))) queue.push(match[1])
    }
  }
  return [...found]
}
