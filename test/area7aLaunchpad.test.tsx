/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Area 7a: the Launchpad's list of tools, the three tools leaving the app, and no black card.
 * The list keeps today's order with thirteen tools; the categories menu filters as the tray did;
 * no door in the interface reaches Catch-Up Lane, Your Possible Life or the Academic Journey
 * Simulator, while each one's own address still opens it; no tool shows a black card.
 *
 * War Room was a fourth leaving tool and came back on 4 December 2026, before the new design went
 * live (Alex: "let's keep war room for now - Let's not get rid in case students have stuff uploaded
 * there"): it keeps every door it has today, and the checks below hold them open.
 */
import React from 'react';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';

const navigation = vi.hoisted(() => ({
  activeTool: null as string | null,
  setActiveTool: vi.fn(),
  goBack: vi.fn(),
  navigateToInnovationZone: vi.fn(),
}));
const device = vi.hoisted(() => ({ mobile: false }));

vi.mock('@/contexts/NavigationContext', () => ({
  useNavigation: () => ({
    state: { activeTool: navigation.activeTool },
    setActiveTool: navigation.setActiveTool,
    goBack: navigation.goBack,
    navigateToInnovationZone: navigation.navigateToInnovationZone,
    navigateToModule: vi.fn(),
    navigateToStudySession: vi.fn(),
  }),
  useOptionalNavigation: () => null,
  useBackStep: () => {},
}));
vi.mock('@/hooks/useMobileAppDesign', () => ({ useMobileAppDesign: () => device.mobile }));
vi.mock('@/hooks/useTopicMastery', () => ({ useTopicMastery: () => ({ mastery: {} }) }));
vi.mock('@/components/gc/gcNotifications', () => ({ getNotifications: () => Promise.resolve([]) }));
// An open tool sits inside the shell's data provider; the bar and the shell are what is tested here.
vi.mock('@/contexts/InnovationDataContext', () => ({
  InnovationDataProvider: ({ children }: { children: React.ReactNode }) => children,
  useInnovationData: () => ({ topicMastery: { mastery: {} } }),
}));
// The tools themselves load lazily; the shell and its bar are what is tested here.
for (const path of ['WarRoom', 'CatchUpLane', 'YourPossibleLife', 'AcademicJourneyGame', 'HowTheyDidIt', 'ExaminersChair', 'PointsPassport', 'CollegeCompass', 'ComebackEngineV2', 'PaperTrail']) {
  vi.doMock(`@/components/${path}`, () => ({ default: () => null }));
}

import InnovationZone from '@/components/InnovationZone';
import { ToolJumpCard } from '@/components/ModuleShared';
import { getLastVisit, recordVisit } from '@/components/lastVisited';
import { LEAVING_TOOL_IDS, isLeavingTool } from '@/components/launchpad/leavingTools';
import WipTools from '@/components/WipTools';
import { createDevStudentProfile, createDevStudentSession } from '@/data/devStudent';

const LEAVING_TITLES = ['Catch-Up Lane', 'Your Possible Life', 'Academic Journey Simulator'];
const TODAY_ORDER = [
  'Coursework Studio', 'Planner & Study', 'Paper Trail', 'Future Finder', 'Mark Bank', 'Listening Studio',
  'War Room', 'Comeback Engine', 'Points Passport', 'College Compass', 'Topic Atlas', 'Command-Word Reflex', 'How They Did It',
];

function renderLaunchpad(cycle: 'senior' | 'junior' = 'senior') {
  // A sixth-year senior: College Compass shows only to active senior years.
  const user = cycle === 'junior'
    ? { ...createDevStudentSession(), yearGroup: '3rd' as const, curriculumLevel: 'junior' as const }
    : { ...createDevStudentSession(), yearGroup: '6th' as const, curriculumLevel: 'senior' as const };
  return render(
    <InnovationZone
      onBack={vi.fn()}
      user={user}
      initialSubjectProfile={createDevStudentProfile(new Date('2026-08-09T12:00:00.000Z'))}
      settings={{ language: 'en', avatar: '', darkMode: false, cardStyle: 'default', defaultWorkMinutes: 25 }}
      updateSetting={vi.fn()}
    />,
  );
}
const toolNames = () => within(screen.getByRole('list', { name: 'Tools' })).getAllByRole('heading', { level: 3 }).map(heading => heading.textContent);

beforeEach(() => { navigation.activeTool = null; device.mobile = false; vi.clearAllMocks(); localStorage.clear(); });
afterEach(() => cleanup());

describe('the Launchpad list', () => {
  test.each([false, true])('lists exactly thirteen tools in today\'s order (phone design: %s)', mobile => {
    device.mobile = mobile;
    renderLaunchpad();
    expect(toolNames()).toEqual(TODAY_ORDER);
  });

  test('the categories menu filters as the tray did, and applies at once', async () => {
    renderLaunchpad();
    const menu = screen.getByRole('button', { name: /Launchpad categories/ });
    expect(menu).toHaveTextContent('All tools');
    fireEvent.click(menu);
    fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Plan' }));
    expect(toolNames()).toEqual(['Planner & Study', 'War Room', 'Comeback Engine', 'College Compass']);
    fireEvent.click(screen.getByRole('button', { name: /Launchpad categories/ }));
    fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Track' }));
    expect(toolNames()).toEqual(['Points Passport']);
    fireEvent.click(screen.getByRole('button', { name: /Launchpad categories/ }));
    fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Practice' }));
    expect(toolNames()).toEqual(['Mark Bank', 'Listening Studio']);
  });

  test('on a phone, Practice also gathers the practice tools, as the tray did', async () => {
    device.mobile = true;
    renderLaunchpad();
    fireEvent.click(screen.getByRole('button', { name: /Launchpad categories/ }));
    fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Practice' }));
    expect(toolNames()).toEqual(expect.arrayContaining(['Mark Bank', 'Listening Studio', 'Paper Trail']));
    expect(toolNames().some(name => LEAVING_TITLES.includes(name ?? ''))).toBe(false);
  });

  test('"How points work" says so in words and opens the points panel', () => {
    renderLaunchpad();
    const points = screen.getByRole('button', { name: 'How points work' });
    expect(points).toHaveAttribute('aria-expanded', 'false');
    fireEvent.click(points);
    expect(points).toHaveAttribute('aria-expanded', 'true');
    expect(screen.getByRole('region', { name: 'How points work' })).toBeInTheDocument();
  });

  test('on a laptop there is no "A place to start" and the card dealer stands beside the opening words', () => {
    renderLaunchpad();
    expect(screen.queryByText('A place to start')).not.toBeInTheDocument();
    expect(screen.queryByText('Your plan for today')).not.toBeInTheDocument();
    expect(document.querySelector('.lp7-intro .lp7-dealer')).toHaveAttribute('src', expect.stringContaining('card-dealer'));
  });

  // The laptop page (tokens.md; Alex, 29 Nov 2026, of every laptop screen spread out: "implement that"): the
  // list and its bar share the frame's one column; a phone or an iPad keeps today's column.
  test('on a laptop the list and its bar take the frame\'s laptop page; a phone keeps its own column', () => {
    renderLaunchpad();
    const column = document.querySelector('.lp-navigation-column');
    const main = document.querySelector('main[data-tool="catalogue"]');
    expect(column).toHaveClass('frame-laptop-page');
    expect(main).toHaveClass('frame-laptop-page');
    expect(column?.className).not.toMatch(/max-w-|px-6/);
    expect(main?.className).not.toMatch(/max-w-|px-4|px-6/);
    cleanup();
    device.mobile = true;
    renderLaunchpad();
    expect(document.querySelector('.lp-navigation-column')).not.toHaveClass('frame-laptop-page');
    expect(document.querySelector('main[data-tool="catalogue"]')).toHaveClass('max-w-4xl');
  });

  test('a tool moved onto the laptop page shares it with its bar; a tool not yet moved keeps its column', () => {
    for (const tool of ['paper-trail', 'topic-atlas', 'college-compass', 'how-they-did-it']) {
      navigation.activeTool = tool;
      renderLaunchpad();
      // A bar spans the same width as its page (Topic Atlas's bar ran 418-1276 over a page of 306-1398).
      expect(document.querySelector('.lp-navigation-column')).toHaveClass('frame-laptop-page');
      expect(document.querySelector(`main[data-tool="${tool}"]`)).toHaveClass('frame-laptop-page');
      cleanup();
    }
    // War Room has not been moved onto the laptop page and keeps its own column.
    navigation.activeTool = 'war-room';
    renderLaunchpad();
    expect(document.querySelector('.lp-navigation-column')).not.toHaveClass('frame-laptop-page');
    expect(document.querySelector('main[data-tool="war-room"]')).toHaveClass('max-w-[1140px]');
  });
});

describe('the three tools that are leaving have no door', () => {
  test('not on the list, in any category or search', () => {
    renderLaunchpad();
    for (const title of LEAVING_TITLES) expect(screen.queryByRole('button', { name: `Open ${title}` })).not.toBeInTheDocument();
    for (const word of ['Catch-Up', 'Possible Life', 'Journey Simulator']) {
      fireEvent.change(screen.getByRole('searchbox', { name: 'Find a tool or task' }), { target: { value: word } });
      for (const title of LEAVING_TITLES) expect(screen.queryByRole('button', { name: `Open ${title}` })).not.toBeInTheDocument();
    }
  });

  test('not in Meet the tools or Help me choose', () => {
    renderLaunchpad();
    fireEvent.click(screen.getByRole('button', { name: 'Meet the tools' }));
    const guide = within(screen.getByRole('list', { name: 'Tools in this guide' }));
    for (const title of LEAVING_TITLES) expect(guide.queryByText(title)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Close Launchpad guide' }));
    fireEvent.click(screen.getByRole('button', { name: 'Help me choose' }));
    // Every goal, every answer: the recommendation is never a leaving tool.
    const goals = screen.getAllByRole('button').filter(button => button.closest('.ui-sheet-body') && button.classList.contains('ui-row'));
    expect(goals.length).toBeGreaterThan(0);
    for (let g = 0; g < goals.length; g += 1) {
      const goal = screen.getAllByRole('button').filter(button => button.closest('.ui-sheet-body') && button.classList.contains('ui-row'))[g];
      fireEvent.click(goal);
      const answers = screen.getAllByRole('button').filter(button => button.closest('.ui-sheet-body') && button.classList.contains('ui-row'));
      for (let a = 0; a < answers.length; a += 1) {
        const answer = screen.getAllByRole('button').filter(button => button.closest('.ui-sheet-body') && button.classList.contains('ui-row'))[a];
        fireEvent.click(answer);
        for (const title of LEAVING_TITLES) expect(screen.queryByRole('button', { name: `Open ${title}` })).not.toBeInTheDocument();
        fireEvent.click(screen.getByRole('button', { name: /Start again/ }));
        fireEvent.click(screen.getAllByRole('button').filter(button => button.closest('.ui-sheet-body') && button.classList.contains('ui-row'))[g]);
      }
      fireEvent.click(screen.getByRole('button', { name: /Back/ }));
    }
  });

  test('not on Home\'s "Pick up where you left off" (a visit saved before they left is skipped)', () => {
    for (const id of ['catch-up-lane', 'your-possible-life', 'journey']) {
      recordVisit('student-a', { kind: 'tool', id, label: id });
      expect(getLastVisit('student-a')).toBeNull();
    }
    recordVisit('student-a', { kind: 'tool', id: 'paper-trail', label: 'Paper Trail' });
    expect(getLastVisit('student-a')?.id).toBe('paper-trail');
  });

  test('not in a module: the shared tool card shows nothing for a leaving tool', () => {
    const { container } = render(<ToolJumpCard toolId="journey" title="Play the Academic Journey Simulator" description="…" ctaLabel="Open the simulator" />);
    expect(container).toBeEmptyDOMElement();
    render(<ToolJumpCard toolId="planner" title="Plan your week" description="…" />);
    expect(screen.getByText('Plan your week')).toBeInTheDocument();
  });

  test('not in the command palette, nor in Future Finder\'s "Explore career paths"', () => {
    const palette = readFileSync(join(process.cwd(), 'components/CommandPalette.tsx'), 'utf8');
    expect(palette).toMatch(/Object\.entries\(TOOL_TITLES\)\.filter\(\(\[id\]\) => !isLeavingTool\(id\)\)/);
    const shell = readFileSync(join(process.cwd(), 'components/InnovationZone.tsx'), 'utf8');
    expect(shell).not.toMatch(/onOpenCareerPaths=/);
    expect([...LEAVING_TOOL_IDS].sort()).toEqual(['answer-architect', 'career-paths', 'catch-up-lane', 'definition-drill', 'diagram-vault',
      'examiners-chair', 'future-finder', 'journey', 'oral-trainer', 'your-possible-life']);
    expect(isLeavingTool('planner')).toBe(false);
  });

  test.each([
    ['catch-up-lane', 'Catch-Up Lane'],
    ['your-possible-life', 'Your Possible Life'],
    ['journey', 'Academic Journey Simulator'],
  ])('its own address still opens it: %s', (id, title) => {
    navigation.activeTool = id;
    renderLaunchpad();
    expect(document.querySelector(`main[data-tool="${id}"]`)).not.toBeNull();
    expect(screen.getByRole('heading', { level: 1, name: title })).toBeInTheDocument();
  });

  test('the old career-paths address still leads to Your Possible Life', () => {
    navigation.activeTool = 'career-paths';
    renderLaunchpad();
    expect(navigation.setActiveTool).toHaveBeenCalledWith('your-possible-life');
  });
});

/* War Room stays (Alex, 4 Dec 2026: "let's keep war room for now - Let's not get rid in case students have
   stuff uploaded there"). Every door it has today is open in the new design. */
describe('War Room keeps its doors', () => {
  test('on the list, in its category and in search', async () => {
    renderLaunchpad();
    expect(screen.getByRole('button', { name: 'Open War Room' })).toBeInTheDocument();
    fireEvent.change(screen.getByRole('searchbox', { name: 'Find a tool or task' }), { target: { value: 'War Room' } });
    expect(toolNames()).toContain('War Room');
  });

  test('on Home\'s "Pick up where you left off", under its own name and its old one', () => {
    for (const id of ['war-room', 'syllabus-xray']) {
      recordVisit('student-c', { kind: 'tool', id, label: 'War Room' });
      expect(getLastVisit('student-c')?.id).toBe(id);
    }
  });

  test('in a module: the shared tool card draws for War Room', () => {
    render(<ToolJumpCard toolId="war-room" title="Map your syllabus in the War Room" description="…" ctaLabel="Open the War Room" />);
    expect(screen.getByText('Map your syllabus in the War Room')).toBeInTheDocument();
  });

  test('in the command palette (the list of leaving tools does not name it)', () => {
    expect(isLeavingTool('war-room')).toBe(false);
    expect(isLeavingTool('syllabus-xray')).toBe(false);
    const palette = readFileSync(join(process.cwd(), 'components/CommandPalette.tsx'), 'utf8');
    expect(palette).toMatch(/'war-room': 'War Room · Subject Coverage'/);
  });

  test.each([
    ['war-room', 'War Room'],
    ['syllabus-xray', 'War Room · Subject Coverage'],
  ])('its address opens it: %s', (id, title) => {
    navigation.activeTool = id;
    renderLaunchpad();
    expect(document.querySelector(`main[data-tool="${id}"]`)).not.toBeNull();
    expect(screen.getByRole('heading', { level: 1, name: title })).toBeInTheDocument();
  });
});

/* The Workshop's six tools left on 29 Nov 2026 ("These are just not going to be a part of the new app"),
   the Junior Cycle Subject Explorer with them ("JC students are not currently using the app"). */
describe('the Workshop tools and the Junior Cycle Subject Explorer have no door', () => {
  const WORKSHOP = ['diagram-vault', 'answer-architect', 'definition-drill', 'oral-trainer', 'examiners-chair'];
  test('the Workshop page lists none of them', () => {
    render(<WipTools onBack={vi.fn()} onOpenTool={vi.fn()} />);
    expect(within(screen.getByRole('list', { name: 'Workshop tools' })).queryAllByRole('button')).toHaveLength(0);
  });

  test('a Junior Cycle student has no Subject Explorer on the Launchpad', () => {
    renderLaunchpad('junior');
    expect(screen.queryByRole('button', { name: 'Open Subject Explorer' })).not.toBeInTheDocument();
  });

  test('not in the command palette or on Home\'s "Pick up where you left off"', () => {
    for (const id of [...WORKSHOP, 'future-finder']) {
      expect(isLeavingTool(id)).toBe(true);
      recordVisit('student-b', { kind: 'tool', id, label: id });
      expect(getLastVisit('student-b')).toBeNull();
    }
  });

  test.each(WORKSHOP)('its own address still opens it: %s', id => {
    navigation.activeTool = id;
    renderLaunchpad();
    expect(document.querySelector(`main[data-tool="${id}"]`)).not.toBeNull();
  });
});

describe('no black card when a tool opens', () => {
  test.each([false, true])('the shell draws no masthead and no first-visit card (phone design: %s)', mobile => {
    device.mobile = mobile;
    for (const id of ['how-they-did-it', 'examiners-chair', 'points-passport', 'college-compass', 'comeback']) {
      navigation.activeTool = id;
      const { unmount } = renderLaunchpad();
      expect(document.querySelector('.lp-masthead, .lp-first-introduction')).toBeNull();
      unmount();
    }
  });
});
