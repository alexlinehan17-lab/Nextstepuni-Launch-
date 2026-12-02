import React from 'react';
import { createRoot } from 'react-dom/client';
import { MotionConfig } from 'framer-motion';
import './index.css';
import SessionScreen from './components/MarkBank/SessionScreen';
import { SUBJECTS } from './components/MarkBank/deck';
const params = new URLSearchParams(location.search);
const subject = params.get('subject') || 'construction-studies';
const level = params.get('level') || 'higher';
const id = params.get('card') || 'cons-2012-hl-q5-c';
document.documentElement.classList.toggle('dark', params.get('dark') === '1');
if (window.frameElement?.getAttribute('data-app-preview') === 'mobile') {
 document.documentElement.style.setProperty('--safe-top', '59px');
 document.documentElement.style.setProperty('--safe-bottom', '34px');
}
const loaders = import.meta.glob('./components/MarkBank/cards/*/*.ts');
const loader = loaders[`./components/MarkBank/cards/${subject}/${level}.ts`];
if (!loader) throw new Error('Unknown subject/level');
const module = await loader() as { CARDS: import('./types/markBank').SecCard[] };
const card = module.CARDS.find(card => card.id === id);
if (!card) throw new Error('Unknown card: '+id);
Object.assign(window, { __readerReviewCard: card });
createRoot(document.getElementById('root')!).render(<MotionConfig reducedMotion="always"><SessionScreen cards={[card]} subjectLabel={SUBJECTS.find(item => item.id === subject)?.title || subject} paperLayout onGrade={()=>{}} onExit={()=>{}} onFinish={()=>{}} /></MotionConfig>);
