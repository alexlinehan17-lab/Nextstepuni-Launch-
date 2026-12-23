import React, { useEffect, useRef, useState } from 'react';
import { RotateCw } from 'lucide-react';
import { STACK_PAPERS } from './fx-c/papers';
import rider from './star-jump.png';

// The first three covers sit back to front, with Maths on top.
const papers = ['english', 'physics', 'maths', 'irish', 'construction-studies', 'economics'].map(
  (id) => STACK_PAPERS.find((paper) => paper.id === id)!,
);
const pick = (i: number) => papers[i % papers.length];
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
      <g transform={`translate(${ringX} ${ringY}) rotate(${ringTilt})`}>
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
        {(front ? [nearStar, 0.68] : [3.57, farStar]).map((a, i) => (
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

const riderX = 308, riderY = 147, riderSize = 237;
const farStar = 5.67, nearStar = 2.36;
const ringX = 308, ringY = 166, ringTilt = -17;

// The stars live in a tilted SVG group. Keep the rider's handoff points in
// the same 600 x 500 coordinate system as the paper stack and both rings.
function starPosition(angle: number) {
  const x = 278 * Math.cos(angle), y = 100 * Math.sin(angle);
  const tilt = ringTilt * Math.PI / 180;
  return {
    x: ringX + x * Math.cos(tilt) - y * Math.sin(tilt),
    y: ringY + x * Math.sin(tilt) + y * Math.cos(tilt),
  };
}

type Pose = [ms: number, x: number, y: number, tilt: number, scale: number, opacity: number];

function flightFrames() {
  const far = starPosition(farStar), near = starPosition(nearStar);
  const poses: Pose[] = [
    [0, riderX, riderY, 0, 1, 1],
    [90, 332, 151, 7, .98, 1],
    [228, 426, 161, 22, .80, 1],
    [360, 516, 120, 21, .54, 1],
    [438, 550, 82, 8, .35, 1],
    [483, 548, 59, -5, .24, 1],
    [535, far.x + 13, far.y + 2, -15, .105, 1],
    [569, far.x, far.y, -17, 0, 0],
    [614, near.x, near.y, -28, 0, 0],
    [710, near.x + 17, near.y - 29, -28, .195, 1],
    [853, 201, 194, -19, .655, 1],
    [1000, 258, 138, -8, .948, 1],
    [1106, 291, 133, -2, 1.013, 1],
    [1296, riderX, riderY, 0, 1, 1],
  ];
  const duration = poses[poses.length - 1][0];
  const frames: Keyframe[] = [];
  // Cubic Hermite interpolation maintains velocity through the bend.
  // Sample once for the browser to play on the compositor at any width.
  for (let j = 1; j < poses.length; j++) {
    const a = poses[j - 1], b = poses[j];
    const before = poses[j - 2], after = poses[j + 1];
    const dt = b[0] - a[0], steps = Math.ceil(dt / 9);
    for (let i = j === 1 ? 0 : 1; i <= steps; i++) {
      const t = i / steps;
      const at = (k: number) => {
        const start = before ? ((b[k] - before[k]) * dt) / (b[0] - before[0]) : 0;
        const end = after ? ((after[k] - a[k]) * dt) / (after[0] - a[0]) : 0;
        const delta = b[k] - a[k];
        return a[k] + t * (start + t * (3 * delta - 2 * start - end + t * (start + end - 2 * delta)));
      };
      const dx = (at(1) - riderX) * 100 / riderSize, dy = (at(2) - riderY) * 100 / riderSize;
      frames.push({
        offset: (a[0] + t * dt) / duration,
        transform: `translate(${dx}%, ${dy}%) rotate(${at(3)}deg) scale(${Math.max(0, at(4))})`,
        opacity: Math.max(0, Math.min(1, at(5))),
      });
    }
  }
  return { frames, duration };
}

const flight = flightFrames();

function playJump(root: HTMLElement, replay: boolean) {
  const delay = replay ? 0 : 280;
  root.querySelector('.jActor')?.animate(flight.frames, { duration: flight.duration, delay, fill: 'backwards' });
  root.querySelectorAll<SVGGElement>('[data-angle]').forEach((node) => {
    const angle = Number(node.dataset.angle);
    if (angle === farStar || angle === nearStar) {
      // Pulse the drawing without moving the star off its contact point.
      node.querySelector('path')?.animate(
        [
          { transform: 'scale(1)' },
          { transform: 'scale(.81)', offset: .15 },
          { transform: 'scale(1.46)', offset: .38 },
          { transform: 'scale(.94)', offset: .72 },
          { transform: 'scale(1)' },
        ],
        { duration: 380, delay: delay + (angle === farStar ? 418 : 526), easing: 'ease-in-out' },
      );
      return;
    }
    node.animate(
      Array.from({ length: 60 }, (_, i) => {
        const t = i / 59;
        const delta = replay ? .19 * Math.sin(Math.PI * t) ** 2 : -.7 * (1 - t) ** 3;
        const x = 278 * Math.cos(angle + delta), y = 100 * Math.sin(angle + delta);
        return { transform: `translate(${x}px,${y}px) rotate(${delta * 108}deg)` };
      }),
      { duration: replay ? 955 : 749, fill: 'backwards' },
    );
  });
}

function Ride({ turn }: { turn: number }) {
  const scene = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const root = scene.current!;
    const motion = matchMedia('(prefers-reduced-motion: reduce)');
    let dead = false;
    const stop = () => {
      if (motion.matches) root.getAnimations({ subtree: true }).forEach((a) => a.cancel());
    };
    if (motion.matches || !root.animate) root.dataset.ready = 'true';
    else {
      root.querySelector('img')!.decode().catch(() => {}).then(() => {
        if (dead) return;
        root.dataset.ready = 'true';
        if (!motion.matches) playJump(root, turn > 0);
      });
    }
    motion.addEventListener('change', stop);
    return () => {
      dead = true;
      motion.removeEventListener('change', stop);
    };
  }, [turn]);
  return (
    <span ref={scene} className="jScene" data-replay={turn > 0} aria-hidden="true">
      <Rings />
      <span
        className="jActor"
        style={{
          left: ((riderX - riderSize / 2) / 600) * 100 + '%',
          top: ((riderY - riderSize / 2) / 500) * 100 + '%',
          width: (riderSize / 600) * 100 + '%',
        }}
      >
        <img alt="" src={rider} draggable={false} />
      </span>
      <Rings front />
    </span>
  );
}

function Covers({ turn }: { turn: number }) {
  return [0, 1, 2].map((n) => (
    <img key={n} alt="" draggable={false} src={pick(turn + n).src} />
  ));
}

function Stack({ turn }: { turn: number }) {
  return (
    <span className="jStack" key={turn} aria-hidden="true">
      <span className="jCurrent"><Covers turn={turn} /></span>
      {turn > 0 && <span className="jPrevious"><Covers turn={turn - 1} /></span>}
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
