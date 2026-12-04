/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The Progress page's Journey points.
 *
 * The Overview used to carry a "Journey points / earned to date" stat. It was wired to
 * `pointsData.balance` — earned MINUS spent — so it fell every time a student bought
 * something, and once spending overtook current earnings it rendered "−23 earned to
 * date": the page told a student they had earned a negative number of points for having
 * used the shop. That wiring was fixed and is still pinned below, at the call site.
 *
 * On 2 December 2026 Alex took the stat off the Overview ("We don't need the journey
 * points here, it just sticks out a bit like a sore thumb."). Points earned and what is
 * left to spend are on Milestones and My Island. So the first test now says the block is
 * not there, whatever the numbers; the router test still guards which number the page
 * is handed, for the day the block returns (OVERVIEW_JOURNEY_POINTS in DashboardView).
 */
import { describe, test, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

vi.mock('@/components/MountainLandscape', () => ({
  default: () => <div data-testid="mountains" />,
}));

import DashboardView from '@/components/DashboardView';

const COURSES = [
  { id: 'm1', category: 'architecture-mindset', title: 'One', subtitle: '', description: '', sectionsCount: 2, tags: [] },
] as never;

const renderDashboard = (pointsEarned: number) =>
  render(
    <DashboardView
      userProgress={{ m1: { unlockedSection: 2 } }}
      allCourses={COURSES}
      categoryTitles={{} as never}
      streak={{ currentStreak: 0 } as never}
      recommendation={null}
      onSelectModule={vi.fn()}
      onBack={vi.fn()}
      pointsEarned={pointsEarned}
    />,
  );

describe('Progress page — journey points', () => {
  test.each([485, 120, 0])('the Overview carries no Journey points block (%i earned)', earned => {
    const { unmount } = renderDashboard(earned);
    expect(document.querySelector('.mp-jp')).toBeNull();
    expect(screen.queryByText('earned to date')).not.toBeInTheDocument();
    expect(screen.queryByText('Journey points')).not.toBeInTheDocument();
    expect(screen.queryByText(/^-\d/)).not.toBeInTheDocument();
    unmount();
  });

  /**
   * The defect was in the WIRING, not in this component — the router handed it
   * `pointsData.balance`. Rendering DashboardView with an explicit prop cannot
   * catch that, and neither can the compiler: balance and totalEarned are both
   * `number`, so `pointsEarned={pointsData.balance}` still typechecks. This
   * reads the call site itself, which is the only place the mistake can recur.
   */
  test('the router feeds the stat lifetime earnings, not the spendable balance', () => {
    const router = readFileSync(
      resolve(__dirname, '../components/AppRouter.tsx'),
      'utf8',
    );
    const call = /<DashboardView[\s\S]*?\/>/.exec(router)?.[0];
    expect(call, 'DashboardView call site not found in AppRouter').toBeTruthy();
    expect(call).toContain('pointsEarned={pointsData.totalEarned}');
    expect(call).not.toContain('pointsEarned={pointsData.balance}');
    expect(call).toContain('pointsAvailable={pointsData.balance}');
  });
});
