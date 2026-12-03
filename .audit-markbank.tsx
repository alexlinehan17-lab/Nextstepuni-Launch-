import React from 'react';
import {createRoot} from 'react-dom/client';
import './index.css';
import SessionScreen from './components/MarkBank/SessionScreen';
import type { SecQuestionCard, SecCard, SecRubricCard } from './types/markBank';
const params = new URLSearchParams(location.search);
const id=params.get('card') || 'maths-2026-hl-p2-q1-a';
if(params.get('dark'))document.documentElement.classList.add('dark');
const families = [
  {prefix:'politics-',load:()=>Promise.all([import('./components/MarkBank/cards/politics-and-society/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/politics-and-society/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'lcvp-',load:()=>import('./components/MarkBank/cards/lcvp/common').then(m=>m.CARDS)},
  {prefix:'ara-',load:()=>Promise.all([import('./scripts/markbank/audit-20261130/arabic-grid-review.json').then(m=>[m.default.card as SecCard]),import('./components/MarkBank/cards/arabic/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'maths-',load:()=>Promise.all([import('./components/MarkBank/cards/maths/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/maths/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'am-',load:()=>Promise.all([import('./components/MarkBank/cards/applied-maths/reviewed').then(m=>m.REVIEWED_CARDS)]).then(decks=>decks.flat())},
  {prefix:'agsci-',load:()=>Promise.all([import('./components/MarkBank/cards/agricultural-science/higher').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'chem-',load:()=>Promise.all([import('./components/MarkBank/cards/chemistry/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/chemistry/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'bio-',load:()=>Promise.all([import('./components/MarkBank/cards/biology/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/biology/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'agr-',load:()=>Promise.all([import('./components/MarkBank/cards/ancient-greek/higher').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'phys-',load:()=>Promise.all([import('./components/MarkBank/cards/physics/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/physics/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'acc-',load:()=>Promise.all([import('./components/MarkBank/cards/accounting/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/accounting/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'bus-',load:()=>Promise.all([import('./components/MarkBank/cards/business/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/business/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'cs-',load:()=>Promise.all([import('./components/MarkBank/cards/computer-science/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/computer-science/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'hist-',load:()=>Promise.all([import('./components/MarkBank/cards/history/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/history/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'eng-',load:()=>Promise.all([import('./components/MarkBank/cards/engineering/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/engineering/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'he-',load:()=>Promise.all([import('./components/MarkBank/cards/home-economics/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/home-economics/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'fr-',load:()=>Promise.all([import('./components/MarkBank/cards/french/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/french/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'dcg-',load:()=>Promise.all([import('./components/MarkBank/cards/dcg/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/dcg/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'cons-',load:()=>Promise.all([import('./components/MarkBank/cards/construction-studies/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/construction-studies/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'econ-',load:()=>Promise.all([import('./components/MarkBank/cards/economics/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
  {prefix:'geography-',load:()=>Promise.all([import('./components/MarkBank/cards/geography/higher').then(m=>m.CARDS),import('./components/MarkBank/cards/geography/ordinary').then(m=>m.CARDS)]).then(decks=>decks.flat())},
 ];
const root=createRoot(document.getElementById('root')!);
const reviewWindow = window as Window & { auditGrades: unknown[]; auditFinishes: unknown[]; auditCard?: SecCard };
reviewWindow.auditGrades = []; reviewWindow.auditFinishes = [];
const onGrade = (result: unknown) => { reviewWindow.auditGrades.push(result); };
const onFinish = (result: unknown) => { reviewWindow.auditFinishes.push(result); };
// Explicitly synthetic media fixture: checks browser states, not an exam source.
if (id === 'fixture-numeric-parts' || id === 'fixture-mixed-marks') {
  const mixed = id === 'fixture-mixed-marks';
  const card: SecQuestionCard = { id, source: 'sec', kind: 'question', subjectId: 'classical-studies', year: 2026,
    level: 'higher', section: 'A', paperFileid: null, topicId: 'fixture', conceptId: 'fixture', specVersion: 'fixture',
    questionRef: 'Synthetic marking controls', questionText: 'Synthetic check of component marking instructions.',
    schemeCitation: 'Browser test fixture', totalMarks: mixed ? 10 : 8, tariffModel: { kind: 'fixed' },
    rows: [...(mixed ? [{ id: 'named', kind: 'point' as const, verbatim: 'Named feature', marks: 2 }] : []),
      { id: 'parts', kind: 'criterion', verbatim: 'Response quality', marks: 8, permittedMarks: [0,2,4,6,8], parts: [
        { id: 'first', verbatim: 'First component', marks: 4, permittedMarks: [0,2,4] },
        { id: 'second', verbatim: 'Second component', marks: 4, permittedMarks: [0,2,4] },
      ] }], qa: { gates: [], humanReviewedBy: 'fixture', humanReviewedAt: '2026-12-02' } };
  root.render(<SessionScreen paperLayout cards={[card]} subjectLabel="Browser test fixture" onGrade={onGrade} onExit={()=>{}} onFinish={onFinish}/>);
} else if (id === 'fixture-counted-grid') {
  const card = { id, source: 'sec', kind: 'rubric', subjectId: 'music', year: 2026, level: 'higher', section: 'B',
    paperFileid: null, topicId: 'fixture', conceptId: 'fixture', specVersion: 'fixture', questionRef: 'Synthetic counted response',
    questionText: 'Synthetic item count for shared-control review.', schemeCitation: 'Browser test fixture', totalMarks: 16,
    rubric: { system: 'french', taskRequirements: [], criteria: [{ id: 'notes', label: 'Bass notes', maxMarks: 16,
      permittedMarks: [0,2,4,6,8,10,12,14,16], guidance: [], counted: { items: 8, rate: 2 } }], markingGuideNote: '' },
    qa: { gates: [], humanReviewedBy: 'fixture', humanReviewedAt: '2026-12-02' } } as SecRubricCard;
  root.render(<SessionScreen paperLayout cards={[card]} subjectLabel="Browser test fixture" onGrade={onGrade} onExit={()=>{}} onFinish={onFinish}/>);
} else if (id === 'fixture-open-answers') {
  const card: SecQuestionCard = { id, source: 'sec', kind: 'question', subjectId: 'classical-studies', year: 2026,
    level: 'higher', section: 'A', paperFileid: null, topicId: 'fixture', conceptId: 'fixture', specVersion: 'fixture',
    questionRef: 'Synthetic response check', stem: 'Read the two extracts.\n\nText A\n\nFirst paragraph.\n\nText B\n\nSecond paragraph.',
    questionText: 'Give three different valid answers.', schemeCitation: 'Browser test fixture', totalMarks: 10,
    tariffModel: { kind: 'fixed' }, rows: [{ id: 'examples', kind: 'anyN', verbatim: 'Illustrative answers', marks: 10, openList: true,
      group: { claimMax: 3, perOption: 4, perOptionSteps: [4, 3, 3], options: ['Example A', 'Example B', 'Example C', 'Example D'] } }],
    qa: { gates: [], humanReviewedBy: 'fixture', humanReviewedAt: '2026-12-02' } };
  root.render(<SessionScreen paperLayout cards={[card]} subjectLabel="Browser test fixture" onGrade={onGrade} onExit={()=>{}} onFinish={onFinish}/>);
} else if (id.startsWith('fixture-media-')) {
  const kind = id.endsWith('video') ? 'video' : 'audio';
  const source = { kind: `source-${kind}`, label: 'Synthetic recording check', title: 'Synthetic recording check',
    playbackUrl: `/__audit_media__/${kind}.wav`, canonicalUrl: `/__audit_media__/${kind}.wav`,
    secFileid: `${kind}.wav`, attribution: 'Browser test fixture', presentationNote: 'Synthetic media for failure and recovery review.' };
  const card = { id, source: 'sec', kind: 'question', subjectId: 'japanese', year: 2026, level: 'higher', section: 'A',
    paperFileid: null, topicId: 'fixture', conceptId: 'fixture', specVersion: 'fixture', questionRef: 'Synthetic task',
    questionText: 'Synthetic recording-dependent prompt.', schemeCitation: 'Browser test fixture', totalMarks: 2,
    tariffModel: { kind: 'fixed' }, rows: [{ id: 'answer', kind: 'point', verbatim: 'Synthetic answer', marks: 2 }],
    qa: { gates: [], humanReviewedBy: 'fixture', humanReviewedAt: '2026-12-02' },
    [kind === 'audio' ? 'audioMaterial' : 'videoMaterial']: source } as SecQuestionCard;
  root.render(<SessionScreen paperLayout cards={[card]} subjectLabel="Browser test fixture" onGrade={onGrade} onExit={()=>{}} onFinish={onFinish}/>);
} else {
const family=families.find(item=>id.startsWith(item.prefix));
if(!family) throw new Error(`Unknown review card ${id}`);
family.load().then(cards=>{
  const card=cards.find(c=>c.id===id);
  if(!card) throw new Error(`Missing review card ${id}`);
  reviewWindow.auditCard = card;
  root.render(<SessionScreen paperLayout cards={[card]} subjectLabel={card.subjectId} studyReview={params.get('study') ? { banner: null, topicTitle: () => card.subjectId, onCue: () => {}, onResponse: () => {} } : undefined} onGrade={onGrade} onExit={()=>{}} onFinish={onFinish}/>);
});

}
