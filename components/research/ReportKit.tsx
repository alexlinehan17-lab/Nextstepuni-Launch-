import React, { useState } from 'react';
import './report-kit.css';
export function Crew({ src }: { src: string }) {
  return (
    <div aria-hidden="true" className="sky">
      <div className="trackline">
        <i />
        <i />
        <i />
        <i />
      </div>
      <div className="rider">
        <img src={src} alt="" />
      </div>
      {[
        [6, 26, 17],
        [24, 12, 10],
        [82, 12, 21],
        [90, 69, 12],
        [72, 86, 20],
        [14, 89, 13],
      ].map(([left, top, size], i) => (
        <b
          key={i}
          style={{ left: left + '%', top: top + '%', width: size / 6 + '%', animationDelay: -i * 0.6 + 's' }}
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
  chapters,
}: {
  topic: string;
  title: React.ReactNode;
  deck: string;
  art: string;
  chapters: string[];
}) {
  const [active, set] = useState(0);
  const [hover, preview] = useState<number>();
  const i = hover ?? active;
  return (
    <>
      <header className="opening">
        <div>
          <div className="date">{topic}</div>
          <h1>
            {title}
            <span>.</span>
          </h1>
          <p className="report-lede">{deck}</p>
        </div>
        <Crew src={art} />
      </header>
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
    </>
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
        <button key={m.label} aria-pressed={i === current} onClick={() => onPick(i)}>
          <span>{m.label}</span>
          <strong>{m.value}</strong>
          <small>{m.note}</small>
        </button>
      ))}
    </div>
  );
}
