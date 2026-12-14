/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The figures a question works from go on the card, even when its words never say "the table" (finding 3ac98797,
 * Codex Audit, 10 December 2026).
 *
 * An Accounting part (b) asks the student to "Advise the bank manager ... Use relevant ratios, percentages and other
 * information from above to support your answer." The accounts it means are printed above the part, so the wording
 * check (scripts/markbank/pictures/pointsAt.mjs) does not flag the card, and the picture build left those figures
 * behind the card's button: 24 reviewed Accounting cards could not be answered from the card. The build's rule 4
 * (scripts/markbank/pictures/build.py, own_regions.py) now draws a source of figures and tables on the card as its
 * author cut it, to the question's own regions, and lets the printed extract stand in place of the typed question
 * when it prints the question (Alex, 4 December 2026: "just the pic is perfect").
 *
 * The rule's own decisions read no PDF, so they are checked here on every run. Building the card itself needs
 * PyMuPDF and the paper corpus, so that part runs where both are.
 */
import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { describe, expect, it } from 'vitest';

const run = (code: string, input: unknown): unknown => JSON.parse(execFileSync('python3', ['-c', code], {
  encoding: 'utf8', input: JSON.stringify(input), maxBuffer: 1 << 24,
}));
const hasPython = (() => { try { execFileSync('python3', ['-c', 'pass'], { stdio: 'ignore' }); return true; } catch { return false; } })();
const hasPyMuPDF = hasPython && (() => { try { execFileSync('python3', ['-c', 'import fitz'], { stdio: 'ignore' }); return true; } catch { return false; } })();
const canBuild = hasPyMuPDF && existsSync('paper-trail-corpus/exampapers/2011/LC032ALP000EV.pdf');

// The card the finding named first, as the picture build reads it (scripts/markbank/pictures/dump-runtime.mjs):
// Accounting 2011 Higher Level Q5(b). Its source holds the reviewed figures of Q5 and the words of part (b), with
// part (a) between them left out.
const SULLY = {
  id: 'acc-2011-hl-q5(b)', subjectId: 'accounting', kind: 'rubric', year: 2011, level: 'higher', section: '2',
  questionRef: '2011 HL Q5(b)', paperFileid: 'LC032ALP000EV', totalMarks: 40,
  stem: 'Advice on Sully’s expansion loan',
  questionText: 'Advise the bank manager if a loan of €400,000, on which an interest rate of 8% would be charged, should be '
    + 'granted to Sully plc for future expansion. Use relevant ratios, percentages and other information from above to '
    + 'support your answer.',
  sourceMaterial: {
    kind: 'source-table', label: 'Question 5(b)', title: 'Figures, tables and instructions', pages: [6],
    regions: [{ p: 6, r: [0.0756023, 0.11401425, 0.92906829, 0.74346793] }, { p: 6, r: [0.11088338, 0.85154394, 0.93074834, 0.90142518] }],
    attribution: '© State Examinations Commission',
  },
};
const OWN = [[6, [0.0756023, 0.11401425, 0.92906829, 0.74346793]], [6, [0.11088338, 0.85154394, 0.93074834, 0.90142518]]];

const DECIDE = `
import json, sys
sys.path.insert(0, 'scripts/markbank/pictures')
from own_regions import own_figure_cuts, same_cuts, typed_for_print
out = []
for case in json.load(sys.stdin):
    card = case['card']
    own = own_figure_cuts(card, card.get('sourceMaterial'), set(case.get('shown', [])))
    out.append(dict(own=own, typed=list(typed_for_print(card)), same=same_cuts(case.get('cuts', []), own)))
print(json.dumps(out))
`;

const variant = (source: Record<string, unknown>, card: Record<string, unknown> = {}) =>
  ({ card: { ...SULLY, ...card, sourceMaterial: { ...SULLY.sourceMaterial, ...source } } });

describe.skipIf(!hasPython)('Mark Bank pictures, rule 4: a source of figures and tables, as its author cut it', () => {
  it('draws the reviewed figures and the part on the card, and leaves everything else as it was', () => {
    const rounded = OWN.map(([page, r]) => [page, ...(r as number[]).map(v => Math.round(v * 1e4) / 1e4)]);
    const [sully, shown, scheme, inline, separate, rotated, reading, paper, question, positional, moved] = run(DECIDE, [
      { card: SULLY, cuts: rounded },
      { card: SULLY, shown: [SULLY.id] },                                   // the card already shows a picture
      variant({ kind: 'marking-scheme' }),                                  // the answer, never before the reveal
      variant({ displayInline: true }),                                     // already on the card
      variant({ sourceFileid: 'LC032ALP000EV-booklet' }),                   // a document beside the paper
      variant({ regions: [{ p: 6, r: [0.1, 0.1, 0.9, 0.7], rotate: 90 }] }), // a cut cannot turn a piece
      variant({ kind: 'source-text' }),                                     // a reading passage stays behind Read
      variant({ kind: 'source-paper' }),                                    // a whole paper
      variant({ kind: 'source-question' }),                                 // a printed question has its own rules
      variant({ regions: [[0.1, 0.1, 0.9, 0.7]] }),                         // a region given by position in pages
      { card: SULLY, cuts: [[6, 0.0756, 0.114, 0.9291, 0.7435], [6, 0.1109, 0.86, 0.9307, 0.9014]] },
    ]) as Array<{ own: unknown; typed: string[]; same: boolean }>;
    expect(sully.own).toEqual(OWN);
    // The cuts the build writes (rounded to four places) are the author's own regions, so verify.py takes them as
    // written: a numbered note in the figures ("(i) Stock on 31/12/2013 is €90,000.") is not another part.
    expect(sully.same).toBe(true);
    expect(moved.same).toBe(false);
    for (const left of [shown, scheme, inline, separate, rotated, reading, paper, question]) expect(left.own).toBeNull();
    expect(positional.own).toEqual([[6, [0.1, 0.1, 0.9, 0.7]]]);
  });

  it('lets the printed extract stand in place of the question, keeping a stem that says more than a title', () => {
    const [title, focus, lifted] = run(DECIDE, [
      { card: SULLY },
      // Prints "the following notes: 1. ... 4." The card asks for the notes alone, and the paper never says so.
      { card: { ...SULLY, stem: 'Notes to the published accounts. Prepare all four required notes to the published accounts.' } },
      { card: { ...SULLY, stem: 'The pictures below show two swards with a varying level of diversity. Analyse the pictures and answer the questions that follow.' } },
    ]) as Array<{ typed: string[] }>;
    expect(title.typed).toEqual(['questionText']);
    expect(focus.typed).toEqual(['questionText', 'stem']);
    expect(lifted.typed).toEqual(['questionText', 'stem']);
  });
});

describe.skipIf(!canBuild)('Mark Bank pictures, rule 4, built from the paper', () => {
  it('puts the 2011 Higher Q5 figures and part (b) on the card, from light pictures, the extract in place of the words', () => {
    const built = run(`
import json, os, sys, tempfile
sys.path.insert(0, 'scripts/markbank/pictures')
import build
tmp = tempfile.mkdtemp(prefix='markbank-own-figures-')
build.OUT, build.PREVIEWS = os.path.join(tmp, 'cards'), os.path.join(tmp, 'sheets')
card = json.load(sys.stdin)
subject, report = build.build_subject(('accounting', [card], {}, set(), False))
print(json.dumps(dict(modes=report['modes'], body=json.load(open(os.path.join(tmp, 'cards', 'accounting.json'))))))
`, SULLY) as { modes: Record<string, number>; body: { cuts: number[][]; cards: Record<string, Array<[number, number[], Record<string, number>]>>; previews: Array<[string, number, number]>; printedWords: string[] } };
    expect(built.modes).toEqual({ 'net: its own figures and tables, as its author cut them': 1 });
    const [[source, cutIndexes, light]] = built.body.cards[SULLY.id];
    expect(source).toBe(0);
    expect(cutIndexes.map(i => built.body.cuts[i])).toEqual(OWN.map(([page, r]) => [page, ...(r as number[]).map(v => Math.round(v * 1e4) / 1e4)]));
    expect(built.body.previews[light['6']][0]).toBe('/exam-figures/markbank-sheets/accounting/2011-LC032ALP000EV-p6.webp');
    // Every word of the question is printed in the cut; the stem is the card's title, which the paper never prints.
    expect(built.body.printedWords).toEqual([SULLY.id]);
  });

  it('leaves a reading passage its author cut behind its button, as before (rule 4 is for figures and tables)', () => {
    const built = run(`
import json, sys
sys.path.insert(0, 'scripts/markbank/pictures')
import build
card = json.load(sys.stdin)
subject, report = build.build_subject(('accounting', [card], {}, set(), True))
print(json.dumps(report['modes']))
`, { ...SULLY, sourceMaterial: { ...SULLY.sourceMaterial, kind: 'source-text' } }) as Record<string, number>;
    expect(built).toEqual({});
  });
});
