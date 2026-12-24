import React, { useState } from 'react';
import { PressBox } from '../ui/List';
import { drawStardust } from './stardust.js';
import './report-kit.css';

export function Stardust({ dark }: { dark: boolean }) {
  const ring = React.useRef<HTMLDivElement>(null);
  React.useEffect(() => {
    if (ring.current) drawStardust(ring.current, dark);
  }, [dark]);
  return <div ref={ring} className="orbit-art" />;
}

export function Crew({ src, orbit }: { src: string; orbit?: React.ReactNode }) {
  const cleanAlpha = React.useId();
  return (
    <div aria-hidden="true" className="sky">
      {orbit ?? <div className="trackline">
        <i />
        <i />
        <i />
        <i />
      </div>}
      <div className="rider">
        {/* Remove faint transparency noise before the sticker outline amplifies it. */}
        <svg width="0" height="0" style={{ position: 'absolute' }}>
          <defs>
            <filter id={cleanAlpha} colorInterpolationFilters="sRGB">
              <feComponentTransfer>
                <feFuncA type="linear" slope="1.03" intercept="-0.03" />
              </feComponentTransfer>
            </filter>
          </defs>
        </svg>
        <img src={src} alt="" style={{ filter: `url("#${cleanAlpha}")` }} />
      </div>
      {!orbit && [
        [6, 26, 17],
        [24, 12, 10],
        [82, 12, 21],
        [90, 69, 12],
        [72, 86, 20],
        [14, 89, 13],
      ].map(([left, top, size], i) => (
        <b
          key={i}
          style={{
            left: left + '%',
            top: top + '%',
            width: size / 6 + '%',
            animationDelay: -i * 0.6 + 's',
          }}
        />
      ))}
    </div>
  );
}
export function ReportOpening({
  topic,
  title,
  deck,
  art,
  orbit,
}: {
  topic: string;
  title: React.ReactNode;
  deck: string;
  art: string;
  orbit?: React.ReactNode;
}) {
  return (
    <header className="opening">
      <div>
        <div className="date">{topic}</div>
        <h1>
          {title}
          <span>.</span>
        </h1>
        <p className="report-lede">{deck}</p>
      </div>
      <Crew src={art} orbit={orbit} />
    </header>
  );
}

export function ReportNav({ chapters }: { chapters: string[] }) {
  const [active, set] = useState(0);
  const [hover, preview] = useState<number>();
  const i = hover ?? active;
  return (
    <nav
      aria-label="Report sections"
      style={
        {
          '--step': i,
          '--column': i % 3,
          '--row': Math.floor(i / 3),
          '--count': chapters.length,
          '--rows': Math.ceil(chapters.length / 3),
        } as React.CSSProperties
      }
      onPointerLeave={() => preview(undefined)}
      onBlur={() => preview(undefined)}
    >
      {chapters.map((n, j) => (
        <a
          href={'#' + n.toLowerCase()}
          key={n}
          onClick={() => set(j)}
          onFocus={() => preview(j)}
          onPointerEnter={() => preview(j)}
        >
          <i aria-hidden="true" />
          {n}
        </a>
      ))}
      <div className="ship" aria-hidden="true">
        <img src="/assets/research/around-the-corner/pilot.webp" alt="" />
      </div>
    </nav>
  );
}
export function Finding({
  index,
  name,
  title,
  answer,
  children,
  notes,
}: {
  index: number;
  name: string;
  title: string;
  answer: string;
  children: React.ReactNode;
  notes: React.ReactNode;
}) {
  return (
    <section id={name.toLowerCase()}>
      <div className="finding-head">
        <div>
          <div className="num">
            {String(index + 1).padStart(2, '0')}&emsp;{name}
          </div>
          <h2>{title}</h2>
        </div>
        <p className="report-lede">{answer}</p>
      </div>
      {children}
      <details>
        <summary>Sources and context</summary>
        {notes}
      </details>
    </section>
  );
}
export function Metrics({
  items,
  current,
  onPick,
  label,
}: {
  items: { label: string; value: string; note: string }[];
  current: number;
  onPick: (index: number) => void;
  label: string;
}) {
  return (
    <div className="metrics" role="group" aria-label={label}>
      {items.map((m, i) => (
        <PressBox key={m.label} pressed={i === current} onPress={() => onPick(i)}>
          <span>{m.label}</span>
          <strong>{m.value}</strong>
          <small>{m.note}</small>
        </PressBox>
      ))}
    </div>
  );
}

// One floating label per article. Dense series use a single tab stop and arrow keys.
export function mark(text: string, index = 0) {
  return { 'data-detail': text, 'aria-label': text, tabIndex: index ? -1 : 0 };
}
export function ReportTips() {
  const ref = React.useRef<HTMLDivElement>(null);
  React.useEffect(() => {
    const tip = ref.current!;
    const root = tip.parentElement!;
    let active: Element | null = null;
    let lastY = 0;
    function scroll() {
      if (active && Math.abs(active.getBoundingClientRect().top - lastY) > 1) hide();
    }
    function hide() {
      active?.removeAttribute('data-show');
      active = null;
      tip.hidden = true;
    }
    function show(event: Event) {
      let target = event.target instanceof Element ? event.target.closest('[data-detail]') : null;
      if (!target || !root.contains(target)) return hide();
      if (event instanceof PointerEvent && target instanceof SVGCircleElement) {
        // Keep browser focus from replacing the nearest point with the topmost overlapping one.
        if (event.type === 'pointerdown') event.preventDefault();
        let best = Infinity;
        for (const candidate of document.elementsFromPoint(event.clientX, event.clientY)) {
          if (!(candidate instanceof SVGCircleElement) || !candidate.hasAttribute('data-detail')) continue;
          const box = candidate.getBoundingClientRect();
          const distance = Math.hypot(
            box.left + box.width / 2 - event.clientX,
            box.top + box.height / 2 - event.clientY,
          );
          if (distance < best) {
            best = distance;
            target = candidate;
          }
        }
      }
      if (target !== active || tip.textContent !== target.getAttribute('data-detail')) {
        hide();
        active = target;
        target.setAttribute('data-show', '');
        tip.textContent = target.getAttribute('data-detail');
        tip.hidden = false;
      }
      const box = target.getBoundingClientRect();
      lastY = box.top;
      const pointer = event instanceof PointerEvent;
      const x = pointer ? event.clientX : box.left + box.width / 2;
      const y = pointer ? event.clientY : box.top;
      tip.style.left =
        Math.max(8, Math.min(innerWidth - tip.offsetWidth - 8, x - tip.offsetWidth / 2)) + 'px';
      tip.style.top = (y > tip.offsetHeight + 24 ? y - tip.offsetHeight - 18 : y + 24) + 'px';
    }
    function keys(e: KeyboardEvent) {
      if (e.key === 'Escape') hide();
      if (!(e.target instanceof Element) || !e.target.matches('circle[data-detail], .ch-grid i[data-detail]'))
        return;
      const items = Array.from(
        e.target
          .closest('svg,.ch-grid')!
          .querySelectorAll<SVGCircleElement | HTMLElement>('circle[data-detail],i[data-detail]'),
      );
      const step = ['ArrowLeft', 'ArrowUp'].includes(e.key)
        ? -1
        : ['ArrowRight', 'ArrowDown'].includes(e.key)
          ? 1
          : 0;
      if (!step) return;
      e.preventDefault();
      items[
        (items.indexOf(e.target as SVGCircleElement | HTMLElement) + step + items.length) % items.length
      ].focus();
    }
    const leave = (e: PointerEvent) => {
      if (e.pointerType === 'mouse') hide();
    };
    root.addEventListener('pointermove', show);
    document.addEventListener('pointerdown', show);
    root.addEventListener('pointerleave', leave);
    root.addEventListener('focusin', show);
    root.addEventListener('focusout', hide);
    document.addEventListener('keydown', keys);
    window.addEventListener('scroll', scroll, true);
    window.addEventListener('resize', hide);
    return () => {
      root.removeEventListener('pointermove', show);
      document.removeEventListener('pointerdown', show);
      root.removeEventListener('pointerleave', leave);
      root.removeEventListener('focusin', show);
      root.removeEventListener('focusout', hide);
      document.removeEventListener('keydown', keys);
      window.removeEventListener('scroll', scroll, true);
      window.removeEventListener('resize', hide);
    };
  }, []);
  return <div ref={ref} className="report-tip frame-float" role="tooltip" hidden />;
}
