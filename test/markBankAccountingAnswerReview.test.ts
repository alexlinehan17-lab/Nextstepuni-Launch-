import { describe, expect, it } from 'vitest';
import review from '../scripts/markbank/authored/accounting-answer-review-20261028.json';
import residue from '../scripts/markbank/authored/accounting-rows-residue.json';
import authored from '../components/MarkBank/cards/accounting/authored.json';
import lifted from '../components/MarkBank/cards/accounting/rows.json';

const rows = lifted.cards as Record<string, { how: string; rows: Array<{ id: string; text: string; marks: number; page: number; block?: boolean }> }>;

describe('Accounting source review, 28 October 2026', () => {
  it('accounts for all 98 original exceptions with source evidence and an honest disposition', () => {
    expect(review.tasks).toHaveLength(98);
    expect(new Set(review.tasks.map(task => task.id)).size).toBe(98);
    const retained = review.tasks.filter(task => task.status === 'retained-source');
    // June's residue; a deferred sitting's residue (accounting/build.py) is its own, each with its reason.
    const deferredResidue = residue.tasks.filter(task => task.id.includes('-deferred-'));
    // Two 2016 Higher budgets read as another part's figures and were withdrawn on 25 December 2026 (acc_row_spans.json).
    // The 2014 Higher break-even graph gave only its axis labels as a row, withdrawn on 26 December 2026 with the 2023 deferred one.
    const withdrawn = ['acc-2016-hl-q9(b)', 'acc-2016-hl-q9(c)', 'acc-2014-hl-q8(a)(ii)'];
    expect([...retained.map(task => task.id), ...withdrawn].sort())
      .toEqual(residue.tasks.filter(task => !deferredResidue.includes(task)).map(task => task.id).sort());
    expect(deferredResidue.map(task => task.id).sort()).toEqual([
      'acc-2022-hl-deferred-q7(a)', 'acc-2022-hl-deferred-q7(e)', 'acc-2022-hl-deferred-q8(a)(i)-break-even',
      'acc-2022-hl-deferred-q8(a)(i)-margin-of-safety', 'acc-2022-hl-deferred-q8(a)(ii)', 'acc-2022-hl-deferred-q8(a)(iii)',
      'acc-2022-hl-deferred-q8(a)(iv)', 'acc-2022-hl-deferred-q8(b)(i)', 'acc-2022-hl-deferred-q8(b)(ii)',
      'acc-2022-hl-deferred-q8(b)(iii)',
      // 2023 Higher deferred: Q6(a)'s itemised credits total 89 of its boxed 90, and Q9(b)-(c) share a question whose
      // printed marks the parser reads as 72 of 80; each keeps the crop and the stepper.
      'acc-2023-hl-deferred-q6(a)', 'acc-2023-hl-deferred-q8(a)(ii)', 'acc-2023-hl-deferred-q9(b)', 'acc-2023-hl-deferred-q9(c)']);
    expect(deferredResidue.every(task => task.reason.length > 0)).toBe(true);
    expect(retained).toHaveLength(49);
    for (const task of review.tasks) {
      const card = authored.cards.find(card => card.id === task.id)!;
      expect(card, task.id).toBeDefined();
      expect(task.source.path).toBe(`paper-trail-corpus/markingschemes/${card.year}/${card.paperFileid}`);
      expect(task.source.sha256).toMatch(/^[0-9a-f]{64}$/);
      expect(task.source.pages.length).toBeGreaterThan(0);
      for (const page of task.source.pages) expect(card.schemeRegions.some(region => region.p === page), task.id).toBe(true);
      if (task.status === 'resolved') {
        expect(rows[task.id]?.how, task.id).toBe('visual-review-20261028');
        expect(rows[task.id].rows, task.id).toEqual(task.rows);
      } else {
        expect(rows[task.id], task.id).toBeUndefined();
        expect(task.nextAction, task.id).toBeTruthy();
      }
    }
  });

  it('keeps whole-response allocations whole, but exposes the separately priced calculations', () => {
    const machineHours = rows['acc-2011-ol-q8(a)(ii)'].rows;
    expect(machineHours).toHaveLength(1);
    expect(machineHours[0]).toMatchObject({ marks: 15, block: true, page: 14 });
    expect(machineHours[0].text).toContain('€12 per machine hour');
    const changedProfit = rows['acc-2020-hl-q8(a)(iv)'].rows;
    expect(changedProfit.map(row => row.marks)).toEqual([6, 4, 2, 2]);
    expect(changedProfit[0].text).toContain('31,200 × €38');
    expect(changedProfit[1].text).toContain('€28.66');
    const absorption = rows['acc-2026-hl-q8(e)(i)-calculation'].rows;
    expect(absorption).toHaveLength(9);
    expect(absorption.reduce((sum, row) => sum + row.marks, 0)).toBe(11);
    expect(absorption.every(row => /Production dept\.|Total Overhead/.test(row.text))).toBe(true);
    // Explanations retain all source alternatives; they are not truncated to the parser's 400 characters.
    expect(rows['acc-2021-hl-q6(b)'].rows[0].text).toContain('The report will state the elements');
    expect(rows['acc-2023-hl-q8(b)(ii)'].rows[0].text).toContain('Profit is higher under absorption costing');
  });

  it('shows each part its own printed answer, whole', () => {
    const text = (id: string) => rows[id].rows.map(row => row.text).join(' | ');
    // These parts carried another part's figures: the scheme prints the marks on the account's title as well.
    expect(text('acc-2023-ol-q4(b)')).toContain('Purchases 160,000');
    expect(text('acc-2025-ol-q8(c)')).toContain('(80 x 17.50)');
    expect(text('acc-2026-ol-q9(b)')).toContain('Fixed assets 490,000');
    expect(text('acc-2026-ol-q9(c)')).toMatch(/surplus\/deficit at the end of each month/);
    // These carried only the last printed line, or a heading in place of the note.
    expect(text('acc-2010-ol-q5(b)(i)')).toMatch(/The amount owed to the shareholders by the Company/);
    expect(text('acc-2018-hl-q6(a)-notes')).toMatch(/The operating profit is arrived at after charging/);
    expect(text('acc-2025-hl-q9(e)')).toMatch(/Uncontrollable costs are costs over which/);
    // No row ends on the next section's heading.
    const headed = Object.entries(rows).filter(([, card]) => card.rows.some(row => row.text.length > 60 && /(?:Performance|Prospects|State of Affairs)$/.test(row.text)));
    expect(headed.map(([id]) => id)).toEqual([]);
  });

  it('shows a one-answer part its whole working, never a scrap of the formula', () => {
    const text = (id: string) => rows[id].rows.map(row => row.text).join(' | ');
    // These carried the next part's figures.
    expect(text('acc-2026-hl-q5(a)(i)')).toMatch(/€392,000 = Cash purchases$/);
    expect(text('acc-2015-ol-q8(a)-production-fixed')).toContain('€6 per hour');
    expect(text('acc-2011-hl-q8(a)-margin-of-safety')).toContain('45,129 units');
    // This stopped before its last printed line, the answer.
    expect(text('acc-2025-hl-q8(a)')).toMatch(/24,565 units$/);
    // "x 100" or "= 3.17" alone is the end of a formula, not an answer.
    const scraps = Object.entries(rows).filter(([, card]) => card.rows.length === 1 && (card.rows[0].text.length < 20 || /^[=×x:–+-]\s/.test(card.rows[0].text)));
    expect(scraps.map(([id]) => id)).toEqual([]);
  });

  it('shows every mark in an account or grid its own printed figure', () => {
    const row = (id: string, n: number) => rows[id].rows[n - 1].text;
    // These rows named the account and left the figure out, or carried the next line's figure.
    expect(row('acc-2022-ol-q4', 12)).toBe('Bank -2,400');
    expect(row('acc-2020-hl-q4(a)', 8)).toBe('Bank 41,600');
    expect(row('acc-2024-hl-q4(b)', 1)).toBe('01/09/2022 Disposal 54,900');
    expect(row('acc-2021-hl-q9(b)(i)-option-2', 10)).toBe('Profit 326,681.25');
    expect(row('acc-2023-hl-deferred-q9(a)', 7)).toBe('Credit Sales Receipts (1 month) 36,000');
    // The Liabilities half was missing: a total was counted beside the two figures it is made of.
    expect(row('acc-2022-hl-q7(a)', 16)).toBe('Accumulated Fund 01/01/2021 596,750');
    // The two costings had each other's answers.
    const said = (id: string) => rows[id].rows.map(r => r.text);
    expect(said('acc-2014-hl-q8(b)(i)-marginal')).toContain('Contribution 22,500');
    expect(said('acc-2014-hl-q8(b)(i)-absorption')).toContain('Fixed Overhead 4,000');
    // Investment income due was given the VAT line's place.
    expect(row('acc-2023-hl-q1B(b)', 12)).toBe('Investment Income due W18 1,860');
    expect(row('acc-2023-hl-q1B(b)', 13)).toBe('VAT W19 5,980');
    // These rows showed the figure and lost the item's name.
    expect(row('acc-2013-hl-q3', 1)).toBe('Jan Creditors 30,000');
    expect(said('acc-2014-ol-q9(a)')).toContain('Closing Cash May 87,500');
    // A figure is never named by its neighbour: "Aug Sept 123,000", "€144,600 €123,120".
    const month = '(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|total)[a-z]*';
    const figure = '[€(]*\\d[\\d,.]*\\)?';
    const byNeighbour = new RegExp(`^(?:${month} ${month} [(€]*\\d|${figure}(?: (?:grams|hrs|kg))? ${figure}$)`, 'i');
    const misnamed = Object.entries(rows).flatMap(([id, card]) => card.rows.filter(r => card.rows.length > 1 && byNeighbour.test(r.text)).map(r => `${id}: ${r.text}`));
    expect(misnamed).toEqual([]);
    // A figure printed a hair above its name takes that name, not the column heading over it ("Net 900,000", "Cost Dep. 430,000").
    const byHeading = /^(?:Net|NBV|Dep\.?|(?:Cost|Dep|Acc\.?) (?:Dep\.?|Acc\.?|NBV)|Purchases Sales|Sales units|Authorised Issued|Production Service) [(€]*\d/;
    expect(Object.entries(rows).flatMap(([id, card]) => card.rows.filter(r => byHeading.test(r.text)).map(r => `${id}: ${r.text}`))).toEqual([]);
    // "Creditors: amounts falling due within 1 year" keeps its last word.
    expect(Object.values(rows).flatMap(card => card.rows).filter(r => /within 1$/.test(r.text))).toEqual([]);
    // No row is a bare name whose figure sits on the same card's other rows, but where the scheme marks the name itself.
    const nameItselfMarked = ['acc-2011-ol-q6(c)', 'acc-2014-hl-q6(d)', 'acc-2014-hl-q7(d)', 'acc-2016-hl-q7(a)-balance-sheet',
      'acc-2021-hl-q7(a)(ii)-cash-flow', 'acc-2022-hl-q2(a)-cash-flow', 'acc-2024-hl-q6(a)(ii)-cash-flow'];
    const bare = Object.entries(rows).filter(([, card]) => card.rows.some(({ text }) => !/\d/.test(text)
      && card.rows.some(other => other.text.startsWith(`${text} `) && /\d/.test(other.text.slice(text.length)))));
    expect(bare.map(([id]) => id).filter(id => !nameItselfMarked.includes(id))).toEqual([]);
  });
});
