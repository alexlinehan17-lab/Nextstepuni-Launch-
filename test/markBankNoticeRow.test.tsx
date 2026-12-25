import { signalRenderedMediaReady } from './fixtures/mediaReady';
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The fixed line "The scheme prints no answer for this part." (UNPRINTED_ANSWER)
 * as the LAST row of a card, carrying no marks of its own: a notice about the
 * rows above it (types/markBank.ts isNoticeRow), never an answer.
 *
 * It used to be drawn as an ordinary row. On a fixed card with 0 marks it was a
 * checkbox with a "0m" chip and was named in "Not claimed yet"; on a card priced
 * as a whole (questionTotal) with no marks it was a tick the card needed before
 * it read as complete, so ticking five printed headings suggested Shaky and
 * ticking the notice as well turned it into Got it (Codex, 20 and 29 Nov 2026,
 * REVIEW/2026-11-20-lcvp-notice-runtime-reproduction). The fixtures are the
 * shapes of Codex's prepared Link Modules cards 2016 Q1(b) and Q3(d).
 *
 * A notice that carries the scheme's printed marks, or that is the card's only
 * row, is claimed exactly as before: German 2011 Higher TEXT II Q3(a) prices
 * the answer the scheme leaves out at 2 marks, and Biology 2010 Ordinary
 * Q11(c)(vii)'s only row is the notice.
 */
import { describe, expect, test, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import SessionScreen, { claimableTotal, marksClaimed, partClaimId, suggestGrade, type SessionCardResult } from '@/components/MarkBank/SessionScreen';
import * as MB from '@/types/markBank';
import { isPointCard, UNPRINTED_ANSWER, type MarkRow, type SecCard, type SecQuestionCard } from '@/types/markBank';
import { CARDS as GERMAN_HIGHER } from '@/components/MarkBank/cards/german/higher';
import { CARDS as BIOLOGY_ORDINARY } from '@/components/MarkBank/cards/biology/ordinary';
import { CARDS as LCVP_COMMON } from '@/components/MarkBank/cards/lcvp/common';

// These test the page around a recording or video that loaded, or failed to; one with no copy in the app has its own tests.
vi.mock('@/components/MarkBank/audioStorage', async original => ({ ...await original<object>(), playsInApp: () => true }));
vi.mock('@/components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

const live = (cards: SecCard[], id: string) => {
  const card = cards.find(candidate => candidate.id === id);
  if (!card || !isPointCard(card)) throw new Error(`no point card ${id}`);
  return card as SecQuestionCard;
};

const notice = (o: Partial<MarkRow> = {}): MarkRow => ({
  id: 'unprinted-answer', kind: 'criterion', verbatim: UNPRINTED_ANSWER, marks: 0, unprinted: true,
  contextNote: 'Notice scope: the scheme names eight characteristics but prints no outlines of them. This notice adds no marks.',
  ...o,
});
const card = (o: Partial<SecQuestionCard>): SecQuestionCard => ({
  source: 'sec', kind: 'question',
  id: 'lcvp-2099-cl-c1b', subjectId: 'lcvp', level: 'common',
  topicId: 'lcvp-link-modules-1-0', conceptId: 'notice-row-fixture',
  year: 2099, paperFileid: 'LC462CLP000EV', section: 'C',
  questionRef: '2099 CL Section C Q1(b)', questionText: 'Outline three characteristics of an entrepreneur.',
  tariffModel: { kind: 'fixed' }, totalMarks: 6, rows: [],
  schemeCitation: 'SEC marking scheme, test fixture', specVersion: 'lcvp-link-modules-programme-statement',
  qa: { gates: [], humanReviewedBy: 'test', humanReviewedAt: '2026-11-29' },
  ...o,
} as SecQuestionCard);

/** Link Modules 2016 Q1(b) in Codex's prepared input: 3 @ 2m (1+1), then the notice at 0. */
const zeroMark = card({
  rows: [
    { id: 'characteristics', kind: 'criterion', verbatim: 'Outline three characteristics of an entrepreneur.', marks: 6,
      permittedMarks: [0, 1, 2, 3, 4, 5, 6],
      parts: [1, 2, 3].map(n => ({ id: `response-${n}`, verbatim: `Response ${n}`, marks: 2, permittedMarks: [0, 1, 2] })) },
    notice(),
  ],
});
/** The same card with a plain ticked row and a notice with no marks at all. */
const nullMark = card({
  rows: [{ id: 'risk', kind: 'point', verbatim: 'Risk-takers', marks: 6 }, notice({ marks: null })],
});
/** Link Modules 2016 Q3(d) in Codex's prepared input: five printed headings marked as a whole, then the notice. */
const wholeResponse = card({
  id: 'lcvp-2099-cl-c3d', questionRef: '2099 CL Section C Q3(d)',
  questionText: 'Write out the evaluation you completed for your work experience/work shadowing placement.',
  tariffModel: { kind: 'questionTotal' }, totalMarks: 9,
  rows: [
    ...['Career Aspirations', 'Future Studies', 'What has been learned can be applied to work in the: Home', 'School', 'Community']
      .map((verbatim, i): MarkRow => ({ id: `heading-${i + 1}`, kind: 'point', verbatim, marks: null })),
    notice({ marks: null, contextNote: 'The scheme prints assessment headings and marking directions but no completed response.' }),
  ],
});

const reveal = (c: SecQuestionCard) => {
  const onGrade = vi.fn<(result: SessionCardResult) => void>();
  render(<SessionScreen cards={[c]} subjectLabel="Mark Bank" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    signalRenderedMediaReady();
  fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
  const grade = () => {
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    return onGrade.mock.calls.at(-1)?.[0];
  };
  return { grade };
};
const noticeButtons = () => screen.queryAllByRole('button', { name: /The scheme prints no answer for this part/ });
const ticked = (claimed: string[]) => Object.fromEntries(claimed.map(id => [id, 'yes' as const]));

describe('a notice row with no marks is a notice', () => {
  test('isNoticeRow: the last row, no marks of its own, on a card with other rows', () => {
    expect(typeof MB.isNoticeRow).toBe('function');
    expect(MB.isNoticeRow(zeroMark.rows[1], zeroMark.rows)).toBe(true);
    expect(MB.isNoticeRow(nullMark.rows[1], nullMark.rows)).toBe(true);
    expect(MB.isNoticeRow(wholeResponse.rows[5], wholeResponse.rows)).toBe(true);
    // The printed rows, a notice carrying printed marks, and a notice that is the card's only row are not.
    expect(MB.isNoticeRow(zeroMark.rows[0], zeroMark.rows)).toBe(false);
    expect(MB.isNoticeRow(notice({ marks: 2, permittedMarks: [0, 1, 2] }), [zeroMark.rows[0], notice({ marks: 2 })])).toBe(false);
    expect(MB.isNoticeRow(notice({ marks: null }), [notice({ marks: null })])).toBe(false);
    // Keyed on the flag the build holds to the fixed wording, never on matching the text.
    expect(MB.isNoticeRow(notice({ unprinted: undefined }), zeroMark.rows)).toBe(false);
  });

  test('2016 Q1(b) shape: no checkbox and no 0m chip; the line and its note are shown', () => {
    reveal(zeroMark);
    expect(noticeButtons()).toEqual([]);
    const shown = screen.getByRole('region', { name: 'Scheme notice' });
    expect(shown).toHaveTextContent(UNPRINTED_ANSWER);
    expect(shown).toHaveTextContent('prints no outlines of them');
    expect(shown).not.toHaveTextContent('0m');
    expect(screen.getAllByText(UNPRINTED_ANSWER)).toHaveLength(1);
  });

  test('2016 Q1(b) shape: Select all claims the printed marks and the card completes without the notice', () => {
    const { grade } = reveal(zeroMark);
    fireEvent.click(screen.getByRole('button', { name: /^Select (?:full marks|all — I had them all)$/ }));
    expect(screen.getByText(/You claimed 6 of 6 marks — that looks like Got it/)).toBeInTheDocument();
    expect(grade()).toEqual({ cardId: zeroMark.id, grade: 'got', marksClaimed: 6, marksAvailable: 6 });
  });

  test('"Not claimed yet" names the printed rows, never the notice', () => {
    reveal(nullMark);
    fireEvent.click(screen.getByRole('button', { name: /Risk-takers/ }));
    fireEvent.click(screen.getByRole('button', { name: /Risk-takers/ }));
    expect(screen.getByText(/Not claimed yet/).parentElement).not.toHaveTextContent(UNPRINTED_ANSWER);
    expect(noticeButtons()).toEqual([]);
  });

  test('2016 Q3(d) shape: the five printed headings complete the card; the notice is no tick', () => {
    const headings = wholeResponse.rows.slice(0, 5).map(r => r.id);
    expect(suggestGrade(wholeResponse, ticked(headings))).toBe('got');
    expect(suggestGrade(wholeResponse, ticked(['unprinted-answer']))).toBe('missed');
    expect(suggestGrade(wholeResponse, ticked([...headings.slice(0, 4), 'unprinted-answer']))).toBe('shaky');
    reveal(wholeResponse);
    expect(noticeButtons()).toEqual([]);
    for (const name of ['Career Aspirations', 'Future Studies', /applied to work in the: Home/, 'School', 'Community']) {
      fireEvent.click(screen.getByRole('button', { name }));
    }
    expect(screen.getByText(/That looks like Got it/)).toBeInTheDocument();
  });

  test.each(['lcvp-2014-cl-a8', 'lcvp-2014-cl-c1d'])('live %s: its 0-mark notice is a notice and Select all claims every printed mark', id => {
    const c = live(LCVP_COMMON, id);
    expect(c.rows.at(-1)).toMatchObject({ unprinted: true, marks: 0 });
    const { grade } = reveal(c);
    expect(noticeButtons()).toEqual([]);
    expect(screen.getByRole('region', { name: 'Scheme notice' })).toHaveTextContent(c.rows.at(-1)!.contextNote!.replace(/\s+/g, ' '));
    fireEvent.click(screen.getByRole('button', { name: /^Select (?:full marks|all — I had them all)$/ }));
    expect(grade()).toMatchObject({ grade: 'got', marksClaimed: c.totalMarks, marksAvailable: c.totalMarks });
  });

  test('a claim saved against a notice adds nothing and completes nothing', () => {
    const responses = Object.fromEntries([1, 2, 3].map(n => [partClaimId('characteristics', `response-${n}`), 2]));
    expect(marksClaimed(zeroMark, { ...responses, 'unprinted-answer': 'yes' })).toBe(6);
    expect(marksClaimed(nullMark, { 'risk': 'yes', 'unprinted-answer': 'yes' })).toBe(6);
    expect(marksClaimed(nullMark, { 'unprinted-answer': 'yes' })).toBe(0);
    expect(suggestGrade(nullMark, { 'unprinted-answer': 'yes' })).toBe('missed');
    expect(claimableTotal(zeroMark)).toBe(6);
  });
});

describe('a notice that carries marks, or is the only row, works as before', () => {
  test('de-2011-hl-t2-3-a: the scheme prices the answer it leaves out at 2; its control scores it', () => {
    const c = live(GERMAN_HIGHER, 'de-2011-hl-t2-3-a');
    const last = c.rows.at(-1)!;
    expect([last.unprinted, last.marks, last.permittedMarks]).toEqual([true, 2, [0, 1, 2]]);
    const { grade } = reveal(c);
    expect(screen.queryByRole('region', { name: 'Scheme notice' })).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: `Award 2 marks for ${UNPRINTED_ANSWER}` }));
    expect(grade()).toMatchObject({ marksClaimed: 2, marksAvailable: 6 });
  });

  test('bio-2010-ol-q11-c-vii: the notice is the card\'s only row and is still ticked', () => {
    const c = live(BIOLOGY_ORDINARY, 'bio-2010-ol-q11-c-vii');
    expect(c.rows.map(r => [r.unprinted, r.marks])).toEqual([[true, null]]);
    expect(suggestGrade(c, ticked([MB.rowId(c.rows[0], 0)]))).toBe('got');
    reveal(c);
    expect(noticeButtons()).toHaveLength(1);
    expect(screen.queryByRole('region', { name: 'Scheme notice' })).toBeNull();
  });
});
