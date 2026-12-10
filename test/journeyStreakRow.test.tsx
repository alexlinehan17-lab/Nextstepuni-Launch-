/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The streak row on Home says exactly what keeps today (Journey Points, 4 Dec 2026).
 */
import React from 'react';
import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import StreakRow, { streakSentence } from '../components/journey/StreakRow';
import type { StreakView } from '../functions/src/journeyRules';

const view = (overrides: Partial<StreakView> = {}): StreakView => ({
  current: 12,
  longest: 12,
  shields: 1,
  recent: [{ day: '2026-12-07', status: 'open' }],
  today: { kept: false, studyMinutes: 14, cards: 0 },
  yesterdayOpen: false,
  ...overrides,
});

describe('the streak row', () => {
  it('says what keeps today', () => {
    expect(streakSentence(view())).toBe('6 more minutes in the study room, or 10 more Mark Bank cards, keeps your streak.');
  });

  it('names the next milestone when today is kept', () => {
    expect(streakSentence(view({ current: 13, today: { kept: true, studyMinutes: 25, cards: 0 } }))).toBe('Streak kept. Tomorrow is day 14: +60 JP.');
  });

  it('explains a broken streak that can still be won back', () => {
    expect(streakSentence(view({ current: 1, winBack: { was: 9, until: '2026-12-09' } }))).toMatch(/^Your 9-day streak broke\. A double day by Wednesday wins it back/);
  });

  it('shows the length, the shield and today', () => {
    render(<StreakRow view={view()} />);
    expect(screen.getByText('12 days')).toBeTruthy();
    expect(screen.getByText('1 shield')).toBeTruthy();
    expect(screen.getByText(/Today 14 \/ 20 min/)).toBeTruthy();
  });
});
