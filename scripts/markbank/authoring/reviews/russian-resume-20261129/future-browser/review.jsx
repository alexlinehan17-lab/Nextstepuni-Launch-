import React from 'react';
import { createRoot } from 'react-dom/client';
import SessionScreen from '../../../../../../components/MarkBank/SessionScreen';
import REVIEWED_CARDS from '../replay-inputs/approved-runtime-targets.json';
import { loadAtlasModel } from '../../../../../../components/PaperTrail/atlasModel';
import '../../../../../../index.css';

const params = new URLSearchParams(location.search);
document.documentElement.classList.toggle('dark', params.get('theme') === 'dark');
const card = REVIEWED_CARDS.find(c => c.id === params.get('card'));
if (!card) throw new Error('Unknown review card');
window.reviewGrades = [];
loadAtlasModel('russian').then(() => createRoot(document.getElementById('root')).render(
  <SessionScreen paperLayout cards={[card]} subjectLabel="Russian"
    onGrade={result => window.reviewGrades.push(result)} onFinish={() => {}} onExit={() => {}} />
));
