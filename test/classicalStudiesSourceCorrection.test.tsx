import React from 'react';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fireEvent, render, screen } from '@testing-library/react';
import { expect, test, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { CARDS as HIGHER_CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { isPointCard, tariffReconciles } from '../types/markBank';
import review from '../scripts/markbank/authoring/reviews/classical-corrections-20261130/correction.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

const card = CARDS.find(candidate => candidate.id === 'clas-2025-ol-q10a')!;
const reviewDir = 'scripts/markbank/authoring/reviews/classical-corrections-20261130/';

test('2025 Ordinary Q10(a) uses its own four-mark scheme line and both complete extracts', () => {
  expect(isPointCard(card)).toBe(true);
  if (!isPointCard(card)) throw new Error('Expected the retained point card');
  const paper = readFileSync(reviewDir + 'paper-page.txt', 'utf8');
  const scheme = readFileSync(reviewDir + 'scheme-page.txt', 'utf8');
  expect(scheme).toContain('(a) 4 marks: Medea or Philoctetes.');
  expect(card.stem).toBe(paper.slice(paper.indexOf('Extract A is'), paper.indexOf('(a)')).replace(/\s+/g, ' ').trim());
  expect(card.stem).toContain('Say something to me.');
  expect(card.questionText).toBe(review.before.questionText);
  expect(card.conceptId).toBe(review.before.conceptId);
  expect(card.topicId).toBe(review.before.topicId);
  expect(card.sourceMaterial?.pages).toEqual([12]);
  expect(card.totalMarks).toBe(4);
  expect(card.rows).toEqual([{ id: 'r-1', kind: 'point', verbatim: 'Medea or Philoctetes.', marks: 4 }]);
  expect(tariffReconciles(card)).toBe(true);
  expect(marksClaimed(card, {})).toBe(0);
  expect(marksClaimed(card, { 'r-1': 'no' })).toBe(0);
  expect(marksClaimed(card, { 'r-1': 'yes' })).toBe(4);
  // A saved claim for the removed Q11 line must not add marks.
  expect(marksClaimed(card, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(4);
});

test('the real session reveals one answer and records four available marks', async () => {
  const onGrade = vi.fn();
  render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
  expect(screen.queryByText('Medea or Philoctetes.')).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
  fireEvent.click(await screen.findByRole('button', { name: /Medea or Philoctetes/ }));
  expect(screen.queryByText(/for any valid lines/)).not.toBeInTheDocument();
  expect(screen.getByText(/You claimed 4 of 4 marks/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ marksClaimed: 4, marksAvailable: 4 }));
});

test('the authoring correction is idempotent and rejects missing, duplicate or changed input', () => {
  const output = execFileSync('python3', ['-c', `
import copy, json, sys
sys.path.insert(0, 'scripts/markbank/authoring')
from cl_source_corrections import apply_source_corrections, REVIEW
r = json.loads(REVIEW.read_text())
before = dict(r['before'], coversAsks=1)
expected = dict(r['after'], coversAsks=1)
assert apply_source_corrections([before]) == [expected]
assert before == dict(r['before'], coversAsks=1)
assert apply_source_corrections([expected]) == [expected]
assert apply_source_corrections([dict(before, stem=expected['stem'])]) == [expected]
drift = copy.deepcopy(before)
drift['totalMarks'] = 99
for cards in ([], [before, before], [drift]):
    try:
        apply_source_corrections(cards)
    except ValueError:
        continue
    raise AssertionError('Unreviewed input accepted')
print('passed')
`], { encoding: 'utf8' });
  expect(output.trim()).toBe('passed');
});

test('long passages retain the second source and its ending under the correct heading', () => {
  const piratePassage = HIGHER_CARDS.find(candidate => candidate.id === 'clas-2025-hl-q8a')!;
  expect(piratePassage.stem).toContain('Extract B');
  expect(piratePassage.stem).toMatch(/and got most of them into his power\.$/);
  expect(piratePassage.stem!.length).toBeGreaterThan(2200);
  expect(piratePassage.sourceMaterial?.pages).toEqual([10]);

  for (const id of ['clas-2025-hl-q4a', 'clas-2025-hl-q4b']) {
    const stem = HIGHER_CARDS.find(candidate => candidate.id === id)!.stem!;
    // The PDF has two columns: each heading must precede its own passage.
    expect(stem).toContain('Extract A: Euripides’ Medea Do you');
    expect(stem).toContain('remain one day. Extract B: Sophocles’ Philoctetes “I know');
    expect(stem).toMatch(/most god-fearing man in the world!”$/);
  }
  for (const id of ['clas-2025-ol-q10a', 'clas-2025-ol-q10c', 'clas-2025-ol-q10d']) {
    expect(CARDS.find(candidate => candidate.id === id)!.stem).toMatch(/Say something to me\.$/);
  }
});

test('passage restoration preserves manual scoring and rejects source or identity drift', () => {
  const output = execFileSync('python3', ['-c', `
import copy, json, sys
sys.path.insert(0, 'scripts/markbank/authoring')
from cl_full_stems import restore_source_stems, REVIEW
records = json.loads(REVIEW.read_text())['cards']
cards = [dict(r['identity'], id=r['id'], stem=r['beforeStem'],
              totalMarks=99, rows=[{'verbatim': 'manual scoring retained'}]) for r in records]
original = copy.deepcopy(cards)
restored = restore_source_stems(cards)
assert cards == original
assert restore_source_stems(restored) == restored
reader_cards = [dict(c, stem=r['readerStem']) for c,r in zip(cards, records)]
assert restore_source_stems(reader_cards) == restored
for before, after, record in zip(original, restored, records):
    assert after == dict(before, stem=record['afterStem'])
bad_stem, bad_identity = copy.deepcopy(cards), copy.deepcopy(cards)
bad_stem[0]['stem'] += ' unreviewed change'
bad_identity[0]['questionRef'] += ' unreviewed change'
for invalid in (cards[1:], cards + [cards[0]], bad_stem, bad_identity):
    try:
        restore_source_stems(invalid)
    except ValueError:
        continue
    raise AssertionError('Unreviewed source input accepted')
print('passed')
`], { encoding: 'utf8' });
  expect(output.trim()).toBe('passed');
});
