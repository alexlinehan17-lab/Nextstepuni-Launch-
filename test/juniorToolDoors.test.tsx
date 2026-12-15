/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Until a Junior Cycle subject is released, Mark Bank, Topic Atlas and Listening Studio are shut to a junior
 * student: behind them are the Leaving Cert's decks, matched by subject name ("Mathematics" opened LC Maths).
 * No door shows them (the laptop sidebar, the command palette, the site guide, My Progress's practise hand-off),
 * and any other way in (an old address, a remembered tool, a link) lands on the Launchpad's front page and takes
 * over its history entry. A senior student sees no change (jc/groundwork, 15 Dec 2026).
 */
import React from 'react';
import { act, cleanup, render, renderHook, screen, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type * as NavigationModule from '@/contexts/NavigationContext';

const nav = vi.hoisted(() => ({
  state: { viewState: 'innovation-zone', activeTool: null as string | null },
  setActiveTool: vi.fn(), goBack: vi.fn(), navigateToInnovationZone: vi.fn(),
  navigateToTree: vi.fn(), navigateToModules: vi.fn(), navigateToStudySession: vi.fn(), navigateToDashboard: vi.fn(),
  navigateToJourney: vi.fn(), navigateToYearPlans: vi.fn(), navigateToYourSetup: vi.fn(),
  navigateToInsights: vi.fn(), navigateToAccreditation: vi.fn(), navigateToLearningPaths: vi.fn(),
}));
const useReal = vi.hoisted(() => ({ navigation: false }));
vi.mock('@/contexts/NavigationContext', async importOriginal => {
  const actual = await importOriginal<typeof NavigationModule>();
  return {
    ...actual,
    useNavigation: () => (useReal.navigation ? actual.useNavigation() : nav),
    useOptionalNavigation: () => (useReal.navigation ? actual.useOptionalNavigation() : null),
    useBackStep: () => {},
  };
});
vi.mock('@/contexts/AuthContext', () => ({ useAuth: () => ({ user: { uid: 'doors-test' }, authResolved: true }) }));
vi.mock('@capacitor/core', () => ({ Capacitor: { isNativePlatform: () => false } }));
vi.mock('@/components/NotificationBell', () => ({ default: () => null }));
vi.mock('@/components/ShortcutsOverlay', () => ({ openShortcutsOverlay: vi.fn() }));
vi.mock('@/hooks/useTopicMastery', () => ({ useTopicMastery: () => ({ mastery: {} }) }));
vi.mock('@/components/gc/gcNotifications', () => ({ getNotifications: () => Promise.resolve([]) }));

import { toolClosedForCycle } from '@/components/MarkBank/juniorRelease';
import { bandMarksLabel } from '@/components/MarkBank/bandMarks';
import InnovationZone from '@/components/InnovationZone';
import NextStepUniSidebar from '@/components/navigation/NextStepUniSidebar';
import SiteGuide from '@/components/SiteGuide';
import { createDevStudentProfile, createDevStudentSession } from '@/data/devStudent';
import { NavigationProvider, useNavigation } from '@/contexts/NavigationContext';

const GATED = ['mark-bank', 'topic-atlas', 'listening-studio'] as const;

beforeEach(() => {
  nav.state = { viewState: 'innovation-zone', activeTool: null };
  nav.setActiveTool.mockReset();
  vi.spyOn(window, 'innerWidth', 'get').mockReturnValue(1280);
  vi.spyOn(window, 'matchMedia').mockImplementation(query => ({
    matches: false, media: query, onchange: null, addEventListener: vi.fn(), removeEventListener: vi.fn(),
    addListener: vi.fn(), removeListener: vi.fn(), dispatchEvent: () => false,
  } as unknown as MediaQueryList));
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); });

describe('which tools are shut', () => {
  it('shuts the three practice tools to a junior student while nothing is released', () => {
    for (const tool of GATED) expect(toolClosedForCycle(tool, 'junior', [], [])).toBe(true);
    for (const tool of ['paper-trail', 'planner', 'command-word-reflex', null]) expect(toolClosedForCycle(tool, 'junior', [], [])).toBe(false);
  });
  it('opens Mark Bank and Topic Atlas with a released subject, Listening Studio only with a released listening subject', () => {
    expect(toolClosedForCycle('mark-bank', 'junior', ['jc-english'], [])).toBe(false);
    expect(toolClosedForCycle('topic-atlas', 'junior', ['jc-english'], [])).toBe(false);
    expect(toolClosedForCycle('listening-studio', 'junior', ['jc-english'], [])).toBe(true);
    expect(toolClosedForCycle('listening-studio', 'junior', ['jc-french'], ['jc-french'])).toBe(false);
  });
  it('never shuts anything to a senior student, or to a student whose cycle is not known', () => {
    for (const tool of GATED) {
      expect(toolClosedForCycle(tool, 'senior', [], [])).toBe(false);
      expect(toolClosedForCycle(tool, undefined, [], [])).toBe(false);
    }
  });
});

const sidebarProps = (curriculumLevel?: 'junior' | 'senior'): React.ComponentProps<typeof NextStepUniSidebar> => ({
  user: { uid: 'doors-test', name: 'Sample Student', avatar: '', ...(curriculumLevel ? { curriculumLevel } : {}) },
  settings: { language: 'en', avatar: '', darkMode: false, cardStyle: 'default', defaultWorkMinutes: 25, showDashboard: false },
  updateSetting: vi.fn(), onLogout: vi.fn(), onOpenSettings: vi.fn(), onOpenPassport: vi.fn(),
  onOpenSiteGuide: vi.fn(), onOpenFeedback: vi.fn(), onOpenDirection: vi.fn(), onUnreadCountChange: vi.fn(),
  completedCount: 0, totalCount: 0, unreadCount: 0, children: <p>Page</p>,
});
const sidebarRows = () => within(screen.getByRole('navigation', { name: 'Main navigation' }))
  .getAllByRole('button').map(button => button.getAttribute('aria-label'));

describe('the laptop sidebar', () => {
  it('has no Mark Bank or Topic Atlas row for a junior student', () => {
    nav.state = { viewState: 'tree', activeTool: null };
    render(<NextStepUniSidebar {...sidebarProps('junior')} />);
    expect(sidebarRows()).toEqual(['Home', 'Modules', 'Study session', 'My Progress', 'My Island', 'Launchpad', 'Planner', 'Paper Trail']);
  });
  it('is unchanged for a senior student', () => {
    nav.state = { viewState: 'tree', activeTool: null };
    render(<NextStepUniSidebar {...sidebarProps('senior')} />);
    expect(sidebarRows()).toEqual(['Home', 'Modules', 'Study session', 'My Progress', 'My Island', 'Launchpad', 'Mark Bank', 'Planner', 'Topic Atlas', 'Paper Trail']);
  });
});

const zone = (curriculumLevel: 'junior' | 'senior') => render(
  <InnovationZone onBack={vi.fn()} user={{ ...createDevStudentSession(), curriculumLevel }}
    initialSubjectProfile={createDevStudentProfile(new Date('2026-08-09T12:00:00.000Z'))}
    settings={{ language: 'en', avatar: '', darkMode: false, cardStyle: 'default', defaultWorkMinutes: 25 }} updateSetting={vi.fn()} />,
);

describe('any other way in', () => {
  it.each(GATED)('an address or remembered tool %s lands a junior student on the Launchpad, in place of the entry', tool => {
    nav.state = { viewState: 'innovation-zone', activeTool: tool };
    zone('junior');
    expect(screen.getByRole('searchbox', { name: 'Find a tool or task' })).toBeInTheDocument();
    expect(nav.setActiveTool).toHaveBeenCalledWith(null, { replace: true });
    expect(screen.queryByRole('button', { name: /^Open (Mark Bank|Topic Atlas|Listening Studio)$/ })).toBeNull();
  });
  it('leaves a senior student on the Launchpad they asked for, with every tool listed', () => {
    zone('senior');
    expect(nav.setActiveTool).not.toHaveBeenCalled();
    for (const name of ['Open Mark Bank', 'Open Topic Atlas', 'Open Listening Studio']) expect(screen.getByRole('button', { name })).toBeInTheDocument();
  });
});

describe('the site guide', () => {
  const pages = (curriculumLevel?: string) => {
    render(<SiteGuide open onClose={() => {}} onGo={() => {}} curriculumLevel={curriculumLevel} />);
    const count = screen.getByRole('status').textContent ?? '';
    cleanup();
    return Number(/of (\d+)/.exec(count)?.[1]);
  };
  it('leaves out the Mark Bank page for a junior student, and only that page', () => {
    expect(pages('junior')).toBe(pages('senior') - 1);
    expect(pages(undefined)).toBe(pages('senior'));
  });
});

describe('history', () => {
  it('a replacing tool change takes over the current entry instead of adding one', () => {
    useReal.navigation = true;
    try {
      const push = vi.spyOn(window.history, 'pushState');
      const replace = vi.spyOn(window.history, 'replaceState');
      const { result } = renderHook(() => useNavigation(), { wrapper: ({ children }) => <NavigationProvider>{children}</NavigationProvider> });
      act(() => result.current.navigateToInnovationZone('mark-bank'));
      expect(result.current.state.activeTool).toBe('mark-bank');
      const pushes = push.mock.calls.length;
      const replaces = replace.mock.calls.length;
      act(() => result.current.setActiveTool(null, { replace: true }));
      expect(result.current.state.activeTool).toBeNull();
      expect(push.mock.calls.length).toBe(pushes);
      expect(replace.mock.calls.length).toBe(replaces + 1);
      act(() => result.current.setActiveTool('paper-trail'));
      expect(push.mock.calls.length).toBe(pushes + 1);
    } finally { useReal.navigation = false; }
  });
});

describe('a band worth one mark', () => {
  it('reads "5 marks" or "1 mark", and a range as before', () => {
    expect(bandMarksLabel([5])).toBe('5 marks');
    expect(bandMarksLabel([1])).toBe('1 mark');
    expect(bandMarksLabel([0])).toBe('0 marks');
    expect(bandMarksLabel([3, 4, 5])).toBe('3–5 marks');
  });
});
