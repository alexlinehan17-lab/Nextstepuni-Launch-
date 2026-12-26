/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The phone's own Your setup, My Direction, Topic Atlas, Planner and Milestones (Alex, 15 Dec 2026: "let's
 * implement and push 1,4,5,6,7"). Each is a short page whose parts open on their own page or sheet; each keeps
 * every action the screen had; an iPad and a laptop keep today's screens.
 */
import React from 'react';
import { afterEach, beforeAll, beforeEach, describe, expect, test, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';

const device = vi.hoisted(() => ({ mobile: true }));
const progress = vi.hoisted(() => ({ update: vi.fn() }));

vi.mock('@/contexts/NavigationContext', () => ({
  useNavigation: () => ({ state: { activeTool: null }, goBack: vi.fn() }),
  useOptionalNavigation: () => null,
  useBackStep: () => {},
}));
vi.mock('@/contexts/ProgressContext', () => ({ useProgress: () => ({ rawProgressDoc: {}, updateDemoProgress: progress.update }), useOptionalProgress: () => null }));
vi.mock('@/hooks/useMobileAppDesign', () => ({ useMobileAppDesign: () => device.mobile }));

import MyDirection from '@/components/MyDirection';
import PhoneMyDirection from '@/components/PhoneMyDirection';
import { loadAllAtlasModels } from '@/components/PaperTrail/atlasModel';
import ReviseByTopic from '@/components/PaperTrail/ReviseByTopic';
import { topicsForSubject } from '@/components/PaperTrail/topics';
import { topicMap } from '@/components/PaperTrail/topicMap';
import { ProgressMilestones } from '@/components/dashboard/progress/ProgressMilestones';
import type { MilestonePage } from '@/components/dashboard/progress/PhoneMilestones';
import { ATHLETE_RANKS, type GamificationState } from '@/gamificationConfig';
import PlannerWorkbench from '@/components/launchpad/PlannerWorkbench';
import { subjectsLine } from '@/components/setup/PhoneSetup';
import YourSetupView from '@/components/setup/YourSetupView';
import { DAYS_OF_WEEK, type WeeklyTimetable } from '@/components/subjectData';
import { useInnerPage } from '@/components/ui/PhonePage';
import { createDemoStudentNorthStar, createDemoStudentProfile, DEMO_STUDENT_UID } from '@/data/devStudent';

const TODAY = new Date('2026-10-14T12:00:00');
const at = (width: number) => { Object.defineProperty(window, 'innerWidth', { configurable: true, writable: true, value: width }); };
const dialog = () => within(screen.getByRole('dialog'));

beforeAll(() => loadAllAtlasModels());
beforeEach(() => {
  localStorage.clear(); progress.update.mockClear(); device.mobile = true; at(390);
  vi.stubGlobal('fetch', vi.fn(() => Promise.reject(new Error('no network in jsdom'))));
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); at(1024); });

describe('Your setup on a phone', () => {
  const handlers = () => ({ onBack: vi.fn(), onFinishSetup: vi.fn(), onEditSubjects: vi.fn(), onEditNorthStar: vi.fn(), onOpenSettings: vi.fn(), onAdvanceYear: vi.fn(), onOpenPlanner: vi.fn(), onSetDarkMode: vi.fn(), onSaveExamDate: vi.fn() });
  const draw = (h = handlers()) => {
    render(<YourSetupView profile={createDemoStudentProfile(TODAY)} northStar={createDemoStudentNorthStar(TODAY)} yearGroup="6th" darkMode={false} {...h} />);
    return h;
  };

  test('the grades sit behind one box; its page lists every subject, now and goal, and opens the editor', () => {
    const h = draw();
    expect(screen.queryByText('Politics & Society')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Subjects and goals: 7 subjects, all Higher. Open' }));
    expect(screen.getByText('Politics & Society')).toBeInTheDocument();
    expect(screen.getByText('465')).toBeInTheDocument();
    expect(screen.getByText('577')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Change subjects or goals' }));
    expect(h.onEditSubjects).toHaveBeenCalledOnce();
  });

  test('North Star, the week, the year and the appearance each reach what they change', () => {
    const h = draw();
    fireEvent.click(screen.getByRole('button', { name: /^Your North Star: .* Edit$/ }));
    fireEvent.click(screen.getByRole('button', { name: /^Your study week: 6 study days, rest on Sunday/ }));
    fireEvent.click(screen.getByRole('button', { name: /^Appearance/ }));
    fireEvent.click(dialog().getByRole('radio', { name: 'Dark' }));
    expect(h.onEditNorthStar).toHaveBeenCalledOnce();
    expect(h.onOpenPlanner).toHaveBeenCalledOnce();
    expect(h.onSetDarkMode).toHaveBeenCalledWith(true);
  });

  test('the exam date is changed in its sheet, with the same check on a date that has passed', () => {
    const h = draw();
    fireEvent.click(screen.getByRole('button', { name: /^Exams start/ }));
    const field = dialog().getByLabelText('When do your exams start?');
    fireEvent.change(field, { target: { value: '2020-06-03' } });
    fireEvent.click(dialog().getByRole('button', { name: 'Save date' }));
    expect(h.onSaveExamDate).not.toHaveBeenCalled();
    fireEvent.change(field, { target: { value: '2027-06-02' } });
    fireEvent.click(dialog().getByRole('button', { name: 'Save date' }));
    expect(h.onSaveExamDate).toHaveBeenCalledWith('2027-06-02');
  });

  test('a student who skipped onboarding is asked to finish it', () => {
    const h = handlers();
    render(<YourSetupView profile={null} northStar={null} darkMode={false} {...h} />);
    fireEvent.click(screen.getByRole('button', { name: /Finish setting up/ }));
    expect(h.onFinishSetup).toHaveBeenCalledOnce();
    expect(screen.queryByRole('button', { name: /^Subjects and goals/ })).toBeNull();
  });

  test('the subjects line says the levels as they are', () => {
    const subject = (level: string) => ({ name: level, level, current: null, target: null }) as never;
    expect(subjectsLine([subject('Higher'), subject('Higher')])).toBe('2 subjects, all Higher');
    expect(subjectsLine([subject('Higher'), subject('Ordinary'), subject('Higher')])).toBe('3 subjects, 2 Higher, 1 Ordinary');
    expect(subjectsLine([subject('Common')])).toBe('1 subject');
  });

  test('an iPad keeps today’s page', () => {
    at(820);
    draw();
    expect(screen.getByText('Politics & Society')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^Subjects and goals/ })).toBeNull();
  });
});

describe('My Direction on a phone', () => {
  const draw = () => render(<MyDirection uid={DEMO_STUDENT_UID} northStar={createDemoStudentNorthStar(TODAY)} onBack={vi.fn()} onEditNorthStar={vi.fn()} onOpenFutureFinder={vi.fn()} onOpenPointsPassport={vi.fn()} />);

  test('each idea says where it stands; its sheet changes that and saves it', async () => {
    draw();
    expect(screen.queryByRole('radiogroup')).toBeNull();
    fireEvent.click(await screen.findByRole('button', { name: 'Seeing the World: Curious. Change' }));
    expect(dialog().getAllByRole('radio')).toHaveLength(5);
    fireEvent.click(dialog().getByRole('radio', { name: 'Serious option' }));
    await waitFor(() => expect(progress.update).toHaveBeenCalled());
    expect(JSON.stringify(progress.update.mock.calls[0][0]({}))).toContain('serious-option');
    expect(screen.getByRole('button', { name: 'Seeing the World: Serious option. Change', hidden: true })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Having Real Choices: Curious. Change', hidden: true })).toBeInTheDocument();
  });

  test('an idea the student has achieved says so, with every mark reached', () => {
    const items = [{ id: 'freedom', state: 'achieved' as const, source: 'onboarding' as const, addedAt: '2026-12-01', updatedAt: '2026-12-01' }];
    render(<PhoneMyDirection quote="Keep my options open" loaded items={items} labels={new Map([['freedom', { label: 'Having Real Choices' }]])} states={[{ id: 'curious', label: 'Curious' }]} onState={vi.fn()} onBack={vi.fn()} onEditNorthStar={vi.fn()} />);
    expect(screen.getByRole('button', { name: 'Having Real Choices: Achieved. Change' })).toBeInTheDocument();
  });

  test('an iPad keeps today’s page, with the choices laid out', () => {
    at(820);
    draw();
    expect(screen.queryByRole('button', { name: /Curious\. Change$/ })).toBeNull();
  });
});

describe('Topic Atlas on a phone', () => {
  const subjects = [{ id: 'accounting', label: 'Accounting' }, { id: 'geography', label: 'Geography' }, { id: 'japanese', label: 'Japanese' }];
  const named = (id: string) => subjects.find(subject => subject.id === id)?.label ?? id;
  const draw = () => render(<ReviseByTopic subjects={subjects} mineIds={['accounting', 'geography']} subjectLabel={named} initialSubjectId="accounting" onOpenQuestion={vi.fn()} onBack={vi.fn()} />);
  const asked = (id: string, level: string | null) => topicMap(id, topicsForSubject(id), level, 'reference').orderedByStrand.flatMap(entry => entry.ordered).reduce((sum, topic) => sum + topic.count, 0);

  test('one button holds the subject and the level, and the total is that level’s alone', () => {
    draw();
    expect(screen.getByRole('button', { name: 'Choose topics: Accounting, Higher' })).toBeInTheDocument();
    const higher = asked('accounting', 'higher');
    expect(higher).toBeLessThan(asked('accounting', 'ordinary') + higher);
    expect(screen.getByText(`${higher.toLocaleString()} questions, Course order`)).toBeInTheDocument();
  });

  test('the sheet offers the student’s own subjects first, the rest behind one tile', () => {
    draw();
    fireEvent.click(screen.getByRole('button', { name: /^Choose topics/ }));
    expect(dialog().queryByRole('radio', { name: 'Japanese' })).toBeNull();
    fireEvent.click(dialog().getByRole('button', { name: 'All subjects' }));
    expect(dialog().getByRole('radio', { name: 'Japanese' })).toBeInTheDocument();
  });

  test('a subject, a level and an order chosen together all hold', async () => {
    draw();
    fireEvent.click(screen.getByRole('button', { name: /^Choose topics/ }));
    fireEvent.click(dialog().getByRole('radio', { name: 'Geography' }));
    fireEvent.click(await dialog().findByRole('radio', { name: 'Ordinary' }));
    fireEvent.click(dialog().getByRole('radio', { name: 'Most asked' }));
    fireEvent.click(dialog().getByRole('button', { name: /^Show \d+ topics$/ }));
    expect(screen.getByRole('button', { name: 'Choose topics: Geography, Ordinary' })).toBeInTheDocument();
    expect(screen.getByText(/ questions, Most asked$/i)).toBeInTheDocument();
  });

  test('closing the sheet changes nothing', () => {
    draw();
    fireEvent.click(screen.getByRole('button', { name: /^Choose topics/ }));
    fireEvent.click(dialog().getByRole('radio', { name: 'Geography' }));
    fireEvent.click(dialog().getByRole('button', { name: 'Close' }));
    expect(screen.getByRole('button', { name: 'Choose topics: Accounting, Higher' })).toBeInTheDocument();
  });

  test('search keeps the level on the button, narrows the topics and says when nothing matches', () => {
    draw();
    fireEvent.click(screen.getByRole('button', { name: 'Search topics' }));
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'cost' } });
    expect(screen.getAllByRole('listitem')).toHaveLength(2);
    fireEvent.touchMove(screen.getAllByRole('listitem')[0]);
    expect(screen.getByRole('searchbox')).not.toHaveFocus();
    expect(screen.getByRole('searchbox')).toHaveValue('cost');
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'zzz' } });
    expect(screen.getByText(/No Higher topics match “zzz”/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Choose topics: Accounting, Higher' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Clear' }));
    expect(screen.getAllByRole('listitem').length).toBeGreaterThan(2);
  });

  test('an iPad keeps today’s map', () => {
    at(820);
    draw();
    expect(screen.getByRole('button', { name: 'Choose a subject' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^Choose topics/ })).toBeNull();
  });
});

describe('the planner on a phone', () => {
  const block = (subjectName: string) => ({ subjectName, sessionType: 'practice' as const, durationMinutes: 45 });
  const timetable: WeeklyTimetable = DAYS_OF_WEEK.map((day, index) => ({ day, blocks: index === 0 ? [block('Irish'), block('Accounting')] : index === 1 ? [block('Geography')] : [] }));
  const props = () => ({ uid: 'student-a', timetable, subjects: ['Irish', 'Accounting', 'Geography'], weekStart: new Date(2026, 8, 28), weekOffset: 0, onWeekChange: vi.fn(), restDays: ['Sunday'], duration: 45, onSettings: vi.fn(), onPlanSettingsChange: vi.fn(), isComplete: () => false, isSkipped: () => false, onComplete: vi.fn(), onSkip: vi.fn(), onStudy: vi.fn(), schoolEvents: [], hints: {}, cues: {}, onCueSave: vi.fn(), explanation: <p>The real allocation.</p> });

  test('one day at a time, its first block ready to study and the others to open', () => {
    const p = props();
    render(<PlannerWorkbench {...p} />);
    const days = within(screen.getByRole('group', { name: 'Choose a day' })).getAllByRole('button');
    expect(days).toHaveLength(7);
    fireEvent.click(days[0]);
    expect(days[0]).toHaveAttribute('aria-pressed', 'true');
    expect(screen.queryByText('Geography')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Study this block' }));
    expect(p.onStudy).toHaveBeenCalledOnce();
    expect(p.onStudy.mock.calls[0][0]).toMatchObject({ block: { subjectName: 'Irish' } });
    fireEvent.click(screen.getByRole('button', { name: /^Accounting Practice/ }));
    expect(screen.getByRole('dialog')).toBeInTheDocument();
  });

  test('a rest day says so, and next week and the settings stay a tap away', () => {
    const p = props();
    render(<PlannerWorkbench {...p} />);
    fireEvent.click(screen.getByRole('button', { name: /^Sunday/ }));
    expect(screen.getByText('Rest is part of the plan.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Next timetable week' }));
    expect(p.onWeekChange).toHaveBeenCalledWith(1);
    fireEvent.click(screen.getByRole('button', { name: /^Plan settings/ }));
    expect(screen.getByRole('dialog')).toHaveAccessibleName('Make room for your week.');
    fireEvent.click(dialog().getByRole('button', { name: 'Save' }));
    expect(p.onPlanSettingsChange).toHaveBeenCalledWith(['Sunday'], 45);
  });

  test('the balance of the week opens on its own page, with the reasons behind the plan', () => {
    render(<PlannerWorkbench {...props()} />);
    expect(screen.queryByText('The real allocation.')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: /^The balance of your week/ }));
    expect(screen.getByText('The real allocation.')).toBeInTheDocument();
    expect(screen.getByText('3 subjects, 3 blocks')).toBeInTheDocument();
  });
});

describe('Milestones on a phone', () => {
  const state: GamificationState = {
    totalPointsEarned: 650, currentStreak: 4, longestStreak: 9, modulesCompleted: 1, sectionsCompleted: 12, categoriesCompleted: 0,
    totalReflections: 3, totalTimetableSessions: 5, northStarCategory: null, currentRank: ATHLETE_RANKS[1], nextRank: ATHLETE_RANKS[2], rankProgress: 31,
    unlockedAchievements: [], achievementTimestamps: {}, weeklyGoalProgress: {}, weekStartDate: '',
    personalBests: { bestDayReflections: 2, bestDayPoints: 112, bestDaySections: 8, bestWeekPoints: 486, bestWeekSessions: 11 },
    journeyMilestones: 0, streakShields: 0,
  };
  const claimReward = vi.fn().mockResolvedValue(undefined);
  const pointsReload = vi.fn();
  function Page() {
    const inner = useInnerPage<MilestonePage>();
    return <ProgressMilestones state={state} streak={{ currentStreak: 4, longestStreak: 9, lastActiveDate: '' }} sessions={[]} strategyMastery={{}} curriculumLevel="senior" pointsAvailable={300} pointsReload={pointsReload} inner={inner}
      weeklyChallenge={{ challenge: { id: 'focus', title: 'Focus Master', description: 'Use Deep Focus in four sessions.', metric: 'strategy-sessions', target: 4, rewardPoints: 100, icon: 'Brain' }, current: 4, isCompleted: true, isClaimed: false, isLoaded: true, claimReward, reload: vi.fn() }} />;
  }

  test('rank, figures and targets on the page; the records open on their own page and come back', () => {
    render(<Page />);
    expect(screen.getByRole('progressbar', { name: 'Rank progress' })).toHaveAttribute('aria-valuenow', '31');
    expect(screen.queryByText('486')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: /^Best efforts/ }));
    expect(within(screen.getByRole('region', { name: 'In a day' })).getByText('112')).toBeInTheDocument();
    expect(within(screen.getByRole('region', { name: 'In a week' })).getByText('486')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(screen.getByRole('heading', { name: 'The work adds up.' })).toBeInTheDocument();
  });

  test('the badges, the methods and the term each have their page', () => {
    render(<Page />);
    for (const [row, title] of [[/^Marks of progress/, 'Marks of progress'], [/^From knowing to doing/, 'From knowing to doing'], [/^A term taking shape/, 'A term taking shape']] as const) {
      fireEvent.click(screen.getByRole('button', { name: row }));
      expect(screen.getAllByText(title).length + screen.queryAllByRole('region', { name: title }).length).toBeGreaterThan(0);
      fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    }
  });

  test('a finished weekly challenge is claimed from its sheet', async () => {
    render(<Page />);
    fireEvent.click(screen.getByRole('button', { name: /^Weekly challenge/ }));
    fireEvent.click(dialog().getByRole('button', { name: 'Claim 100 JP' }));
    expect(claimReward).toHaveBeenCalledTimes(1);
    await waitFor(() => expect(pointsReload).toHaveBeenCalledTimes(1));
  });
});
