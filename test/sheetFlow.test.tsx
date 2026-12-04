/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Area 12c (the owner, 29 Nov 2026: "This looks way better ... And yes slide is the way to go"). The shared
 * Sheet's flow form: the count at the right of the head, the segmented progress under it, and the step's
 * body sliding (forward from the right, Back from the left, the old step inert while it leaves); with
 * reduced motion the steps simply change; a double press cannot skip a step. Then Study profile on it: the
 * six titles and the buttons in sentence case, edit mode on step 2, and what onComplete receives unchanged.
 */
import React, { useState } from 'react';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { Sheet } from '../components/ui/Sheet';
import { Button, TextButton } from '../components/ui/Button';
import SubjectOnboarding from '../components/SubjectOnboarding';
import type { StudentSubjectProfile } from '../components/subjectData';
import type * as MotionModule from '../components/Motion';

const motion = vi.hoisted(() => ({ reduced: false }));
vi.mock('../components/Motion', async original => ({ ...await original<typeof MotionModule>(), useReducedMotion: () => motion.reduced }));

type Effect = { frames: Keyframe[]; options: KeyframeAnimationOptions; target: Element; finish: () => void };
const effects: Effect[] = [];
beforeEach(() => {
  motion.reduced = false;
  effects.length = 0;
  vi.useFakeTimers({ toFake: ['Date'] });
  vi.setSystemTime(new Date('2026-11-29T12:00:00Z'));
  Object.defineProperty(Element.prototype, 'animate', { configurable: true, value: function (this: Element, frames: Keyframe[], options: KeyframeAnimationOptions) {
    let finish!: () => void;
    const finished = new Promise<void>(resolve => { finish = resolve; });
    effects.push({ frames, options, target: this, finish });
    return { finished, cancel: vi.fn() } as unknown as Animation;
  } });
});
afterEach(() => {
  cleanup();
  delete (Element.prototype as unknown as { animate?: unknown }).animate;
  vi.useRealTimers();
});

function Flow() {
  const [step, setStep] = useState(2);
  return <Sheet open title="Study profile" titleSize="small" onClose={vi.fn()} flow={{ step, total: 4 }}
    footer={<><Button kind="main" size="lg" block arrow="forward" onClick={() => setStep(value => value + 1)}>Continue</Button>
      <TextButton tone="quiet" onClick={() => setStep(value => value - 1)}>Back</TextButton></>}>
    <h3>Question {step}</h3><p>Body of step {step}</p>
  </Sheet>;
}
const leaving = () => document.querySelector('[data-leaving]');
const settle = async () => { await act(async () => { effects.forEach(effect => effect.finish()); await Promise.resolve(); }); };

describe('the Sheet as a flow of steps', () => {
  it('counts the step at the right of the head and fills the progress up to it', () => {
    render(<Flow />);
    expect(screen.getByText('2 of 4')).toHaveClass('ui-sheet-count');
    const bar = screen.getByRole('progressbar');
    expect(bar).toHaveAttribute('aria-valuenow', '2');
    expect(bar).toHaveAttribute('aria-valuetext', 'Step 2 of 4');
    expect([...bar.children].map(segment => segment.getAttribute('data-done'))).toEqual(['true', 'true', 'false', 'false']);
  });

  it('slides forward from the right and Back from the left, the old step inert while it leaves', async () => {
    render(<Flow />);
    fireEvent.click(screen.getByRole('button', { name: 'Continue' }));
    expect(screen.getByText('3 of 4')).toBeInTheDocument();
    expect(leaving()).toHaveTextContent('Body of step 2');
    expect(leaving()).toHaveAttribute('aria-hidden', 'true');
    expect(leaving()?.hasAttribute('inert')).toBe(true);
    const out = effects.find(effect => effect.target === leaving());
    const into = effects.find(effect => effect.target !== leaving() && String(effect.frames[0].transform).startsWith('translateX'));
    expect(out?.frames.at(-1)).toMatchObject({ transform: 'translateX(-33%)', opacity: 0 });
    expect(into?.frames[0]).toMatchObject({ transform: 'translateX(100%)' });
    expect(out?.options.duration).toBe(320);
    expect(document.querySelector('.ui-sheet-foot')?.hasAttribute('inert')).toBe(true);
    await settle();
    expect(leaving()).toBeNull();
    expect(document.querySelector('.ui-sheet-foot')?.hasAttribute('inert')).toBe(false);

    effects.length = 0;
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(screen.getByText('2 of 4')).toBeInTheDocument();
    expect(effects.find(effect => effect.target === leaving())?.frames.at(-1)).toMatchObject({ transform: 'translateX(33%)' });
    expect(effects.find(effect => effect.target !== leaving() && String(effect.frames[0].transform).startsWith('translateX'))?.frames[0]).toMatchObject({ transform: 'translateX(-100%)' });
    await settle();
    expect(leaving()).toBeNull();
  });

  it('moves focus to the new step’s question, so it is read out', async () => {
    render(<Flow />);
    fireEvent.click(screen.getByRole('button', { name: 'Continue' }));
    expect(screen.getByRole('heading', { name: 'Question 3' })).toHaveFocus();
    await settle();
  });

  it('a double press cannot skip a step', async () => {
    render(<Flow />);
    const next = screen.getByRole('button', { name: 'Continue' });
    fireEvent.click(next);
    fireEvent.click(next);
    expect(screen.getByText('3 of 4')).toBeInTheDocument();
    await settle();
    fireEvent.click(screen.getByRole('button', { name: 'Continue' }));
    expect(screen.getByText('4 of 4')).toBeInTheDocument();
    await settle();
  });

  it('with reduced motion the steps simply change', () => {
    motion.reduced = true;
    render(<Flow />);
    fireEvent.click(screen.getByRole('button', { name: 'Continue' }));
    expect(screen.getByText('Body of step 3')).toBeInTheDocument();
    expect(leaving()).toBeNull();
    expect(effects.some(effect => String(effect.frames[0].transform).startsWith('translateX'))).toBe(false);
  });
});

const existing: StudentSubjectProfile = {
  subjects: [
    { subjectName: 'English', level: 'higher', currentGrade: 'H3', targetGrade: 'H1' },
    { subjectName: 'Biology', level: 'higher', currentGrade: 'H4', targetGrade: 'H2' },
  ],
  examStartDate: '2027-06-09', restDays: ['Sunday'], yearGroup: '6th', curriculumLevel: 'senior',
  createdAt: '2026-09-01T10:00:00.000Z', updatedAt: '2026-09-01T10:00:00.000Z',
} as unknown as StudentSubjectProfile;
const step = (title: string) => screen.getByRole('heading', { name: title });
const press = async (name: string) => { fireEvent.click(screen.getByRole('button', { name })); await settle(); };

describe('Study profile on the Sheet', () => {
  it('opens an edit on step 2 and walks the six steps in sentence case, Back and Continue as before', async () => {
    const onComplete = vi.fn();
    render(<SubjectOnboarding user={{ uid: 's1', yearGroup: '6th' }} existingProfile={existing} onComplete={onComplete} onClose={vi.fn()} />);
    expect(screen.getByRole('dialog', { name: 'Study profile' })).toBeInTheDocument();
    expect(step('Select your subjects')).toBeInTheDocument();
    expect(screen.getByText('2 of 6')).toBeInTheDocument();
    await press('Back');
    expect(step('Set up your subjects')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Do this later' })).toBeInTheDocument();
    await press('Get started');
    await press('Continue');
    expect(step('Set your grades')).toBeInTheDocument();
    await press('Continue');
    expect(step('When do exams start?')).toBeInTheDocument();
    expect(screen.getByLabelText('Exam start date')).toHaveValue('2027-06-09');
    await press('Continue');
    expect(step('Rest days')).toBeInTheDocument();
    await press('Continue');
    expect(step('Your study profile')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Update & save' }));
    expect(onComplete).toHaveBeenCalledOnce();
    expect(onComplete.mock.calls[0][0]).toEqual({
      subjects: [
        { subjectName: 'English', level: 'higher', currentGrade: 'H3', targetGrade: 'H1' },
        { subjectName: 'Biology', level: 'higher', currentGrade: 'H4', targetGrade: 'H2' },
      ],
      examStartDate: '2027-06-09', restDays: ['Sunday'], yearGroup: '6th', curriculumLevel: 'senior',
      createdAt: '2026-09-01T10:00:00.000Z', updatedAt: '2026-11-29T12:00:00.000Z',
    });
  });

  it('a new profile starts on step 1 and ends on Save & continue; Continue says what is missing instead of going on', async () => {
    render(<SubjectOnboarding user={{ uid: 's2', yearGroup: '6th' }} onComplete={vi.fn()} onClose={vi.fn()} />);
    expect(step('Set up your subjects')).toBeInTheDocument();
    await press('Get started');
    expect(step('Select your subjects')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Continue' }));
    expect(screen.getByText('Choose at least one subject.')).toBeInTheDocument();
    expect(step('Select your subjects')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('checkbox', { name: 'English' }));
    expect(screen.queryByText('Choose at least one subject.')).not.toBeInTheDocument();
    await press('Continue');
    expect(step('Set your grades')).toBeInTheDocument();
  });
});
