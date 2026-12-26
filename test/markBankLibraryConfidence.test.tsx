import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeAll, expect, it, vi } from 'vitest';
import { loadAtlasModel, modelHeadings, registerAtlasModelFile } from '../components/PaperTrail/atlasModel';
import MarkBankLibrary from '../components/MarkBank/MarkBankLibrary';
import { markBankCurriculumMenu, menuTopicIds } from '../components/MarkBank/curriculumMenu';
import { REVIEWED_CARDS } from '../components/MarkBank/cards/russian/reviewed';
import type { SecCard } from '../types/markBank';
import noAwardFixture from './fixtures/markBankNoAward.json';

afterEach(cleanup);
// Russian is in the single model: the library lists a card under its filed heading, which MarkBank.tsx loads first.
beforeAll(async () => {
  await loadAtlasModel('russian');
  // This unreleased compatibility fixture has no live filing. Register only
  // its reviewed heading in this test; the Arabic lane owns the real filing.
  const heading = modelHeadings('arabic')!.findIndex(t => t.id === 'arabic-0-2');
  if (heading < 0) throw new Error('Missing reviewed production heading');
  registerAtlasModelFile({ v: 2, subjectId: 'arabic', questions: [],
    unplaced: [[noAwardFixture.card.id, [heading]]] });
});

function library(card: SecCard, subjectId = 'russian') {
  const onStart = vi.fn();
  // The questions of a topic are listed on its Browse page (Structure A, 24 Nov 2026), not under the topic list.
  const topicId = menuTopicIds(card, markBankCurriculumMenu(subjectId, 'higher', undefined, [card]))[0];
  render(<MarkBankLibrary subjectId={subjectId} level="higher" cards={[card]} pages={[{ at: 'home' }, { at: 'browse', topicId }]}
    state={{ v: 1, cards: {}, updatedAt: 0 }} now={() => Date.UTC(2026, 10, 12)}
    chooseSubject={vi.fn()} chooseLevel={vi.fn()} canSelectSubject={() => true}
    onStart={onStart} busy={false} ready loading={false} error={false}
    onRetry={vi.fn()} online />);
  const sample = screen.getByText(card.questionRef).closest('button');
  if (!sample) throw new Error('Missing startable library sample');
  return { sample, onStart };
}

it('labels the actual source conflict as confidence review before starting the full task', () => {
  const card = REVIEWED_CARDS.find(candidate => candidate.id === 'ru-2012-hl-c1-2-ii');
  if (!card) throw new Error('Missing reviewed source conflict');
  expect(card.totalMarks).toBe(6);
  const { sample, onStart } = library(card);
  expect(within(sample).getByText('Confidence review')).toBeVisible();
  expect(within(sample).queryByText('6')).not.toBeInTheDocument();
  expect(within(sample).queryByText('marks')).not.toBeInTheDocument();
  fireEvent.click(sample);
  expect(onStart).toHaveBeenCalledWith(expect.any(String), [card]);
});

it('retains the numeric preview for a source-priced task', () => {
  const card = REVIEWED_CARDS.find(candidate => candidate.id === 'ru-2012-hl-c1-1-i');
  if (!card) throw new Error('Missing priced comparison task');
  expect(card.totalMarks).toBe(4);
  const { sample } = library(card);
  expect(within(sample).getByText(String(card.totalMarks), { exact: true })).toBeVisible();
  expect(within(sample).getByText('marks')).toBeVisible();
  expect(within(sample).queryByText('Confidence review')).not.toBeInTheDocument();
});

it('keeps an explicit no-award question discoverable and practisable with the correct label', () => {
  const card = noAwardFixture.card as SecCard;
  const { sample, onStart } = library(card, 'arabic');
  expect(within(sample).getByText('No marks awarded')).toBeVisible();
  expect(within(sample).queryByText('0')).not.toBeInTheDocument();
  fireEvent.click(sample);
  expect(onStart).toHaveBeenCalledWith(expect.any(String), [card]);
});
