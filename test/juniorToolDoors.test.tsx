/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank and Topic Atlas open to a junior student once a Junior Cycle subject is released (Mathematics was the
 * first); Listening Studio stays shut until a released one has listening cards, and the Leaving Cert's own tools
 * always. Behind a shut door are Leaving Cert decks, matched by subject name ("Mathematics" opened LC Maths).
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
const auth = vi.hoisted(() => ({ user: { uid: 'doors-test' } as { uid: string; curriculumLevel?: string } }));
vi.mock('@/contexts/AuthContext', () => ({ useAuth: () => ({ user: auth.user, authResolved: true }) }));
vi.mock('@capacitor/core', () => ({ Capacitor: { isNativePlatform: () => false } }));
vi.mock('@/components/NotificationBell', () => ({ default: () => null }));
vi.mock('@/components/ShortcutsOverlay', () => ({ openShortcutsOverlay: vi.fn() }));
vi.mock('@/hooks/useTopicMastery', () => ({ useTopicMastery: () => ({ mastery: {} }) }));
// The two tools a junior student can open, as plain stand-ins: this file is about the doors, not what is behind them.
vi.mock('@/components/MarkBank/MarkBank', () => ({ default: () => <p>Mark Bank is open</p> }));
vi.mock('@/components/PaperTrail', () => ({ default: () => <p>Topic Atlas is open</p> }));
vi.mock('@/contexts/InnovationDataContext', async importOriginal => ({
  ...await importOriginal<object>(), InnovationDataProvider: ({ children }: { children: React.ReactNode }) => <>{children}</>,
}));
vi.mock('@/components/gc/gcNotifications', () => ({ getNotifications: () => Promise.resolve([]) }));

import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { juniorToolOpen, SENIOR_ONLY_TOOL_IDS, toolClosedForCycle } from '@/components/MarkBank/juniorRelease';
import { bandMarksLabel } from '@/components/MarkBank/bandMarks';
import InnovationZone from '@/components/InnovationZone';
import { ToolJumpCard } from '@/components/ModuleShared';
import NextStepUniSidebar from '@/components/navigation/NextStepUniSidebar';
import SiteGuide from '@/components/SiteGuide';
import { createDevStudentProfile, createDevStudentSession } from '@/data/devStudent';
import { NavigationProvider, useNavigation } from '@/contexts/NavigationContext';

const GATED = ['mark-bank', 'topic-atlas', 'listening-studio'] as const;
/** As the app ships: what a junior student's doors open and shut today. */
const OPEN_TO_JUNIORS = ['mark-bank', 'topic-atlas'] as const;
const SHUT_TO_JUNIORS = ['listening-studio', ...SENIOR_ONLY_TOOL_IDS];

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
  it('shuts every Leaving Cert tool to a junior student, whatever is released, and to nobody else', () => {
    for (const tool of SENIOR_ONLY_TOOL_IDS) {
      expect(toolClosedForCycle(tool, 'junior', ['jc-english'], ['jc-english']), tool).toBe(true);
      expect(toolClosedForCycle(tool, 'senior', [], []), tool).toBe(false);
      expect(toolClosedForCycle(tool, undefined, [], []), tool).toBe(false);
    }
  });
  it('the shut list is the Launchpad\u2019s own senior tag, and the old names that lead to one of those tools', () => {
    const source = readFileSync(resolve(process.cwd(), 'components/InnovationZone.tsx'), 'utf8');
    const tools = source.slice(source.indexOf('const tools = ['));
    const tagged = tools.split(/\n {12}id: '/).slice(1)
      .filter(block => /\n {12}curriculum: 'senior' as const,/.test(block))
      .map(block => block.slice(0, block.indexOf("'")));
    expect(tagged.length).toBeGreaterThan(10);
    expect([...SENIOR_ONLY_TOOL_IDS].filter(id => id !== 'career-paths').sort()).toEqual([...new Set(tagged)].sort());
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

describe('what is released today', () => {
  it('opens Mark Bank and Topic Atlas to a junior student, and not Listening Studio', () => {
    expect(GATED.filter(tool => juniorToolOpen(tool))).toEqual([...OPEN_TO_JUNIORS]);
  });
});

describe('the laptop sidebar', () => {
  it('has the Mark Bank and Topic Atlas rows for a junior student', () => {
    nav.state = { viewState: 'tree', activeTool: null };
    render(<NextStepUniSidebar {...sidebarProps('junior')} />);
    expect(sidebarRows()).toEqual(['Home', 'Modules', 'Study session', 'My Progress', 'My Island', 'Launchpad', 'Mark Bank', 'Planner', 'Topic Atlas', 'Paper Trail']);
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
  it.each(SHUT_TO_JUNIORS)('an address or remembered tool %s lands a junior student on the Launchpad, in place of the entry', tool => {
    nav.state = { viewState: 'innovation-zone', activeTool: tool };
    zone('junior');
    expect(screen.getByRole('searchbox', { name: 'Find a tool or task' })).toBeInTheDocument();
    expect(nav.setActiveTool).toHaveBeenCalledWith(null, { replace: true });
    expect(screen.queryByRole('button', { name: 'Open Listening Studio' })).toBeNull();
    for (const name of ['Open Mark Bank', 'Open Topic Atlas']) expect(screen.getByRole('button', { name })).toBeInTheDocument();
  });
  it.each([['mark-bank', 'Mark Bank is open'], ['topic-atlas', 'Topic Atlas is open']])('an address or remembered tool %s opens for a junior student', async (tool, screenText) => {
    nav.state = { viewState: 'innovation-zone', activeTool: tool };
    zone('junior');
    expect(await screen.findByText(screenText)).toBeInTheDocument();
    expect(nav.setActiveTool).not.toHaveBeenCalledWith(null, { replace: true });
    expect(screen.queryByRole('searchbox', { name: 'Find a tool or task' })).toBeNull();
  });
  it('leaves a senior student on the Launchpad they asked for, with every tool listed', () => {
    zone('senior');
    expect(nav.setActiveTool).not.toHaveBeenCalled();
    for (const name of ['Open Mark Bank', 'Open Topic Atlas', 'Open Listening Studio']) expect(screen.getByRole('button', { name })).toBeInTheDocument();
  });
});

describe('hand-offs from other screens', () => {
  const card = (curriculumLevel?: string) => {
    auth.user = { uid: 'doors-test', curriculumLevel };
    render(<ToolJumpCard toolId="points-passport" title="See your points" description="Open the planner." />);
    const shown = screen.queryByText('See your points') !== null;
    cleanup();
    auth.user = { uid: 'doors-test' };
    return shown;
  };
  it('a module shows no card for a Leaving Cert tool to a junior student', () => {
    expect(card('junior')).toBe(false);
    expect(card('senior')).toBe(true);
    expect(card(undefined)).toBe(true);
  });
  it('Paper Trail\u2019s progress page has no button to the Examiner\u2019s Chair when it is shut', () => {
    const source = readFileSync(resolve(process.cwd(), 'components/PaperTrail/index.tsx'), 'utf8');
    expect(source).toContain("toolClosedForCycle('examiners-chair', junior ? 'junior' : 'senior')");
    expect(source).toContain('chairClosed={chairClosed}');
  });
});

describe('the site guide', () => {
  const pages = (curriculumLevel?: string) => {
    render(<SiteGuide open onClose={() => {}} onGo={() => {}} curriculumLevel={curriculumLevel} />);
    const count = screen.getByRole('status').textContent ?? '';
    cleanup();
    return Number(/of (\d+)/.exec(count)?.[1]);
  };
  it('leaves out the Points Passport page for a junior student, and only that', () => {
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
