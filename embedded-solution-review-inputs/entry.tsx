import React from 'react';
import { createRoot } from 'react-dom/client';
import '../index.css';
import StudioSitting from '../components/ListeningStudio/StudioSitting';
import { listeningSittings } from '../components/ListeningStudio/model';
import { CARDS as HIGHER } from '../components/MarkBank/cards/music/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/music/ordinary';
import type { SessionCardResult } from '../components/MarkBank/SessionScreen';
const query = new URLSearchParams(location.search);
document.documentElement.classList.toggle('dark', query.get('theme') === 'dark');
if (window.frameElement?.getAttribute('data-app-preview') === 'mobile') {
  document.documentElement.style.setProperty('--safe-top', '59px');
  document.documentElement.style.setProperty('--safe-bottom', '34px');
}
const card = [...HIGHER, ...ORDINARY].find(card => card.id === query.get('card'));
if (!card) throw new Error('Exact reviewed Music card missing');
const sitting = listeningSittings([card])[0];
Object.assign(window, { __solutionReview: { grades: [] as SessionCardResult[], card } });
createRoot(document.getElementById('root')!).render(<StudioSitting subjectLabel="Music" sittingLabel={sitting.title}
  section={sitting.sections[0]} onGrade={result => { (window as unknown as { __solutionReview: { grades: SessionCardResult[] } }).__solutionReview.grades.push(result); }} onClose={() => {}}
/>);
