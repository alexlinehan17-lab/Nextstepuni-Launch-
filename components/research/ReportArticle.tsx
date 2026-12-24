import React, { lazy, Suspense, useEffect, useState } from 'react';
import { ReportOpening, Stardust } from './ReportKit';

// Readers can start reading while the larger data and chart modules arrive.
const Dropout = lazy(() => import('./Dropout'));
const Ambition = lazy(() => import('./Ambition'));
const Choice = lazy(() => import('./Choice'));

const reports = {
  'the-dropout-equation': {
    className: 'drop',
    topic: 'Irish higher education　 ·　 December 2026',
    title: <>The dropout<br />equation</>,
    deck: 'In an Irish survey, 63% of students who considered leaving mainly because of money would still recommend their college. What would help them stay?',
    art: 'reach.png',
  },
  'the-geography-of-ambition': {
    className: 'ch ambition',
    topic: 'Irish education  ·  December 2026',
    title: <>The geography<br />of ambition</>,
    deck: 'Two students can earn the same points and put different courses first. In Ireland, one clue lies in the distance from the school gate.',
    art: 'flight.png',
  },
  'the-choice-you-never-had': {
    className: 'ch',
    topic: 'Leaving Cert subjects  ·  December 2026',
    title: <>The Choice<br />You Never Had</>,
    deck: 'Eight subjects. Four choices. A single timetable can turn 70 possible combinations into 16.',
    art: 'timetable.png',
  },
};

function PendingSections() {
  const [show, setShow] = useState(false);
  useEffect(() => {
    const timer = window.setTimeout(() => setShow(true), 300);
    return () => window.clearTimeout(timer);
  }, []);
  return (
    <div className="report-pending" role="status" aria-label="Opening report sections">
      {show && <div aria-hidden="true"><i /><i /><i /></div>}
    </div>
  );
}

export function ReportArticle({ view, dark }: { view: keyof typeof reports; dark: boolean }) {
  const { className, topic, title, deck, art } = reports[view];
  return (
    <article className={`report-kit ${className}`}>
      <ReportOpening
        topic={topic}
        title={title}
        deck={deck}
        art={`/assets/research/${view}/${art}`}
        orbit={view === 'the-dropout-equation' ? <Stardust dark={dark} /> : undefined}
      />
      <Suspense fallback={<PendingSections />}>
        {view === 'the-dropout-equation' ? <Dropout dark={dark} /> :
          view === 'the-choice-you-never-had' ? <Choice /> : <Ambition />}
      </Suspense>
    </article>
  );
}
