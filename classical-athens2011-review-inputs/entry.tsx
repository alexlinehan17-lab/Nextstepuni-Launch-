import React from 'react';
import { createRoot } from 'react-dom/client';
import '../index.css';
import '../components/study/quiz/study-quiz.css';
import SessionScreen, { type SessionCardResult } from '../components/MarkBank/SessionScreen';
import type { SecCard } from '../types/markBank';
import generated from './cards.json';

// Exact proposed source objects through the canonical compiler. No account or writes.
const query = new URLSearchParams(location.search);
const study = query.get('flow') === 'study';
document.documentElement.classList.toggle('dark', query.get('theme') === 'dark');
if (window.frameElement?.getAttribute('data-app-preview') === 'mobile') {
  document.documentElement.style.setProperty('--safe-top', '59px');
  document.documentElement.style.setProperty('--safe-bottom', '34px');
}
const card = (generated as SecCard[]).find(card => card.id === query.get('card'));
if (!card) throw new Error('Exact reviewed Classical card missing');
const observed = { card, grades: [] as SessionCardResult[], finishes: [] as SessionCardResult[][] };
Object.assign(window, { __classicalAthens2011Review: observed });
createRoot(document.getElementById('root')!).render(<SessionScreen
  paperLayout cards={[card]} subjectLabel="Classical Studies"
  onGrade={result => { observed.grades.push(result); }}
  onFinish={results => { observed.finishes.push(results); }} onExit={() => {}}
  studyReview={study ? { banner: null, barOver: 'Session review', topicTitle: () => 'Classical Studies', onCue: () => {}, onResponse: () => {} } : undefined}
/>);
