import React, { useEffect, useRef, useState } from 'react';
import { publicHref } from '../publicRoutes';
import { ArrowLeft, ArrowRight, ArrowUpRight } from 'lucide-react';
import CrewIllustration from '../../CrewIllustration';
import { DustRing } from './DustRing';
import '../our-story.css';

const stages = [
  {
    id: 'sessions',
    date: '2021–22',
    name: 'One-to-one sessions',
    title: 'One student at a time',
    copy: 'We founded Nextstepuni in 2021. Until 2022, we worked one-to-one with secondary school students on how to study and what to do after school.',
    point: [171, 403.5],
    character: 'reader',
  },
  {
    id: 'visits',
    date: '2022–24',
    name: 'School visits',
    title: 'Taking the sessions into schools',
    copy: 'Between 2022 and 2024, we took those conversations into classrooms. We worked with groups of students on planning revision and exploring what to do after school.',
    point: [171, 196.5],
    character: 'beanie',
  },
  {
    id: 'funding',
    date: '2025',
    name: 'First funding',
    title: 'A funded school programme',
    copy: 'In 2025, a multinational company funded our first study and guidance programme. A series of workshops gave us time to follow up with students on what they’d tried.',
    point: [350, 93],
    character: 'maker',
  },
  {
    id: 'app',
    date: '2026',
    name: 'App in schools',
    title: 'The app joins the workshops',
    copy: 'Fifth and sixth year students in six schools now use Nextstepuni between workshops. They can plan their week, practise exam questions and explore courses in the same place.',
    point: [529, 196.5],
    character: 'stargazer',
  },
  {
    id: 'study',
    date: '2027',
    name: 'University study',
    title: 'Renewed funding and an independent study',
    copy: 'We’ve secured another year of funding for schools in Dublin’s North East Inner City (NEIC). An independent university validation study, confirmed for 2027, will examine how the programme affects students’ study habits.',
    point: [529, 403.5],
    character: 'hugger',
  },
  {
    id: 'beta',
    date: 'Sept 2027',
    name: 'Public beta',
    title: 'The public beta opens',
    copy: 'Students across Ireland will be able to try Nextstepuni from September 2027. The public beta will cover all subjects, with tools for exam practice, planning and course choices.',
    point: [350, 507],
    character: 'skater',
  },
];
const now = stages.findIndex((stage) => stage.id === 'app');

function Glints({ points }: { points: number[][] }) {
  return (
    <g fill="currentColor" stroke="none">
      {points.map(([x, y, r], i) => (
        <path
          key={i}
          transform={'translate(' + x + ' ' + y + ') scale(' + r / 10 + ')'}
          d="M0-12C1-3 3-1 10 0 3 1 1 3 0 12-1 3-3 1-10 0-3-1-1-3 0-12Z"
        />
      ))}
    </g>
  );
}

function DialDrawing({ active }: { active: number }) {
  // The missing arc between September and the first sessions keeps the path open.
  return (
    <svg
      className="skyChart"
      viewBox="0 0 700 600"
      aria-hidden="true"
      fill="none"
      stroke="currentColor"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <g transform="translate(350 300)">
        <DustRing />
        <g className="dialMeasures">
          <circle r="228" />
          {Array.from({ length: 120 }, (_, i) => (
            <path
              key={i}
              transform={'rotate(' + i * 3 + ')'}
              strokeWidth={i % 5 === 0 ? 1.7 : 1}
              d={'M0 -228v' + (i % 10 === 0 ? 18 : i % 5 === 0 ? 11 : 5)}
            />
          ))}
        </g>
        <circle r="168" strokeDasharray="1 7" className="dialGuide" strokeWidth="2" />
        <path d="M-179.27 103.5 A207 207 0 0 1 179.27 -103.5" strokeWidth="2.1" />
        <path d="M179.27 -103.5 A207 207 0 0 1 0 207" strokeWidth="2.1" strokeDasharray="5 8" />
        <g className="sight" style={{ transform: 'rotate(' + (240 + 60 * active) + 'deg)' }}>
          <path
            d="M-5-164L0-170L5-164Z"
            fill="currentColor"
            paintOrder="stroke"
            stroke="var(--pg)"
            strokeWidth="5"
          />
        </g>
      </g>
      <Glints
        points={[
          [102, 95, 8],
          [148, 115, 4],
          [274, 182, 7],
          [221, 290, 5],
          [500, 152, 5],
          [461, 236, 10],
          [413, 409, 6],
          [248, 395, 9],
          [434, 175, 3],
          [604, 308, 7],
          [77, 312, 4],
          [157, 508, 7],
          [568, 481, 8],
          [584, 459, 4],
        ]}
      />
    </svg>
  );
}

export default function OurStory({ dark }: { dark: boolean }) {
  const [active, select] = useState(now);
  const section = useRef<HTMLElement>(null);
  const stage = stages[active];

  useEffect(() => {
    if (location.hash === '#our-story') {
      section.current?.scrollIntoView({ block: 'center' });
    }
  }, []);

  function navigate(event: React.KeyboardEvent<HTMLButtonElement>, i: number) {
    const next = new Map([
      ['ArrowRight', i + 1],
      ['ArrowLeft', i - 1],
      ['Home', 0],
      ['End', stages.length - 1],
    ]).get(event.key);
    if (next === undefined) return;
    event.preventDefault();
    if (!stages[next]) return;
    select(next);
    section.current
      ?.querySelector<HTMLButtonElement>('[data-phase="' + next + '"]')
      ?.focus({ preventScroll: true });
  }
  return (
    <section id="our-story" className="landingOrbit" aria-labelledby="our-story-title" ref={section}>
      <h2 id="our-story-title">The story so far</h2>
      <div className="dialMap" role="group" aria-label="Choose a milestone around the orbit">
        <DialDrawing active={active} />
        <div className="dialCrew" key={stage.id}>
          <CrewIllustration character={'star-crew:' + stage.character} />
        </div>
        {stages.map(({ id, date, name, point: [x, y] }, i) => (
          <button
            key={id}
            type="button"
            className="skyPoint"
            aria-label={date + (i === now ? ' · Now' : '') + ' · ' + name}
            aria-pressed={i === active}
            data-phase={i}
            style={{ left: (x / 700) * 100 + '%', top: (y / 600) * 100 + '%' }}
            onClick={() => select(i)}
            onKeyDown={(event) => navigate(event, i)}
          >
            <svg className="pointIcon" viewBox="0 0 52 52" aria-hidden="true">
              <path d="M24.1 4.7Q26 1.6 27.8 5L34 17l13 2q3.7.6.9 3.5L38.5 32l2.2 13.1q.5 3.7-2.9 2L26 40.8 14 47q-3.1 1.7-2.7-1.6L13.5 32 4 22.7Q1 19.5 5.1 19L18 17Z" />
            </svg>
            <span className="skyLabel">
              {date}
              {i === now && (
                <span className="skyNow">
                  <span> · </span>Now
                </span>
              )}
            </span>
          </button>
        ))}
      </div>
      <div className="dialNotes">
        <div className="phaseText" aria-live="polite" aria-atomic="true">
          <div key={stage.id} className="changedText">
            <div className="phaseYear">
              {stage.date}
              {active === now && <span className="nowTag">Now</span>}
            </div>
            <h3>{stage.title}</h3>
            <p>{stage.copy}</p>
          </div>
        </div>
        <div className="skyControls">
          <div className="storyArrows">
            <button
              type="button"
              aria-label="Previous phase"
              disabled={active === 0}
              onClick={() => select(active - 1)}
            >
              <ArrowLeft />
            </button>
            <button
              type="button"
              aria-label="Next phase"
              disabled={active === stages.length - 1}
              onClick={() => select(active + 1)}
            >
              <ArrowRight />
            </button>
          </div>
          <a className="storyResearch" href={publicHref('/research', dark)}>
            Explore our research <ArrowUpRight size={18} />
          </a>
        </div>
      </div>
    </section>
  );
}
