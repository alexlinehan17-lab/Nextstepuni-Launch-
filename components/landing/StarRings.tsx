import React, { useEffect, useRef, useState } from 'react';
import { RotateCw } from 'lucide-react';
import { STACK_PAPERS } from './fx-c/papers';
import rider from './star-jump.png';

// The first three covers sit back to front, with Maths on top.
const papers = ['english', 'physics', 'maths', 'irish', 'construction-studies', 'economics'].map(
  (id) => STACK_PAPERS.find((paper) => paper.id === id)!,
);
const pick = (i: number) => papers[i % papers.length];
const ease = 'cubic-bezier(.23,1,.32,1)';
const star =
  'M-3 -17Q0-25 4-17L9-8 19-7 Q26-6 21-1L13 7 15 18Q16 24 11 21L0 15-11 20Q-17 23-15 17L-13 6-21-2Q-25-6-19-7L-9-8Z';

function Star({
  x,
  y,
  z = 1,
  angle = 0,
  outline = false,
}: {
  x: number;
  y: number;
  z?: number;
  angle?: number;
  outline?: boolean;
}) {
  return (
    <g transform={`translate(${x} ${y}) rotate(${angle}) scale(${z})`}>
      <path
        d={star}
        stroke="currentColor"
        fill={outline ? 'var(--pg)' : 'var(--accent)'}
        strokeWidth={2.2 / Math.sqrt(z)}
        strokeLinejoin="round"
      />
    </g>
  );
}
function Glints({ points }: { points: number[][] }) {
  return (
    <g fill="currentColor">
      {points.map(([x, y, r], i) => (
        <path
          className="jGlint"
          key={i}
          style={{ animationDelay: 215 + i * 55 + 'ms' }}
          transform={`translate(${x} ${y}) scale(${r / 10})`}
          d="M0-12C1-3 3-1 10 0 3 1 1 3 0 12-1 3-3 1-10 0-3-1-1-3 0-12Z"
        />
      ))}
    </g>
  );
}

// Paired half-ellipses let the rider pass through the rings, once behind and
// once in front. Their stars follow the same ellipse as the page turns.
function Rings({ front = false }: { front?: boolean }) {
  return (
    <svg className="jPlate" viewBox="0 0 600 500" aria-hidden="true">
      {!front && (
        <Glints
          points={[
            [158, 91, 9],
            [212, 40, 5],
            [431, 30, 7],
            [556, 34, 5],
            [540, 214, 11],
            [457, 264, 6],
            [62, 321, 7],
            [101, 147, 4],
            [32, 172, 8],
          ]}
        />
      )}
      <g transform="translate(308 166) rotate(-17)">
        <g fill="none" stroke="currentColor">
          {[88, 100].map((r, i) => (
            <path
              key={r}
              className="jRingPath"
              pathLength={1}
              strokeWidth={i ? 1.8 : 1.15}
              d={`M${front ? '' : '-'}${265 + 13 * i} 0 A${265 + 13 * i} ${r} 0 0 1 ${front ? '-' : ''}${265 + 13 * i} 0`}
            />
          ))}
        </g>
        {(front ? [2.36, 0.68] : [3.57, 5.67]).map((a, i) => (
          <g key={a} data-angle={a} transform={`translate(${Math.cos(a) * 278} ${Math.sin(a) * 100})`}>
            <Star
              x={0}
              y={0}
              z={front ? (i ? 0.64 : 1.04) : i ? 0.88 : 0.51}
              angle={i ? 34 : 4}
              outline={front ? i === 1 : i === 0}
            />
          </g>
        ))}
      </g>
    </svg>
  );
}

function Ride({ turn }: { turn: number }) {
  const scene = useRef<HTMLSpanElement>(null);
  const { w, h, x, y, size, run, rise } = { w: 600, h: 500, x: 308, y: 147, size: 237, run: 302, rise: 142 };
  useEffect(() => {
    const root = scene.current!,
      motion = matchMedia('(prefers-reduced-motion: reduce)');
    let dead = false;
    const play = () => {
      if (dead) return;
      root.dataset.ready = 'true';
      if (motion.matches) return;
      const delay = turn ? 100 : 0;
      const follow = run - 134;
      const height = rise * 0.43;
      const sample = (count: number, fn: (v: number) => Keyframe) =>
        Array.from({ length: count }, (_, i) => fn(i / (count - 1)));
      const position = (dx: number, dy: number, tilt: number, opacity: number) => ({
        transform: `translate(${(100 * dx) / size}%,${(100 * dy) / size}%) rotate(${tilt}deg)`,
        opacity,
      });
      // Board and rider leave together. The next skater crouches, takes off,
      // and comes to rest at the apex of a second arc.
      if (turn)
        root.querySelector('.jExit')?.animate(
          sample(22, (t) =>
            position(361 * t, 158 * t * t, 30 * t, 1 - t ** 3),
          ),
          { duration: 345, fill: 'backwards', easing: 'cubic-bezier(.39,.15,.65,.64)' },
        );
      root.querySelector('.jRun')?.animate(
        sample(18, (t) =>
          position(
            -follow - 134 * (1 - t),
            height + rise * 0.57 * (1 - t),
            -10 - 11 * t,
            Math.min(1, t * 3),
          ),
        ),
        { duration: 204, delay, easing: 'linear', fill: 'backwards' },
      );
      const flight = sample(35, (t) => ({
        ...position(-follow * (1 - t), height * (1 - t) ** 2, -10 * Math.sin(t * Math.PI), 1),
        offset: t || 0.001,
      }));
      root
        .querySelector('.jAir')
        ?.animate([{ ...flight[0], offset: 0, opacity: 0 }, ...flight], {
          duration: 545,
          delay: delay + 204,
          easing: 'cubic-bezier(.18,.48,.29,1)',
          fill: 'backwards',
        });
      const flip = root.parentElement?.querySelector('.jFlip');
      flip?.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 225, delay: delay + 360, fill: 'backwards' });
      root.querySelectorAll<SVGGElement>('[data-angle]').forEach((node) => {
        const finish = Number(node.dataset.angle);
        node.animate(
          sample(50, (t) => {
            const a = finish - (1 - t) * 0.88;
            return {
              transform: `translate(${Math.cos(a) * 278}px,${Math.sin(a) * 100}px) rotate(${(t - 1) * 126}deg)`,
              opacity: Math.min(1, t * 4),
            };
          }),
          { delay: delay + 48, duration: 798, easing: ease, fill: 'backwards' },
        );
      });
    };
    if (motion.matches || !root.animate) root.dataset.ready = 'true';
    else
      root
        .querySelector('img')!
        .decode()
        .catch(() => {})
        .then(play);
    const stop = () => {
      if (motion.matches) root.getAnimations({ subtree: true }).forEach((a) => a.cancel());
    };
    motion.addEventListener('change', stop);
    return () => {
      dead = true;
      motion.removeEventListener('change', stop);
    };
  }, [turn, run, rise, size]);
  return (
    <span ref={scene} className="jScene" aria-hidden="true">
      <Rings />
      {['jRun', 'jExit', 'jAir'].map((frame) => (
        <span
          className={'jActor ' + frame}
          key={frame}
          style={{
            left: ((x - size / 2) / w) * 100 + '%',
            top: ((y - size / 2) / h) * 100 + '%',
            width: (size / w) * 100 + '%',
          }}
        >
          <img alt="" src={rider} draggable={false} />
        </span>
      ))}
      <Rings front />
    </span>
  );
}

function Stack({ turn }: { turn: number }) {
  return (
    <span className="jStack" key={turn} aria-hidden="true">
      {[0, 1, 2].map((n) => (
        <img key={n} alt="" draggable={false} src={pick(turn + n).src} />
      ))}
    </span>
  );
}
function Announcement({ turn }: { turn: number }) {
  const paper = pick(turn + 2);
  return (
    <span className="sr-only" role="status" aria-atomic="true">
      {paper.subject}, {paper.year}, {paper.level}
    </span>
  );
}
const intro =
  'Practise past papers, see where the marks go and plan your revision. When you’re ready, explore courses across Ireland.';
export default function StarRings({ children }: { children: React.ReactNode }) {
  const [turn, setTurn] = useState(0);
  return (
    <section className="intro starRings">
      <div className="jWords">
        <h1>
          Take on your
          <br />
          Leaving Cert.
        </h1>
        <p>{intro}</p>
        {children}
      </div>
      <button
        type="button"
        className="jStage"
        aria-label="Flip papers and replay the jump"
        onClick={() => setTurn((t) => t + 1)}
      >
        <Stack turn={turn} />
        <Ride turn={turn} key={turn} />
        <span className="jFlip">
          <RotateCw size={16} />
          Flip papers
        </span>
      </button>
      <Announcement turn={turn} />
    </section>
  );
}
