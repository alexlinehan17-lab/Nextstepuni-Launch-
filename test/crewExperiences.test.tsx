import React, { useState } from 'react';
import { readFileSync } from 'node:fs';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { describe, expect, test, vi } from 'vitest';
import Subjects from '@/components/landing/sections/Subjects';
import catalogue from '@/components/landing/subjectShowcase.json';
import StudySessionFinish from '@/components/study/StudySessionFinish';
import StudyBreak from '@/components/study/StudyBreak';
import { curateAchievements } from '@/components/AchievementGallery';
import { getAchievementsForCurriculum } from '@/achievementData';

describe('subject carousel', () => {
  test('shows five cards and two previews, updates real stats, and wraps in both directions', () => {
    const { container } = render(<Subjects />);
    expect(container.querySelectorAll('.lsc-card:not(.lsc-peek)')).toHaveLength(5);
    expect(container.querySelectorAll('.lsc-peek')).toHaveLength(2);
    const subject = screen.getByRole('combobox', { name: 'Jump to a subject' });
    fireEvent.change(subject, { target: { value: 'biology' } });
    // Read from the generated showcase (scripts/build-subject-showcase.mjs), so carding a sitting moves no pin here.
    const biology = catalogue.find(item => item.id === 'biology')!;
    expect(biology.markBankCards).toBeGreaterThan(0);
    expect(screen.getByLabelText('Biology resources'))
      .toHaveTextContent(biology.markBankCards.toLocaleString('en-IE'));
    expect(screen.getByLabelText('Biology resources'))
      .toHaveTextContent(biology.atlasQuestions.toLocaleString('en-IE'));
    const lc = catalogue.filter(item => item.cycle === 'lc');
    fireEvent.change(subject, { target: { value: lc[0].id } });
    fireEvent.click(screen.getByRole('button', { name: 'Previous subject' }));
    expect(subject).toHaveValue(lc.at(-1)!.id);
    fireEvent.click(screen.getByRole('button', { name: 'Next subject' }));
    expect(subject).toHaveValue(lc[0].id);
    fireEvent.keyDown(screen.getByRole('region', { name: 'Explore subjects' }), { key: 'ArrowRight' });
    expect(subject).toHaveValue(lc[1].id);
  });
  test('keeps programme catalogues separate and distinguishes unavailable resources', () => {
    render(<Subjects />);
    const programme = screen.getByRole('combobox', { name: 'Exam programme' });
    const subject = screen.getByRole('combobox', { name: 'Jump to a subject' });
    fireEvent.change(programme, { target: { value: 'jc' } });
    const jc = catalogue.filter(item => item.cycle === 'jc');
    expect(subject).toHaveValue(jc[0].id);
    expect(subject.children).toHaveLength(jc.length);
    // Read from the generated showcase, so opening a subject to students moves no pin here:
    // a subject with no Mark Bank cards says so, and one with cards and Atlas questions does not.
    const waiting = catalogue.find(item => !item.markBankCards)!;
    fireEvent.change(programme, { target: { value: waiting.cycle } });
    fireEvent.change(subject, { target: { value: waiting.id } });
    expect(within(screen.getByLabelText(`${waiting.name} resources`))
      .getAllByText('Not yet available for this subject').length).toBeGreaterThan(0);
    const open = catalogue.find(item => item.markBankCards && item.atlasQuestions)!;
    fireEvent.change(programme, { target: { value: open.cycle } });
    fireEvent.change(subject, { target: { value: open.id } });
    expect(within(screen.getByLabelText(`${open.name} resources`))
      .queryByText('Not yet available for this subject')).toBeNull();
  });
  test('flicks horizontally without hijacking vertical scrolling or selecting a released card', () => {
    render(<Subjects />);
    const region = screen.getByRole('region', { name: 'Explore subjects' });
    const subject = screen.getByRole('combobox', { name: 'Jump to a subject' });
    fireEvent.pointerDown(region, { clientX: 200, clientY: 100 });
    fireEvent.pointerUp(region, { clientX: 190, clientY: 200 });
    expect(subject).toHaveValue('music');
    fireEvent.pointerDown(region, { clientX: 200, clientY: 100 });
    fireEvent.pointerUp(region, { clientX: 100, clientY: 105 });
    expect(subject).toHaveValue('ancient-greek');
    fireEvent.click(screen.getByRole('button', { name: 'Explore Music' }));
    expect(subject).toHaveValue('ancient-greek');
    fireEvent.wheel(region, { deltaX: 0, deltaY: 60 });
    expect(subject).toHaveValue('ancient-greek');
    fireEvent.wheel(region, { deltaX: 60, deltaY: 0 });
    expect(subject).toHaveValue('art');
  });
});

const finishProps = {
  subject: 'Irish', elapsedSeconds: 1505, plannedSeconds: 1800, practice: 'Revision',
  character: 'star-crew:stargazer', strategies: ['Active Recall'], basePoints: 25, isSaving: false,
};

describe('session receipt and debrief', () => {
  test('uses actual time and validates the quick debrief before saving once', async () => {
    let release: () => void = () => {};
    const onSave = vi.fn(() => new Promise<void>(resolve => { release = resolve; }));
    render(<StudySessionFinish {...finishProps} mode="quick" onModeChange={vi.fn()} onSave={onSave} onSkip={vi.fn()} />);
    expect(screen.getByLabelText('Your study receipt')).toHaveTextContent('25 min 5 sec');
    expect(screen.getByText('Session ended early')).toBeInTheDocument();
    // Never a dead button (agreed design): until a feeling is chosen Save
    // session says what is missing and saves nothing.
    expect(screen.getByRole('button', { name: 'Save session' })).toHaveAttribute('data-missing');
    fireEvent.click(screen.getByRole('button', { name: 'Save session' }));
    expect(onSave).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('radio', { name: 'Good' }));
    fireEvent.click(screen.getByRole('button', { name: 'Save session' }));
    expect(screen.getByRole('button', { name: 'Save without a debrief' })).toHaveAttribute('aria-disabled', 'true');
    expect(onSave).toHaveBeenCalledExactlyOnceWith('good');
    release();
    await waitFor(() => expect(screen.getByRole('button', { name: 'Save session' })).not.toHaveAttribute('aria-disabled'));
  });
  test('keeps a failed full reflection for retry and preserves its structured confidence', async () => {
    const onSave = vi.fn().mockRejectedValueOnce(new Error('offline')).mockResolvedValueOnce(undefined);
    render(<StudySessionFinish {...finishProps} mode="full" onModeChange={vi.fn()} onSave={onSave} onSkip={vi.fn()} />);
    fireEvent.click(screen.getByRole('radio', { name: 'Okay' }));
    const note = screen.getByRole('textbox');
    fireEvent.change(note, { target: { value: 'Short' } });
    expect(screen.getByRole('button', { name: 'Save session' })).toHaveAttribute('data-missing');
    fireEvent.click(screen.getByRole('button', { name: 'Save session' }));
    expect(onSave).not.toHaveBeenCalled();
    fireEvent.change(note, { target: { value: 'Next time I will revisit the verbs.' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save session' }));
    await screen.findByRole('alert');
    expect(note).toHaveValue('Next time I will revisit the verbs.');
    fireEvent.click(screen.getByRole('button', { name: 'Save session' }));
    await waitFor(() => expect(onSave).toHaveBeenCalledTimes(2));
    expect(onSave).toHaveBeenLastCalledWith('okay|Next time I will revisit the verbs.');
  });
  test('saving without a debrief does not submit reflection or bonus data', async () => {
    const skip = vi.fn().mockResolvedValue(undefined), save = vi.fn();
    function Finish() { const [mode, setMode] = useState<'quick' | 'full'>('quick'); return <StudySessionFinish {...finishProps} mode={mode} onModeChange={setMode} onSave={save} onSkip={skip} />; }
    render(<Finish />);
    fireEvent.click(screen.getByRole('button', { name: 'Save without a debrief' }));
    await waitFor(() => expect(skip).toHaveBeenCalledOnce());
    expect(save).not.toHaveBeenCalled();
  });
});

// The study receipt is a ticket with a stub. Alex, 3 Dec 2026: "Study Receipt – I actually think the ticket Stub is the
// best one" (s19-receipt, option C). Of today's receipt he said "the red text doesn't fit ... the little jagged edges at
// the bottom ... weird gray triangles" and "I love the idea of the receipt with like time studied and practice
// strategies feeling good feeling": every word and number stays; the tilt, the serif, the orange sentence and the
// painted edges go.
describe('the study receipt: a ticket with a stub', () => {
  test('keeps every word and number, the session on the ticket and the next step on the stub', () => {
    render(<StudySessionFinish {...finishProps} strategies={['Active Recall', 'Elaboration']} extensionBonus={5} mode="full" onModeChange={vi.fn()} onSave={vi.fn()} onSkip={vi.fn()} />);
    fireEvent.click(screen.getByRole('radio', { name: 'Good' }));
    fireEvent.change(screen.getByRole('textbox'), { target: { value: 'The verbs are fine now.\nNext time the poetry.' } });
    const receipt = screen.getByRole('article', { name: 'Your study receipt' });
    const ticket = receipt.querySelector<HTMLElement>('.study-receipt-main')!;
    const stub = receipt.querySelector<HTMLElement>('.study-receipt-stub')!;
    expect(ticket).not.toBeNull();
    expect(stub).not.toBeNull();
    for (const words of ['Nextstepuni / Your study receipt', 'A good little session.', 'Subject', 'Irish', 'Time studied', '25 min 5 sec',
      'Practice', 'Revision', 'JP on saving', '25 + 5 kept going + 20 debrief', 'Feeling', 'Good', 'Strategies', 'Active Recall, Elaboration',
      'Topics not recorded · subject time is saved.']) expect(ticket).toHaveTextContent(words);
    expect(within(ticket).getByRole('heading', { name: 'A good little session.' })).toBeInTheDocument();
    for (const words of ['A note to take with you', 'The verbs are fine now.', 'One step taken. Your step.', 'Small steps, on the record.'])
      expect(stub).toHaveTextContent(words);
    expect(stub).toHaveTextContent(/(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday), \d{1,2} [A-Z][a-z]+/);
  });
  test('says "Next time" with the sentence when there is no note of the student\'s own', () => {
    render(<StudySessionFinish {...finishProps} mode="quick" onModeChange={vi.fn()} onSave={vi.fn()} onSkip={vi.fn()} />);
    const stub = screen.getByRole('article', { name: 'Your study receipt' }).querySelector<HTMLElement>('.study-receipt-stub')!;
    expect(stub).toHaveTextContent('Next time');
    expect(stub).toHaveTextContent('Pick up where you left off. One step at a time.');
  });
  test('is drawn upright from tokens: no tilt, no serif or italics, no painted edges, no lift, nothing under 11px', () => {
    const css = readFileSync('components/study/study-crew.css', 'utf8').replace(/\/\*[\s\S]*?\*\//g, ' ');
    const receipt = css.slice(css.indexOf('.study-receipt {'));
    expect(receipt.length).toBeGreaterThan(200);
    expect(receipt).not.toMatch(/rotate|Georgia|serif|italic|linear-gradient|box-shadow|#[0-9a-f]{3,8}\b|rgba?\(/i);
    // The 1px line round the cut shape, the notches cut from the paper by a mask on each part, 14px corners.
    expect(receipt).toMatch(/drop-shadow\(1px 0 0 var\(--outline-soft\)\)/);
    expect(receipt).toMatch(/\.study-receipt-stub\s*\{[^}]*mask:/);
    expect(receipt).toMatch(/border-radius: var\(--r-box\)/);
    for (const size of receipt.matchAll(/font-size:\s*(\d+)px/g)) expect(Number(size[1])).toBeGreaterThanOrEqual(11);
  });
});

test('break starts only when shown, keeps actual studied time, and resumes explicitly', () => {
  const resume = vi.fn(), leave = vi.fn();
  render(<StudyBreak subject="Irish" elapsedSeconds={301} onResume={resume} onLeave={leave} />);
  expect(screen.getByText('5 min 1 sec studied · Timer paused')).toBeInTheDocument();
  expect(resume).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'Take a few slow breaths' }));
  expect(screen.getByRole('dialog', { name: 'Take a moment.' })).toBeInTheDocument();
  expect(screen.getByText(/^Breathe in/)).toBeInTheDocument();
  expect(resume).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'Back to your break' }));
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  expect(screen.getByText('5 min 1 sec studied · Timer paused')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Back to study' }));
  expect(resume).toHaveBeenCalledOnce();
  fireEvent.click(screen.getByRole('button', { name: 'Finish for now' }));
  expect(leave).toHaveBeenCalledOnce();
});

test('curated achievements keep all earned stamps and limit upcoming milestones', () => {
  const all = getAchievementsForCurriculum('senior');
  const earned = new Set(all.filter((_, i) => i % 4 === 0).map(item => item.id));
  const curated = curateAchievements(all, earned, false);
  for (const id of earned) expect(curated.some(item => item.id === id)).toBe(true);
  for (const category of new Set(all.map(item => item.category))) {
    expect(curated.filter(item => item.category === category && !earned.has(item.id)).length).toBeLessThanOrEqual(2);
  }
  expect(curateAchievements(all, earned, true)).toHaveLength(all.filter(item => !item.isHidden || earned.has(item.id)).length);
});
