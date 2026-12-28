import { signalRenderedMediaReady } from './fixtures/mediaReady';
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Irish exact answers as claimable rows (cards/irish/answers.ts): the shapes
 * the parser reads, the cards it must leave alone, and how the rows score,
 * including on the combined listening sheet.
 */
import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/irish/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/irish/ordinary';
import { parseIrishAnswers } from '../components/MarkBank/cards/irish/answers';
import SessionScreen, { irishMarks } from '../components/MarkBank/SessionScreen';
import IrishAllocationPanel from '../components/MarkBank/IrishAllocationPanel';
import { printedAwards } from '../components/MarkBank/cards/irish/printedAwards';
import { irishPartMarks, irishRowClaimed, irishRowScoreId } from '../components/MarkBank/irishScoring';
import type { IrishAllocation, SecRubricCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

const cards = [...HIGHER, ...ORDINARY];
const byId = (id: string): SecRubricCard => {
  const card = cards.find(candidate => candidate.id === id);
  if (!card) throw new Error(`no card ${id}`);
  return card;
};
const parts = (allocation: IrishAllocation) =>
  allocation.parts.map(part => [part.prompt, part.tariff, part.ladder, part.rows.map(row => [row.text, row.marks])]);
// A reviewed listening card marks each printed question as its own criterion; its parts, read in printed order.
const cardParts = (id: string) => {
  const card = byId(id);
  if (card.rubric.system !== 'irish') throw new Error(`${id} is not Irish`);
  return card.rubric.criteria.flatMap(criterion => {
    if (!criterion.allocation) throw new Error(`${id} ${criterion.id} is not structured`);
    return parts(criterion.allocation);
  });
};

describe('Irish scheme text becomes sub-questions and rows', () => {
  it('cuts a Higher listening fógra at its prices: prompt + tariff, answers at "= N mharc"', () => {
    expect(cardParts('irish-2021-hl-p1-listening-a-f1')).toEqual([
      ['1. Cad atá á lorg ag Ollscoil na hÉireann, Gaillimh?', 2, undefined, [['Oifigeach Gaeilge', 2], ['Oifigeach', 1]]],
      ['2. Cén dualgas a bheidh ar an duine a cheapfar?', 2, undefined, [
        ['Imeachtaí a eagrú a chuirfidh an Ghaeilge chun cinn', 2], ['Imeachtaí a eagrú', 1],
        ['Imeachtaí Gaeilge (Gaelacha) a eagrú', 1], ['An Ghaeilge a chur chun cinn', 1],
      ]],
      ['3. Scríobh síos dhá cháilíocht atá riachtanach don phost seo.', 4, undefined, [
        ['Gaeilge líofa (den scoth/an-mhaith)', 2], ['Scileanna maithe cumarsáide', 2], ['Cumas maith eagrúcháin', 2],
        ['Gaeilge', 1], ['Scileanna cumarsáide', 1], ['Cumas eagrúcháin', 1],
      ]],
    ]);
  });

  it('reads an Ordinary grid where the answer comes before its tariff', () => {
    expect(cardParts('irish-2021-ol-p1-listening-a-f1')).toEqual([
      // Each grid question is its own criterion since the 2021 Ordinary review; the grid's lead-in is the card's question.
      ['Cén ollscoil a chuir amach an fógra seo?', 3, undefined,
        // "Éireann/Éirinn/Éire" (2 marks): three forms, each the scheme's 2-mark answer on its own (slashSplits.ts).
        [['(Ollscoil) na hÉireann, Gaillimh', 3], ['Gaillimh', 3], ['Éireann', 2], ['Éirinn', 2], ['Éire', 2]]],
      ['Cén cineál Gaeilge atá riachtanach don phost seo?', 3, undefined, [['Líofa', 3]]],
      ['Cén tuarastal a gheobhaidh an duine a cheapfar?', 3, undefined, [['€30,000', 3], ['Tríocha míle', 3], ['30,000', 3]]],
      ['Cén seoladh ríomhphoist ar chóir litir iarratais a chur chuige?', 3, undefined, [['oifig@gaeilge.ie', 3]]],
    ]);
  });

  it('reads reading braces: "{3 mharc}" prices bullets, "3 mharc + 2 mharc = 5 mharc" is a ladder with rules as directions', () => {
    // The 2021 Higher reading questions mark each printed part as its own criterion since their paper review.
    const higher = byId('irish-2021-hl-p2-reading-a-q1');
    const higherParts = (higher.rubric.system === 'irish' ? higher.rubric.criteria : []).flatMap(criterion => criterion.allocation?.parts ?? []);
    expect(higherParts.map(part => [part.tariff, part.rows.length])).toEqual([[3, 2], [2, 4], [2, 2]]);
    expect(higherParts[0].rows[0]).toMatchObject({ marks: 3 });
    // The 2021 Ordinary reading questions too: each lettered part its own criterion, its 3 + 2 ladder and rules.
    const ordinary = byId('irish-2021-ol-p2-reading-b-q1');
    const ordinaryCriteria = ordinary.rubric.system === 'irish' ? ordinary.rubric.criteria : [];
    expect(ordinaryCriteria.map(criterion => criterion.allocation!.parts.map(part => [part.tariff, part.ladder, part.rows.length])))
      .toEqual([[[5, [3, 5], 2]], [[5, [3, 5], 4]]]);
    expect(ordinaryCriteria.flatMap(criterion => criterion.allocation!.directions)).toEqual(expect.arrayContaining([
      'An chéad ghaisce atá ceart', 'an dara gaisce atá ceart', 'An chéad chúis mhórtais atá ceart', 'an dara cúis mhórtais atá ceart',
    ]));
  });

  it('stops where the excerpt runs into the next section; the section-level language rule is the card note', () => {
    // The 2022 Higher listening review gives each printed question its own criterion; the scheme's 0-3 deduction
    // applies to the whole section once, so it is the card's note, never a row or a per-question direction.
    const card = byId('irish-2022-hl-p1-listening-c-p2');
    if (card.rubric.system !== 'irish') throw new Error('not irish');
    expect(card.rubric.criteria.map(criterion => criterion.id)).toEqual(['q1', 'q2', 'q3']);
    const rows = card.rubric.criteria.flatMap(criterion => criterion.allocation?.parts.flatMap(part => part.rows) ?? []);
    expect(rows.length).toBeGreaterThan(0);
    expect(rows.some(row => /Roinn ar an bpáipéar|Bainfear ó 0 go 3/.test(row.text))).toBe(false);
    expect(card.rubric.markingGuideNote).toContain('Bainfear ó 0 go 3 ar chaighdeán na Gaeilge.');
  });

  it('cuts an excerpt per printed part once its paper is reviewed; the Q6 composite tariff is read by tariffs.ts', () => {
    // The 2021 Ordinary A Q2 had no rows on main: its whole-question excerpt priced unpriced bullets under one
    // ladder. Reviewed, each part is its own criterion and cuts its own 3 + 2 ladder over the printed answers.
    const card = byId('irish-2021-ol-p2-reading-a-q2');
    if (card.rubric.system !== 'irish') throw new Error('not irish');
    expect(card.rubric.criteria.map(criterion => [criterion.id, criterion.allocation?.parts.map(part => part.ladder)]))
      .toEqual([['a', [[3, 5]]], ['b', [[3, 5]]]]);
    expect(parseIrishAnswers({ id: card.id, totalMarks: 5, questionRef: card.questionRef, questionText: card.questionText, guidance: card.rubric.criteria[0].guidance }).ok).toBe(true);
    // Since the 2021 Higher paper review, Q6 marks (a) and each 6(b) trait as its own criterion, each with rows.
    const q6 = byId('irish-2021-hl-p2-reading-a-q6');
    if (q6.rubric.system !== 'irish') throw new Error('not irish');
    expect(q6.rubric.criteria.map(criterion => [criterion.id, criterion.allocation?.parts.map(part => part.tariff)]))
      .toEqual([['grammar', [3]], ['trait-1', [6]], ['trait-2', [6]]]);
  });
});

describe('Irish rows score', () => {
  it('adds the highest claims per sub-question up to its tariff, and ladders by rows ticked', () => {
    // The 2021 Higher Fógra a hAon marks each printed question as its own criterion (q1, q2, q3), one part each.
    const card = byId('irish-2021-hl-p1-listening-a-f1');
    const claim = (ids: [string, string][]) => Object.fromEntries(ids.map(([criterion, row]) => [irishRowScoreId(criterion, 'p1', row), 1]));
    expect(irishMarks(card, claim([['q1', 'r1']]))).toBe(2);
    expect(irishMarks(card, claim([['q1', 'r2'], ['q2', 'r2']]))).toBe(2);
    expect(irishMarks(card, claim([['q3', 'r1'], ['q3', 'r2'], ['q3', 'r3']]))).toBe(4);
    expect(irishMarks(card, claim([['q1', 'r1'], ['q2', 'r1'], ['q3', 'r1'], ['q3', 'r4']]))).toBe(7);
    const ladder = byId('irish-2021-ol-p2-reading-b-q1');
    const ladderCriterion = ladder.rubric.system === 'irish' ? ladder.rubric.criteria[0] : undefined;
    if (!ladderCriterion) throw new Error('not irish');
    expect(irishMarks(ladder, { [irishRowScoreId(ladderCriterion.id, 'p1', 'r1')]: 1 })).toBe(3);
    expect(irishMarks(ladder, { [irishRowScoreId(ladderCriterion.id, 'p1', 'r1')]: 1, [irishRowScoreId(ladderCriterion.id, 'p1', 'r2')]: 1 })).toBe(5);
    // The legacy placed mark is ignored on a structured criterion.
    expect(irishMarks(card, { 'irish:eolas': 8 })).toBe(0);
  });

  it('claims rows on the combined listening sheet and grades each extract by its own rows', () => {
    const first = byId('irish-2021-hl-p1-listening-b-c1-first');
    const second = byId('irish-2021-hl-p1-listening-b-c1-second');
    const onGrade = vi.fn();
    render(<SessionScreen cards={[first, second]} subjectLabel="Irish" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    signalRenderedMediaReady();
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Gan taisteal thar lear · 2m' }));
    fireEvent.click(screen.getByRole('button', { name: 'Ghlac siad rothair ar cíos · 2m' }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ cardId: first.id, marksClaimed: 2, marksAvailable: 8 }));
    expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ cardId: second.id, marksClaimed: 2, marksAvailable: 6 }));
  });
});

describe('Irish printed awards in the single and combined cards', () => {
  const cases = Object.entries(printedAwards).flatMap(([cardId, reviews]) => {
    const { rubric } = byId(cardId);
    if (rubric.system !== 'irish') throw new Error(cardId);
    return Object.entries(reviews).map(([id, action]) => {
      const criterion = rubric.criteria.find(candidate => candidate.id === id)!;
      const allocation = criterion.allocation!;
      const part = allocation.parts[0];
      const key = (i: number) => irishRowScoreId(id, part.id, part.rows[i].id);
      const scores = (...indices: number[]) =>
        Object.fromEntries(indices.map(i => [key(i), part.rows[i].steps ? part.rows[i].marks : 1]));
      const value = (...indices: number[]) => irishPartMarks(id, part, scores(...indices));
      return { id, action, criterion, allocation, part, key, scores, value };
    });
  });
  const forAction = (action: string) => cases.filter(c => c.action === action);

  it('keeps printed zero examples visible and out of the claims, even in saved scores', () => {
    expect(Object.keys(printedAwards)).toHaveLength(178);
    expect(cases).toHaveLength(209);
    let rejected = 0;
    for (const { id, part, scores, value } of forAction('reference')) {
      for (const [i, row] of part.rows.entries()) {
        if (row.marks) continue;
        rejected++;
        expect(row.award).toBe('none');
        expect(irishRowClaimed(id, part, row.id, scores(i))).toBe(false);
        expect(value(i)).toBe(0);
      }
    }
    expect(rejected).toBe(131);
    const { id, allocation, part, scores } = forAction('reference')[0];
    const { container } = render(<IrishAllocationPanel criterionId={id} allocation={allocation} scores={scores()} onScore={vi.fn()} />);
    const examples = container.querySelectorAll('.mb-irish-no-credit');
    expect(examples).toHaveLength(part.rows.filter(r => !r.marks).length);
    expect(examples[0].textContent).toContain('0m');
    expect(examples[0].querySelector('button')).toBeNull();
  });

  it('gives a complete answer its printed price without a second tick', () => {
    expect(forAction('bundle')).toHaveLength(60);
    for (const { part, value } of forAction('bundle')) {
      const full = part.rows.findIndex(row => row.marks === part.tariff);
      expect(full).toBeGreaterThanOrEqual(0);
      expect(value(full)).toBe(part.tariff);
      expect(value(...part.rows.map((_, i) => i))).toBe(part.tariff);
    }
    const { id, allocation, part, scores } = forAction('bundle').find(c => c.part.ladder)!;
    const full = part.rows.findIndex(r => r.award === 'whole');
    const single = part.rows.findIndex(r => !r.award);
    const panel = (i: number) => <IrishAllocationPanel criterionId={id} allocation={allocation} scores={scores(i)} onScore={vi.fn()} />;
    const { container, rerender } = render(panel(full));
    const claims = () => container.querySelectorAll<HTMLButtonElement>('button.mb-claim-row');
    expect(claims()[single].disabled).toBe(true);
    expect(claims()[full].disabled).toBe(false);
    rerender(panel(single));
    expect(claims()[full].disabled).toBe(true);
  });

  it('lets each graded component take its own printed steps', () => {
    const scales = cases.filter(c => c.action.startsWith('scale-'));
    expect(scales).toHaveLength(30);
    for (const { id, action, part, key } of scales) {
      const i = part.rows.findIndex(r => r.id === action.slice(6));
      const row = part.rows[i];
      expect(row.steps).toEqual(Array.from({ length: row.marks + 1 }, (_, m) => m));
      for (const m of row.steps!) expect(irishPartMarks(id, part, { [key(i)]: m })).toBe(m);
    }
  });

  it('keeps short answers distinct from a second fact and honours the first correct item', () => {
    const prices: Record<string, number[]> = {
      definition: [2, 1], debs: [2, 2, 2, 3], incomplete: [2, 2, 2, 1],
      upbringing: [2, 2, 2, 2, 1, 1, 2, 2], fashion: [3, 3, 3],
      powers: [5, 3, 3, 3, 3], festivals: [5, 3], counties: [5, 3],
      kennedy: [5, 3, 3], meeting: [5, 3, 3, 2], term: [3, 2],
    };
    for (const [action, expected] of Object.entries(prices)) {
      expect(forAction(action)).toHaveLength(action === 'term' ? 1 : 2);
      for (const { part, value, criterion } of forAction(action)) {
        expect(part.rows.map((_, i) => value(i))).toEqual(expected);
        expect(criterion.permittedMarks).toEqual(expect.arrayContaining(expected));
        expect(value(...part.rows.map((_, i) => i))).toBe(part.tariff);
      }
    }
    for (const { value } of forAction('upbringing')) {
      expect(value(4, 5)).toBe(1);
      expect(value(2, 4)).toBe(2);
      expect(value(0, 4)).toBe(3);
    }
    for (const { value } of forAction('meeting')) {
      expect(value(2, 3)).toBe(3);
      expect(value(1, 3)).toBe(5);
    }
    for (const { criterion } of forAction('twoSingles')) expect(criterion.permittedMarks).toContain(1);
    for (const { criterion } of forAction('history')) expect(criterion.permittedMarks).toEqual(expect.arrayContaining([12, 13]));
  });
});
