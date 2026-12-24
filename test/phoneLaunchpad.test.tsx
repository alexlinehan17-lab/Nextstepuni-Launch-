/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The phone's Launchpad (Alex, 15 Dec 2026: "B is the best"): tools under three headings with Mark Bank leading,
 * the search in the bar, opening full screen. An iPad and a laptop keep today's list. A tool that needs the
 * student's subjects, or that a counsellor recommended, still says so; no tool a student can open is lost.
 */
import React from 'react';
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';

const navigation = vi.hoisted(() => ({ setActiveTool: vi.fn() }));
const device = vi.hoisted(() => ({ mobile: true }));

vi.mock('@/contexts/NavigationContext', () => ({
  useNavigation: () => ({
    state: { activeTool: null }, setActiveTool: navigation.setActiveTool, goBack: vi.fn(),
    navigateToInnovationZone: vi.fn(), navigateToModule: vi.fn(), navigateToStudySession: vi.fn(),
  }),
  useOptionalNavigation: () => null,
  useBackStep: () => {},
}));
vi.mock('@/hooks/useMobileAppDesign', () => ({ useMobileAppDesign: () => device.mobile }));
vi.mock('@/hooks/useTopicMastery', () => ({ useTopicMastery: () => ({ mastery: {} }) }));
vi.mock('@/components/gc/gcNotifications', () => ({ getNotifications: () => Promise.resolve([]) }));

import InnovationZone from '@/components/InnovationZone';
import PhoneLaunchpad, { LaunchpadToolSearch, PHONE_TOOL_SECTIONS, type PhoneLaunchpadTool } from '@/components/launchpad/PhoneLaunchpad';
import { DRAWING_EDGES, LINE_DRAWINGS } from '@/components/launchpad/ToolMasthead';
import { TopBar } from '@/components/ui/Bars';
import { createDevStudentProfile, createDevStudentSession } from '@/data/devStudent';

const IPAD = 'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile/15E148 Safari/604.1';
const width = window.innerWidth;
const setWidth = (value: number) => Object.defineProperty(window, 'innerWidth', { configurable: true, writable: true, value });

function renderLaunchpad(cycle: 'senior' | 'junior' = 'senior') {
  const user = cycle === 'junior'
    ? { ...createDevStudentSession(), yearGroup: '3rd' as const, curriculumLevel: 'junior' as const }
    : { ...createDevStudentSession(), yearGroup: '6th' as const, curriculumLevel: 'senior' as const };
  return render(
    <InnovationZone onBack={vi.fn()} user={user}
      initialSubjectProfile={createDevStudentProfile(new Date('2026-08-09T12:00:00.000Z'))}
      settings={{ language: 'en', avatar: '', darkMode: false, cardStyle: 'default', defaultWorkMinutes: 25 }}
      updateSetting={vi.fn()} />,
  );
}
const doors = (scope: HTMLElement) => within(scope).getAllByRole('button', { name: /^Open / }).map(door => door.getAttribute('aria-label')!.slice(5));
const tool = (id: string, title: string, more: Partial<PhoneLaunchpadTool> = {}): PhoneLaunchpadTool =>
  ({ id, title, description: `${title} in full.`, tag: 'Practice', pending: false, locked: false, ...more });

beforeEach(() => { device.mobile = true; setWidth(390); navigation.setActiveTool.mockClear(); });
afterEach(() => { cleanup(); setWidth(width); vi.restoreAllMocks(); });

describe('the list on a phone', () => {
  test('the tools stand under three headings, Mark Bank first with its full line', () => {
    renderLaunchpad();
    const lists = PHONE_TOOL_SECTIONS.map(section => [section.title, doors(screen.getByRole('list', { name: section.title }))]);
    expect(lists).toEqual([
      ['Practise for the exam', ['Mark Bank', 'Paper Trail', 'Listening Studio', 'Topic Atlas', 'Command-Word Reflex']],
      ['Stay on track', ['Planner & Study', 'War Room', 'Comeback Engine', 'Coursework Studio']],
      ['Plan what comes next', ['Future Finder', 'College Compass', 'Points Passport', 'How They Did It']],
    ]);
    expect(screen.getByRole('button', { name: 'Open Mark Bank' })).toHaveTextContent('Flashcards from real exam questions');
    expect(screen.getByRole('button', { name: 'Open Paper Trail' })).toHaveTextContent('Past papers');
  });

  test('a box opens its tool, and "Help me choose" is the one way in to guidance', () => {
    renderLaunchpad();
    expect(screen.queryByRole('button', { name: 'Meet the tools' })).toBeNull();
    expect(screen.getByRole('button', { name: 'Help me choose' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Open Topic Atlas' }));
    expect(navigation.setActiveTool).toHaveBeenCalledWith('topic-atlas');
  });

  // Mark Bank and Topic Atlas open to juniors with the first released Junior Cycle deck, Listening Studio with the first
  // one that has listening cards (MarkBank/juniorRelease.ts).
  test('a Junior Cycle student has their eight tools, Mark Bank leading, and no empty heading', () => {
    const { container } = renderLaunchpad('junior');
    expect(doors(container)).toEqual(['Mark Bank', 'Paper Trail', 'Listening Studio', 'Topic Atlas', 'Command-Word Reflex', 'Planner & Study', 'Comeback Engine', 'How They Did It']);
    expect(container.querySelector('.lpp-lead')).not.toBeNull();
  });

  test.each([['an iPad upright', 744, IPAD, true], ['a wide tablet', 1024, IPAD, true], ['a laptop', 1440, undefined, false]])(
    '%s keeps today\'s list', (_name, size, agent, mobile) => {
      setWidth(size as number);
      device.mobile = mobile as boolean;
      if (agent) vi.spyOn(window.navigator, 'userAgent', 'get').mockReturnValue(agent as string);
      const { container } = renderLaunchpad();
      expect(container.querySelector('.lpp')).toBeNull();
      expect(container.querySelectorAll('.lp7-tool')).toHaveLength(13);
    });
});

describe('what a tool says about itself', () => {
  const show = (tools: PhoneLaunchpadTool[]) => render(<PhoneLaunchpad tools={tools} guide={null} dealer="/dealer.png" onOpen={vi.fn()} />);

  test('needs subjects, still loading, or recommended', () => {
    show([tool('planner', 'Planner & Study', { locked: true }), tool('comeback', 'Comeback Engine', { pending: true }), tool('mark-bank', 'Mark Bank', { recommendation: 'Ms Byrne' })]);
    expect(screen.getByRole('button', { name: 'Set up profile to unlock Planner & Study' })).toHaveTextContent('Add your subjects to unlock');
    expect(screen.getByRole('button', { name: 'Loading profile for Comeback Engine' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Open Mark Bank' })).toHaveTextContent('Recommended by Ms Byrne');
  });

  test('a tool no heading names joins the last one, with its own line', () => {
    show([tool('paper-trail', 'Paper Trail'), tool('new-tool', 'New Tool')]);
    expect(within(screen.getByRole('list', { name: 'Plan what comes next' })).getByRole('button', { name: 'Open New Tool' })).toHaveTextContent('New Tool in full.');
  });

  test('every line drawing has its edges, so none is drawn at the wrong size', () => {
    expect(Object.keys(DRAWING_EDGES).sort()).toEqual([...LINE_DRAWINGS].sort());
  });
});

describe('finding a tool', () => {
  test('the bar\'s search opens full screen with every tool, and opening one closes it', async () => {
    renderLaunchpad();
    fireEvent.click(screen.getByRole('button', { name: 'Find a tool' }));
    const search = screen.getByRole('dialog', { name: 'Find a tool' });
    expect(doors(search)).toHaveLength(13);
    const field = within(search).getByRole('searchbox', { name: 'Find a tool or task' });
    expect(field).toHaveFocus();
    fireEvent.change(field, { target: { value: 'cao' } });
    expect(doors(search)).toEqual(['College Compass', 'Points Passport']);
    fireEvent.click(within(search).getByRole('button', { name: 'Open Points Passport' }));
    expect(navigation.setActiveTool).toHaveBeenCalledWith('points-passport');
    await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Find a tool' })).toBeNull());
  });

  test('dragging the list puts the keyboard away, and what was typed stays', () => {
    render(<LaunchpadToolSearch tools={[tool('paper-trail', 'Paper Trail')]} onOpen={vi.fn()} onClose={vi.fn()} />);
    const field = screen.getByRole('searchbox');
    field.focus();
    fireEvent.change(field, { target: { value: 'paper' } });
    expect(field).toHaveFocus();
    fireEvent.touchMove(screen.getByRole('button', { name: 'Open Paper Trail' }));
    expect(field).not.toHaveFocus();
    expect(field).toHaveValue('paper');
  });

  test('nothing found says so, and Close leaves', () => {
    const close = vi.fn();
    render(<LaunchpadToolSearch tools={[tool('paper-trail', 'Paper Trail')]} onOpen={vi.fn()} onClose={close} />);
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'zzz' } });
    expect(screen.getByText('No matching tools.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Close' }));
    expect(close).toHaveBeenCalledTimes(1);
  });

  test('a bar with a field holds only the leave control and the field', () => {
    const { container } = render(<TopBar leave={{ kind: 'close', onPress: vi.fn() }} field={<input aria-label="Find" />} />);
    expect(container.querySelector('.ui-bar--field .ui-bar-field input')).not.toBeNull();
    expect(container.querySelectorAll('.ui-bar-slot')).toHaveLength(1);
  });
});
