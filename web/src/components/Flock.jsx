import React, { useEffect, useRef } from 'react'

// The "Look up." murmuration (docs/social) for a live page: a folding, twisting ribbon of birds that settles into
// the BioMap mark, then takes off again. The pointer scatters it. The motion is a function of time rather than a
// simulation, so it can never collapse or drift away however long the page stays open.
const MARK = 'M6 27C11 14 21 7 34 7c2.7 0 5 .4 7 1.1-1.8 1-3.3 2.3-4.4 4C40 12.4 43 13.4 45 15.3c-3 .3-5.6 1.4-7.7 3.2 1 6.7-1.2 13-6.4 17.6C25.8 41.4 18.8 43.6 11 42.4c3.6-1 6.6-2.9 8.8-5.5-5-.4-9.4-3-12.2-7.1 2.6.7 5.1.6 7.4-.4C11 27.8 7.9 25 6 21.2'

const FLY = 3, FORM = 4, HOLD = 9, LEAVE = 3   // seconds
const ease = x => { x = Math.min(1, Math.max(0, x)); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2 }

/** Where the mark sits: right of the headline on wide screens, above it on narrow ones. */
function layout(w, h) {
  return w > 900
    ? { cx: w * 0.72, cy: h * 0.44, size: Math.min(w * 0.36, h * 0.7) }
    : { cx: w * 0.5, cy: h * 0.19, size: Math.min(w * 0.68, h * 0.32) }
}

function markPoints({ cx, cy, size }, count) {
  const path = document.createElementNS('http://www.w3.org/2000/svg', 'path')
  path.setAttribute('d', MARK)
  const length = path.getTotalLength()
  const u = size / 40
  const eye = Math.round(count * 0.025)
  const points = []
  for (let i = 0; i < count - eye; i++) {
    const p = path.getPointAtLength((i + 0.5) / (count - eye) * length)
    points.push([cx + (p.x - 25.5 + (Math.random() - 0.5) * 1.3) * u, cy + (p.y - 25 + (Math.random() - 0.5) * 1.3) * u])
  }
  for (let i = 0; i < eye; i++) {
    const a = Math.random() * Math.PI * 2, r = 1.5 * Math.sqrt(Math.random())
    points.push([cx + (33.5 + r * Math.cos(a) - 25.5) * u, cy + (14.5 + r * Math.sin(a) - 25) * u])
  }
  return points
}

/** A bird's screen position at time `t`: `p` is its fixed place along (`u`) and across (`v`, `w`) the ribbon. */
export function ribbon(p, t, { cx, cy, size }) {
  const u = Math.asin(Math.sin(p.u + t * p.pace)) * 2 / Math.PI     // glides end to end and back
  const spineY = 0.2 * Math.sin(u * 2.1 + t * 0.55) + 0.09 * Math.sin(u * 4.7 - t * 0.9)
  const spineZ = 0.35 * Math.cos(u * 1.7 + t * 0.4)
  const thick = (1 - u * u * 0.65) * (0.2 + 0.13 * Math.sin(u * 3.1 + t * 0.8))
  const twist = u * 2.6 + t * 0.6, c = Math.cos(twist), s = Math.sin(twist)
  const x = u * 0.82 + p.w * thick * 0.5 + 0.02 * Math.sin(t * 2.3 + p.u * 7)
  const y = spineY + (p.v * c - p.w * s) * thick + 0.02 * Math.cos(t * 1.9 + p.u * 11)
  const z = spineZ + (p.v * s + p.w * c) * thick
  const yaw = 0.55 * Math.sin(t * 0.19), depth = 1 / (1 + (x * Math.sin(yaw) + z * Math.cos(yaw)) * 0.28)
  return [cx + (x * Math.cos(yaw) - z * Math.sin(yaw)) * depth * size * 0.72, cy + y * depth * size * 0.95]
}

export default function Flock({ className = '' }) {
  const ref = useRef(null)

  useEffect(() => {
    const canvas = ref.current
    const ctx = canvas?.getContext('2d')
    if (!ctx) return
    const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
    let w, h, place, birds, raf = 0, last = 0, clock = 0, assigned = false, visible = true
    const pointer = { x: -1e4, y: -1e4 }

    function reset() {
      const box = canvas.getBoundingClientRect()
      const dpr = Math.min(window.devicePixelRatio || 1, 2)
      w = box.width
      h = box.height
      canvas.width = w * dpr
      canvas.height = h * dpr
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      place = layout(w, h)
      const count = Math.round(Math.min(1700, Math.max(700, w * h / 560)))
      birds = Array.from({ length: count }, () => {
        const a = Math.random() * Math.PI * 2, r = Math.pow(Math.random(), 0.7)
        return {
          u: Math.random() * Math.PI * 2, v: Math.cos(a) * r, w: Math.sin(a) * r, pace: 0.16 + Math.random() * 0.1,
          x: 0, y: 0, vx: 0, vy: 0, ox: 0, oy: 0, to: null, lag: Math.random() * 0.3, shade: Math.random() * 3 | 0,
        }
      })
      clock = 0
      assigned = false
      step(0)
      if (still) { assign(); draw(1) } else draw(0)
    }

    function step(t) {
      for (const b of birds) {
        const [x, y] = ribbon(b, t, place)
        const [px, py] = ribbon(b, t - 1 / 30, place)
        b.x = x; b.y = y; b.vx = x - px; b.vy = y - py
      }
    }

    /** Pair birds with points of the mark by angle, so their paths rarely cross. */
    function assign() {
      const angle = (x, y) => Math.atan2(y - place.cy, x - place.cx)
      const points = markPoints(place, Math.round(birds.length * 0.82))
        .sort((a, b) => angle(a[0], a[1]) - angle(b[0], b[1]))
      const order = birds.map((b, i) => i).sort((i, j) => angle(birds[i].x, birds[i].y) - angle(birds[j].x, birds[j].y))
      birds.forEach(b => { b.to = null })
      points.forEach((p, q) => { birds[order[Math.floor(q * birds.length / points.length)]].to = p })
      assigned = true
    }

    /** `formed` runs 0 (flying) to 1 (sitting on the mark). */
    function draw(formed) {
      ctx.clearRect(0, 0, w, h)
      const paths = [new Path2D(), new Path2D(), new Path2D()]
      const loose = new Path2D()   // birds with no place on the mark, dimmed while the others hold it
      for (const b of birds) {
        const k = b.to ? ease(formed * 1.3 - b.lag) : 0
        let x = b.x + (b.to ? (b.to[0] - b.x) * k : 0)
        let y = b.y + (b.to ? (b.to[1] - b.y) * k : 0)
        const dx = x + b.ox - pointer.x, dy = y + b.oy - pointer.y, d = Math.hypot(dx, dy)
        if (d < 90 && d > 0.1) { b.ox += dx / d * (90 - d) * 0.09; b.oy += dy / d * (90 - d) * 0.09 }
        b.ox *= 0.94; b.oy *= 0.94
        x += b.ox; y += b.oy
        const tail = (1 - k) * Math.min(3, 7 / (Math.hypot(b.vx, b.vy) || 1)) + 0.35
        const path = b.to || formed <= 0 ? paths[b.shade] : loose
        path.moveTo(x, y)
        path.lineTo(x - b.vx * tail, y - b.vy * tail)
      }
      ctx.lineCap = 'round'
      ctx.lineWidth = 1.5
      ;['rgba(247,247,245,.38)', 'rgba(247,247,245,.62)', 'rgba(247,247,245,.92)'].forEach((colour, i) => {
        ctx.strokeStyle = colour
        ctx.stroke(paths[i])
      })
      ctx.strokeStyle = `rgba(247,247,245,${0.6 - 0.45 * ease(formed)})`
      ctx.stroke(loose)
    }

    function frame(now) {
      raf = requestAnimationFrame(frame)
      const dt = Math.min(0.05, (now - (last || now)) / 1000)
      last = now
      clock += dt
      const t = clock % (FLY + FORM + HOLD + LEAVE)
      let formed = 0
      if (t > FLY) {
        if (!assigned) assign()
        formed = t < FLY + FORM + HOLD ? (t - FLY) / FORM : 1 - (t - FLY - FORM - HOLD) / LEAVE
      } else assigned = false
      step(clock)
      draw(Math.min(1, formed))
    }

    function run() {
      const should = visible && !still
      if (should && !raf) { last = 0; raf = requestAnimationFrame(frame) }
      if (!should && raf) { cancelAnimationFrame(raf); raf = 0 }
    }

    reset()
    run()

    let width = w
    const onResize = () => {
      // Phone browsers fire resize as their toolbar slides; only a real width change restarts the flock.
      if (Math.abs(canvas.getBoundingClientRect().width - width) < 2) return
      reset()
      width = w
    }
    const onMove = e => {
      const box = canvas.getBoundingClientRect()
      pointer.x = e.clientX - box.left
      pointer.y = e.clientY - box.top
    }
    const onLeave = () => { pointer.x = pointer.y = -1e4 }
    const observer = new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; run() })
    observer.observe(canvas)
    window.addEventListener('resize', onResize)
    window.addEventListener('pointermove', onMove, { passive: true })
    window.addEventListener('pointerup', onLeave)
    document.documentElement.addEventListener('pointerleave', onLeave)
    return () => {
      cancelAnimationFrame(raf)
      observer.disconnect()
      window.removeEventListener('resize', onResize)
      window.removeEventListener('pointermove', onMove)
      window.removeEventListener('pointerup', onLeave)
      document.documentElement.removeEventListener('pointerleave', onLeave)
    }
  }, [])

  return <canvas ref={ref} aria-hidden="true" className={className} />
}
