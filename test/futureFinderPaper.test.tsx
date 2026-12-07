import React from 'react';
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';
import FutureFinderPaper, { FUTURE_FINDER_ADVANCE_MS } from '../components/FutureFinderPaper';
import { computeAnalysis } from '../components/futureFinderAnalysis';
import type { FutureFinderRevampedState } from '../hooks/useFutureFinderRevamped';
import type { StudentSubjectProfile } from '../components/subjectData';
const state = vi.hoisted(() => ({ saved: null as FutureFinderRevampedState | null, persist: vi.fn(), reset: vi.fn() }));
vi.mock('../hooks/useFutureFinderRevamped', () => ({useFutureFinderRevamped:()=>({...state,isLoaded:true})}));
const profile: StudentSubjectProfile = {subjects:[{subjectName:'Mathematics',level:'higher',targetGrade:'H1'}],examStartDate:'2027-06-09',restDays:[],createdAt:'',updatedAt:''};
beforeEach(()=>{state.saved=null;state.persist.mockClear();Element.prototype.scrollIntoView=vi.fn();});
afterEach(()=>{cleanup();vi.useRealTimers();});

test('the focus flow saves the final answer, values, and actual ranked results', () => {
  vi.useFakeTimers();
  render(<FutureFinderPaper uid="student-test" profile={profile}/>);
  fireEvent.click(screen.getByRole('radio',{name:/Quick discovery/}));
  fireEvent.click(screen.getByRole('button',{name:'Let’s explore'}));
  // An answer is chosen (ink outline and tick) and the next question follows by itself (Alex,
  // 7 Dec 2026); the answers, the scoring and what is saved are as before.
  for(let i=0;i<42;i++) {
    const scale = document.querySelector('.ff7-answers')!;
    fireEvent.click(within(scale as HTMLElement).getAllByRole('radio')[3]);
    expect(within(scale as HTMLElement).getAllByRole('radio')[3]).toHaveAttribute('aria-checked','true');
    expect(screen.queryByText('Keep this answer')).not.toBeInTheDocument();
    act(()=>{vi.advanceTimersByTime(FUTURE_FINDER_ADVANCE_MS);});
  }
  expect(state.persist).toHaveBeenCalledOnce();
  const saved = state.persist.mock.calls[0][0] as FutureFinderRevampedState;
  expect(Object.keys(saved.responses)).toHaveLength(30);
  expect(Object.keys(saved.valueResponses)).toHaveLength(12);
  expect(Object.values(saved.valueResponses)).toEqual(Array(12).fill(4));
  expect(saved.topMatches).toEqual(computeAnalysis(saved.responses,saved.valueResponses,125,['Mathematics']).shown.slice(0,10).map(item=>item.course.code));
  expect(saved.picks).toEqual([]);
});

test('saved results restore, expose all course facts, and preserve answers when bookmarking', () => {
  state.saved={length:'quick',responses:{R1:4,I1:5},valueResponses:{},completedAt:'2026-09-28',updatedAt:'2026-09-28',picks:[],rankingVersion:2};
  render(<FutureFinderPaper profile={profile} uid="student-test"/>);
  const course = document.querySelector('.ff-course')! as HTMLElement;
  fireEvent.click(within(course).getByRole('button',{name:'Save'}));
  expect(state.persist.mock.lastCall?.[0]).toMatchObject({responses:state.saved.responses,valueResponses:{},picks:[expect.any(String)]});
  // Area 7a: the course's name opens it (the board drops the second "Explore" button).
  fireEvent.click(within(course).getByRole('button',{name:/^Explore /}));
  const dialog = screen.getByRole('dialog');
  for(const label of ['Region','Salary band','Duration','Typical entry','Why it appears here','Possible paths']) expect(within(dialog).getByText(label)).toBeInTheDocument();
  expect(within(dialog).getByRole('link',{name:/Visit .* page/})).toHaveAttribute('href');
});
