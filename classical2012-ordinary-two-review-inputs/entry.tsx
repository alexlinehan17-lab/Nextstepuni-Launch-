import React from 'react';
import { createRoot } from 'react-dom/client';
import '../index.css';
import '../components/study/quiz/study-quiz.css';
import SessionScreen, { type SessionCardResult } from '../components/MarkBank/SessionScreen';
import type { SecCard } from '../types/markBank';
import generated from './cards.json';

// Isolated reviewed source proposals in the exact current component. No runtime import or writes.
const query = new URLSearchParams(location.search);
const study = query.get('flow') === 'study';
document.documentElement.classList.toggle('dark', query.get('theme') === 'dark');
if (window.frameElement?.getAttribute('data-app-preview') === 'mobile') {
  document.documentElement.style.setProperty('--safe-top', '59px');
  document.documentElement.style.setProperty('--safe-bottom', '34px');
}
const expected = (generated as SecCard[]).find(card => card.id === query.get('card'));
if (!expected) throw new Error('Review fixture missing');
const card = expected;
const observed = { card, grades: [] as SessionCardResult[], finishes: [] as SessionCardResult[][] };
Object.assign(window, { __conditionalReview: observed });
createRoot(document.getElementById('root')!).render(<SessionScreen
  paperLayout cards={[card]} subjectLabel="Classical Studies"
  onGrade={result => { observed.grades.push(result); }}
  onFinish={results => { observed.finishes.push(results); }} onExit={() => {}}
  studyReview={study ? { banner: null, barOver: 'Session review', topicTitle: () => 'Classical Studies', onCue: () => {}, onResponse: () => {} } : undefined}
/>);
