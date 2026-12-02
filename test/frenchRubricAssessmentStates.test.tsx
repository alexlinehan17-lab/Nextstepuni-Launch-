import React, { useState } from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import FrenchRubricPanel from '../components/MarkBank/FrenchRubricPanel';
import { frenchMarks, frenchScoreId, frenchShortId, type FrenchScores } from '../components/MarkBank/frenchRubric';
import type { FrenchCriterion, FrenchRubric, SecRubricCard } from '../types/markBank';
afterEach(cleanup);
type Grid = SecRubricCard & { rubric: FrenchRubric };
const criterion=(id:string,maxMarks:number):FrenchCriterion=>({id,label:id,maxMarks,permittedMarks:Array.from({length:maxMarks+1},(_,i)=>i),guidance:[]});
// Synthetic contracts for the shared Arabic/French/Music marking-grid control.
const grid=(criteria:FrenchCriterion[]):Grid=>({id:'synthetic-grid',subjectId:'arabic',totalMarks:criteria.reduce((n,c)=>n+c.maxMarks,0),rubric:{system:'french',taskRequirements:[],criteria,markingGuideNote:''}} as unknown as Grid);
function Harness({card}:{card:Grid}) {const [scores,setScores]=useState<FrenchScores>({});return <><FrenchRubricPanel card={card} scores={scores} onScore={(id,mark)=>setScores(old=>({...old,[id]:mark}))}/><output aria-label="Saved marks">{frenchMarks(card,scores)}</output></>;}
describe('shared marking grids distinguish untouched from an explicit zero',()=>{
 it('starts every short strip unselected, then accepts zero or a published positive mark',()=>{
  render(<Harness card={grid([criterion('Content',6),criterion('Accuracy',5)])}/>);
  expect(screen.queryAllByRole('button',{pressed:true})).toHaveLength(0);
  expect(screen.getByLabelText('No marks selected')).toHaveTextContent('— / 11');
  fireEvent.click(screen.getByRole('button',{name:'Set Content to 0 marks'}));
  expect(screen.queryByLabelText('No marks selected')).not.toBeInTheDocument();
  expect(screen.getByText('0 / 11')).toBeInTheDocument();
  expect(screen.getByRole('button',{name:'Set Content to 0 marks'})).toHaveAttribute('aria-pressed','true');
  expect(within(screen.getByRole('group',{name:'Accuracy mark'})).queryAllByRole('button',{pressed:true})).toHaveLength(0);
  fireEvent.click(screen.getByRole('button',{name:'Set Content to 4 marks'}));
  expect(screen.getByRole('button',{name:'Set Content to 0 marks'})).toHaveAttribute('aria-pressed','false');
  expect(screen.getByLabelText('Saved marks')).toHaveTextContent('4');
  expect(screen.getByText('4 / 11')).toBeInTheDocument();
 });
 it('shows no slider placement until input and offers an explicit zero without moving the thumb',()=>{
  render(<Harness card={grid([criterion('Communication',24)])}/>);
  const slider=screen.getByRole('slider',{name:'Communication mark'});
  expect(slider).toHaveAttribute('aria-valuetext','No mark selected');
  expect(screen.getByText('No mark selected')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button',{name:'Set Communication to 0 marks'}));
  expect(slider).toHaveAttribute('aria-valuetext','0 marks');
  expect(screen.getByRole('button',{name:'Set Communication to 0 marks'})).toHaveAttribute('aria-pressed','true');
  fireEvent.change(slider,{target:{value:'19'}});
  expect(screen.getByLabelText('Saved marks')).toHaveTextContent('19');
 });
 it('distinguishes an untouched item count, explicitly selected zero, and a count at the published rate',()=>{
  const counted={...criterion('Bass notes',16),permittedMarks:[0,2,4,6,8,10,12,14,16],counted:{items:8,rate:2}};
  render(<Harness card={grid([counted])}/>);
  const slider=screen.getByRole('slider',{name:'Number of items right, out of 8'});
  expect(slider).toHaveAttribute('aria-valuetext','No count selected');
  fireEvent.click(screen.getByRole('button',{name:'Set Bass notes to 0 marks'}));
  expect(screen.getByText('0 of 8')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button',{name:'One more item right'}));
  expect(screen.getByText('1 of 8')).toBeInTheDocument();
  expect(screen.getByLabelText('Saved marks')).toHaveTextContent('2');
 });
 it('leaves a gated criterion unselected while retaining the published zero-when-zero rule',()=>{
  const card=grid([criterion('Content',6),{...criterion('Language',5),zeroWhenZero:'Content'}]);
  const scores={[frenchScoreId('Content')]:0,[frenchScoreId('Language')]:5};
  render(<FrenchRubricPanel card={card} scores={scores} onScore={()=>undefined}/>);
  const language=screen.getByRole('group',{name:'Language mark'});
  expect(within(language).queryAllByRole('button',{pressed:true})).toHaveLength(0);
  expect(within(language).getAllByRole('button').every(b=>(b as HTMLButtonElement).disabled)).toBe(true);
  expect(frenchMarks(card,scores)).toBe(0);
 });
 it('never paints a stale higher-scale placement as a deliberately selected zero',()=>{
  const c={...criterion('Language',15),lowerScale:{label:'Lower',maxMarks:10,permittedMarks:Array.from({length:11},(_,i)=>i),bands:[],contentCriteria:[],wordsUnder:140,rule:'Synthetic lower scale rule'}};
  const card=grid([c]);const scores={[frenchScoreId('Language')]:15,[frenchShortId('Language')]:1};
  render(<FrenchRubricPanel card={card} scores={scores} onScore={()=>undefined}/>);
  expect(within(screen.getByRole('group',{name:'Language mark'})).queryAllByRole('button',{pressed:true})).toHaveLength(0);
  expect(frenchMarks(card,scores)).toBe(0);
 });
});
