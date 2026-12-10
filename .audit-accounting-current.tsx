import React from 'react';
import { createRoot } from 'react-dom/client';
import './index.css';
import SessionScreen from './components/MarkBank/SessionScreen';
import { loadCards } from './components/MarkBank/deck';
import type { SecCard } from './types/markBank';

const params = new URLSearchParams(location.search);
const id = params.get('card');
if (!id?.startsWith('acc-')) throw new Error('An exact Accounting review ID is required');
document.documentElement.classList.toggle('dark', params.get('dark') === '1');
const reviewWindow = window as Window & {
  auditGrades: unknown[]; auditFinishes: unknown[]; auditCard?: SecCard;
};
reviewWindow.auditGrades = [];
reviewWindow.auditFinishes = [];
// Use the same loader as the app, including its generated picture cuts.
const cards = await loadCards('accounting', id.includes('-ol-') ? 'ordinary' : 'higher');
const card = cards.find(candidate => candidate.id === id);
if (!card) throw new Error(`Missing review card ${id}`);
reviewWindow.auditCard = card;
createRoot(document.getElementById('root')!).render(
  <SessionScreen paperLayout cards={[card]} subjectLabel="Accounting"
    onGrade={result => { reviewWindow.auditGrades.push(result); }}
    onFinish={result => { reviewWindow.auditFinishes.push(result); }}
    onExit={() => {}} />,
);
