// Hand-drawn diagram kit: roughjs shapes, Patrick Hand text, SVG and PNG output.
// Usage in a drawing script:
//   import { diagram } from '<skill dir>/scripts/kit.mjs'
//   const drawing = await diagram(1400, 650)
//   drawing.rect(40, 120, 300, 160); drawing.save('out/diagram')
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { homedir } from 'node:os'
import { dirname, join } from 'node:path'

const CACHE = join(homedir(), '.cache', 'dot-diagram')
const FONT = join(CACHE, 'PatrickHand.ttf')
const FONT_URL = 'https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/patrickhand/PatrickHand-Regular.ttf'

export const C = { ink: '#1e1e1e', blue: '#1971c2', green: '#2f9e44', red: '#e03131', gray: '#868e96', orange: '#e8590c', violet: '#7048e8', teal: '#0c8599', pink: '#c2255c', yellow: '#f08c00' }
// Light fills that go with each color in C.
export const L = { ink: '#f1f3f5', blue: '#d0ebff', green: '#d3f9d8', red: '#ffe3e3', gray: '#f1f3f5', orange: '#ffe8cc', violet: '#e5dbff', teal: '#c5f6fa', pink: '#ffdeeb', yellow: '#fff3bf' }

export async function diagram(width, height) {
  const { rough, Resvg } = await load()
  const generator = rough.generator()
  const out = []
  let seed = 1

  const emit = (drawable, extra = {}) => {
    for (const path of generator.toPaths(drawable)) {
      const dash = extra.dash ? ` stroke-dasharray="${extra.dash}"` : ''
      out.push(`<path d="${path.d}" stroke="${path.stroke}" stroke-width="${path.strokeWidth}" fill="${path.fill || 'none'}"${dash}/>`)
    }
  }
  const options = (style) => ({ roughness: 1, bowing: 1, seed: seed++, ...style })
  const escape = (text) => String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')

  const kit = {
    rect: (x, y, w, h, style = {}) => emit(generator.rectangle(x, y, w, h, options({ stroke: C.ink, strokeWidth: 1.6, ...style })), style),
    fillRect: (x, y, w, h, fill, style = {}) => kit.rect(x, y, w, h, { fill, fillStyle: 'solid', ...style }),
    line: (points, style = {}) => emit(generator.linearPath(points, options({ stroke: C.ink, strokeWidth: 1.6, roughness: 0.7, ...style })), style),
    path: (d, style = {}) => emit(generator.path(d, options({ stroke: C.ink, strokeWidth: 1.6, roughness: 0.5, ...style })), style),
    circle: (x, y, diameter, style = {}) => emit(generator.circle(x, y, diameter, options({ stroke: C.ink, strokeWidth: 1.4, roughness: 0.6, ...style })), style),
    text: (x, y, text, style = {}) => {
      const size = ((style.size || 18) * 1.22).toFixed(1)
      const rotate = style.rotate ? ` transform="rotate(${style.rotate} ${x} ${y})"` : ''
      out.push(`<text x="${x}" y="${y}" font-family="Patrick Hand" font-size="${size}" fill="${style.color || C.ink}" text-anchor="${style.anchor || 'middle'}" dominant-baseline="middle"${rotate}>${escape(text)}</text>`)
    },
    // An arrow head at (x, y), pointing along angle (radians).
    head: (x, y, angle, color = C.ink) => {
      const length = 13, spread = 0.45
      kit.line([[x - length * Math.cos(angle - spread), y - length * Math.sin(angle - spread)], [x, y], [x - length * Math.cos(angle + spread), y - length * Math.sin(angle + spread)]], { stroke: color, strokeWidth: 2, roughness: 0.3 })
    },
    arrow: (from, to, style = {}) => {
      kit.line([from, to], style)
      kit.head(to[0], to[1], Math.atan2(to[1] - from[1], to[0] - from[0]), style.stroke || C.ink)
    },
    save: (name) => {
      mkdirSync(dirname(name) || '.', { recursive: true })
      const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}"><rect width="100%" height="100%" fill="#ffffff"/>${out.join('\n')}</svg>`
      writeFileSync(`${name}.svg`, svg)
      const png = new Resvg(svg, { font: { fontFiles: [FONT], loadSystemFonts: false, defaultFontFamily: 'Patrick Hand' }, fitTo: { mode: 'zoom', value: 1.5 } }).render().asPng()
      writeFileSync(`${name}.png`, png)
      console.log(`Wrote ${name}.svg and ${name}.png`)
    },
  }
  return kit
}

async function load() {
  if (!existsSync(join(CACHE, 'node_modules', 'roughjs')) || !existsSync(join(CACHE, 'node_modules', '@resvg', 'resvg-js'))) {
    mkdirSync(CACHE, { recursive: true })
    console.error(`Installing roughjs and resvg into ${CACHE}`)
    execFileSync('npm', ['install', '--prefix', CACHE, '--no-save', '--silent', 'roughjs@4.6.6', '@resvg/resvg-js@2.6.2'], { stdio: 'inherit' })
  }
  if (!existsSync(FONT)) {
    const response = await fetch(FONT_URL)
    if (!response.ok) throw new Error(`Font download failed: ${response.status}`)
    writeFileSync(FONT, Buffer.from(await response.arrayBuffer()))
  }
  const require = createRequire(join(CACHE, 'package.json'))
  return { rough: require('roughjs'), Resvg: require('@resvg/resvg-js').Resvg }
}
