/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank session screen — behaviour and design guards.
 *
 * The design tests here are not fussiness. Two of the rules they enforce exist
 * because breaking them silently destroys meaning: if the environment green ever
 * shares a surface with the success green, "you had this mark" stops reading as
 * a state; and if the suggested grade is signalled with colour rather than
 * shape, orange starts to mean "correct", which it must never do.
 */

import { describe, test, expect, vi } from 'vitest';
import { act, render, screen, fireEvent, within, waitFor } from '@testing-library/react';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

import SessionScreen, {
  claimableTotal,
  committedRoute,
  marksClaimed,
  rowMarks,
  showsRowMarks,
  suggestGrade,
} from '@/components/MarkBank/SessionScreen';
import { groupMarks, isRubricCard, ladderGroupMarks, optionGroupMarks, tariffReconciles, type IrishCriterion, type MarkRow, type SecCard, type SecDiagramCard, type SecQuestionCard } from '@/types/markBank';
import { irishPartCount } from '@/components/MarkBank/irishScoring';
import { CARDS as ART_HIGHER } from '@/components/MarkBank/cards/art/higher';
import { CARDS as IRISH_HIGHER } from '@/components/MarkBank/cards/irish/higher';
import { CARDS as IRISH_ORDINARY } from '@/components/MarkBank/cards/irish/ordinary';
import { CARDS as ECONOMICS_HIGHER } from '@/components/MarkBank/cards/economics/higher';
import { CARDS as ECONOMICS_ORDINARY } from '@/components/MarkBank/cards/economics/ordinary';
import { CARDS as SPANISH_HIGHER } from '@/components/MarkBank/cards/spanish/higher';
import { CARDS as SPANISH_ORDINARY } from '@/components/MarkBank/cards/spanish/ordinary';

vi.mock('@/components/PaperTrail/vaultDocs', () => ({
  // Source-reader interaction is independent of PDF rasterisation. Keep the
  // document in its deliberate loading state here; Paper Trail owns canvas QA.
  vaultPdf: vi.fn(() => new Promise(() => {})),
}));

const row = (o: Partial<MarkRow> = {}): MarkRow => ({ id: 'r0', kind: 'point', verbatim: 'Oesophagus', marks: 2, ...o });

const card = (o: Partial<SecQuestionCard> = {}): SecQuestionCard => ({
  source: 'sec', kind: 'question',
  id: 'bio-2025-hl-q6-ab', subjectId: 'biology', level: 'higher',
  topicId: 'biology-2-3', conceptId: 'digestive-parts',
  year: 2025, paperFileid: 'LC025ALP038EV', section: 'A',
  questionRef: '2025 HL Q6(a)–(b)',
  questionText: 'Name the parts labelled A and B.',
  tariffModel: { kind: 'fixed' }, totalMarks: 4,
  rows: [row({ id: 'r0', verbatim: 'Oesophagus', marks: 2 }), row({ id: 'r1', verbatim: 'Stomach', marks: 2 })],
  schemeCitation: 'SEC marking scheme, Biology 2025 Higher Level — © State Examinations Commission',
  specVersion: 'lc-biology-2002',
  qa: { gates: [], humanReviewedBy: 'al', humanReviewedAt: '2026-07-30' },
  ...o,
} as SecQuestionCard);

const renderSession = (cards: SecCard[], reviewPool?: { total: number; label: string }) => {
  const onGrade = vi.fn();
  const onFinish = vi.fn();
  const onExit = vi.fn();
  const utils = render(
    <SessionScreen
      cards={cards} subjectLabel="Biology"
      reviewPoolTotal={reviewPool?.total}
      reviewPoolLabel={reviewPool?.label}
      onGrade={onGrade} onFinish={onFinish} onExit={onExit}
    />,
  );
  return { ...utils, onGrade, onFinish, onExit };
};

/** Full marks on one Irish criterion through its revealed box: each sub-question's best rows claimed (a stepped
 *  row at its top step, a ladder's rows ticked), or the mark itself where the scheme is not cut into rows. */
const claimIrishCriterion = (criterion: IrishCriterion, label = criterion.label) => {
  const scope = screen.getByText(label, { selector: 'strong' }).closest('section')!;
  if (!criterion.allocation) {
    fireEvent.click(within(scope).getByRole('button', { name: `Set ${label} to ${criterion.maxMarks} marks` }));
    return;
  }
  const clicked = new Set<HTMLElement>();
  for (const part of criterion.allocation.parts) {
    const rows = part.ladder ? part.rows.slice(0, part.ladder.length) : [...part.rows].sort((a, b) => b.marks - a.marks).slice(0, irishPartCount(part));
    for (const row of rows) {
      const name = row.steps ? `Claim ${row.steps.at(-1)} marks for ${row.text}` : part.ladder ? row.text : `${row.text} · ${row.marks}m`;
      const button = within(scope).getAllByRole('button', { name }).find(candidate => !clicked.has(candidate))!;
      clicked.add(button);
      fireEvent.click(button);
    }
  }
};

/* ------------------------------------------------------------ mark logic ---- */

describe('mark arithmetic follows the scheme, not a convenient default', () => {
  test('sums a fixed tariff from its rows', () => {
    expect(claimableTotal(card())).toBe(4);
  });

  test('a best-N-of-parts card counts only the claimable subset', () => {
    const rows = Array.from({ length: 6 }, (_, i) => row({ id: `r${i}`, verbatim: `p${i}`, marks: 4 }));
    const c = card({ tariffModel: { kind: 'bestNofParts', answer: 5, ofParts: 6, perPart: 4 }, totalMarks: 20, rows });
    // Six rows at 4m would read as 24 on a 20-mark question.
    expect(claimableTotal(c)).toBe(20);
    expect(showsRowMarks(c)).toBe(false);
  });

  test('an order-dependent split shows no per-row marks at all', () => {
    const c = card({ tariffModel: { kind: 'orderedSplit', notation: '2(5) + 5(2)' }, totalMarks: 20 });
    expect(showsRowMarks(c)).toBe(false);
  });

  test('an asterisked row carries its real marks', () => {
    // The SEC asterisk means the exact term is required, not that the row is
    // worth nothing: the 2025 scheme awards "A: *Sporangium 1".
    expect(rowMarks(row({ kind: 'gate', marks: 1 }))).toBe(1);
  });

  test('an anyN group is worth its claimable maximum in total', () => {
    expect(rowMarks(row({ kind: 'anyN', marks: null, group: { claimMax: 4, perOption: 3, options: ['a', 'b', 'c', 'd', 'e'] } }))).toBe(12);
  });

  test('an anyN group scores by how many options the student actually had', () => {
    // Treating "Any four 4(3)" as one tick makes a 12-mark row all-or-nothing and
    // leaves a student who had two of them no way to say so.
    const c = card({
      totalMarks: 12,
      rows: [row({ id: 'g', kind: 'anyN', marks: null, group: { claimMax: 4, perOption: 3, options: ['a', 'b', 'c', 'd', 'e'] } })],
    });
    expect(marksClaimed(c, {}, { g: [0, 1] })).toBe(6);
    expect(marksClaimed(c, {}, { g: [0, 1, 2, 3] })).toBe(12);
    // Never more than the examiner marks, however many are ticked.
    expect(marksClaimed(c, {}, { g: [0, 1, 2, 3, 4] })).toBe(12);
  });

  test('options priced one by one pay the best claimed, once, at its own price', () => {
    // Spanish 2020 HL listening Q5(b): "A recognised qualification" (2m)
    // "[degree = 2m]", then "to understand how the language works" (2m)
    // "[to understand the language = 1m]". The full answer and its partial are
    // one pick: claiming both still earns the full answer once.
    const c = card({
      totalMarks: 4,
      rows: [
        row({ id: 'a', kind: 'anyN', marks: null, group: { claimMax: 1, perOption: 2, options: ['A recognised qualification', 'degree'], optionMarks: [2, 2] } }),
        row({ id: 'b', kind: 'anyN', marks: null, group: { claimMax: 1, perOption: 2, options: ['to understand how the language works', 'to understand the language'], optionMarks: [2, 1] } }),
      ],
    });
    expect(claimableTotal(c)).toBe(4);
    expect(marksClaimed(c, {}, { b: [1] })).toBe(1);
    expect(marksClaimed(c, {}, { b: [0] })).toBe(2);
    expect(marksClaimed(c, {}, { b: [1, 0] })).toBe(2);
    expect(marksClaimed(c, {}, { a: [1], b: [1] })).toBe(3);
    // A menu of two answers with a partial option: the best two, each once.
    const menu = card({
      totalMarks: 4,
      rows: [row({ id: 'g', kind: 'anyN', marks: null, group: { claimMax: 2, perOption: 2, options: ['x', 'y', 'z', 'part of y'], optionMarks: [2, 2, 2, 1] } })],
    });
    expect(marksClaimed(menu, {}, { g: [0, 3] })).toBe(3);
    expect(marksClaimed(menu, {}, { g: [3, 0, 1] })).toBe(4);
  });

  test('a full answer and its own partial in one menu pay once, at the best of them', () => {
    // Spanish 2010 OL listening Q2(b) "Two of: White [1m] blouse (shirt) [1m]/
    // green [1m] jersey[1m]/ grey [1m] skirt[1m] (1+1+1+1 marks)": each garment
    // answer at 2 and its colour or garment alone at 1. Before optionOf the
    // menu paid its best two TICKS, so "White blouse (shirt)" with "White" paid
    // 3 for an answer worth 2. Each answer now counts once.
    const shipped = SPANISH_ORDINARY.find(c => c.id === 'es-2010-ol-l-2-b') as SecQuestionCard;
    const group = shipped.rows[0].group!;
    expect(group.options.slice(0, 4)).toEqual(['White blouse (shirt)', 'green jersey', 'grey skirt', 'White']);
    expect(group.optionOf).toEqual([null, null, null, 0, 0, 1, 1, 2, 2]);
    const g = 'r-1';
    expect(marksClaimed(shipped, {}, { [g]: [0, 3] })).toBe(2);
    expect(marksClaimed(shipped, {}, { [g]: [0, 3, 4] })).toBe(2);
    expect(marksClaimed(shipped, {}, { [g]: [3, 4] })).toBe(1);
    expect(marksClaimed(shipped, {}, { [g]: [0, 1] })).toBe(4);
    expect(marksClaimed(shipped, {}, { [g]: [0, 5] })).toBe(3);
    expect(marksClaimed(shipped, {}, { [g]: [3, 5, 7] })).toBe(2);
    expect(marksClaimed(shipped, {}, { [g]: group.options.map((_o, i) => i) })).toBe(4);
    // The same group read without its links pays the double claim: the defect.
    expect(optionGroupMarks({ ...group, optionMarks: group.optionMarks!, optionOf: undefined }, [0, 3])).toBe(3);
    // Three partials of one answer pay that answer once, at the best partial
    // (2022 HL B Q4(b) "[to help them = 1m; to improve = 1m; to improve their
    // working conditions =1m]").
    const desigual = SPANISH_HIGHER.find(c => c.id === 'es-2022-hl-b-4-b') as SecQuestionCard;
    expect(marksClaimed(desigual, {}, { 'r-1': [3, 4, 5] })).toBe(1);
    expect(marksClaimed(desigual, {}, { 'r-1': [1, 3] })).toBe(3);
    expect(marksClaimed(desigual, {}, { 'r-1': [0, 1, 3] })).toBe(6);
  });

  test('every Spanish menu priced option by option ties each partial to an answer it cannot raise', () => {
    // Claiming an answer with any of its partials pays the answer alone, and the
    // whole menu claimed pays what the group is worth, never more.
    let partials = 0;
    for (const c of [...SPANISH_HIGHER, ...SPANISH_ORDINARY] as SecQuestionCard[]) {
      for (const r of c.rows ?? []) {
        const gr = r.group;
        if (!gr?.optionMarks) continue;
        expect(gr.optionOf, `${c.id} links its partials`).toHaveLength(gr.options.length);
        const marks = gr.optionMarks;
        // A menu paid in falling steps pays by the ladder (#366: es-2015-hl-a1a-3,
        // "Leaves a tip [2] of 100 million" in a 4 + 3 + 3 menu).
        const steps = gr.perOptionSteps;
        const pay = (picked: number[]) => (steps
          ? ladderGroupMarks({ ...gr, perOptionSteps: steps, optionMarks: marks }, picked)
          : optionGroupMarks({ ...gr, optionMarks: marks }, picked));
        gr.optionOf!.forEach((of, i) => {
          if (of === null) return;
          partials += 1;
          expect(gr.optionOf![of], `${c.id} option ${i} credits an answer`).toBeNull();
          expect(pay([of, i]), `${c.id} option ${i} with its answer`).toBe(steps ? Math.min(marks[of], Math.max(...steps)) : marks[of]);
        });
        expect(pay(gr.options.map((_o, i) => i))).toBe(groupMarks(gr));
        expect(groupMarks(gr)).toBeLessThanOrEqual(c.totalMarks);
      }
    }
    expect(partials).toBeGreaterThanOrEqual(59);
  });

  test('an unclaimed asterisked row costs only its own marks', () => {
    // It does not zero the rest of the question — each asterisked item stands or
    // falls alone, per the scheme's own preamble.
    const c = card({
      totalMarks: 5,
      rows: [row({ id: 'g', kind: 'gate', verbatim: 'Sporangium', marks: 1, exactTermRequired: true }), row({ id: 'r1', verbatim: 'Stomach', marks: 4 })],
    });
    expect(marksClaimed(c, { g: 'no', r1: 'yes' })).toBe(4);
    expect(marksClaimed(c, { g: 'yes', r1: 'yes' })).toBe(5);
  });

  test('mutually exclusive routes cannot be mixed', () => {
    // Chemistry's double solidus: "a partial answer from one side of the // may
    // not be taken in conjunction with a partial answer from the other side."
    const c = card({
      totalMarks: 6,
      rows: [
        row({ id: 'a1', verbatim: 'Route A first point', marks: 3, route: 'a' }),
        row({ id: 'a2', verbatim: 'Route A second point', marks: 3, route: 'a' }),
        row({ id: 'b1', verbatim: 'Route B first point', marks: 3, route: 'b' }),
        row({ id: 'b2', verbatim: 'Route B second point', marks: 3, route: 'b' }),
      ],
    });
    expect(committedRoute(c, { a1: 'yes' })).toBe('a');
    // Both of route A scores in full.
    expect(marksClaimed(c, { a1: 'yes', a2: 'yes' })).toBe(6);
    // Mixing sides earns nothing extra — the far side is not credited.
    expect(marksClaimed(c, { a1: 'yes', b1: 'yes', b2: 'yes' })).toBe(3);
  });

  test('a card with no routes is unaffected', () => {
    expect(committedRoute(card(), { r0: 'yes' })).toBe(null);
    expect(marksClaimed(card(), { r0: 'yes', r1: 'yes' })).toBe(4);
  });

  test('the reachable total counts the routes once, not both', () => {
    // Summing every row states a total no student can reach, and then tells one
    // who answered a full route perfectly that they left half the marks behind.
    const c = card({
      totalMarks: 6,
      rows: [
        row({ id: 'a1', verbatim: 'Route A first point', marks: 3, route: 'a' }),
        row({ id: 'a2', verbatim: 'Route A second point', marks: 3, route: 'a' }),
        row({ id: 'b1', verbatim: 'Route B, in one step', marks: 6, route: 'b' }),
      ],
    });
    expect(claimableTotal(c)).toBe(6);
    expect(tariffReconciles(c)).toBe(true);
    // A row outside both routes is claimable whichever route is taken.
    const withCommon = card({
      totalMarks: 8,
      rows: [
        row({ id: 'r0', verbatim: 'Claimable either way', marks: 2 }),
        row({ id: 'a1', verbatim: 'Route A', marks: 6, route: 'a' }),
        row({ id: 'b1', verbatim: 'Route B', marks: 6, route: 'b' }),
      ],
    });
    expect(claimableTotal(withCommon)).toBe(8);
    expect(tariffReconciles(withCommon)).toBe(true);
  });

  test('a route that cannot reach the tariff fails the check', () => {
    // Each route must be a complete answer on its own. One that falls short is a
    // transcription error, not a cheaper way to the same marks.
    expect(tariffReconciles(card({
      totalMarks: 6,
      rows: [
        row({ id: 'a1', verbatim: 'Route A', marks: 6, route: 'a' }),
        row({ id: 'b1', verbatim: 'Route B, short', marks: 3, route: 'b' }),
      ],
    }))).toBe(false);
  });

  test('a synonym claim earns the mark', () => {
    expect(marksClaimed(card(), { r0: 'synonym', r1: 'no' })).toBe(2);
  });
});

describe('the suggested grade', () => {
  test('says Got it when every mark was claimed, even on a first encounter', () => {
    // Regression: an override used to force Shaky on a card's first showing, so a
    // student who claimed 12 of 12 marks was told "that looks like Shaky" directly
    // beneath "ALL 12 MARKS. NOTHING LEFT BEHIND." FSRS learning steps already
    // stop a single pass buying a long interval, so the override bought nothing.
    expect(suggestGrade(card(), { r0: 'yes', r1: 'yes' })).toBe('got');
  });

  test('follows the marks', () => {
    expect(suggestGrade(card(), { r0: 'yes', r1: 'no' })).toBe('shaky');
    expect(suggestGrade(card(), { r0: 'no', r1: 'no' })).toBe('missed');
  });
});

/* -------------------------------------------------------------- the screen -- */

describe('the question comes first and stays', () => {
  test('shows the verbatim question, the tariff and the provenance before any reveal', () => {
    renderSession([card()]);
    expect(screen.getByText('Name the parts labelled A and B.')).toBeInTheDocument();
    expect(screen.getByText('4m')).toBeInTheDocument();
    expect(screen.getByText(/BIOLOGY · HIGHER LEVEL · 2025/i)).toBeInTheDocument();
  });

  test('hides the scheme until the student asks for it', () => {
    renderSession([card()]);
    expect(screen.queryByText('Oesophagus')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText('Oesophagus')).toBeInTheDocument();
  });

  test('requires an open-choice route and reveals only that route\'s scheme', () => {
    renderSession([card({
      questionText: 'Describe one method of cooking meat.',
      rows: [],
      totalMarks: 4,
      answerVariants: [
        { id: 'roasting', label: 'Roasting', rows: [row({ id: 'roast', verbatim: 'Roasting scheme', marks: 4 })] },
        { id: 'stewing', label: 'Stewing', rows: [row({ id: 'stew', verbatim: 'Stewing scheme', marks: 4 })] },
      ],
    })]);

    const reveal = screen.getByRole('button', { name: /Choose your answer route first/i });
    expect(reveal).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: 'Stewing' }));
    expect(screen.getByRole('button', { name: /Reveal the marking scheme/i })).not.toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText('Stewing scheme')).toBeInTheDocument();
    expect(screen.queryByText('Roasting scheme')).not.toBeInTheDocument();
  });

  test('offers Ways In inside the still-closed question flow', () => {
    renderSession([card()]);
    expect(screen.getByRole('button', { name: /Open Ways In/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
    expect(screen.getByRole('heading', { name: /Work with the wording/i })).toBeInTheDocument();
    expect(screen.getAllByText('Name the parts labelled A and B.').length).toBeGreaterThanOrEqual(1);
    expect(screen.queryByText('Oesophagus')).not.toBeInTheDocument();
  });

  test('opens required source pages before reveal and lets the student move through them', () => {
    renderSession([card({
      subjectId: 'english',
      paperFileid: 'LC002ALP100EV',
      questionText: 'Support your answer with reference to TEXT 1.',
      sourceMaterial: {
        kind: 'source-text',
        label: 'TEXT 1',
        title: 'The Underdog Effect — Changing Perspectives',
        pages: [2, 3],
        attribution: 'David Robson, BBC Essential, August 2024.',
        presentationNote: 'Official SEC examination layout.',
      },
    })]);

    fireEvent.click(screen.getByRole('button', { name: /Read TEXT 1/i }));
    expect(screen.getByRole('dialog', { name: /The Underdog Effect/i })).toBeInTheDocument();
    expect(screen.getByText('PDF page 2')).toBeInTheDocument();
    expect(screen.queryByText('Oesophagus')).not.toBeInTheDocument();

    const pages = screen.getByLabelText('TEXT 1 pages');
    fireEvent.touchStart(pages, { touches: [{ clientX: 320, clientY: 360 }] });
    fireEvent.touchEnd(pages, { changedTouches: [{ clientX: 80, clientY: 365 }] });
    expect(screen.getByLabelText('Page 2 of 2')).toBeInTheDocument();
    expect(screen.getByText('PDF page 3')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /Previous source page/i }));
    expect(screen.getByLabelText('Page 1 of 2')).toBeInTheDocument();

    fireEvent.keyDown(screen.getByRole('dialog'), { key: 'Escape' });
    expect(screen.queryByRole('dialog', { name: /The Underdog Effect/i })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Reveal the marking scheme/i })).toBeInTheDocument();
  });

  test('opens the Economics demand graph before reveal while keeping the worked calculation hidden', () => {
    const economicsCard = ECONOMICS_HIGHER.find(item => item.id === 'econ-2022-hl-sa-q1-a')!;
    renderSession([economicsCard]);
    expect(economicsCard.kind).toBe('question');
    if (economicsCard.kind !== 'question' || !economicsCard.figure) throw new Error('Missing solution figure');
    expect(economicsCard.figure.solution).toBe(true);
    expect(screen.queryByAltText(economicsCard.figure.alt)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Read ENGLISH QUESTION PAGE/i }));
    expect(screen.getByRole('dialog', { name: 'English question 1' })).toBeInTheDocument();
    // The reader labels every page by its PDF page number (main, #232).
    expect(screen.getByText('PDF page 3')).toBeInTheDocument();
    fireEvent.keyDown(screen.getByRole('dialog'), { key: 'Escape' });
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Reveal the marking scheme/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByAltText(economicsCard.figure.alt)).toBeInTheDocument();
  });

  test('closes the source reader with Escape after the last-page control loses focus', () => {
    const economicsCard = ECONOMICS_HIGHER.find(item => item.id === 'econ-2022-hl-sa-q6-a-b')!;
    renderSession([economicsCard]);
    fireEvent.click(screen.getByRole('button', { name: /Read IRISH QUESTION PAGE/i }));
    const next = screen.getByRole('button', { name: 'Next source page' });
    next.focus();
    fireEvent.click(next);
    expect(next).toBeDisabled();
    expect(screen.getByLabelText('Page 2 of 2')).toBeInTheDocument();
    // Chrome blurs a focused navigation control when it becomes disabled.
    next.blur();
    fireEvent.keyDown(document.body, { key: 'Escape' });
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(document.body).not.toHaveAttribute('data-scroll-lock');
  });

  test.each(['econ-2022-hl-q12-b-ii', 'econ-2022-hl-q15-a-iii', 'econ-2022-hl-q16-c-i'])(
    'reveals the completed Economics diagram only with the answer: %s', id => {
      const card = ECONOMICS_HIGHER.find(item => item.id === id)!;
      if (card.kind !== 'question' || !card.figure) throw new Error('Missing solution diagram');
      renderSession([card]);
      expect(screen.queryByAltText(card.figure.alt)).not.toBeInTheDocument();
      if (card.questionFigure) expect(screen.getByAltText(card.questionFigure.alt)).toBeInTheDocument();
      fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
      expect(screen.getByAltText(card.figure.alt)).toBeInTheDocument();
    },
  );

  test('assesses the FDI response as a whole without asking for every example', () => {
    const economicsCard = ECONOMICS_HIGHER.find(item => item.id === 'econ-2022-hl-sa-q4-c')!;
    renderSession([economicsCard]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText('Check your complete response.')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Select all/ })).not.toBeInTheDocument();
    expect(screen.getByText(/Give two reasons.*not three compulsory points/)).toBeInTheDocument();
  });

  test('assesses a definition and example together at the confirmed eight-mark boundary', () => {
    const economicsCard = ECONOMICS_ORDINARY.find(item => item.id === 'econ-2022-ol-q16-c-ii')!;
    renderSession([economicsCard]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText('Check your complete response.')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Select all/ })).not.toBeInTheDocument();
    expect(screen.getByText(/Explain the hidden economy and give one example other than/)).toBeInTheDocument();
    // Economics is not a confidence-review subject: the question total stays the assessment.
    expect(screen.getByText(/Assess your complete answer against the 8-mark total/)).toBeInTheDocument();
    expect(screen.queryByText('Confidence review')).not.toBeInTheDocument();
  });

  test('keeps a multi-row complete route under one published total', () => {
    const economicsCard = ECONOMICS_HIGHER.find(item => item.id === 'econ-2022-hl-sa-q6-a-b')!;
    renderSession([economicsCard]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText('Check your complete response.')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Select all/ })).not.toBeInTheDocument();
    expect(screen.getByText(/Explain the market diagram: supernormal profit attracts entry/)).toBeInTheDocument();
    expect(screen.getByText(/Answer \(b\) as well as both diagrams and their explanations/)).toBeInTheDocument();
    expect(screen.getByText(/Assess your complete answer against the 15-mark total/)).toBeInTheDocument();
    expect(screen.queryByText('Confidence review')).not.toBeInTheDocument();
  });

  test('opens the Irish edition and reveals its distinct labels only with the answer', () => {
    const economicsCard = ECONOMICS_ORDINARY.find(item => item.id === 'econ-2022-ol-sa-q2-i')!;
    renderSession([economicsCard]);
    expect(screen.queryByText(/Príomhoifig Staidrimh/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Read IRISH QUESTION PAGE/ }));
    expect(screen.getByRole('dialog', { name: /Irish question 2/ })).toBeInTheDocument();
    // The Irish edition is the question paper, not an illustration sheet.
    expect(screen.getByRole('link', { name: /Open the original paper/ }))
      .toHaveAttribute('href', expect.stringContaining('LC034GLP000IV.pdf'));
    fireEvent.keyDown(document.body, { key: 'Escape' });
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText(/POS stands for Príomhoifig Staidrimh/)).toBeInTheDocument();
  });

  test('does not lose a rapid Next click to an intermediate source-page scroll', async () => {
    renderSession([card({ sourceMaterial: {
      kind: 'source-text', label: 'Listening pictures', title: 'Three printed pages',
      pages: [3, 4, 5], attribution: 'SEC', presentationNote: 'Original pages.',
    } })]);
    fireEvent.click(screen.getByRole('button', { name: /Read Listening pictures/i }));
    const track = screen.getByLabelText('Listening pictures pages');
    Object.defineProperty(track, 'clientWidth', { value: 390 });
    fireEvent.click(screen.getByRole('button', { name: 'Next source page' }));
    track.scrollLeft = 40;
    await act(async () => {
      fireEvent.scroll(track);
      await new Promise(resolve => requestAnimationFrame(resolve));
    });
    expect(screen.getByLabelText('Page 2 of 3')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Next source page' }));
    expect(screen.getByLabelText('Page 3 of 3')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Open the original paper' })).toHaveAttribute('href', expect.stringContaining('#page=5'));
  });

  test('opens Art imagery from the companion booklet, not the question paper', () => {
    const art = ART_HIGHER.find(entry => entry.id === 'art-2025-hl-q1-a')!;
    renderSession([art]);

    expect(screen.getByText(/official examination imagery/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Read ILLUSTRATION SHEET · Q1/i }));
    expect(screen.getByRole('dialog', { name: /Official illustrations for Question 1/i })).toBeInTheDocument();
    const original = screen.getByRole('link', { name: /Open the original illustration sheet/i });
    expect(original).toHaveAttribute('href', expect.stringContaining('LC014ALP004BV.pdf'));
    expect(original).not.toHaveAttribute('href', expect.stringContaining('LC014ALP000EV.pdf'));
  });

  test('keeps every Irish additional-poetry part when opening and closing both printed versions', () => {
    const irish = IRISH_HIGHER.find(entry => entry.id === 'irish-2025-hl-p2-literature-4-f')!;
    renderSession([irish]);
    const prompt = screen.getByTestId('mark-bank-question-text');
    expect(prompt).toHaveTextContent('Tabhair sampla amháin');
    expect(prompt).toHaveTextContent('Scríobh síos tréith amháin');
    fireEvent.click(screen.getByRole('button', { name: /Read Litríocht Bhreise/i }));
    expect(screen.getByRole('dialog', { name: /Caoineadh Airt Uí Laoghaire/i })).toBeInTheDocument();
    // The reader shows the paper's own pages 13 and 14, page for page.
    expect(screen.getByLabelText('Page 1 of 2')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Open the original paper' })).toHaveAttribute('href', expect.stringContaining('#page=13'));
    fireEvent.click(screen.getByRole('button', { name: /Next source page/i }));
    expect(screen.getByLabelText('Page 2 of 2')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Open the original paper' })).toHaveAttribute('href', expect.stringContaining('#page=14'));
    fireEvent.click(screen.getByRole('button', { name: /Close source text/i }));
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(prompt).toHaveTextContent('Scríobh síos tréith amháin');
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    // (i), (ii) and (iii) are each cut into the scheme's rows; Gaeilge is one placed mark.
    if (!isRubricCard(irish) || irish.rubric.system !== 'irish') throw new Error('not an Irish card');
    expect(irish.rubric.criteria.map(criterion => [criterion.label, criterion.maxMarks, Boolean(criterion.allocation)])).toEqual([
      ['(i) Eolas', 17, true], ['(ii) Eolas', 9, true], ['(iii) Eolas', 9, true], ['Gaeilge', 5, false],
    ]);
    for (const criterion of irish.rubric.criteria) claimIrishCriterion(criterion);
    expect(screen.getByText('40 / 40')).toBeInTheDocument();
  });

  test('renders and scores the published Art descriptor bands', () => {
    const art = ART_HIGHER.find(entry => entry.id === 'art-2025-hl-q8')!;
    renderSession([art]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));

    expect(screen.getByText('Place your response on the published Art scale.')).toBeInTheDocument();
    expect(screen.getByText('Coherence and Focus')).toBeInTheDocument();
    expect(screen.getByText('Subject Knowledge')).toBeInTheDocument();
    expect(screen.getAllByText('High').length).toBeGreaterThanOrEqual(4);

    fireEvent.click(screen.getByRole('button', { name: /Set Coherence and Focus to 7 marks/i }));
    fireEvent.click(screen.getByRole('button', { name: /Set Subject Knowledge to 14 marks/i }));
    fireEvent.click(screen.getByRole('button', { name: /Set Relevant Examples to 7 marks/i }));
    // The audited label as the scheme prints it.
    fireEvent.click(screen.getByRole('button', { name: /Set Visual Language \(terminology and\/or sketches\) to 7 marks/i }));
    expect(screen.getByText('35 / 50')).toBeInTheDocument();
  });

  test('keeps the paper line breaks that separate Art tasks and bullets', () => {
    const art = ART_HIGHER.find(entry => entry.id === 'art-2023-hl-q8')!;
    renderSession([art]);

    expect(screen.getByTestId('mark-bank-question-text')).toHaveStyle({ whiteSpace: 'pre-line' });
  });

  test('lays out nested roman and lettered parts without collapsing the prose column', () => {
    const question = '(a) An tEarrach Thiar (i) (a) Cén séasúr atá i gceist sa dán seo? '
      + '(b) Conas atá an aimsir? (c) Cad atá á dhéanamh ag an bhfear? '
      + '(d) Tabhair pointe amháin eolais. (8 marc) '
      + '(ii) Déan cur síos ar an íomhá den churrach. (8 marc) '
      + '(iii) An bhfuil an file sásta? Tabhair dhá fháth. (9 marc)';
    renderSession([card({ questionText: question })]);

    const rendered = screen.getByTestId('mark-bank-question-text');
    expect(rendered).toHaveTextContent('Cén séasúr atá i gceist sa dán seo?');
    expect(rendered).toHaveTextContent('An bhfuil an file sásta? Tabhair dhá fháth.');
    expect(rendered.querySelectorAll('[data-question-depth="0"]')).toHaveLength(4);
    expect(rendered.querySelectorAll('[data-question-depth="1"]')).toHaveLength(4);
    expect(rendered.querySelector('[data-question-depth="0"]'))
      .toHaveStyle({ display: 'grid', gridTemplateColumns: '34px minmax(0, 1fr)' });
  });

  test('a long printed answer line wraps on a phone, and a part label never breaks', () => {
    renderSession([card({ questionText: `(i) Wie oft? ${'_'.repeat(45)} (ii) Wie lange? (iii) (a) Wann? (b) Wo?` })]);

    const rendered = screen.getByTestId('mark-bank-question-text');
    expect(rendered).toHaveStyle({ overflowWrap: 'anywhere' });
    const labels = [...rendered.querySelectorAll('[data-question-depth]')].map(part => part.firstElementChild!);
    expect(labels.map(label => label.textContent)).toEqual(['(i)', '(ii)', '(iii)', '(a)', '(b)']);
    for (const label of labels) expect(label).toHaveStyle({ whiteSpace: 'nowrap', overflowWrap: 'normal' });
  });

  test('leaves a bracketed symbol or a reference to an earlier part inside the part that prints it', () => {
    // Synthetic, shaped like Chemistry 2026 OL Q5(a): "(B)" is an element
    // symbol and "(ii)" a reference back, not printed part labels.
    const question = '(i) Say what the term means. '
      + '(ii) Write down the values for element one (B) and element two (Cl) from the table. '
      + '(iii) Use the values you wrote down in (ii) to predict the bond type. '
      + '(iv) Name two shapes.';
    renderSession([card({ questionText: question })]);

    const rendered = screen.getByTestId('mark-bank-question-text');
    const parts = [...rendered.querySelectorAll('[data-question-depth="0"]')];
    expect(parts.map(part => part.firstElementChild?.textContent)).toEqual(['(i)', '(ii)', '(iii)', '(iv)']);
    expect(rendered.querySelectorAll('[data-question-depth="1"]')).toHaveLength(0);
    expect(parts[1]).toHaveTextContent('element one (B) and element two (Cl) from the table.');
    expect(parts[2]).toHaveTextContent('Use the values you wrote down in (ii) to predict the bond type.');
  });

  test('keeps "part (b) above" in the part that refers to it', () => {
    renderSession([card({ questionText: '(a) Name it. (b) Describe it. (c) Justify your answer at part (b) above.' })]);

    const parts = [...screen.getByTestId('mark-bank-question-text').querySelectorAll('[data-question-depth="0"]')];
    expect(parts.map(part => part.firstElementChild?.textContent)).toEqual(['(a)', '(b)', '(c)']);
    expect(parts[2]).toHaveTextContent('Justify your answer at part (b) above.');
  });

  test('keeps the Irish "(a) thuas" (part (a) above) in the part that refers to it', () => {
    // 2010 Ordinary Paper 2, Filíocht Roghnach (b)(ii): the "(a)" is a reference back to part (a), not a sub-part.
    const printed = IRISH_ORDINARY.find(entry => entry.id === 'irish-2010-ol-p2-poetry-roghnach-b-ii')!;
    renderSession([printed]);

    const rendered = screen.getByTestId('mark-bank-question-text');
    expect(rendered.querySelectorAll('[data-question-depth="1"]')).toHaveLength(0);
    expect(rendered).toHaveTextContent('agus nár úsáid tú i gcuid (a) thuas, roghnaigh dán amháin díobh a chum bean.');
  });

  test('sets a printed bullet list in the stem one item to a line', () => {
    // Synthetic, shaped like Art 2018 OL Q4.
    renderSession([card({ stem: 'Choose one of the following and answer (a), (b) and (c):\n• First building\n• Second building.' })]);

    const stem = screen.getByText(/Choose one of the following/);
    expect(stem).toHaveStyle({ whiteSpace: 'pre-line' });
    expect(stem.textContent).toBe('Choose one of the following and answer (a), (b) and (c):\n• First building\n• Second building.');
  });

  test('runs any other line break in the stem on as ordinary prose', () => {
    renderSession([card({ stem: 'The table shows the results\nof the trial.\n\nStudy it carefully.' })]);

    expect(screen.getByText(/The table shows/).textContent).toBe('The table shows the results of the trial. Study it carefully.');
  });

  test('still splits at a part that follows one the card leaves out', () => {
    renderSession([card({ questionText: '(i) What is meant by the term? (iii) Give one advantage. (b) (ii) Does it rise?' })]);

    const rendered = screen.getByTestId('mark-bank-question-text');
    expect([...rendered.querySelectorAll('[data-question-depth="0"]')].map(part => part.firstElementChild?.textContent))
      .toEqual(['(i)', '(iii)', '(ii)']);
    expect([...rendered.querySelectorAll('[data-question-depth="1"]')].map(part => part.firstElementChild?.textContent))
      .toEqual(['(b)']);
  });

  test('still restarts the numerals under each new lettered part', () => {
    renderSession([card({ questionText: '(a) (i) One. (ii) Two. (b) (i) Three. (ii) Four.' })]);

    const rendered = screen.getByTestId('mark-bank-question-text');
    expect([...rendered.querySelectorAll('[data-question-depth="0"]')].map(part => part.firstElementChild?.textContent))
      .toEqual(['(a)', '(i)', '(ii)', '(i)', '(ii)']);
    expect(rendered.querySelectorAll('[data-question-depth="1"]')).toHaveLength(1);
    expect(rendered).toHaveTextContent('Four.');
  });

  test('shows and grades an Irish listening section once, then advances past every child card', () => {
    // June's two fógraí (the deferred sitting's play their own recording: markBankIrishDeferred.test.ts).
    const listening = IRISH_HIGHER.filter(entry =>
      entry.year === 2025 && entry.topicId === 'irish-1-0' && !entry.id.includes('-deferred-'));
    const next = card({ id: 'after-listening', questionText: 'The next visible exercise.' });
    const { onGrade, onFinish } = renderSession([...listening, next]);

    expect(document.querySelectorAll('audio')).toHaveLength(1);
    fireEvent.canPlay(document.querySelector('audio')!);
    const questions = screen.getByTestId('mark-bank-listening-questions');
    expect(within(questions).getByRole('heading', { name: 'Questions for this recording' }))
      .toBeInTheDocument();
    expect(questions.querySelectorAll('[data-listening-section]')).toHaveLength(2);
    expect(questions.querySelectorAll('[data-listening-prompt]')).toHaveLength(8);
    expect(within(questions).getByRole('heading', { name: 'Fógra a hAon' }))
      .toBeInTheDocument();
    expect(within(questions).getByRole('heading', { name: 'Fógra a Dó' }))
      .toBeInTheDocument();
    expect(within(questions).getAllByText('Cé a chuir amach an fógra seo?')).toHaveLength(2);
    expect(within(questions).getByText('Cén dáta a chuirfear tús leis an gclár nua?'))
      .toBeInTheDocument();
    expect(within(questions).getByText(/Cén ról a bheidh ag Máire Treasa/))
      .toBeInTheDocument();
    expect(screen.queryByTestId('mark-bank-question-text')).not.toBeInTheDocument();
    expect(screen.getByText('18m')).toBeInTheDocument();
    expect(screen.getByText('1 of 2 this review')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    // Each fógra keeps one box per printed question ("Fógra a hAon · Ceist 1(a)"), cut into the scheme's
    // answers: claim the full answers of every question so each extract earns its whole tariff.
    for (const [index, section] of ['Fógra a hAon', 'Fógra a Dó'].entries()) {
      const member = listening[index];
      if (!isRubricCard(member) || member.rubric.system !== 'irish') throw new Error('not an Irish card');
      expect(member.rubric.criteria.every(criterion => criterion.allocation)).toBe(true);
      for (const criterion of member.rubric.criteria) claimIrishCriterion(criterion, `${section} · ${criterion.label}`);
    }
    // The "Official answers and tariff" chip heads each fógra's run of boxes once, not every box.
    expect(screen.getAllByText('Official answers and tariff')).toHaveLength(2);
    expect(screen.getByText('18 / 18')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /^Got it/i }));
    expect(onGrade).toHaveBeenCalledTimes(2);
    expect(onGrade).toHaveBeenNthCalledWith(1, expect.objectContaining({
      cardId: 'irish-2025-hl-p1-listening-a-f1', marksClaimed: 10, marksAvailable: 10,
    }));
    expect(onGrade).toHaveBeenNthCalledWith(2, expect.objectContaining({
      cardId: 'irish-2025-hl-p1-listening-a-f2', marksClaimed: 8, marksAvailable: 8,
    }));
    expect(onFinish).not.toHaveBeenCalled();
    expect(document.querySelector('audio')).not.toBeInTheDocument();
    expect(screen.getByText('The next visible exercise.')).toBeInTheDocument();
    expect(screen.queryByTestId('mark-bank-listening-questions')).not.toBeInTheDocument();
  });

  test('heads each announcement\'s run of one-question listening boxes with one guidance chip', () => {
    // 2026 Higher Cuid A ships one card per printed question; the sheet still reads as two announcements.
    const listening = IRISH_HIGHER.filter(entry => entry.year === 2026 && /^irish-2026-hl-p1-listening-a-f[12]-/.test(entry.id));
    expect(listening).toHaveLength(7);
    renderSession(listening);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getAllByText('Official answers and tariff')).toHaveLength(2);
  });

  test('reads numbered question parts with their wording instead of as isolated numbers', () => {
    renderSession([card({
      stem: 'Give the collective name for:',
      questionText: '1. The male reproductive parts of the flower. 2. The female reproductive parts of the flower.',
    })]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
    fireEvent.click(screen.getByRole('button', { name: /^02Read$/i }));

    expect(screen.getByText('1 of 3')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Next question line/i }));
    expect(screen.getByText('1. The male reproductive parts of the flower.')).toBeInTheDocument();
    expect(screen.queryByText(/^1\.$/)).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /Next question line/i }));
    expect(screen.getByText('2. The female reproductive parts of the flower.')).toBeInTheDocument();
    expect(screen.getByText('3 of 3')).toBeInTheDocument();
    expect(screen.queryByText(/^2\.$/)).not.toBeInTheDocument();
  });

  test('builds the plan from printed labels rather than hidden scheme rows', () => {
    const c = card({
      rows: [
        row({ id: 'r0', verbatim: 'Oesophagus', marks: 1 }),
        row({ id: 'r1', verbatim: 'Stomach', marks: 1 }),
        row({ id: 'r2', verbatim: 'Small intestine', marks: 1 }),
        row({ id: 'r3', verbatim: 'Large intestine', marks: 1 }),
      ],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
    fireEvent.click(screen.getByRole('button', { name: /^03Plan$/i }));
    expect(screen.getAllByRole('textbox', { name: /Plan idea/i })).toHaveLength(2);
    expect(screen.queryByText(/Small intestine|Large intestine/)).not.toBeInTheDocument();
  });

  test('breaks each printed item down beside its own planning field', () => {
    renderSession([card({
      stem: 'Give the collective name for:',
      questionText: '1. The male reproductive parts of the flower. 2. The female reproductive parts of the flower.',
    })]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
    fireEvent.click(screen.getByRole('button', { name: /^03Plan$/i }));

    // Each printed item gets its own space, named by the item, and the
    // lead-in's key part sits under every one of them.
    expect(screen.getByRole('textbox', { name: /Plan idea 1: 1\. The male reproductive parts of the flower$/i })).toBeInTheDocument();
    expect(screen.getByRole('textbox', { name: /Plan idea 2: 2\. The female reproductive parts of the flower$/i })).toBeInTheDocument();
    expect(screen.getAllByText('the collective name for')).toHaveLength(2);
  });

  test('can temporarily hide the full question while keeping the focused line available', () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
    fireEvent.click(screen.getByRole('button', { name: /^02Read$/i }));
    const questionPane = screen.getByTestId('mark-bank-question-pane');
    expect(questionPane).not.toHaveAttribute('hidden');

    fireEvent.click(screen.getByRole('button', { name: /Focus on this line/i }));
    expect(questionPane).toHaveAttribute('hidden');
    expect(screen.getByText('Line 1 of 1: Name the parts labelled A and B.')).toBeInTheDocument();

    const showFullQuestion = screen.getByRole('button', { name: /Show the full question/i });
    showFullQuestion.focus();
    fireEvent.click(showFullQuestion);
    expect(questionPane).not.toHaveAttribute('hidden');
    expect(screen.getByRole('button', { name: /Focus on this line/i })).toHaveFocus();
  });

  test('keeps hook order stable if the current card disappears', () => {
    const onGrade = vi.fn();
    const onFinish = vi.fn();
    const onExit = vi.fn();
    const current = card();
    const { rerender } = render(
      <SessionScreen
        cards={[current]} subjectLabel="Biology"
        onGrade={onGrade} onFinish={onFinish} onExit={onExit}
      />,
    );

    expect(() => rerender(
      <SessionScreen
        cards={[]} subjectLabel="Biology"
        onGrade={onGrade} onFinish={onFinish} onExit={onExit}
      />,
    )).not.toThrow();
  });

  test('names the printed item each part covers', () => {
    renderSession([card({ questionText: 'Explain the following types of reward: Commission, Flexitime.' })]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));

    const parts = screen.getByRole('list', { name: /Key parts of the question/i });
    expect(within(parts).getAllByText('Item')).toHaveLength(2);
    expect(within(parts).getByText('Commission')).toBeInTheDocument();
    expect(within(parts).getByText('Flexitime')).toBeInTheDocument();
  });

  test('shows a part it cannot read exactly as printed, never drops it', () => {
    renderSession([card({ questionText: '(i) Name the parts labelled A and B. (ii) Maslow / McGregor believed that once a need is satisfied it stops motivating.' })]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));

    const parts = screen.getByRole('list', { name: /Key parts of the question/i });
    expect(within(parts).getByText('Read it as printed')).toBeInTheDocument();
    expect(within(parts).getByText(/Maslow \/ McGregor believed/)).toBeInTheDocument();
  });

  test('opens on the key parts, announces stage changes and omits empty slots', () => {
    renderSession([card({ questionText: 'State one feature.' })]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));

    expect(screen.getByRole('status')).toHaveTextContent(/Break it down stage/i);
    const parts = screen.getByRole('list', { name: /Key parts of the question/i });
    expect(within(parts).getByText('Do')).toBeInTheDocument();
    expect(within(parts).getByText('State')).toBeInTheDocument();
    expect(within(parts).getByText('How many')).toBeInTheDocument();
    expect(within(parts).getByText('one feature')).toBeInTheDocument();
    expect(within(parts).queryByText('Only counts if')).not.toBeInTheDocument();
    expect(within(parts).queryByText('Use')).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /^02Read$/i }));
    expect(screen.getByRole('status')).toHaveTextContent(/Read stage/i);
  });

  test('keeps a typed attempt beside the scheme without saving or grading it', () => {
    const { onGrade } = renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
    fireEvent.click(screen.getByRole('button', { name: /^03Plan$/i }));
    fireEvent.change(screen.getByRole('textbox', { name: /Your attempt/i }), {
      target: { value: 'A is the oesophagus and B is the stomach.' },
    });
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByRole('heading', { name: /Compare your attempt/i })).toBeInTheDocument();
    expect(screen.getByText('A is the oesophagus and B is the stomach.')).toBeInTheDocument();
    expect(onGrade).not.toHaveBeenCalled();
  });

  test('labels the full draft as optional', () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
    fireEvent.click(screen.getByRole('button', { name: /^03Plan$/i }));
    expect(screen.getByText(/Full draft/i)).toHaveTextContent(/optional/i);
  });

  test('keeps Ways In off by default and lets the student close and reopen it without losing work', async () => {
    renderSession([card()]);
    expect(screen.queryByRole('heading', { name: /Work with the wording/i })).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
    fireEvent.click(screen.getByRole('button', { name: /^03Plan$/i }));
    fireEvent.change(screen.getByRole('textbox', { name: /Plan idea 1/i }), {
      target: { value: 'First idea in my own words' },
    });
    fireEvent.click(screen.getByRole('button', { name: /Close Ways In/i }));

    const reopen = screen.getByRole('button', { name: /Open Ways In/i });
    await waitFor(() => expect(reopen).toHaveFocus());
    fireEvent.click(reopen);
    fireEvent.click(screen.getByRole('button', { name: /^03Plan$/i }));
    expect(screen.getByRole('textbox', { name: /Plan idea 1/i })).toHaveValue('First idea in my own words');

    fireEvent.keyDown(window, { key: 'Escape' });
    expect(screen.queryByRole('heading', { name: /Work with the wording/i })).not.toBeInTheDocument();
  });

  test('closes Ways In before opening the leave dialog and restores modal focus safely', async () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
    expect(screen.getByRole('heading', { name: /Work with the wording/i })).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /^Leave review$/i }));
    const dialog = screen.getByRole('dialog', { name: /Your completed cards are safe/i });
    expect(screen.queryByRole('heading', { name: /Work with the wording/i })).not.toBeInTheDocument();
    const keepReviewing = screen.getByRole('button', { name: /Keep reviewing/i });
    const leaveSession = within(dialog).getByRole('button', { name: /^Leave review$/i });
    expect(keepReviewing).toHaveFocus();

    fireEvent.keyDown(dialog, { key: 'Tab', shiftKey: true });
    expect(leaveSession).toHaveFocus();
    fireEvent.keyDown(dialog, { key: 'Tab' });
    expect(keepReviewing).toHaveFocus();

    fireEvent.keyDown(dialog, { key: 'Escape' });
    await waitFor(() => expect(screen.getByRole('button', { name: /^Leave review$/i })).toHaveFocus());
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  test('reads the exact paper instruction and question aloud at a student-selected pace', () => {
    const speak = vi.fn();
    const cancel = vi.fn();
    const previousSpeech = Object.getOwnPropertyDescriptor(window, 'speechSynthesis');
    class TestUtterance {
      text: string;
      lang = '';
      rate = 1;
      onboundary: ((event: SpeechSynthesisEvent) => void) | null = null;
      onend: (() => void) | null = null;
      onerror: (() => void) | null = null;
      constructor(text: string) { this.text = text; }
    }
    vi.stubGlobal('SpeechSynthesisUtterance', TestUtterance);
    Object.defineProperty(window, 'speechSynthesis', {
      configurable: true,
      value: { cancel, speak },
    });

    try {
      renderSession([card({ stem: 'Read the graph carefully.' })]);
      fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
      fireEvent.click(screen.getByRole('button', { name: /^02Read$/i }));
      fireEvent.click(screen.getByRole('button', { name: /Read this line/i }));
      expect(speak).toHaveBeenCalledTimes(1);
      expect(speak.mock.calls[0][0]).toMatchObject({
        text: 'Read the graph carefully.',
        lang: 'en-IE',
        rate: 0.9,
      });

      fireEvent.click(screen.getByRole('button', { name: /Next question line/i }));
      fireEvent.click(screen.getByRole('button', { name: /Read this line/i }));
      expect(speak.mock.calls[1][0].text).toBe('Name the parts labelled A and B.');

      // A cancelled utterance may report onend late. It must not cancel the
      // newer utterance or reset its controls.
      act(() => speak.mock.calls[0][0].onend?.());
      expect(screen.getByRole('button', { name: /Stop reading/i })).toHaveAttribute('aria-pressed', 'true');
      act(() => speak.mock.calls[1][0].onend?.());
      expect(screen.getByRole('button', { name: /Read this line/i })).toHaveAttribute('aria-pressed', 'false');
    } finally {
      vi.unstubAllGlobals();
      if (previousSpeech) Object.defineProperty(window, 'speechSynthesis', previousSpeech);
      else delete (window as Window & { speechSynthesis?: SpeechSynthesis }).speechSynthesis;
    }
  });

  test('keeps the question on screen after the reveal, because a flip would hide it', () => {
    // Judging yourself against an answer you can no longer see is the foresight
    // bias that inflates self-assessment.
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText('Name the parts labelled A and B.')).toBeInTheDocument();
  });

  test('always credits the marking scheme', () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText(/State Examinations Commission/)).toBeInTheDocument();
  });
});

describe('claiming marks', () => {
  test('rows start unclaimed, so overconfidence takes an action rather than an omission', () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByRole('button', { name: /Oesophagus/ })).toHaveAttribute('aria-pressed', 'false');
    expect(screen.getByText(/Not claimed yet/i)).toBeInTheDocument();
  });

  test('one tap claims a row and the marks-left figure falls', () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /Oesophagus/ }));
    expect(screen.getByRole('button', { name: /Oesophagus/ })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByText(/You claimed 2 of 4 marks/)).toBeInTheDocument();
  });

  test('the marks-left figure settles on the right number', async () => {
    // It counts DOWN as marks are claimed, so a stuck animation would leave a
    // wrong number on screen — the one thing this strip must never do.
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /Oesophagus/ }));
    // The label is its own span; the count lives beside it, so read the band.
    const strip = screen.getByText(/Not claimed yet/i).parentElement!;
    await waitFor(() => expect(strip.textContent).toMatch(/\b2\b/), { timeout: 1000 });
  });

  test('names unclaimed points in the scheme\'s own case', () => {
    // Regression: the band lowercased every name, so a gamete "R" read as "r"
    // and the formula "C H O" as "c h o" — a different answer from the scheme's.
    const c = card({
      totalMarks: 6,
      rows: [
        row({ id: 'r1', verbatim: 'Gamete — R', marks: 3 }),
        row({ id: 'r2', verbatim: 'Elements — C H O', marks: 3 }),
      ],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const strip = screen.getByText(/Not claimed yet/i).parentElement!;
    expect(strip.textContent).toContain('Gamete — R');
    expect(strip.textContent).toContain('C H O');
    expect(strip.textContent).not.toMatch(/c h o/);
  });

  test('the marks-left figure can never exceed the marks on the card', async () => {
    // Regression: the count-down animation seeded its clock from
    // performance.now() while receiving rAF's own timestamp. Where those epochs
    // differ, progress went negative, the easing inverted, and a 9-mark card
    // displayed "11 marks left behind" — a number the card cannot produce.
    const c = card({
      totalMarks: 9,
      rows: [
        row({ id: 'g-a', kind: 'gate', verbatim: 'A — Sporangium', marks: 0, exactTermRequired: true }),
        row({ id: 'r-fn', verbatim: 'One function of C — spreads the fungus', marks: 3 }),
        row({ id: 'r-nut', kind: 'alt', verbatim: 'Method of nutrition — saprophytic', marks: 6 }),
      ],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /A — Sporangium/ }));
    fireEvent.click(screen.getByRole('button', { name: /One function of C/ }));
    const strip = screen.getByText(/Not claimed yet/i).parentElement!;
    await waitFor(() => {
      // The count, not the named points beside it.
      const n = Number(/·\s*(\d+)\s*marks?/.exec(strip.textContent || '')?.[1]);
      expect(n).toBe(6);
    }, { timeout: 1500 });
  });

  test('shows the scheme\'s own accepted alternatives, not just the first word', () => {
    const c = card({
      totalMarks: 6,
      rows: [row({ id: 'r0', kind: 'alt', verbatim: 'saprophytic', marks: 6, accepts: ['heterotrophic'] })],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText(/heterotrophic/)).toBeInTheDocument();
  });

  test('"I had them all" claims every row at once', () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /I had them all/i }));
    expect(screen.getByText(/Nothing left behind/i)).toBeInTheDocument();
  });

  test('an asterisked row offers no synonym escape, and says nothing about why', () => {
    // The asterisk is marking-scheme mechanics. It changes what the tool accepts;
    // it is not a caption for the student to read and act on.
    const c = card({
      totalMarks: 4,
      rows: [row({ id: 'g', kind: 'gate', verbatim: 'Sporangium', marks: 1, exactTermRequired: true }), row({ id: 'r1', verbatim: 'Stomach', marks: 3 })],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.queryByText(/exact term/i)).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /I had something like this/i })).not.toBeInTheDocument();
  });

  test('an open-ended list lets a correct student say so', () => {
    // The scheme's ellipsis means the list is not exhaustive; a student who
    // wrote "cartilage" was right and must not be told otherwise.
    const c = card({ rows: [row({ id: 'r0', verbatim: 'muscles or tendons or ligament', marks: 4, openList: true })], totalMarks: 4 });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /I had something like this/i }));
    expect(screen.getByText(/accepts synonyms here/i)).toBeInTheDocument();
  });

  test('a dependent row cannot be claimed until the row it rests on is', () => {
    const c = card({
      totalMarks: 6,
      rows: [row({ id: 'r0', verbatim: 'X — the neuron', marks: 2 }), row({ id: 'r1', verbatim: 'Justify: it is connected to a muscle cell', marks: 4, dependsOn: 'r0' })],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByRole('button', { name: /Justify/ })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: /X — the neuron/ }));
    expect(screen.getByRole('button', { name: /Justify/ })).not.toBeDisabled();
  });

  test('lets a student claim options inside an "Any four" group one by one', () => {
    const c = card({
      totalMarks: 12,
      rows: [row({
        id: 'g', kind: 'anyN', verbatim: 'Any four of the following', marks: null,
        group: { claimMax: 4, perOption: 3, options: ['zygospore formed', 'diploid nuclei formed', 'gametangium formed', 'progametangia are formed', 'survives adverse conditions'] },
      })],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText(/Any 4 of these — 3 marks each/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /zygospore formed/ }));
    fireEvent.click(screen.getByRole('button', { name: /diploid nuclei formed/ }));
    expect(screen.getByText(/You claimed 6 of 12 marks/)).toBeInTheDocument();
  });

  test('a menu priced only as a whole states the choice without a per-option value', () => {
    // An orderedSplit card ("[6+2+2+2]") prints no value for any one option,
    // and its group carries none; the label once read "undefined marks each".
    const c = card({
      totalMarks: 12,
      tariffModel: { kind: 'orderedSplit', notation: '[6+2+2+2]' },
      rows: [row({ id: 'r1', verbatim: 'with deionised water', marks: null }), row({
        id: 'g', kind: 'anyN', verbatim: 'add drop by drop', marks: null,
        group: { claimMax: 2, options: ['add drop by drop', 'swirl solution', 'rinse inside of flask'] } as never,
      })],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText('Any 2 of these')).toBeInTheDocument();
    expect(screen.queryByText(/undefined/)).not.toBeInTheDocument();
  });

  test('stops a student claiming more of a group than the examiner marks', () => {
    const c = card({
      totalMarks: 6,
      rows: [row({
        id: 'g', kind: 'anyN', verbatim: 'Any two', marks: null,
        group: { claimMax: 2, perOption: 3, options: ['alpha', 'beta', 'gamma'] },
      })],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /alpha/ }));
    fireEvent.click(screen.getByRole('button', { name: /beta/ }));
    expect(screen.getByRole('button', { name: /gamma/ })).toBeDisabled();
    expect(screen.getByText(/any more score nothing/i)).toBeInTheDocument();
  });

  test('locks the route not taken, and says why', () => {
    const c = card({
      totalMarks: 6,
      rows: [
        row({ id: 'a1', verbatim: 'Oxidation route', marks: 6, route: 'a' }),
        row({ id: 'b1', verbatim: 'Reduction route', marks: 6, route: 'b' }),
      ],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByRole('button', { name: /Reduction route/ })).not.toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: /Oxidation route/ }));
    expect(screen.getByRole('button', { name: /Reduction route/ })).toBeDisabled();
    expect(screen.getByText(/one route or the other/i)).toBeInTheDocument();
  });

  test('shows no per-row mark chips when the scheme does not define them', () => {
    const c = card({ tariffModel: { kind: 'orderedSplit', notation: '2(5) + 5(2)' }, totalMarks: 20 });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.queryByText(/^−2( marks|m)$/)).not.toBeInTheDocument();
    expect(screen.getByText(/depends on how many you got/i)).toBeInTheDocument();
  });
});

describe('a diagram card always decodes its figure', () => {
  test('shows every label, including the ones this question never asked about', () => {
    const diagram: SecDiagramCard = {
      ...card(),
      kind: 'diagram',
      figure: {
        candId: 'cand_1', src: '/exam-figures/biology/x.png', srcHash: 'h',
        alt: 'Digestive tract with lettered leader lines',
        lettersVisible: ['A', 'B', 'C'], attribution: 'SEC Biology 2025 HL Q6',
      },
      labelKey: [
        { letter: 'A', meaning: 'Oesophagus', askedInThisQuestion: true },
        { letter: 'B', meaning: 'Stomach', askedInThisQuestion: true },
        { letter: 'C', meaning: 'Small intestine', askedInThisQuestion: false },
      ],
    };
    renderSession([diagram]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const key = screen.getByText(/Also on the diagram/i).parentElement!;
    // C is on the diagram but this question never asks about it, so the panel
    // explains it — that is the whole reason the panel exists.
    expect(within(key).getByText(/Small intestine/)).toBeInTheDocument();
    // A and B ARE asked, and they are the marking points the student is about to
    // self-mark. Repeating them here printed the answer twice, directly beneath
    // itself, and gave away the rows the panel sits under.
    expect(within(key).queryByText(/Oesophagus/)).toBeNull();
    expect(within(key).queryByText(/Stomach/)).toBeNull();
    // The figure carries its attribution.
    expect(screen.getByAltText(/Digestive tract/)).toBeInTheDocument();
  });

  test('the label panel disappears when it has nothing the question left alone', () => {
    const diagram: SecDiagramCard = {
      ...card(),
      kind: 'diagram',
      figure: {
        candId: 'cand_2', src: '/exam-figures/biology/y.png', srcHash: 'h2',
        alt: 'Two lettered structures',
        lettersVisible: ['A', 'B'], attribution: 'SEC Biology 2025 HL Q6',
      },
      labelKey: [
        { letter: 'A', meaning: 'Oesophagus', askedInThisQuestion: true },
        { letter: 'B', meaning: 'Stomach', askedInThisQuestion: true },
      ],
    };
    renderSession([diagram]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.queryByText(/Also on the diagram/i)).toBeNull();
  });

  test('keeps the printed figure available when line focus hides the full card', () => {
    const diagram: SecDiagramCard = {
      ...card(),
      kind: 'diagram',
      figure: {
        candId: 'cand_focus', src: '/exam-figures/biology/focus.png', srcHash: 'hf',
        alt: 'Printed cell diagram used by the question',
        lettersVisible: ['A', 'B'], attribution: 'SEC Biology 2025 HL Q6',
      },
      labelKey: [],
    };
    renderSession([diagram]);
    fireEvent.click(screen.getByRole('button', { name: /Open Ways In/i }));
    fireEvent.click(screen.getByRole('button', { name: /^02Read$/i }));
    fireEvent.click(screen.getByRole('button', { name: /Focus on this line/i }));

    expect(screen.getByTestId('mark-bank-question-pane')).toHaveAttribute('hidden');
    const focusedFigure = screen.getByRole('img', { name: /Printed cell diagram/i }).closest('figure');
    expect(focusedFigure).not.toBeNull();
    expect(within(focusedFigure!).getByText('SEC Biology 2025 HL Q6')).toBeVisible();
  });
});

describe('grading', () => {
  test('distinguishes the sitting size from the full topic inventory', () => {
    const sitting = Array.from({ length: 12 }, (_, index) => card({
      id: `bio-topic-card-${index + 1}`,
      questionText: `Question ${index + 1}.`,
    }));

    renderSession(sitting, { total: 23, label: 'Scientific knowledge' });

    expect(screen.getByText('1 of 12 this review')).toBeInTheDocument();
    expect(screen.getByText('23 cards in Scientific knowledge')).toBeInTheDocument();
  });

  test('never presents a short subject-wide queue as the complete card bank', () => {
    const sitting = Array.from({ length: 5 }, (_, index) => card({
      id: `bio-due-card-${index + 1}`,
      questionText: `Due question ${index + 1}.`,
    }));

    renderSession(sitting, { total: 684, label: 'Biology' });

    expect(screen.getByText('1 of 5 this review')).toBeInTheDocument();
    expect(screen.getByText('684 cards in Biology')).toBeInTheDocument();
  });

  test('offers all three grades and lets the student overrule the suggestion', () => {
    const { onGrade } = renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /I had them all/i }));
    for (const label of ['Missed it', 'Shaky', 'Got it']) {
      expect(screen.getByRole('button', { name: label })).toBeEnabled();
    }
    fireEvent.click(screen.getByRole('button', { name: 'Missed it' }));
    expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ grade: 'missed', marksClaimed: 4, marksAvailable: 4 }));
  });

  test('stays neutral until the student interacts with the marking points', () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));

    expect(screen.getByText(/No points selected yet/i)).toBeInTheDocument();
    expect(screen.getByText(/Select the points you actually got/i)).toBeInTheDocument();
    expect(screen.queryByText(/that looks like Missed it/i)).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Missed it' })).not.toHaveAttribute('data-suggested');

    fireEvent.click(screen.getByRole('button', { name: /Oesophagus/ }));
    expect(screen.getByText(/You claimed 2 of 4 marks — that looks like Shaky/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Shaky' })).toHaveAttribute('data-suggested');
  });

  test('preserves dominant and recessive allele symbols in the unclaimed-points summary', () => {
    renderSession([card({ totalMarks: 2, rows: [row({ verbatim: 'HhLl', marks: 2 })] })]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const strip = screen.getByText(/Not claimed yet/i).parentElement!;
    expect(strip).toHaveTextContent('HhLl');
    expect(strip).not.toHaveTextContent('hhll');
  });

  test('says the decision is the student\'s', () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText(/You decide\. Tap any of the three\./)).toBeInTheDocument();
  });

  test('recommends point selection without blocking a student who chooses Got it', () => {
    const { onGrade } = renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));

    const gotIt = screen.getByRole('button', { name: 'Got it' });
    expect(gotIt).toBeEnabled();
    fireEvent.click(gotIt);

    expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ grade: 'got', marksClaimed: 0 }));
  });

  test('marks the suggestion with shape, never with colour', () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /I had them all/i }));
    const suggestedBtn = screen.getByRole('button', { name: 'Got it' });
    expect(suggestedBtn).toHaveAttribute('data-suggested');
    // Every grade button keeps the same neutral surface — no green "right" button.
    for (const label of ['Missed it', 'Shaky', 'Got it']) {
      const style = screen.getByRole('button', { name: label }).getAttribute('style') || '';
      expect(style).toMatch(/background:\s*(rgb\(255,\s*255,\s*255\)|#FFFFFF|white)/i);
    }
  });

  test('never renders "Missed it" in red', () => {
    renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const style = screen.getByRole('button', { name: 'Missed it' }).getAttribute('style') || '';
    expect(style).not.toMatch(/red|#e\d|#f00|rgb\(2[0-5]\d,\s*[0-5]\d,/i);
  });

  test('never makes a success read like a punishment', () => {
    // A first encounter graded well still returns within the hour — that is the
    // FSRS learning step consolidating, not a penalty. Said plainly it would read
    // as being punished for getting it right, so the words must reframe it.
    render(
      <SessionScreen
        cards={[card(), card({ id: 'bio-q7', questionText: 'Second.' })]}
        subjectLabel="Biology"
        onGrade={() => 'before you finish today'}
        onExit={() => undefined}
        onFinish={() => undefined}
      />,
    );
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /I had them all/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));

    const whisper = screen.getByText(/one more look|Nice\.|No bother/).textContent || '';
    expect(whisper).not.toMatch(/No bother/);
    expect(whisper).toMatch(/one more look before you finish today, then it starts spacing out/);
  });

  test('finishes the session and reports every result', () => {
    const { onFinish } = renderSession([card()]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onFinish).toHaveBeenCalledWith([expect.objectContaining({ cardId: 'bio-2025-hl-q6-ab', grade: 'got' })]);
  });

  test('a missed card really does come back, even when it is not the last one', () => {
    // Regression: the re-queued card was appended and then discarded by a
    // "finished" heuristic unless it happened to be last, silently killing the
    // one mechanic that brings a failed card back.
    const three = [card(), card({ id: 'bio-q7', questionText: 'Second.' }), card({ id: 'bio-q8', questionText: 'Third.' })];
    const { onFinish } = renderSession(three);
    // Miss the first, then answer the other two.
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Missed it' }));
    for (const q of ['Second.', 'Third.']) {
      expect(screen.getByText(q)).toBeInTheDocument();
      fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
      fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    }
    // The missed card must be served again before the session can end.
    expect(onFinish).not.toHaveBeenCalled();
    expect(screen.getByText('Name the parts labelled A and B.')).toBeInTheDocument();
  });

  test('an asterisked row shows the marks it is worth', () => {
    // Regression: gate rows were treated as worth zero, so their chip was
    // suppressed — but the scheme awards "A: *Sporangium 1".
    const c = card({
      totalMarks: 4,
      rows: [row({ id: 'g', kind: 'gate', verbatim: 'Sporangium', marks: 1, exactTermRequired: true }), row({ id: 'r1', verbatim: 'Stomach', marks: 3 })],
    });
    renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    // Shown as what the point is WORTH, not as a deduction. An unclaimed row used
    // to render "−1m" in the accent tint, so revealing a card greeted the student
    // with a column of orange minus signs before they had touched anything.
    expect(screen.getByText('1 mark')).toBeInTheDocument();
  });

  test('reports no total for a card whose scheme defines no per-row marks', () => {
    // Otherwise the close screen reads "0 of 20 marks" for a card the student
    // may have answered perfectly.
    const c = card({ tariffModel: { kind: 'orderedSplit', notation: '2(5) + 5(2)' }, totalMarks: 20 });
    const { onGrade } = renderSession([c]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ marksClaimed: 0, marksAvailable: 0 }));
  });

  test('a missed card comes back later in the same sitting', () => {
    const two = [card(), card({ id: 'bio-2025-hl-q7', questionText: 'Second question.' })];
    const { onFinish } = renderSession(two);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Missed it' }));
    // Still going: the missed card was re-queued rather than the session ending.
    expect(onFinish).not.toHaveBeenCalled();
    expect(screen.getByText('Second question.')).toBeInTheDocument();
  });

  test('leaving mid-session is safe because grades commit per card', () => {
    const { onGrade, onExit } = renderSession([card(), card({ id: 'bio-q7', questionText: 'Second.' })]);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole('button', { name: /^Leave review$/i }));
    expect(screen.getByRole('dialog', { name: /Your completed cards are safe/i })).toBeInTheDocument();
    fireEvent.click(within(screen.getByRole('dialog', { name: /Your completed cards are safe/i })).getByRole('button', { name: /^Leave review$/i }));
    expect(onExit).toHaveBeenCalled();
  });
});

/* ------------------------------------------------------- design guardrails -- */

describe('design rules that carry meaning', () => {
  const source = readFileSync(resolve(__dirname, '..', 'components/MarkBank/SessionScreen.tsx'), 'utf8');

  test('carries no decorative colour field — surfaces stay plain until designed', () => {
    expect(source).not.toMatch(/#123B2B|environmentColor/);
  });

  test('no banned surfaces: warm cream, coloured left borders, gradients or emoji', () => {
    expect(source).not.toMatch(/#FDF8F0|#FAF7F4|#F9F9F7/i);
    expect(source).not.toMatch(/borderLeft(?!Radius)|border-l-4/);
    expect(source).not.toMatch(/linear-gradient|backdrop-filter/);
    expect(source).not.toMatch(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u);
  });

  test('the grade bar is solid, never translucent glass over the colour field', () => {
    // Blurred or translucent white over a saturated ground goes muddy and is a
    // reliable tell of generated UI. Translucent white is fine ON the
    // environment itself — the progress rail and counter use it correctly —
    // so this checks the fixed bar's own surface rather than banning the value.
    const bar = source.slice(source.indexOf("position: 'fixed'"));
    expect(bar).toMatch(/background:\s*'#FFFFFF'/);
    expect(bar.slice(0, bar.indexOf('</div>'))).not.toMatch(/rgba\(255,\s*255,\s*255,\s*0\.\d/);
    expect(source).not.toMatch(/backdrop-filter|backdropFilter/);
  });

  test('marks are set in the mono face so a tariff can never be mistaken for a word', () => {
    expect(source).toMatch(/MONO/);
  });

  test('respects a reduced-motion preference', () => {
    expect(source).toMatch(/useReducedMotion/);
  });

  test('the safe area is honoured, so the grade bar clears the home indicator', () => {
    expect(source).toMatch(/--sab/);
  });
});

/**
 * One answer earns marks once.
 *
 * A question marked "7 + 7 + 6" for three answers is carried as one menu per
 * ANSWER POSITION, each listing everything the examiner allows, because the
 * split follows the order the candidate answered in rather than which item they
 * picked. Nothing stopped the same item being ticked in two of those menus: a
 * student could claim one element three times and be told they had scored 20 of
 * 20. Seventy-two Business cards carry that shape.
 */
describe('a menu option claimed once cannot be claimed again', () => {
  const CARD = card({
    id: 'dup-menu-card',
    totalMarks: 20,
    tariffModel: { kind: 'orderedSplit', notation: '7 + 7 + 6' },
    rows: [
      row({ id: 'r-1', kind: 'anyN', verbatim: 'The first element you explained', marks: null,
        group: { claimMax: 1, perOption: 7, options: ['Offer', 'Acceptance', 'Consideration'] } }),
      row({ id: 'r-2', kind: 'anyN', verbatim: 'The second element you explained', marks: null,
        group: { claimMax: 1, perOption: 7, options: ['Offer', 'Acceptance', 'Consideration'] } }),
    ],
  });

  test('ticking an option in one menu disables it in the other', () => {
    renderSession([CARD]);
    fireEvent.click(screen.getByRole('button', { name: /reveal/i }));

    const offers = screen.getAllByRole('button', { name: /Offer/ });
    expect(offers.length, 'the same option appears in both menus').toBe(2);

    fireEvent.click(offers[0]);

    const after = screen.getAllByRole('button', { name: /Offer/ });
    expect(after[0]).toHaveAttribute('aria-pressed', 'true');
    expect(after[1].hasAttribute('disabled'), 'the sibling menu still offers the claimed answer').toBe(true);
    expect(after[1].textContent).toMatch(/Already claimed above/);
  });
});

test('paper review keeps the draft and marking state across expand and contract', async () => {
  const onGrade = vi.fn();
  const onFinish = vi.fn();
  render(<SessionScreen paperLayout cards={[card()]} subjectLabel="Biology" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()} />);
  fireEvent.change(screen.getByRole('textbox', {name:'Your answer'}), {target:{value:'Oesophagus and stomach'}});
  fireEvent.click(screen.getByRole('button', {name:'Expand to full screen'}));
  expect(screen.getByRole('dialog')).toHaveAttribute('data-expanded', 'true');
  fireEvent.click(screen.getByRole('button', {name:/Reveal the marking scheme/i}));
  fireEvent.click(screen.getByRole('button', {name:'Contract to compact view'}));
  expect(screen.getByRole('textbox', {name:'Your answer'})).toHaveValue('Oesophagus and stomach');
  expect(screen.getByRole('dialog')).toHaveAttribute('data-expanded', 'false');
  fireEvent.click(screen.getByRole('button', {name:'Got it'}));
  expect(onGrade).toHaveBeenCalledOnce();
  expect(onFinish).toHaveBeenCalledOnce();
});
