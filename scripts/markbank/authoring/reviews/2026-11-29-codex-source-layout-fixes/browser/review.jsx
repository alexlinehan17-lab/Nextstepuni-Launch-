import React from 'react';
import { createRoot } from 'react-dom/client';
import SessionScreen from '../../../components/MarkBank/SessionScreen';
import { loadAtlasModel } from '../../../components/PaperTrail/atlasModel';
import cards from './cards.json';
import '../../../index.css';

const params = new URLSearchParams(location.search);
document.documentElement.classList.toggle('dark', params.get('theme') === 'dark');
const card = cards.find(c => c.id === params.get('card'));
if (!card) throw new Error('Unknown source-review card');
loadAtlasModel(card.subjectId).then(() => createRoot(document.getElementById('root')).render(
  <SessionScreen paperLayout cards={[card]} subjectLabel={card.subjectId === 'russian' ? 'Russian' : 'Link Modules'}
    onGrade={() => {}} onFinish={() => {}} onExit={() => {}} />
));
