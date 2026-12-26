/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper numbers and counts are independent of the syllabus index. Keep the old bookmarks working.
 */
import React from 'react';
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import MarkBankLibrary, { type LibraryPage } from '../components/MarkBank/MarkBankLibrary';
import { loadCards, type Level } from '../components/MarkBank/deck';
import { loadAtlasModel, askRecord, modelHeadingGroups } from '../components/PaperTrail/atlasModel';
import { cardsForMenuTopic, markBankCurriculumMenu, menuTopicIds, printedPaper } from '../components/MarkBank/curriculumMenu';
import type { SecCard } from '../types/markBank';

afterEach(cleanup);
const NOW = Date.UTC(2026, 10, 29, 12);
const decks: Record<Level, SecCard[]> = { higher: [], ordinary: [], foundation: [] } as unknown as Record<Level, SecCard[]>;
beforeAll(async () => {
  await loadAtlasModel('maths');
  for (const level of ['higher', 'ordinary', 'foundation'] as const) decks[level] = (await loadCards('maths', level)).filter(card => !card.audioMaterial);
}, 60000);

function library(level: Level, pages?: LibraryPage[]) {
  const onStart = vi.fn();
  const onPagesChange = vi.fn();
  const props = {
    subjectId: 'maths', level, cards: decks[level], state: { v: 1 as const, cards: {}, updatedAt: 0 }, now: () => NOW,
    chooseSubject: vi.fn(), chooseLevel: vi.fn(), canSelectSubject: () => true, onStart, busy: false, ready: true,
    loading: false, error: false, onRetry: vi.fn(), online: true,
  };
  const view = render(<MarkBankLibrary {...props} pages={pages} onPagesChange={onPagesChange} />);
  const go = (next: LibraryPage[]) => view.rerender(<MarkBankLibrary {...props} pages={next} onPagesChange={onPagesChange} />);
  return { onStart, onPagesChange, go };
}

describe('Maths uses one topic list and a paper filter', () => {
  it.each([['higher', 925, 992], ['ordinary', 987, 1147]] as const)(
    'files every %s question under its cited paper and a course or former heading', (level, p1, p2) => {
      const cards = decks[level];
      const menu = markBankCurriculumMenu('maths', level, undefined, cards);
      expect(menu.strands.map(s => s.title)).toEqual([
        'Statistics and Probability', 'Geometry and Trigonometry', 'Number', 'Algebra', 'Functions', 'Former syllabus',
      ]);
      const headings = menu.strands.flatMap(s => s.topics.map(t => [t.id, t.title]));
      expect(headings).toEqual(modelHeadingGroups('maths', level).flatMap(g => g.topics.map(t => [t.id, t.title])));
      const available = new Set(headings.map(([id]) => id));
      for (const card of cards) {
        expect(printedPaper(card), card.id).not.toBeNull();
        expect(askRecord(card.id)?.paperSection, card.id).toBe('Paper ' + printedPaper(card));
        const ids = menuTopicIds(card, menu);
        expect(ids.length, card.id).toBeGreaterThan(0);
        expect(ids.every(id => available.has(id)), card.id).toBe(true);
      }
      expect([1, 2].map(n => cards.filter(c => printedPaper(c) === n).length)).toEqual([p1, p2]);
      expect(p1 + p2).toBe(cards.length);
      library(level);
      expect(within(screen.getByRole('list', { name: 'All topics' })).getAllByRole('button')).toHaveLength(6);
    });

  it('keeps saved selections from the old paper rows on the original papers', () => {
    const cards = decks.higher;
    const menu = markBankCurriculumMenu('maths', 'higher', undefined, cards);
    const [one, two] = [1, 2].map(n => cardsForMenuTopic('mathematics-higher-area-volume~p' + n, cards, menu));
    expect([one.length, two.length]).toEqual([29, 75]);
    expect(one.every(c => printedPaper(c) === 1)).toBe(true);
    expect(two.every(c => printedPaper(c) === 2)).toBe(true);
    expect(new Set(two.map(c => c.year)).size).toBe(14);
    const sections = new Map<string, number>();
    for (const c of two) sections.set(c.section, (sections.get(c.section) ?? 0) + 1);
    expect([...sections.values()].sort((x, y) => x - y)).toEqual([10, 65]);
    const old = 'mathematics-higher-algebra-cubics';
    const retired = cardsForMenuTopic(old, cards, menu);
    expect(retired.length).toBeGreaterThan(0);
    expect(cardsForMenuTopic(old + '~p1', cards, menu)).toEqual(retired.filter(c => printedPaper(c) === 1));
  });

  it('puts the 2011 Ordinary Paper 1 booklet ("…000EV") under Paper 1', () => {
    const cards = decks.ordinary.filter(card => /000EV/.test(card.paperFileid ?? ''));
    expect(cards.length).toBe(49);
    for (const card of cards) expect(askRecord(card.id)?.paperSection, card.id).toBe('Paper 1');
  });

  it.each([1, 2])('limits a topic practice session to Paper %d', async n => {
    const menu = markBankCurriculumMenu('maths', 'higher', undefined, decks.higher);
    const { onStart, onPagesChange, go } = library('higher');
    fireEvent.click(screen.getByRole('button', { name: /Paper section.*All sections/ }));
    fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Paper ' + n }));
    fireEvent.click(within(screen.getByRole('list', { name: 'All topics' })).getAllByRole('button')[2]);
    const strandPages = onPagesChange.mock.calls.at(-1)![0] as LibraryPage[];
    expect(strandPages.at(-1)).toMatchObject({ at: 'strand', strandId: menu.strands[2].id });
    go(strandPages);
    const topic = menu.strands[2].topics.find(item => item.title === 'Length, area and volume')!;
    fireEvent.click(screen.getByRole('button', { name: /^Length, area and volume,/ }));
    go(onPagesChange.mock.calls.at(-1)![0] as LibraryPage[]);
    fireEvent.click(screen.getByRole('button', { name: /^Practise \d+ questions/ }));
    expect(onStart).toHaveBeenCalledTimes(1);
    const [topicId, seed] = onStart.mock.calls[0] as [string, SecCard[]];
    expect(topicId).toBe(topic.id);
    expect(seed.length).toBeGreaterThan(0);
    expect(seed.every(card => printedPaper(card) === n && menuTopicIds(card, menu).includes(topicId))).toBe(true);
  });

  it('keeps one Foundation paper, the five strands and only its own archived material', () => {
    const menu = markBankCurriculumMenu('maths', 'foundation', undefined, decks.foundation);
    expect(menu.strands).toHaveLength(6);
    expect(menu.strands.at(-1)?.topics.map(t => t.title)).toEqual(['Areas and volumes']);
    expect(decks.foundation).toHaveLength(1137);
    library('foundation');
    expect(screen.queryByRole('button', { name: /Paper section/ })).not.toBeInTheDocument();
    expect(screen.queryByText('Paper 2')).not.toBeInTheDocument();
  });
});
