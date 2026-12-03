import React from 'react';
import { createRoot } from 'react-dom/client';
import '../index.css';
import StudioSitting from '../components/ListeningStudio/StudioSitting';
import { listeningSittings } from '../components/ListeningStudio/model';
import { CARDS } from '../components/MarkBank/cards/music/higher';
import type { SessionCardResult } from '../components/MarkBank/SessionScreen';

const query = new URLSearchParams(location.search);
document.documentElement.classList.toggle('dark', query.get('theme') === 'dark');
if (window.frameElement?.getAttribute('data-app-preview') === 'mobile') {
  document.documentElement.style.setProperty('--safe-top', '59px');
  document.documentElement.style.setProperty('--safe-bottom', '34px');
}
const paper = listeningSittings(CARDS).find(sitting => sitting.year === 2025 && !sitting.deferred)!;
const section = structuredClone(paper.sections[4]);
if (query.get('fixture') === 'components') {
  // Explicit synthetic assessment fixture; never authored examination content.
  const fusion = section.cards.find(card => card.id === 'mus-2025-hl-l-q5-a-f')!;
  if (fusion.kind !== 'question') throw new Error('Missing Music question');
  fusion.rows = [
    { id: 'first', kind: 'criterion', verbatim: 'Synthetic first component', marks: 2, permittedMarks: [0, 1, 2] },
    { id: 'second', kind: 'criterion', verbatim: 'Synthetic second component', marks: 2, permittedMarks: [0, 1, 2] },
  ];
  section.extracts = section.extracts.map(extract => ({ ...extract, cards: extract.cards.map(card => card.id === fusion.id ? fusion : card) }));
}
const observed = { grades: [] as SessionCardResult[], cards: section.cards, closed: 0 };
Object.assign(window, { __studioReview: observed });
createRoot(document.getElementById('root')!).render(<StudioSitting
  subjectLabel="Music" sittingLabel={paper.title} section={section}
  onGrade={result => { observed.grades.push(result); }} onClose={() => { observed.closed++; }}
/>);
