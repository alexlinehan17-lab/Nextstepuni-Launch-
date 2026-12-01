/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail's milestone celebration (Alex, 29 Nov 2026: "Yes" to the picture): the student's own Star
 * Crew character stands bare where the emoji was, chosen as the loading screen chooses it, so a student
 * whose avatar is an old picture gets the same member of the crew the loading screen drew. The sheet keeps
 * its handle and has no header; its words and buttons are as before.
 */
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import MilestoneCelebration from '../components/PaperTrail/MilestoneCelebration';
import { LoadingCrewProvider } from '../contexts/LoadingCrewContext';
import { resolveLoadingCrew } from '../utils/loadingCrew';
import type { Milestone } from '../components/PaperTrail/milestones';

afterEach(() => { cleanup(); vi.restoreAllMocks(); });

const milestone = { id: 'streak-7', kind: 'streak', title: '7-day streak', blurb: 'Consistency compounds. Keep the run going.' } as unknown as Milestone;
const crewSource = () => (document.querySelector('.pt-milestone-crew img') as HTMLImageElement | null)?.getAttribute('src') ?? '';

describe('the milestone celebration\'s character', () => {
  it('is the student\'s own Star Crew character, on a sheet with its handle and no header', () => {
    render(<LoadingCrewProvider avatar="star-crew:maker" transitionKey="t"><MilestoneCelebration milestone={milestone} dateIso="2026-07-05" onClose={vi.fn()} /></LoadingCrewProvider>);
    expect(crewSource()).toContain('07-maker');
    const sheet = screen.getByRole('dialog', { name: 'Milestone: 7-day streak' });
    expect(sheet.querySelector('.ui-sheet-grab')).not.toBeNull();
    expect(sheet.querySelector('.ui-sheet-head')).toBeNull();
    expect(screen.getByText('Milestone reached')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Share card' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Nice' })).toBeInTheDocument();
  });

  it('for an old picture avatar is the crew member the loading screen draws', () => {
    vi.spyOn(Math, 'random').mockReturnValue(0.5);
    render(<LoadingCrewProvider avatar="adventurer-seed-42" transitionKey="t"><MilestoneCelebration milestone={milestone} dateIso="2026-07-05" onClose={vi.fn()} /></LoadingCrewProvider>);
    const expected = resolveLoadingCrew('personal', 'adventurer-seed-42', 0.5);
    expect(crewSource()).toContain(expected.src.split('/').pop()!.replace('.png', ''));
  });
});
