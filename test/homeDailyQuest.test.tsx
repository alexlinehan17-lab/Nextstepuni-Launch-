/**
 * The daily quest on Home on a phone, as a row under today's plan. The My Progress board Alex approved (25 Nov
 * 2026) leaves "Today" off its Overview with the words "Today's plan and the daily quest (both on Home)". "Today"
 * held the quest and the only button that claims its points, so with it gone from My Progress on a phone the
 * quest is drawn on Home. The Home board does not draw the row, so he was asked on 2 December 2026 and chose
 * "Keep it on Home" (HOME_DAILY_QUEST in components/KnowledgeTree.tsx).
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';
import HomeNextStep, { type HomeQuest } from '../components/HomeNextStep';

afterEach(cleanup);
const plan = { blocks: [{ subjectName: 'Irish', durationMinutes: 25, sessionType: 'revision' as const }], completions: [], hasProfile: true, onProgress: vi.fn(), part: 'today' as const };
const done: HomeQuest = { quest: { title: 'Keep your streak alive', rewardPoints: 25, target: 1 }, current: 1, isCompleted: true, isClaimed: false, dayNumber: 3 };

test('Home on a phone passes the quest to today\'s plan; with no quest there is no row', () => {
  const home = readFileSync(join(process.cwd(), 'components/KnowledgeTree.tsx'), 'utf8');
  expect(home).toMatch(/const HOME_DAILY_QUEST: boolean = true;/);
  expect(home).toMatch(/<HomeNextStep part="today" quest=\{HOME_DAILY_QUEST \? questState : undefined\} onClaimQuest=\{onClaimQuestReward\}/);
  render(<HomeNextStep {...plan} />);
  expect(screen.queryByRole('list', { name: 'Daily quest' })).toBeNull();
  expect(screen.queryByText('Daily quest')).toBeNull();
});

test('passed a completed quest, the row names it and its button claims the points', () => {
  const claim = vi.fn();
  render(<HomeNextStep {...plan} quest={done} onClaimQuest={claim} />);
  const row = screen.getByRole('list', { name: 'Daily quest' });
  expect(row).toHaveTextContent('Daily quest');
  expect(row).toHaveTextContent('Keep your streak alive');
  expect(row).toHaveTextContent('Completed');
  fireEvent.click(screen.getByRole('button', { name: 'Claim 25 JP' }));
  expect(claim).toHaveBeenCalledTimes(1);
});

test('a quest under way shows how far along it is, and a claimed one has no button', () => {
  const view = render(<HomeNextStep {...plan} quest={{ ...done, quest: { ...done.quest, target: 3 }, current: 2, isCompleted: false }} onClaimQuest={vi.fn()} />);
  expect(screen.getByRole('list', { name: 'Daily quest' })).toHaveTextContent('2 of 3');
  expect(screen.queryByRole('button', { name: /^Claim / })).toBeNull();
  view.rerender(<HomeNextStep {...plan} quest={{ ...done, isClaimed: true }} onClaimQuest={vi.fn()} />);
  expect(screen.getByRole('list', { name: 'Daily quest' })).toHaveTextContent('Completed · points claimed');
  expect(screen.queryByRole('button', { name: /^Claim / })).toBeNull();
});
