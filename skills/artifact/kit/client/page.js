// Runs in the page. Drives the floating contents and the theme button, and opens images and Pele
// diagrams in a full-screen viewer: a tap on the picture zooms in at that point; a tap outside,
// the button or Escape closes it.
(() => {
  const ZOOM = 2.5
  const SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
  const LINK = `${SVG}<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/></svg>`
  const COPY = `${SVG}<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg>`
  const CHECK = `${SVG}<path d="M20 6 9 17l-5-5"/></svg>`
  const EXPAND = `${SVG}<path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/></svg>`
  const TABLE = `${SVG}<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M3 15h18M9 4v16"/></svg>`
  const BARS = `${SVG}<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>`
  contents(document.querySelector('.toc'))
  headingLinks(document.querySelectorAll('article :is(h2, h3)[id]'))
  codeCopy(document.querySelectorAll('article pre'))
  charts(document.querySelectorAll('figure[data-chart]'))
  themeButton(document.querySelector('.theme'))
  // A printed page shows its folded detail too.
  addEventListener('beforeprint', () => document.querySelectorAll('article details').forEach((details) => { details.open = true }))

  const PICTURES = 'figure.zoom img, figure.zoom:not([data-chart]) .diagram'
  let viewer = null
  let opener = null
  let viewerEvents = null
  const close = () => {
    if (!viewer) return
    viewer.remove()
    viewerEvents.abort()
    viewer = null
    document.documentElement.style.overflow = ''
    opener?.focus()
  }
  // A picture opens with a keyboard too. A chart opens with its expand button, because a tap on a
  // chart shows its values.
  for (const picture of document.querySelectorAll(PICTURES)) {
    picture.tabIndex = 0
    picture.setAttribute('role', 'button')
    picture.setAttribute('aria-label', `Open full screen: ${picture.getAttribute('alt') || picture.getAttribute('aria-label') || 'picture'}`)
  }
  document.addEventListener('click', (event) => {
    const expand = event.target.closest('figure[data-chart] .expand')
    const picture = expand ? expand.closest('figure').querySelector('.diagram') : event.target.closest(PICTURES)
    if (picture?.closest('.as-table')) return
    if (picture) open(picture, expand || picture)
  })
  addEventListener('keydown', (event) => {
    if (event.key === 'Escape') close()
    if (viewer && event.key === 'Tab') {
      event.preventDefault()
      viewer.querySelector('button').focus()
    }
    const picture = (event.key === 'Enter' || event.key === ' ') && !viewer && event.target.closest?.(PICTURES)
    if (picture) {
      event.preventDefault()
      open(picture, picture)
    }
  })

  // The viewer is a modal dialog: focus moves to its close button and comes back to the opener.
  function open(picture, from) {
    opener = from
    viewerEvents = new AbortController()
    viewer = document.createElement('div')
    viewer.className = 'viewer'
    viewer.setAttribute('role', 'dialog')
    viewer.setAttribute('aria-modal', 'true')
    viewer.setAttribute('aria-label', 'Full screen view')
    viewer.innerHTML = '<button aria-label="Close">×</button><p>Tap to zoom</p>'
    const large = enlarge(picture)
    viewer.append(large)
    document.body.append(viewer)
    document.documentElement.style.overflow = 'hidden'
    viewer.querySelector('button').focus()
    viewer.onclick = close
    const figure = picture.closest('figure[data-chart]')
    if (figure) {
      viewer.querySelector('p').textContent = 'Tap the chart to see its values'
      large.onclick = (tap) => tap.stopPropagation()
      chartValues(large.querySelector('svg'), JSON.parse(figure.dataset.chart), large, viewerEvents.signal)
      return
    }
    large.onclick = (tap) => {
      tap.stopPropagation()
      const box = large.getBoundingClientRect()
      const x = (tap.clientX - box.left) / box.width
      const y = (tap.clientY - box.top) / box.height
      const full = viewer.classList.toggle('full')
      large.style.width = full ? `${Math.round(box.width * ZOOM)}px` : ''
      if (full) {
        viewer.scrollLeft = large.offsetWidth * x - innerWidth / 2
        viewer.scrollTop = large.offsetHeight * y - innerHeight / 2
      }
    }
  }

  // An image is copied as it is. A diagram is copied in its wide render, inside a .diagram box so
  // that it keeps the Pele colors.
  function enlarge(picture) {
    if (picture.tagName === 'IMG') return picture.cloneNode()
    const box = document.createElement('div')
    box.className = 'diagram large'
    const copy = (picture.querySelector('.wide-only svg') || picture.querySelector('svg')).cloneNode(true)
    copy.querySelector('.chart-band')?.remove()
    box.append(copy)
    return box
  }

  // Open on a wide screen, a pill on a narrow one. The pill shows the section in view, and comes
  // only after the reader scrolls past the title.
  function contents(nav) {
    if (!nav) return
    const list = nav.querySelector('details')
    const now = nav.querySelector('summary span')
    const head = document.querySelector('.head')
    const links = [...nav.querySelectorAll('a')]
    const targets = links.map((link) => document.getElementById(decodeURIComponent(link.hash.slice(1))))
    const wide = matchMedia('(min-width: 1240px)')
    const fit = () => { list.open = wide.matches }
    const mark = () => {
      let current = 0
      targets.forEach((target, i) => { if (target && target.getBoundingClientRect().top < 120) current = i })
      links.forEach((link, i) => link.classList.toggle('on', i === current))
      now.textContent = links[current].textContent
      nav.classList.toggle('shown', wide.matches || head.getBoundingClientRect().bottom < 0)
    }
    fit()
    mark()
    wide.addEventListener('change', () => { fit(); mark() })
    addEventListener('scroll', mark, { passive: true })
    addEventListener('resize', mark, { passive: true })
    const fold = () => { if (!wide.matches) list.open = false }
    nav.addEventListener('click', (event) => { if (event.target.closest('a')) fold() })
    document.addEventListener('click', (event) => { if (!nav.contains(event.target)) fold() })
    addEventListener('keydown', (event) => { if (event.key === 'Escape') fold() })
  }

  // Switches to the other mode and remembers it. The head script applies it on the next load.
  function themeButton(button) {
    if (!button) return
    const root = document.documentElement
    button.addEventListener('click', () => {
      const dark = root.classList.contains('dark') || (!root.classList.contains('light') && matchMedia('(prefers-color-scheme: dark)').matches)
      const next = dark ? 'light' : 'dark'
      root.classList.remove('light', 'dark')
      root.classList.add(next)
      try { localStorage.setItem('theme', next) } catch {}
    })
  }

  // A button after each section heading copies the link to that section.
  function headingLinks(headings) {
    for (const heading of headings) {
      const button = iconButton('anchor', 'Copy link to this section', LINK)
      button.addEventListener('click', () => {
        const url = `${location.href.split('#')[0]}#${heading.id}`
        history.replaceState(null, '', `#${heading.id}`)
        copy(url, button, LINK)
      })
      heading.append(button)
    }
  }

  // A button on each code block copies its text.
  function codeCopy(blocks) {
    for (const pre of blocks) {
      const box = pre.closest('figure.code') || wrap(pre)
      box.classList.add('code-box')
      const button = iconButton('copy', 'Copy the code', COPY)
      button.addEventListener('click', () => copy(pre.innerText.replace(/\n$/, ''), button, COPY))
      box.append(button)
    }
  }

  function wrap(pre) {
    const box = document.createElement('div')
    pre.replaceWith(box)
    box.append(pre)
    return box
  }

  function iconButton(className, label, icon) {
    const button = document.createElement('button')
    button.type = 'button'
    button.className = className
    button.setAttribute('aria-label', label)
    button.title = label
    button.innerHTML = icon
    return button
  }

  // Copies the text, then shows a check mark for a moment.
  // A page opened from a file has no clipboard API in some browsers, so the old copy command is
  // the fallback. When both fail, the button shows no check mark.
  async function copy(text, button, icon) {
    let copied = true
    try {
      await navigator.clipboard.writeText(text)
    } catch {
      const area = Object.assign(document.createElement('textarea'), { value: text })
      document.body.append(area)
      area.select()
      copied = document.execCommand('copy')
      area.remove()
    }
    if (!copied) return
    button.innerHTML = CHECK
    button.classList.add('done')
    setTimeout(() => { button.innerHTML = icon; button.classList.remove('done') }, 1500)
  }

  // Each chart shows the values of the label under the pointer or the tap, and of the label that the
  // arrow keys select. An expand button opens it full screen.
  function charts(figures) {
    for (const figure of figures) {
      const data = JSON.parse(figure.dataset.chart)
      figure.append(chartTools(figure))
      const views = [...figure.querySelectorAll('.diagram svg')].map((svg) => chartValues(svg, data, figure)).filter(Boolean)
      if (!views.length) continue
      figure.tabIndex = 0
      figure.setAttribute('aria-label', `${figure.querySelector('.diagram').getAttribute('aria-label')}. Use the arrow keys to read the values.`)
      let index = -1
      figure.addEventListener('keydown', (event) => {
        const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[event.key]
        if (!step) return
        event.preventDefault()
        index = (index + step + data.labels.length) % data.labels.length
        views.find((view) => view.visible())?.show(index)
      })
      figure.addEventListener('focusout', () => views.forEach((view) => view.hide()))
    }
  }

  // The buttons at the top right of a chart: show its data table in its place, and full screen.
  function chartTools(figure) {
    const tools = document.createElement('div')
    tools.className = 'tools'
    const data = figure.querySelector('details.data')
    if (data) {
      figure.classList.add('scripted')
      const swap = iconButton('show-data', 'Show the data', TABLE)
      swap.setAttribute('aria-pressed', 'false')
      swap.addEventListener('click', () => {
        const table = figure.classList.toggle('as-table')
        data.open = table
        swap.setAttribute('aria-pressed', String(table))
        swap.setAttribute('aria-label', table ? 'Show the chart' : 'Show the data')
        swap.title = swap.getAttribute('aria-label')
        swap.innerHTML = table ? BARS : TABLE
      })
      tools.append(swap)
    }
    tools.append(iconButton('expand', 'Open the chart full screen', EXPAND))
    return tools
  }

  // Finds the plot area in Pele's axis path: "M left,top V bottom M left,bottom H right". Each label
  // owns an equal band of it. With another path shape the chart stays static.
  // signal removes the listeners when the full-screen copy of the chart closes.
  function chartValues(svg, data, box, signal) {
    const match = (svg.querySelector('.pele-axis')?.getAttribute('d') || '').match(/^M([\d.]+),([\d.]+)V([\d.]+)M[\d.]+,[\d.]+H([\d.]+)/)
    if (!match) return null
    const [left, top, bottom, right] = match.slice(1).map(Number)
    const count = data.labels.length
    const size = data.horizontal ? (bottom - top) / count : (right - left) / count
    const band = document.createElementNS('http://www.w3.org/2000/svg', 'rect')
    band.setAttribute('class', 'chart-band')
    svg.querySelector('.pele-plot').before(band)
    const tip = document.createElement('div')
    tip.className = 'chart-tip'
    tip.hidden = true
    box.append(tip)

    const show = (i, point) => {
      const at = data.horizontal ? { x: left, y: top + i * size, width: right - left, height: size } : { x: left + i * size, y: top, width: size, height: bottom - top }
      for (const [key, value] of Object.entries(at)) band.setAttribute(key, value)
      band.classList.add('on')
      fillTip(tip, data, i)
      tip.hidden = false
      const area = band.getBoundingClientRect()
      const frame = box.getBoundingClientRect()
      const x = (point ? point.x : area.left + area.width / 2) - frame.left
      const y = (point ? point.y : area.top + (data.horizontal ? area.height / 2 : 24)) - frame.top
      tip.style.left = `${Math.min(Math.max(x - tip.offsetWidth / 2, 0), frame.width - tip.offsetWidth)}px`
      tip.style.top = `${y - tip.offsetHeight - 12 < 0 ? y + 16 : y - tip.offsetHeight - 12}px`
    }
    const hide = () => { band.classList.remove('on'); tip.hidden = true }
    const indexAt = (event) => {
      const point = new DOMPoint(event.clientX, event.clientY).matrixTransform(svg.getScreenCTM().inverse())
      const offset = data.horizontal ? point.y - top : point.x - left
      const inside = point.x >= left && point.x <= right && point.y >= top && point.y <= bottom
      return inside ? Math.min(count - 1, Math.floor(offset / size)) : -1
    }
    // A mouse moves; a tap on a phone only presses.
    const point = (event) => {
      const i = indexAt(event)
      if (i < 0) hide()
      else show(i, { x: event.clientX, y: event.clientY })
    }
    svg.addEventListener('pointermove', point)
    svg.addEventListener('pointerdown', point)
    svg.addEventListener('pointerleave', (event) => { if (event.pointerType === 'mouse') hide() })
    document.addEventListener('pointerdown', (event) => { if (!svg.contains(event.target)) hide() }, { signal })
    return { show: (i) => show(i), hide, visible: () => svg.getClientRects().length > 0 }
  }

  // The tooltip: the label, then one line for each series with its color key, name and value.
  function fillTip(tip, data, i) {
    const head = document.createElement('strong')
    head.textContent = data.labels[i]
    tip.replaceChildren(head)
    data.series.forEach((line, n) => {
      const row = document.createElement('span')
      const key = document.createElement('i')
      key.className = `key s${n + 1}`
      const value = document.createElement('b')
      const number = Number(line.values[i])
      value.textContent = `${Number.isFinite(number) ? number.toLocaleString('en-US') : line.values[i]}${data.unit ? ` ${data.unit}` : ''}`
      row.append(key, line.name || '', value)
      tip.append(row)
    })
    if (data.stacked) {
      const total = data.series.reduce((sum, line) => sum + Number(line.values[i]), 0)
      const row = document.createElement('span')
      const value = document.createElement('b')
      value.textContent = `${total.toLocaleString('en-US')}${data.unit ? ` ${data.unit}` : ''}`
      row.className = 'total'
      row.append('Total', value)
      tip.append(row)
    }
  }
})()
