import React, { useEffect, useRef } from 'react';

// Keep the original two ink weights and exact positions, including after a resize.
function belt(count: number, width: number, offset: number) {
  return Array.from({ length: count }, (_, i) => {
    const angle = i * 2.39996323;
    const spread = Math.sin(i * 31.15 + offset) * Math.cos(i * 1.713 + offset) * width;
    const x = (278 + spread * 1.3) * Math.cos(angle);
    const y = (48 + spread) * Math.sin(angle);
    return { x, y, home: dot(x, y), grain: 0.5 + 0.5 * Math.sin(i * 79.633 + offset) };
  });
}
function dot(x: number, y: number) {
  return 'M' + x.toFixed(2) + ' ' + y.toFixed(2) + 'l.08 0';
}
const belts = [belt(690, 8, 1), belt(580, 22, 6)];
const resting = belts.map((b) => b.map((p) => p.home).join(''));
type Point = { x: number; y: number };
type Particle = (typeof belts)[number][number] & {
  dx: number;
  dy: number;
  vx: number;
  vy: number;
  pushed: number;
};

// Keep each new push continuous, even if a grain was halfway home.
function position(p: Particle, now: number, reduced: boolean) {
  const age = Math.max(0, now - p.pushed);
  const pause = reduced ? 2000 : 1800 + 420 * p.grain;
  const t = reduced ? (age >= pause ? 1 : 0) : Math.max(0, (age - pause) / 1500);
  if (t >= 1) {
    p.pushed = p.dx = p.dy = p.vx = p.vy = 0;
    return;
  }
  const inertia = reduced ? 0 : Math.exp(-age / 145);
  const scale = 1 - t * t * (3 - 2 * t);
  return {
    dx: (p.dx - p.vx * inertia) * scale,
    dy: (p.dy - p.vy * inertia) * scale,
    carry: inertia * scale,
    wait: t > 0 || inertia > 0.005 ? 0 : pause - age,
  };
}

export function DustRing() {
  const ring = useRef<SVGGElement>(null);
  useEffect(() => {
    const layer = ring.current!;
    const chart = layer.ownerSVGElement!;
    const paths = layer.querySelectorAll('path');
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const clouds = belts.map((b) => b.map((p) => ({ ...p, dx: 0, dy: 0, vx: 0, vy: 0, pushed: 0 })));
    let last: Point | null = null;
    let frame = 0;
    let timer = 0;

    // Evaluate each grain from its last impulse. Timing stays the same on 60 and
    // 120 Hz displays, and a background tab can resume straight at rest.
    function draw(now: number) {
      frame = 0;
      let next = Infinity;
      clouds.forEach((cloud, i) => {
        let d = '';
        for (const p of cloud) {
          const state = p.pushed ? position(p, now, reduced.matches) : undefined;
          if (!state) {
            d += p.home;
            continue;
          }
          d += dot(p.x + state.dx, p.y + state.dy);
          next = Math.min(next, state.wait);
        }
        paths[i].setAttribute('d', d);
      });
      if (next <= 16) frame = requestAnimationFrame(draw);
      else if (Number.isFinite(next)) timer = window.setTimeout(wake, next);
    }
    function wake() {
      clearTimeout(timer);
      if (!frame) frame = requestAnimationFrame(draw);
    }
    function push(e: PointerEvent) {
      if (!e.isPrimary || (reduced.matches && !e.buttons)) return;
      const matrix = layer.getScreenCTM();
      if (!matrix) return;
      const point = new DOMPoint(e.clientX, e.clientY).matrixTransform(matrix.inverse());
      const press = e.type === 'pointerdown';
      if (press && e.target === layer.querySelector('ellipse')) chart.setPointerCapture(e.pointerId);
      const entered = !last;
      const start = press || !last ? point : last;
      const mx = point.x - start.x,
        my = point.y - start.y;
      last = point;
      const length = Math.hypot(mx, my);
      if (!press && !entered && length < 0.1) return;
      const radius = reduced.matches ? 48 : e.buttons ? 78 : 57;
      const now = performance.now();
      let changed = false;
      for (const cloud of clouds)
        for (const p of cloud) {
          // Hit-test the whole stroke so fast swipes never skip over the belt.
          const state = p.pushed ? position(p, now, reduced.matches) : undefined;
          const dx = state?.dx ?? 0,
            dy = state?.dy ?? 0;
          const inertia = state?.carry ?? 0;
          const x = p.x + dx - start.x,
            y = p.y + dy - start.y;
          const along = length ? Math.max(0, Math.min(1, (x * mx + y * my) / (length * length))) : 0;
          const rx = x - mx * along,
            ry = y - my * along;
          const distance = Math.hypot(rx, ry);
          if (distance >= radius) continue;

          const weight = (1 - distance / radius) ** 1.5 * (0.6 + 0.8 * p.grain);
          const strength =
            weight * (press ? 105 : entered ? 42 : Math.min(length * 2.7, 78)) * (reduced.matches ? 0.24 : 1);
          const carry = length ? 0.55 / length : 0;
          const vx = p.vx * inertia + strength * (rx / Math.max(1, distance) + mx * carry);
          const vy = p.vy * inertia + strength * (ry / Math.max(1, distance) + my * carry);
          const limit = Math.min(1, 125 / Math.max(1, Math.hypot(dx + vx, dy + vy)));
          // Soften the outermost throws before they reach the edge of the SVG.
          const tx = (dx + vx) * limit;
          const room = 327 - Math.sign(tx) * p.x;
          p.dx =
            Math.abs(tx) > room / 2
              ? Math.sign(tx) * room * (1 - 0.5 * Math.exp(1 - (2 * Math.abs(tx)) / room))
              : tx;
          p.dy = (dy + vy) * limit;
          p.vx = p.dx - dx;
          p.vy = p.dy - dy;
          p.pushed = now;
          changed = true;
        }
      if (changed) wake();
    }
    function clear() {
      last = null;
    }
    chart.addEventListener('pointermove', push);
    chart.addEventListener('pointerdown', push);
    chart.addEventListener('pointerleave', clear);
    chart.addEventListener('pointerup', clear);
    chart.addEventListener('pointercancel', clear);
    return () => {
      cancelAnimationFrame(frame);
      clearTimeout(timer);
      chart.removeEventListener('pointermove', push);
      chart.removeEventListener('pointerdown', push);
      chart.removeEventListener('pointerleave', clear);
      chart.removeEventListener('pointerup', clear);
      chart.removeEventListener('pointercancel', clear);
    };
  }, []);
  return (
    <g ref={ring} transform="rotate(-11)">
      <path d={resting[0]} strokeWidth="2.2" opacity=".55" />
      <path d={resting[1]} strokeWidth="1.5" opacity=".36" />
      <ellipse className="dustTouch" rx="278" ry="48" stroke="transparent" strokeWidth="76" />
    </g>
  );
}
