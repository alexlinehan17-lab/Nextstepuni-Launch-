/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Maths in Mark Bank as Paper 1 and Paper 2 (Alex, 29 Nov 2026; before-building shots/5-mb-*.png). At Higher
 * and Ordinary the home shows two rows, Paper 1 and Paper 2; each question sits under the paper that printed
 * it; a topic appears under each paper that asked it, with only that paper's questions, the biggest first.
 * Foundation stays one row. Every count comes from the cards and matches the papers report
 * (build/evidence/maths-papers/REPORT.md).
 */
import React from 'react';
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import MarkBankLibrary, { type LibraryPage } from '../components/MarkBank/MarkBankLibrary';
import { loadCards, type Level } from '../components/MarkBank/deck';
import { loadAtlasModel, modelHeadings } from '../components/PaperTrail/atlasModel';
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

describe('Maths at Higher and Ordinary: Paper 1 and Paper 2', () => {
  it.each([['higher', 925, 992, 24, 22], ['ordinary', 987, 1147, 13, 15]] as const)(
    'every %s card sits under exactly one paper, and the two rows add up to the level', (level, p1, p2, t1, t2) => {
      const cards = decks[level];
      const menu = markBankCurriculumMenu('maths', level, undefined, cards);
      expect(menu.strands.map(strand => strand.title)).toEqual(['Paper 1', 'Paper 2']);
      const inRow = menu.strands.map(strand => new Set(strand.topics.flatMap(topic => cardsForMenuTopic(topic.id, cards, menu).map(card => card.id))));
      for (const card of cards) {
        expect(printedPaper(card), card.id).not.toBeNull();
        expect(inRow.filter(row => row.has(card.id)).length, card.id).toBe(1);
        expect(inRow[printedPaper(card)! - 1].has(card.id), card.id).toBe(true);
        expect(menuTopicIds(card, menu).length, card.id).toBeGreaterThan(0);
      }
      expect([inRow[0].size, inRow[1].size]).toEqual([p1, p2]);
      expect(inRow[0].size + inRow[1].size).toBe(cards.length);
      expect(menu.strands.map(strand => strand.topics.length)).toEqual([t1, t2]);

      library(level);
      const rows = within(screen.getByRole('list', { name: 'All topics' })).getAllByRole('button');
      expect(rows).toHaveLength(2);
      expect(rows[0]).toHaveTextContent(`Paper 1${t1} topics · ${p1.toLocaleString()} questions, none tried yet`);
      expect(rows[1]).toHaveTextContent(`Paper 2${t2} topics · ${p2.toLocaleString()} questions, none tried yet`);
    });

  it('keeps the Topic Atlas heading names and lists each paper biggest first', () => {
    const cards = decks.higher;
    const menu = markBankCurriculumMenu('maths', 'higher', undefined, cards);
    const names = new Set((modelHeadings('maths') ?? []).map(topic => topic.title));
    for (const strand of menu.strands) {
      for (const topic of strand.topics) expect(names.has(topic.title), topic.title).toBe(true);
      const counts = strand.topics.map(topic => cardsForMenuTopic(topic.id, cards, menu).length);
      expect(counts).toEqual([...counts].sort((a, b) => b - a));
    }
    // The report's counts for a topic on both papers: Area & Volume, 29 on Paper 1 and 75 on Paper 2.
    const areaVolume = menu.strands.map(strand => strand.topics.find(topic => topic.title === 'Area & Volume')!);
    expect(areaVolume.map(topic => cardsForMenuTopic(topic.id, cards, menu).length)).toEqual([29, 75]);
    // Its page on Paper 2 (shots/5-mb-av-paper2-light.png): 14 exam years, Section A 10 and Section B 65.
    const onPaper2 = cardsForMenuTopic(areaVolume[1].id, cards, menu);
    expect(new Set(onPaper2.map(card => card.year)).size).toBe(14);
    const sections = new Map<string, number>();
    for (const card of onPaper2) sections.set(card.section, (sections.get(card.section) ?? 0) + 1);
    expect([...sections.values()].sort((x, y) => x - y)).toEqual([10, 65]);
    expect(menu.strands[0].topics[0].title).toBe('Differentiation - Applications');
    expect(menu.strands[1].topics[0].title).toBe('Probability');
  });

  it('puts the 2011 Ordinary Paper 1 booklet ("…000EV") under Paper 1', () => {
    const cards = decks.ordinary.filter(card => /000EV/.test(card.paperFileid ?? ''));
    expect(cards.length).toBe(49);
    const menu = markBankCurriculumMenu('maths', 'ordinary', undefined, decks.ordinary);
    for (const card of cards) expect(menuTopicIds(card, menu).every(id => id.endsWith('~p1')), card.id).toBe(true);
  });

  it('practising from inside Paper 1 serves only Paper 1 questions', () => {
    const cards = decks.higher;
    const menu = markBankCurriculumMenu('maths', 'higher', undefined, cards);
    const { onStart, onPagesChange, go } = library('higher');
    fireEvent.click(within(screen.getByRole('list', { name: 'All topics' })).getAllByRole('button')[0]);
    const strandPages = onPagesChange.mock.calls.at(-1)![0] as LibraryPage[];
    expect(strandPages.at(-1)).toMatchObject({ at: 'strand', strandId: menu.strands[0].id });
    go(strandPages);
    expect(screen.getByRole('heading', { level: 1, name: 'Paper 1' })).toBeInTheDocument();
    expect(screen.getByText('925 questions. You have not tried any yet.')).toBeInTheDocument();
    const topic = menu.strands[0].topics.find(item => item.title === 'Area & Volume')!;
    fireEvent.click(within(screen.getByRole('list', { name: 'Topics in Paper 1' })).getByRole('button', { name: /^Area & Volume,/ }));
    const topicPages = onPagesChange.mock.calls.at(-1)![0] as LibraryPage[];
    go(topicPages);
    // As the agreed list: Area & Volume is thirteenth on Paper 1 (29 questions, after Algebra - Cubics's 29).
    expect(screen.getByText('Paper 1 · 13')).toBeInTheDocument();
    expect(screen.getByText(/^29 questions from \d+ exam years?\.$/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /^Practise \d+ questions/ }));
    expect(onStart).toHaveBeenCalledTimes(1);
    const [topicId, seed] = onStart.mock.calls[0] as [string, SecCard[]];
    expect(topicId).toBe(topic.id);
    expect(seed.length).toBeGreaterThan(0);
    for (const card of seed) expect(printedPaper(card), card.id).toBe(1);
    for (const card of cardsForMenuTopic(topicId, cards, menu)) expect(printedPaper(card), card.id).toBe(1);
  });
});

describe('Maths at Foundation: one row', () => {
  it('keeps one row of all ten topics, though its 2015 to 2018 cards are cited "Paper 1"', () => {
    const menu = markBankCurriculumMenu('maths', 'foundation', undefined, decks.foundation);
    expect(menu.strands).toHaveLength(1);
    library('foundation');
    const row = within(screen.getByRole('list', { name: 'All topics' })).getByRole('button');
    expect(row).toHaveTextContent('All 10 topics');
    expect(row).toHaveTextContent('1,137 questions, none tried yet');
    expect(screen.queryByText('Paper 2')).not.toBeInTheDocument();
  });
});
