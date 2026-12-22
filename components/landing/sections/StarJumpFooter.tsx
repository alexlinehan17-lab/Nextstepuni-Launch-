import React, { useEffect, useRef } from 'react';
import { publicHref } from '../publicRoutes';
import { ArrowRight, ArrowUp, ArrowUpRight } from 'lucide-react';
import { betaMonth } from '../Waitlist';
import trick from '../star-jump.png';
import '../star-jump.css';

const glint = 'M0-12C1-3 3-1 10 0 3 1 1 3 0 12-1 3-3 1-10 0-3-1-1-3 0-12Z';
// Three transparent frames share a single sheet. Keep the final artwork in the DOM
// so it also works without animation, during a theme change and in print.
function Rider({ pose, className = '' }: { pose: 'crouch' | 'air'; className?: string }) {
  return (
    <div className={'skater ' + pose + ' ' + className}>
      <span>
        <img src={trick} alt="" loading="lazy" draggable="false" width={2172} height={724} />
      </span>
    </div>
  );
}

// Individually placed Diatype letters form the ramp. The dot on the i is
// the same star that marks public beta on the timeline.
const glyphs = [32, 177, 311, 461, 555, 674, 767, 906, 1058, 1203];
function StarJump() {
  return (
    <>
      <svg viewBox="0 0 1500 464" fill="currentColor">
        <path d="M-5 460 1505 307V470H-5Z" />
        <g transform="rotate(-5.8 750 310)">
          <g fontFamily="Word" fontWeight="700" fontSize="267">
            {glyphs.map((x, i) => (
              <g key={i} transform={'translate(' + x + ' 310) scale(' + (i === 3 || i === 5 ? 0.925 : 0.964) + ' 1)'}>
                <text className="rampLetter">{'nextstepun'[i]}</text>
              </g>
            ))}
            <rect x="1358" y="177" width="40" height="133" />
            <rect x="1427" y="272" width="38" height="38" fill="var(--accent)" />
          </g>
          <g transform="translate(1378 120)">
            <g className="jumpStar">
              <path
                transform="rotate(12) scale(1.75) translate(-26 -26)"
                fill="var(--accent)"
                d="M24.1 4.7Q26 1.6 27.8 5L34 17l13 2q3.7.6.9 3.5L38.5 32l2.2 13.1q.5 3.7-2.9 2L26 40.8 14 47q-3.1 1.7-2.7-1.6L13.5 32 4 22.7Q1 19.5 5.1 19L18 17Z"
              />
            </g>
          </g>
        </g>
        <g
          className="streaks"
          transform="translate(810 83) rotate(-8)"
          fill="none"
          stroke="currentColor"
          strokeLinecap="round"
        >
          <path d="M116 0h86M32 29h150M90 55h111" strokeWidth="4.3" />
          <path d="M0 29h12M54 55h14" strokeWidth="3.3" />
        </g>
        <g className="burst">
          <path d={glint} transform="translate(1252 39) scale(1.1)" />
          <path d={glint} transform="translate(1296 72) scale(.6)" />
        </g>
      </svg>
      <Rider pose="crouch" className="rolling" />
      <Rider pose="air" className="freeze" />
    </>
  );
}

function rideLetters(stage: HTMLElement) {
  const letters = stage.querySelectorAll<SVGTextElement>('.rampLetter');
  const star = stage.querySelector('.jumpStar');
  letters.forEach((letter, i) => {
    const delay = [55, 124, 186, 242, 292, 340, 397, 449, 510, 566][i];
    letter.animate(
      [{ transform: 'translateY(0)' }, { transform: 'translateY(13px)', offset: 0.32 }, { transform: 'translateY(0)' }],
      { duration: 280, delay, easing: 'ease-in-out' },
    );
  });
  star?.animate(
    [
      { transform: 'translate(-73px, 30px) rotate(-120deg)', opacity: 0 },
      { transform: 'translate(-32px, -24px) rotate(-52deg)', opacity: 1, offset: 0.46 },
      { transform: 'translate(0, 0) rotate(0)', opacity: 1 },
    ],
    { duration: 295, delay: 578, easing: 'cubic-bezier(.27,.53,.44,1)', fill: 'backwards' },
  );
}

// Match the slope of the lettering in the 1500-unit viewBox. Translate in
// rider widths so the wheels stay on the same baseline at every screen size.
function runTrick(stage: HTMLDivElement) {
  const play = (selector: string, frames: Keyframe[], duration: number, delay = 0, easing = 'linear') =>
    stage.querySelector(selector)?.animate(frames, { duration, delay, easing, fill: 'backwards' });
  rideLetters(stage);
  const pose = (x: number, rise = 0, tilt = 0) => {
    const y = 171 - (x - 750) * 0.1015 - rise;
    const size = 1500 * 0.123;
    return {
      transform: `translate(${(100 * x) / size - 50}%,${(100 * y) / size - 100}%) rotate(${-5.8 - tilt}deg)`,
      opacity: 1,
    };
  };
  const wheel = [pose(-86), pose(815)];
  play('.rolling', wheel, 540, 0, 'cubic-bezier(.42,.12,.7,1)');
  const arc = Array.from({ length: 16 }, (_, i) => {
    const t = i / 15;
    return { ...pose(815 + 323 * t, 23 * (2 * t - t * t), 9 * Math.sin(t * Math.PI)), offset: i ? t : 0.001 };
  });
  play('.freeze', [{ ...arc[0], opacity: 0, offset: 0 }, ...arc], 330, 540, 'cubic-bezier(.25,.55,.44,1)');
  play(
    '.streaks',
    [
      { opacity: 0, translate: '-4% 1%' },
      { opacity: 1, translate: '0 0' },
    ],
    280,
    485,
    'ease-out',
  );
  play(
    '.burst',
    [
      { opacity: 0, scale: '.38' },
      { opacity: 1, scale: '1' },
    ],
    195,
    672,
    'ease-out',
  );
}

function SkateArt() {
  const scene = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const stage = scene.current;
    if (!stage) return;
    if (!window.IntersectionObserver || !stage.animate || matchMedia('(prefers-reduced-motion: reduce)').matches) {
      stage.dataset.ready = 'true';
      return;
    }
    const reduce = matchMedia('(prefers-reduced-motion: reduce)');
    let live = true;
    const stop = () => {
      stage.dataset.ready = 'true';
      stage.getAnimations({ subtree: true }).forEach((anim) => anim.cancel());
    };
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!live || entry.intersectionRatio < 0.18) return;
        observer.disconnect();
        stage.dataset.ready = 'true';
        if (!reduce.matches) runTrick(stage);
      },
      { threshold: 0.18 },
    );
    Promise.all([document.fonts.ready, ...Array.from(stage.querySelectorAll('img'), (im) => im.decode())])
      .then(() => {
        if (live) observer.observe(stage);
      })
      .catch(() => {
        if (live) stop();
      });
    reduce.addEventListener('change', stop);
    return () => {
      live = false;
      observer.disconnect();
      stop();
      reduce.removeEventListener('change', stop);
    };
  }, []);
  return (
    <div className="lastScene skateFrame" aria-hidden="true">
      <div ref={scene} className="skateArt">
        <StarJump />
      </div>
    </div>
  );
}

function toTop() {
  document.querySelector<HTMLElement>('.mast .brand')?.focus({ preventScroll: true });
  window.scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
}
function Navigation({ dark }: { dark: boolean }) {
  return (
    <nav className="lastNav" aria-label="Footer">
      <div>
        <h3>Students</h3>
        <a href={'/landing?app' + (dark ? '' : '&light')}>
          Explore App <ArrowUpRight size={16} aria-hidden="true" />
        </a>
        <a href="#try">Study tools</a>
        <a href={publicHref('/certle', dark)}>Certle</a>
      </div>
      <div>
        <h3>Nextstepuni</h3>
        <a href={publicHref('/tools/school-dashboards', dark)}>For schools</a>
        <a href={publicHref('/research', dark)}>Research</a>
        <a href={publicHref('/faq', dark)}>FAQ</a>
      </div>
    </nav>
  );
}

function Colophon() {
  return (
    <div className="lastLine">
      <span className="rights">© {new Date().getFullYear()} Nextstepuni</span>
      <a href="/privacy.html">Privacy</a>
      <a href="/terms.html">Terms</a>
      <button className="lastUp" type="button" onClick={toTop} aria-label="Back to top" title="Back to top">
        <ArrowUp size={21} aria-hidden="true" />
      </button>
    </div>
  );
}

export default function StarJumpFooter({ dark, onJoin }: { dark: boolean; onJoin: () => void }) {
  return (
    <footer className="finish starjump" aria-label="Nextstepuni">
      <SkateArt />
      <div className="lastBody">
        <div className="lastWrap">
          <div className="lastMain">
            <div className="lastPitch">
              <h2>
                Public beta opens in <time dateTime="2027-09">{betaMonth}</time>.
              </h2>
              <button type="button" aria-haspopup="dialog" className="lastJoin solidJoin" onClick={onJoin}>
                Join waitlist <ArrowRight size={19} aria-hidden="true" />
              </button>
            </div>
            <Navigation dark={dark} />
          </div>
          <Colophon />
        </div>
      </div>
    </footer>
  );
}
