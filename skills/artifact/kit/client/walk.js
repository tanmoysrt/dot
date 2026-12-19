// Plays each Walkthrough: one step at a time, from when it comes into view. A diagram step lights
// its nodes and runs dots along the edges between them. A chart step shades the labels outside its
// range. The bar under the figure has a play button and one segment for each step. With reduced
// motion the steps do not play by themselves and no dots move.
(() => {
  const NS = 'http://www.w3.org/2000/svg'
  const STEP_MS = 4500
  const NEAR = 14
  const PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>'
  const PAUSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h3v14H7zM14 5h3v14h-3z" fill="currentColor"/></svg>'
  const AGAIN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>'
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches

  for (const walk of document.querySelectorAll('.walk')) play(walk)

  function play(walk) {
    const steps = [...walk.querySelectorAll('.walk-steps > li')]
    const chart = walk.querySelector('figure[data-chart]')
    const chartData = chart && JSON.parse(chart.dataset.chart)
    const cells = walk.querySelector('.cells-figure')
    const views = cells ? [cellsView(cells)] : [...walk.querySelectorAll('.diagram svg')].map((svg) => figureView(svg, chartData)).filter(Boolean)
    const bar = document.createElement('div')
    bar.className = 'walk-bar'
    const button = document.createElement('button')
    button.type = 'button'
    button.className = 'walk-play'
    const segments = steps.map((step, i) => {
      const segment = document.createElement('button')
      segment.type = 'button'
      segment.className = 'walk-segment'
      segment.setAttribute('aria-label', `Step ${i + 1} of ${steps.length}`)
      segment.append(document.createElement('i'))
      segment.addEventListener('click', () => { stop(); show(i) })
      return segment
    })
    const track = document.createElement('div')
    track.className = 'walk-track'
    track.append(...segments)
    bar.append(button, track)
    walk.querySelector('.walk-steps').before(bar)
    walk.classList.add('scripted')
    walk.style.setProperty('--step', `${STEP_MS}ms`)

    let current = 0
    let timer = null
    const playing = () => timer !== null
    const label = () => {
      const ended = !playing() && current === steps.length - 1
      button.innerHTML = playing() ? PAUSE : ended ? AGAIN : PLAY
      button.setAttribute('aria-label', playing() ? 'Pause' : ended ? 'Play again' : 'Play')
    }
    const show = (i) => {
      current = i
      steps.forEach((step, n) => step.classList.toggle('on', n === i))
      segments.forEach((segment, n) => {
        segment.classList.toggle('done', n < i || (n === i && !playing()))
        segment.classList.toggle('run', n === i && playing())
        segment.setAttribute('aria-current', n === i ? 'step' : 'false')
      })
      views.forEach((view) => view.apply(steps[i].dataset, playing()))
      label()
    }
    const tick = () => {
      if (current === steps.length - 1) { stop(); return }
      show(current + 1)
      timer = setTimeout(tick, STEP_MS)
    }
    let started = false
    const start = () => {
      started = true
      if (playing()) return
      timer = setTimeout(tick, STEP_MS)
      show(current === steps.length - 1 ? 0 : current)
    }
    function stop() {
      clearTimeout(timer)
      timer = null
      show(current)
    }
    button.addEventListener('click', () => (playing() ? stop() : start()))
    show(0)

    if (still) return
    new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting && !started) start()
      else if (!entry.isIntersecting && playing()) stop()
    }, { threshold: 0.6 }).observe(walk.querySelector('figure') || walk)
  }

  function figureView(svg, chartData) {
    if (chartData) return chartView(svg, chartData)
    if (svg.classList.contains('pele-sequence')) return sequenceView(svg)
    return diagramView(svg)
  }

  // A diagram view finds the 2 nodes of each edge from the geometry of the SVG: the start and the
  // end of the edge path lie on the border of a node box. Pele gives a node an id, not an edge.
  // getBBox needs a rendered SVG, so a hidden render, such as the wide one on a phone, is measured
  // in a copy off screen. The zoom viewer copies the wide render, so it must have the step too.
  function diagramView(svg) {
    const nodes = [...svg.querySelectorAll('.pele-node[data-id]')].map((node) => ({ node, id: node.dataset.id }))
    let edges = null
    const measure = () => {
      const shown = svg.getBoundingClientRect().width > 0
      const copy = shown ? svg : offScreen(svg)
      const copyNodes = copy.querySelectorAll('.pele-node[data-id]')
      nodes.forEach((node, i) => { node.box = nodeBox(copyNodes[i]) })
      const copyPaths = [...copy.querySelectorAll('.pele-edge')].map((edge) => edge.querySelector('path:not(.pele-marker)'))
      edges = [...svg.querySelectorAll('.pele-edge')].map((edge, i) => {
        const path = copyPaths[i]
        if (!path) return null
        const length = path.getTotalLength()
        return {
          edge, d: path.getAttribute('d'), length,
          from: nearest(nodes, path.getPointAtLength(0)),
          to: nearest(nodes, path.getPointAtLength(length)),
          label: svg.querySelector(`.pele-edge-label[data-id="${CSS.escape(edge.dataset.id || '')}"]`),
        }
      }).filter(Boolean)
      if (!shown) copy.parentNode.remove()
    }
    let flow = null
    return {
      apply({ show }, playing) {
        if (!edges) measure()
        // "a b" lights both nodes and the edges between them. "a>b" lights only the edge from a to b.
        const tokens = (show || '').split(/[\s,]+/).filter(Boolean)
        const named = new Set(tokens.filter((token) => !token.includes('>')))
        const directed = new Set(tokens.filter((token) => token.includes('>')))
        const on = new Set([...named, ...[...directed].flatMap((token) => token.split('>'))])
        svg.classList.toggle('walk-lit', on.size > 0)
        for (const { node, id } of nodes) node.classList.toggle('on', on.has(id))
        flow?.remove()
        flow = document.createElementNS(NS, 'g')
        flow.setAttribute('class', 'walk-flow')
        for (const { edge, d, length, from, to, label } of edges) {
          const lit = (named.has(from) && named.has(to)) || directed.has(`${from}>${to}`)
          edge.classList.toggle('on', lit)
          label?.classList.toggle('on', lit)
          if (lit && !still) flow.append(...dots(d, length))
        }
        svg.append(flow)
        // Dots move only while the steps play. A pause holds them where they are.
        if (playing) svg.unpauseAnimations()
        else svg.pauseAnimations()
      },
    }
  }

  function offScreen(svg) {
    const box = document.createElement('div')
    box.style.cssText = 'position:absolute;left:-10000px;top:0;visibility:hidden'
    const copy = svg.cloneNode(true)
    box.append(copy)
    document.body.append(box)
    return copy
  }

  function nearest(nodes, point) {
    let best = null
    let bestDistance = NEAR
    for (const { id, box } of nodes) {
      const distance = Math.hypot(Math.max(box.left - point.x, 0, point.x - box.right), Math.max(box.top - point.y, 0, point.y - box.bottom))
      if (distance <= bestDistance) { best = id; bestDistance = distance }
    }
    return best
  }

  // A sequence view lights the messages and the notes that a step names by number, from 1 at the top.
  // Pele gives each item of the source an id in order, i0, i1 and on, and a loop or an alt block
  // takes ids too. So the numbers count only the messages and the notes. The actors stay lit.
  function sequenceView(svg) {
    for (const actor of svg.querySelectorAll('.pele-node')) actor.classList.add('on')
    const order = [...svg.querySelectorAll('.pele-message, .pele-note')].map((part) => part.dataset.id).sort((a, b) => a.slice(1) - b.slice(1))
    let lengths = null
    const measureLengths = () => {
      const shown = svg.getBoundingClientRect().width > 0
      const copy = shown ? svg : offScreen(svg)
      lengths = new Map([...copy.querySelectorAll('.pele-message')].map((part) => {
        const path = part.querySelector('path:not(.pele-marker)')
        return [part.dataset.id, path ? path.getTotalLength() : 0]
      }))
      if (!shown) copy.parentNode.remove()
    }
    let flow = null
    return {
      apply({ show }, playing) {
        if (!lengths) measureLengths()
        const on = new Set((show || '').split(/[\s,]+/).filter(Boolean).map((number) => order[Number(number) - 1]).filter(Boolean))
        svg.classList.toggle('walk-lit', on.size > 0)
        flow?.remove()
        flow = document.createElementNS(NS, 'g')
        flow.setAttribute('class', 'walk-flow')
        for (const part of svg.querySelectorAll('.pele-message, .pele-note, .pele-edge-label')) {
          const lit = on.has(part.dataset.id)
          part.classList.toggle('on', lit)
          const path = lit && !still && part.classList.contains('pele-message') && part.querySelector('path:not(.pele-marker)')
          if (path) flow.append(...dots(path.getAttribute('d'), lengths.get(part.dataset.id) || 0))
        }
        svg.querySelector('.pele-edges')?.parentNode.append(flow)
        if (playing) svg.unpauseAnimations()
        else svg.pauseAnimations()
      },
    }
  }

  // A cells view sets the values of a step. A changed cell flashes, the pointers slide to their
  // cells and the range band moves.
  function cellsView(figure) {
    const cells = [...figure.querySelectorAll('.cell')]
    const band = figure.querySelector('.cells-range')
    const row = figure.querySelector('.cells-pointers')
    const pointers = new Map([...row.children].map((pointer) => [pointer.dataset.name, pointer]))
    return {
      apply({ cells: values = '', pointers: marks = '', range = '' }) {
        values.trim().split(/\s+/).forEach((value, i) => {
          const text = value === '_' ? '' : value
          const cell = cells[i]
          const label = cell.querySelector('span')
          if (label.textContent === text) return
          label.textContent = text
          cell.classList.toggle('empty', !text)
          cell.classList.remove('changed')
          void cell.offsetWidth
          cell.classList.add('changed')
        })
        const named = new Map(marks.trim().split(/\s+/).filter(Boolean).map((mark) => [mark.split(':')[0], Number(mark.split(':')[1])]))
        const rows = new Map()
        for (const [name, at] of named) {
          if (!pointers.has(name)) {
            const pointer = document.createElement('span')
            pointer.dataset.name = name
            pointer.textContent = name
            row.append(pointer)
            pointers.set(name, pointer)
          }
          const stack = rows.get(at) || 0
          rows.set(at, stack + 1)
          pointers.get(name).style.setProperty('--at', at)
          pointers.get(name).style.setProperty('--row', stack)
          pointers.get(name).classList.toggle('stacked', stack > 0)
        }
        for (const [name, pointer] of pointers) pointer.hidden = !named.has(name)
        row.style.setProperty('--rows', Math.max(1, ...rows.values()))
        const [from, to = from] = range.split('..').map(Number)
        band.style.display = range ? '' : 'none'
        band.style.setProperty('--from', from)
        band.style.setProperty('--count', to - from + 1)
      },
    }
  }

  // 2 dots a path, half a trip apart, at about 80 px a second.
  function dots(d, length) {
    const seconds = Math.max(1.2, length / 80)
    return [0, 0.5].map((offset) => {
      const dot = document.createElementNS(NS, 'circle')
      dot.setAttribute('class', 'walk-dot')
      dot.setAttribute('r', '3.5')
      const motion = document.createElementNS(NS, 'animateMotion')
      motion.setAttribute('path', d)
      motion.setAttribute('dur', `${seconds}s`)
      motion.setAttribute('begin', `${-offset * seconds}s`)
      motion.setAttribute('repeatCount', 'indefinite')
      dot.append(motion)
      return dot
    })
  }

  // The box of a node in SVG units. getBBox leaves out the translate of the node itself.
  function nodeBox(node) {
    const [x, y] = (node.getAttribute('transform') || '').match(/-?[\d.]+/g)?.map(Number) || [0, 0]
    const box = node.getBBox()
    return { left: box.x + x, right: box.x + box.width + x, top: box.y + y, bottom: box.y + box.height + y }
  }

  // A chart view shades the labels outside the range of the step: "30..90", or one label. It finds
  // the plot area in the axis path, like the values on hover in page.js.
  function chartView(svg, data) {
    const match = (svg.querySelector('.pele-axis')?.getAttribute('d') || '').match(/^M([\d.]+),([\d.]+)V([\d.]+)M[\d.]+,[\d.]+H([\d.]+)/)
    if (!match || data.horizontal) return null
    const [left, top, bottom, right] = match.slice(1).map(Number)
    const size = (right - left) / data.labels.length
    const shades = [0, 1].map(() => {
      const shade = document.createElementNS(NS, 'rect')
      shade.setAttribute('class', 'walk-shade')
      shade.setAttribute('y', top)
      shade.setAttribute('height', bottom - top)
      svg.querySelector('.pele-plot').after(shade)
      return shade
    })
    const place = (shade, from, to) => {
      shade.setAttribute('x', from)
      shade.setAttribute('width', Math.max(0, to - from))
    }
    return {
      apply({ range }) {
        const [first, last = first] = (range || '').split('..').map((label) => data.labels.map(String).indexOf(label.trim()))
        if (first < 0 || last < 0) { place(shades[0], left, left); place(shades[1], right, right); return }
        place(shades[0], left, left + first * size)
        place(shades[1], left + (last + 1) * size, right)
      },
    }
  }
})()
