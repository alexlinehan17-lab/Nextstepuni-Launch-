import React from 'react';
import {createRoot} from 'react-dom/client';
import './index.css';
import SessionScreen from './components/MarkBank/SessionScreen';
const params = new URLSearchParams(location.search);
const id=params.get('card') || 'maths-2026-hl-p2-q1-a';
if(params.get('dark'))document.documentElement.classList.add('dark');
const families = [
  {prefix:'maths-',load:()=>Promise.all([import('./components/MarkBank/cards/maths/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/maths/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'am-',load:()=>Promise.all([import('./components/MarkBank/cards/applied-maths/reviewed').then(m=>m.REVIEWED_CARDS)]).then(decks=>decks.flat())},
  {prefix:'agsci-',load:()=>Promise.all([import('./components/MarkBank/cards/agricultural-science/higher').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'chem-',load:()=>Promise.all([import('./components/MarkBank/cards/chemistry/higher').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'bio-',load:()=>Promise.all([import('./components/MarkBank/cards/biology/higher').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'agr-',load:()=>Promise.all([import('./components/MarkBank/cards/ancient-greek/higher').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'phys-',load:()=>Promise.all([import('./components/MarkBank/cards/physics/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'acc-',load:()=>Promise.all([import('./components/MarkBank/cards/accounting/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/accounting/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'bus-',load:()=>Promise.all([import('./components/MarkBank/cards/business/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/business/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'cs-',load:()=>Promise.all([import('./components/MarkBank/cards/computer-science/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/computer-science/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'hist-',load:()=>Promise.all([import('./components/MarkBank/cards/history/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/history/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'eng-',load:()=>Promise.all([import('./components/MarkBank/cards/engineering/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/engineering/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'he-',load:()=>Promise.all([import('./components/MarkBank/cards/home-economics/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/home-economics/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'fr-',load:()=>Promise.all([import('./components/MarkBank/cards/french/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/french/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'dcg-',load:()=>Promise.all([import('./components/MarkBank/cards/dcg/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/dcg/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'con-',load:()=>Promise.all([import('./components/MarkBank/cards/construction-studies/higher').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'econ-',load:()=>Promise.all([import('./components/MarkBank/cards/economics/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'geography-',load:()=>Promise.all([import('./components/MarkBank/cards/geography/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/geography/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
 ];
const root=createRoot(document.getElementById('root')!);
const family=families.find(item=>id.startsWith(item.prefix));
if(!family) throw new Error(`Unknown review card ${id}`);
family.load().then(cards=>{
  const card=cards.find(c=>c.id===id);
  if(!card) throw new Error(`Missing review card ${id}`);
  root.render(<SessionScreen paperLayout cards={[card]} subjectLabel={card.subjectId} onGrade={()=>{}} onExit={()=>{}} onFinish={()=>{}}/>);
});
