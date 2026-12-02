/** @license SPDX-License-Identifier: Apache-2.0 */
import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { accountingCardsForLevel } from '../components/MarkBank/cards/accounting/factory';
import authored from '../components/MarkBank/cards/accounting/authored.json';
import sourceOnlyIds from '../components/MarkBank/cards/accounting/source-only.json';
import discovery from '../scripts/markbank/audit-20261130/accounting-restored.json';
import evidence from '../scripts/markbank/audit-20261130/accounting-source-only.json';
import additional from '../scripts/markbank/audit-20261130/accounting-additional-mismatches.json';
import confirmed from '../scripts/markbank/audit-20261130/accounting-confirmed.json';
import retainedSource from '../scripts/markbank/audit-20261130/accounting-retained-source.json';
import additionalSourceReviews from '../scripts/markbank/audit-20261130/accounting-additional-source-reviews.json';
import AccountingAssessment, { accountingMarks, accountingRowScoreId, accountingScoreId } from '../components/MarkBank/AccountingAssessment';
import SessionScreen, { rubricMarks } from '../components/MarkBank/SessionScreen';
import type { AccountingRubric, SecRubricCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

type Card = SecRubricCard & { rubric: AccountingRubric };
const cards = [...accountingCardsForLevel('higher'), ...accountingCardsForLevel('ordinary')] as Card[];
const byId = (id: string) => cards.find(card => card.id === id)!;
const completed = ['acc-2010-hl-q6(e)', 'acc-2011-hl-q2(c)', 'acc-2019-hl-q2(c)'];
const reconstructed = confirmed.filter(item => item.kind === 'wrong-task-row-reconstruction' || item.kind === 'complete-priced-blocks');

describe('Accounting original-source fallback', () => {
  it('covers the complete remaining discovery scope without changing card identities or task totals', () => {
    const truncated = [...new Set(discovery.rows.map(row => row.cardId))].filter(id => !completed.includes(id));
    expect(truncated).toHaveLength(122);
    expect(additional.cards).toHaveLength(8);
    const originalScope = [...truncated, ...additional.cards.map(card => card.cardId)].sort();
    expect(originalScope).toHaveLength(130);
    const repaired = reconstructed.map(item => item.cardId);
    expect(repaired).toHaveLength(23);
    const remainingOriginal = originalScope.filter(id => !repaired.includes(id));
    expect(remainingOriginal).toHaveLength(107);
    const reviewedAdditional = additionalSourceReviews.cards.map(card => card.cardId);
    expect(reviewedAdditional).toHaveLength(17);
    expect(reviewedAdditional.some(id => originalScope.includes(id))).toBe(false);
    const expected = [...remainingOriginal, ...reviewedAdditional].sort();
    expect(expected).toHaveLength(124);
    expect(sourceOnlyIds).toEqual(expected);
    expect(cards.filter(card => card.rubric.sourceOnlyAssessment).map(card => card.id).sort()).toEqual(expected);
    expect(evidence.cards.map(card => card.cardId)).toEqual(originalScope);
    expect(evidence.reconstructed.cardIds.sort()).toEqual(repaired.sort());
    expect(evidence.reconstructed.activeFallbackCards).toBe(expected.length);
    expect(evidence.expandedReviewedScope.cardIds).toEqual(reviewedAdditional.sort());
    expect(cards).toHaveLength(authored.cards.length);
    for (const task of authored.cards) {
      const card = byId(task.id);
      expect(card.totalMarks, task.id).toBe(task.totalMarks);
      expect(card.rubric.solution.pages, task.id).toEqual([...new Set(task.schemeRegions.map(region => region.p))]);
    }
    for (const id of [...completed, ...repaired]) expect(byId(id).rubric.sourceOnlyAssessment).toBeUndefined();
  });

  it('does not let any active Accounting row claim marks from outside its bound solution pages', () => {
    for (const card of cards.filter(card => !card.rubric.sourceOnlyAssessment)) {
      for (const row of card.rubric.rows ?? []) {
        expect(card.rubric.solution.pages, `${card.id}: ${row.id}`).toContain(row.page);
      }
    }
  });

  it.each(retainedSource.cards)('keeps unsplit published allocations on original-source task assessment: $cardId', review => {
    const card = byId(review.cardId);
    expect(card.totalMarks).toBe(review.totalMarks);
    expect(card.rubric.sourceOnlyAssessment).toBe(true);
    expect(card.rubric.solution.pages).toEqual(expect.arrayContaining(review.reviewedPages));
    render(<AccountingAssessment card={card} score={0} onScore={vi.fn()} onClaim={vi.fn()} />);
    expect(screen.getByRole('region', { name: 'Worked solution and mark allocation — original print' })).toBeInTheDocument();
    expect(screen.queryByRole('list', { name: 'Scheme rows' })).not.toBeInTheDocument();
    expect(screen.getByRole('spinbutton', { name: `Your marks out of ${review.totalMarks}` })).toHaveAttribute('max', String(review.totalMarks));
  });

  it.each(reconstructed)('preserves valid saved claims and retires wrong-task claims: $cardId', review => {
    const card = byId(review.cardId);
    expect(card.rubric.rows).toEqual(review.after.rows);
    const allClaims = Object.fromEntries(review.after.rows.map(row => [accountingRowScoreId(row.id), 1]));
    expect(rubricMarks(card, allClaims)).toBe(card.totalMarks);
    for (const id of review.retiredRowIds!) {
      expect(rubricMarks(card, { [accountingRowScoreId(id)]: 1 })).toBe(0);
    }
    for (const id of review.preservedRowIds!) {
      const before = review.before.rows.find(row => row.id === id)!;
      expect(rubricMarks(card, { [accountingRowScoreId(id)]: 1 })).toBe(before.marks);
      expect(card.rubric.rows!.find(row => row.id === id)?.figure).toBe('figure' in before ? before.figure : undefined);
    }
    expect(rubricMarks(card, { [accountingScoreId]: 1.5 })).toBe(1.5);
  });

  it('keeps the printed joint allocations and four half marks in the drawings account', () => {
    const card = byId('acc-2020-hl-q4(d)');
    expect(card.rubric.rows!.map(row => [row.text, row.marks])).toEqual([
      ['Milk 650; Lamb 470', 1],
      ['Loan interest 175', 0.5],
      ['Light and heat 468', 0.5],
      ['Health insurance 1,260', 0.5],
      ['Repairs 460', 0.5],
      ['Depreciation – machinery 3,400; Depreciation - buildings 520', 1],
    ]);
    render(<SessionScreen cards={[card]} subjectLabel="Accounting" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal/ }));
    const loan = screen.getByRole('button', { name: /Loan interest 175/ });
    fireEvent.click(loan);
    expect(screen.getByText(/0.5 of 4 marks claimed/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Milk 650; Lamb 470/ }));
    expect(screen.getByText(/1.5 of 4 marks claimed/)).toBeInTheDocument();
    fireEvent.click(loan);
    expect(screen.getByText(/1 of 4 marks claimed/)).toBeInTheDocument();
  });

  it('retains all seven complete 2026 debenture blocks and both sides of the liquidity and sector advice', () => {
    const card = byId('acc-2026-hl-q5(b)');
    const rows = card.rubric.rows!;
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(rows.map(row => row.marks)).toEqual([7, 5, 6, 8, 6, 5, 3]);
    expect(rows[0].text.endsWith('All very positive trends.')).toBe(true);
    expect(rows[1].id).toBe('dividend-policy');
    expect(rows[2].text).toContain('May be a disimproving trend');
    expect(rows[2].text.endsWith('There should be no issue meeting interest repayments.')).toBe(true);
    expect(rows[3].text).toContain('interest cover in 2025 is 7.6 times');
    expect(rows[4].text.endsWith('Investments are generating €6,000 in interest every year.')).toBe(true);
    expect(rows[5].text).toContain('Long term prospects are mixed as:');
    expect(rows[5].text.endsWith('national and international competition.')).toBe(true);
    expect(rubricMarks(card, { [accountingRowScoreId('r2')]: 1 })).toBe(0);
    expect(rubricMarks(card, { [accountingRowScoreId('dividend-policy')]: 1 })).toBe(5);
  });

  it('rebuilds the 2026 job price from its own nine claims and retires neighbouring-task marks', () => {
    const card = byId('acc-2026-hl-q8(d)');
    const rows = card.rubric.rows!;
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(rows.map(row => [row.figure, row.marks])).toEqual([
      ['18,000', 1], ['3,900', 1], ['4,000', 1], ['10,500', 1], ['380.40', 3],
      ['580.80', 3], ['37,361.20', 3], ['9,340.30', 2], ['46,701.50', 3],
    ]);
    expect(rows.every(row => row.page === 30)).toBe(true);
    expect(rows.some(row => /Actual overhead incurred|Service departments/.test(row.text))).toBe(false);
    expect(card.rubric.allocationNote).toContain('prime cost 36,400.00 have no separate printed awards');
    expect(rubricMarks(card, Object.fromEntries(['r1', 'r7', 'r8'].map(id => [accountingRowScoreId(id), 1])))).toBe(0);
    expect(rubricMarks(card, Object.fromEntries(rows.slice(0, 4).map(row => [accountingRowScoreId(row.id), 1])))).toBe(4);
    expect(rubricMarks(card, Object.fromEntries(rows.map(row => [accountingRowScoreId(row.id), 1])))).toBe(18);
  });

  it('restores eight whole-task 2026 explanations with source conflicts and comparison columns intact', () => {
    const endings = [
      ['acc-2026-hl-q3(c)', 'which would attract more members.'],
      ['acc-2026-hl-q4(c)', 'liability due within one year in the Balance Sheet.'],
      ['acc-2026-hl-q5(c)', 'There is no charge over fixed assets.'],
      ['acc-2026-hl-q6(b)', 'Ensure taxation returns are made.'],
      ['acc-2026-hl-q7(e)', 'credits the expenses account.'],
      ['acc-2026-hl-q8(b)(ii)', 'included as a cost of production.'],
      ['acc-2026-hl-q9(e)', 'Accounting Standard such as FRS’s.'],
      ['acc-2026-ol-q7(e)', 'not regular or day to day income/expenditure.'],
    ];
    for (const [id, ending] of endings) {
      const card = byId(id);
      expect(card.rubric.sourceOnlyAssessment, id).toBe(true);
      expect(card.rubric.rows![0].text.endsWith(ending), id).toBe(true);
      expect(card.rubric.rows![0].inferred, id).toBeUndefined();
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 }), id).toBe(0);
    }
    expect(byId('acc-2026-hl-q3(c)').rubric.rows![0].text).toContain('I would or would not recommend');
    expect(byId('acc-2026-hl-q7(e)').rubric.allocationNote).toContain('the purchase entered in equipment is (ii)');
    expect(byId('acc-2026-hl-q7(e)').rubric.allocationNote).toContain('rather than clearly showing two cancelling amount errors');
    expect(byId('acc-2026-hl-q9(e)').rubric.rows![0].text).toContain('Frequency — Management Accounting: Prepared regularly, whenever required by managers. Financial Accounting: Prepared on an annual basis.');
  });

  it('completes 2025 explanations and preserves the original opening-credit-balance question', () => {
    const endings = [
      ['2(c)', 'balancing the control accounts.'],
      ['3(b)', 'on a straight-line basis each year at 2% per annum.'],
      ['4(c)', 'branches of the business.'],
      ['5(c)', 'as they are already highly geared.'],
      ['9(e)', 'rates to the local authority are uncontrollable.'],
    ];
    for (const [part, ending] of endings) {
      const card = byId(`acc-2025-hl-q${part}`);
      expect(card.rubric.sourceOnlyAssessment, part).toBe(true);
      expect(card.rubric.rows![0].text.endsWith(ending), part).toBe(true);
      expect(card.rubric.rows![0].text, part).not.toContain('Workings');
      expect(card.rubric.rows![0].text, part).not.toMatch(/[\uFB00-\uFB06ƟƩ]/);
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 }), part).toBe(0);
    }
    expect(byId('acc-2025-hl-q2(c)').questionText).toContain('an opening credit balance');
    expect(byId('acc-2025-hl-q2(c)').questionText).not.toContain('an ongoing credit balance');
    expect(byId('acc-2025-hl-q4(c)').rubric.rows![0].text).toContain('a sports shop attached to a gym');
    expect(byId('acc-2025-hl-q5(c)').rubric.rows![0].text).toContain('additional dividend of €24,725');
    expect(byId('acc-2025-hl-q5(c)').rubric.rows![0].text).toContain('interest in this case would be €28,000');
  });

  it('restores 2024 loan advice while preserving eight prices and retiring a heading-only claim', () => {
    const card = byId('acc-2024-hl-q5(b)');
    const rows = card.rubric.rows!;
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(rows.map(row => row.marks)).toEqual([2, 7, 4, 5, 9, 7, 5, 1]);
    expect(rows[1].text).toContain('27.1 cent in 2023');
    expect(rows[2].id).toBe('dividend-policy');
    expect(rows[2].text.endsWith('future repayments of loans and interest.')).toBe(true);
    expect(rows[4].text).toContain('4.06 times');
    expect(rows[5].text).toContain('€480,000/€530,000/€630,000');
    expect(rows[6].text.endsWith('energy bills due to volatile economic conditions.')).toBe(true);
    expect(card.rubric.allocationNote).toContain('refers once to Goodwin plc');
    expect(rubricMarks(card, { [accountingRowScoreId('r3')]: 1 })).toBe(0);
    expect(rubricMarks(card, { [accountingRowScoreId('dividend-policy')]: 1 })).toBe(4);
  });

  it('keeps the five priced 2024 cash-flow headings distinct from nine numerical awards', () => {
    const card = byId('acc-2024-ol-q6(b)');
    const rows = card.rubric.rows!;
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(rows).toHaveLength(14);
    expect(rows.filter(row => row.id.endsWith('-heading')).map(row => row.marks)).toEqual([2, 2, 2, 2, 2]);
    expect(rows.filter(row => row.figure).map(row => [row.figure, row.marks])).toEqual([
      ['166,000', 6], ['(9,000)', 6], ['(46,000)', 8], ['(150,000)', 8], ['(32,000)', 6],
      ['100,000', 6], ['10,000', 6], ['80,000', 6], ['9,000', 3],
    ]);
    expect(rows.find(row => row.id === 'debentures-financing')?.text).toContain('Debentures (30,000); net financing 80,000');
    expect(card.rubric.allocationNote).toContain('the paper names Davy Ltd');
    expect(card.rubric.allocationNote).toContain('(71,000), without a separate allocation');
    expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
    expect(rubricMarks(card, { [accountingRowScoreId('operating-heading')]: 1, [accountingRowScoreId('operating-inflow')]: 1 })).toBe(8);
    expect(rubricMarks(card, Object.fromEntries(rows.map(row => [accountingRowScoreId(row.id), 1])))).toBe(65);
  });

  it('completes the six 2024 explanations and excludes neighbouring account allocations', () => {
    const endings = [
      ['2(b)', 'The Stock Exchange-Listing Rules'],
      ['3(d)', 'has just repaid a loan of €30,000.'],
      ['4(d)', 'over the 5 year period.'],
      ['5(c)', 'a better return on their investment.'],
      ['6(b)', '€8,000 was spent on government securities.'],
      ['9(e)', 'per month.'],
    ];
    for (const [part, ending] of endings) {
      const card = byId(`acc-2024-hl-q${part}`);
      expect(card.rubric.sourceOnlyAssessment, part).toBe(true);
      expect(card.rubric.rows![0].text.endsWith(ending), part).toBe(true);
      expect(card.rubric.rows![0].inferred, part).toBeUndefined();
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 }), part).toBe(0);
    }
    expect(byId('acc-2024-hl-q3(d)').rubric.rows![0].text).toContain('€16,747/€18,608');
    expect(byId('acc-2024-hl-q5(c)').rubric.rows![0].text).toContain('if they are prepared to take a risk');
    expect(byId('acc-2024-hl-q6(b)').rubric.rows![0].text).toContain('Cash but not Profit:');
  });

  it('restores all nine 2023 explanation boundaries without inventing separate awards', () => {
    const cases = [
      ['acc-2023-hl-q2(b)', 'to determine profit.'],
      ['acc-2023-hl-q3(c)', 'customer’s premises etc.'],
      ['acc-2023-hl-q5(c)', 'enhancing the productive capacity of the business.'],
      ['acc-2023-hl-q6(b)', 'financial state of affairs the business.'],
      ['acc-2023-hl-q7(e)', 'healthy return.'],
      ['acc-2023-hl-q9(c)', 'business of €45,135.'],
      ['acc-2023-hl-deferred-q5(c)', 'see if a takeover is possible.'],
      ['acc-2023-hl-deferred-q6(b)', 'Details of directors’ share holdings and dealings during the year.'],
      ['acc-2023-hl-deferred-q8(b)(iii)', 'Therefore, the higher the better.'],
    ];
    for (const [id, ending] of cases) {
      const card = byId(id);
      expect(card.rubric.sourceOnlyAssessment, id).toBe(true);
      expect(card.rubric.rows, id).toHaveLength(1);
      expect(card.rubric.rows![0].text.endsWith(ending), id).toBe(true);
      expect(card.rubric.rows![0].text, id).not.toContain('Workings');
      expect(card.rubric.rows![0].inferred, id).toBeUndefined();
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 }), id).toBe(0);
    }
    expect(byId('acc-2023-hl-q5(c)').rubric.rows![0].text).toContain('However, if the ratio is much higher than 1:1');
    expect(byId('acc-2023-hl-q7(e)').rubric.rows![0].text).toContain('net non-recurring expenditure on equipment of €22,100');
    expect(byId('acc-2023-hl-q9(c)').rubric.rows![0].text).toContain('Arrange a maximum bank overdraft of €69,525');
    expect(byId('acc-2023-hl-deferred-q5(c)').rubric.allocationNote).toContain('different wording');
    expect(byId('acc-2023-hl-deferred-q6(b)').questionText).toContain('State three items');
    expect(byId('acc-2023-hl-deferred-q8(b)(iii)').questionText).toContain('Outline two implications');
  });

  it('completes the deferred 2022 notes and replaces four numbered-heading claims with their priced notes', () => {
    const card = byId('acc-2022-hl-deferred-q4(a)-notes');
    const rows = card.rubric.rows!;
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(rows.map(row => [row.id, row.marks])).toEqual([
      ['r1', 4], ['operating-profit-note', 3], ['interest-payable-note', 2],
      ['tangible-fixed-assets-note', 5], ['dividends-note', 2],
    ]);
    expect(rows[0].text.endsWith('at the lower of cost and net realisable value.')).toBe(true);
    expect(rows[1].text).toContain('Directors fees 60,000 Auditors fees 6,500');
    expect(rows[2].text).toContain('(Repayable by 2026) €10,400');
    expect(rows[3].text).toContain('Disposal: (100,000); —; (100,000).');
    expect(rows[3].text.endsWith('787,000; 74,000; 861,000.')).toBe(true);
    expect(rows[4].text).toContain('Preference dividends 6c per share €6,000');
    expect(card.rubric.allocationNote).toContain('revaluation of buildings that the paper does not describe');
    expect(rubricMarks(card, Object.fromEntries(['r2', 'r3', 'r4', 'r5'].map(id => [accountingRowScoreId(id), 1])))).toBe(0);
    expect(rubricMarks(card, Object.fromEntries(rows.map(row => [accountingRowScoreId(row.id), 1])))).toBe(16);
  });

  it('retains deferred 2022 shareholder prices and visibly separates unpriced guidance and source-date conflicts', () => {
    const card = byId('acc-2022-hl-deferred-q5(b)');
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(card.rubric.rows!.map(row => row.marks)).toEqual([2, 7, 7, 7, 7, 5, 5]);
    expect(card.rubric.rows![0].text).toContain('The Shareholders would not satisfied');
    expect(card.rubric.rows![4].text.endsWith('Ash should follow up on this.')).toBe(true);
    expect(card.rubric.rows![6].text.endsWith('reduced confidence in the company.')).toBe(true);
    expect(card.rubric.rows![6].text).not.toContain('Investment Policy');
    expect(card.rubric.allocationNote).toContain('debentures due in 2023');
    expect(card.rubric.allocationNote).toContain('the paper gives that price at 31/12/2021');
    expect(card.rubric.allocationNote).toContain('without a separate printed allocation');
    expect(card.rubric.allocationNote).toContain('Shareholders will not be pleased with this.');
    expect(rubricMarks(card, Object.fromEntries(card.rubric.rows!.map(row => [accountingRowScoreId(row.id), 1])))).toBe(40);
  });

  it('restores complete deferred 2022 explanations while excluding adjacent workings', () => {
    const cases = [
      ['4(b)', '11. Any events affecting the company since the balance sheet date.'],
      ['5(c)', 'Staff turnover.'],
      ['6(d)', 'Income and Expenditure Account.'],
      ['9(c)', 'see if they can be reduced further.'],
    ];
    for (const [part, ending] of cases) {
      const card = byId(`acc-2022-hl-deferred-q${part}`);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows![0].text.endsWith(ending), part).toBe(true);
      expect(card.rubric.rows![0].text).not.toContain('Workings');
    }
    const advice = byId('acc-2022-hl-deferred-q9(c)').rubric.rows![0].text;
    expect(advice).toContain('maximum of €63,690');
    expect(advice).toContain('debtors to pay within 1 month');
    expect(advice).not.toContain('Budgeted profit and loss account');
  });

  it('retains the complete 2022 loan analysis and retires incomplete or misbound figure claims', () => {
    const card = byId('acc-2022-hl-q5(b)');
    const rows = card.rubric.rows!;
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(rows.map(row => [row.id, row.marks])).toEqual([
      ['r1', 7], ['dividend-assessment', 5], ['liquidity-assessment', 7], ['r4', 6],
      ['security-assessment', 6], ['r6', 5], ['r7', 2], ['r8', 2],
    ]);
    expect(rows[0].text).toContain('profitable/not very profitable');
    expect(rows[2].text.endsWith('The Current Ratio is also an extremely safe 3.43 to 1.')).toBe(true);
    expect(rows[3].text).toContain('71.16%/246.78%');
    expect(rows[4].text).toContain('€737,000/€787,000/487,000/1,037,000');
    expect(rows[5].text.endsWith('the reduction in the real income of consumers.')).toBe(true);
    expect(rows[7].text).toContain('The bank manager should not grant the loan');
    expect(rows[7].text.endsWith('it would be insolvent if the loan is granted.')).toBe(true);
    expect(rows[7].text).not.toContain('gross profit');
    expect(rubricMarks(card, { [accountingRowScoreId('r2')]: 1, [accountingRowScoreId('r3')]: 1, [accountingRowScoreId('r5')]: 1 })).toBe(0);
    expect(rubricMarks(card, { [accountingRowScoreId('liquidity-assessment')]: 1, [accountingRowScoreId('security-assessment')]: 1 })).toBe(13);
    expect(rubricMarks(card, Object.fromEntries(rows.map(row => [accountingRowScoreId(row.id), 1])))).toBe(40);
  });

  it('restores 2022 whole-task examples through their final source lines without adjacent accounts or annotation keys', () => {
    const cases = [
      ['hl-q2(b)', 'investment income €3,700', 'profit on sale of fixed asset €1,000.'],
      ['hl-q3(c)', '3. Entering one figure', 'Mathematical Errors/errors of calculation, addition, subtraction in totalling or closing off.'],
      ['hl-q4(b)', 'percentage figure is often an approximation', 'preparing accounts.'],
      ['hl-q5(c)', '28.21% a disimprovement of 7.79%', 'Avail of cash discount rather than relying on credit.'],
      ['hl-q7(d)', 'reduce to €294,291', 'reduction in the subscription fee of 10%.'],
      ['hl-q8(e)', '8- Transport costs have increased', '9- Depreciation expenses have increased due to higher expenditure on fixed assets.'],
      ['hl-q9(e)', '(ii) Explain what is meant by a favourable variance', 'patents coming close to their retirement date.'],
      ['ol-q7(e)', 'expenses due/prepaid', 'not regular or day to day income/expenditure.'],
    ];
    for (const [part, middle, ending] of cases) {
      const card = byId(`acc-2022-${part}`);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows).toHaveLength(1);
      const row = card.rubric.rows![0];
      expect(row.inferred).toBeUndefined();
      expect(row.text, part).toContain(middle);
      expect(row.text.endsWith(ending), part).toBe(true);
      expect(row.text).not.toMatch(/Annotation|Correct element/);
      expect(row.text).not.toContain(String.fromCharCode(3));
    }
    expect(byId('acc-2022-hl-q7(d)').rubric.rows![0].text).toContain('Examples Running a bar, a restaurant, a lotto, a dance.');
    expect(byId('acc-2022-hl-q9(e)').rubric.rows![0].text).toContain('7 To compare budgeted figures with actual figures and to identify variances.');
  });

  it('restores both parts of the 2021 whole-task answers, including the continuation page', () => {
    const cases = [
      ['3(d)', 'Less Selling Expenses Vehicles Depreciation 37,800', 'Add Profit on Disposal 400', 8],
      ['5(c)', '(ii) Explain two ways to reduce gearing', 'increasing shareholders equity.', 10],
      ['7(b)', '9. Payments to redeem Debentures, €50,000', '7. To comply with Company Law.', 12],
      ['9(c)', '2. To compare actual costs and budgeted costs at the same level of activity', '4. To help in controlling costs or planning production levels.', 10],
    ] as const;
    for (const [part, restored, ending, marks] of cases) {
      const card = byId(`acc-2021-hl-q${part}`);
      expect(card.totalMarks).toBe(marks);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows).toHaveLength(1);
      expect(card.rubric.rows![0].text).toContain(restored);
      expect(card.rubric.rows![0].text.endsWith(ending), part).toBe(true);
      expect(card.rubric.rows![0].inferred).toBeUndefined();
    }
    const cash = byId('acc-2021-hl-q7(b)').rubric.rows![0].text;
    expect(cash).toContain('(ii) Outline the reasons why Reid PLC would prepare a cash flow statement.');
    expect(cash).toContain('6. To assist in applications for loans from financial institutions.');
    expect(cash).not.toContain('Reconciliation of Net Cash');
    expect(cash).not.toContain('7 12');
  });

  it('completes 2020 theory and budget advice without importing adjacent accounts or tariffs', () => {
    const cases = [
      ['2(b)', '3. To attract investors', 'whether or not to invest funds.', 9],
      ['3(b)', 'All incomes earned must be included', '€250 of it has yet to be received.', 8],
      ['4(e)', 'the farm’s tax liability.', '4. The amount it may be able to borrow.', 6],
      ['5(c)', 'bulk-buying discounts', 'reduce costs and increase profitability.', 10],
      ['6(e)', 'D O’ Flaherty.', 'an error has been made.', 8],
      ['7(e)', 'a net €163,000 on new fixed assets', 'eliminate any future interest payments.', 10],
      ['8(b)(ii)', 'The profit difference is €21,480 – €19,800 = €1,680', 'matches costs with revenues.', 8],
      ['9(e)', '(ii) Master Budget', 'a sales budget, a cash budget.', 6],
    ] as const;
    for (const [part, middle, end, marks] of cases) {
      const card = byId(`acc-2020-hl-q${part}`);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows).toHaveLength(1);
      expect(card.rubric.rows![0].text).toContain(middle);
      expect(card.rubric.rows![0].text.endsWith(end)).toBe(true);
      expect(card.rubric.rows![0].inferred).toBeUndefined();
      expect(card.rubric.rows![0].marks).toBe(marks);
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
    }
    expect(byId('acc-2020-hl-q4(e)').rubric.rows![0].text).not.toContain('Drawings Account');
    expect(byId('acc-2020-hl-q3(b)').rubric.allocationNote).toContain('€2,480, while the working and balance sheet correctly show €2,580');
  });

  it('preserves both 2020 opening judgments and the full seven shareholder assessments', () => {
    const card = byId('acc-2020-hl-q5(b)');
    expect(card.rubric.rows!.map(row => row.marks)).toEqual([2, 7, 7, 7, 7, 5, 5]);
    expect(card.rubric.rows![0].text).toContain('would be/not be satisfied');
    expect(card.rubric.rows![1].text).toContain('20c in 2019.');
    expect(card.rubric.rows![2].text.endsWith('6% return on preference shares.')).toBe(true);
    expect(card.rubric.rows![4].text).toContain('If using the debt to equity ratio it is a negative trend');
    expect(card.rubric.rows![4].text.endsWith('investments may fall further in value.')).toBe(true);
    expect(card.rubric.rows![5].text.endsWith('an affordable option.')).toBe(true);
    expect(card.rubric.rows![6].text.endsWith('the firm by the stock market.')).toBe(true);
    render(<AccountingAssessment card={card} score={0} onScore={vi.fn()} onClaim={vi.fn()} />);
    expect(screen.getByText(/Investment Policy note without a separate printed allocation:/)).toHaveTextContent('valued at €130,000');
    expect(screen.queryByRole('button', { name: /The firm has investments currently valued/ })).toBeNull();
    expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1, [accountingRowScoreId('r5')]: 1 })).toBe(9);
  });

  it('replaces the 2019 dividend-cover mismatch with its own complete calculation', () => {
    const card = byId('acc-2019-hl-q5(a)(iii)');
    expect(card.rubric.rows).toEqual([{
      id: 'dividend-cover-source', text: 'Dividend cover = (net profit − preference dividend) / Ordinary dividend = (90,000 − 20,000) / 35,000 = 2 times.',
      marks: 10, page: 11, block: true,
    }]);
    expect(card.rubric.sourceOnlyAssessment).toBe(true);
    expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
    expect(rubricMarks(card, { [accountingScoreId]: 7.5 })).toBe(7.5);
  });

  it('completes all 2019 theory and funding explanations at the source boundaries', () => {
    const cases = [
      ['3(b)', 'A revaluation reserve arises', 'profit cannot be distributed to the owners.', 8],
      ['5(c)', 'The acid test ratio is 0.68:1.', 'decides to buy this company or not.', 10],
      ['6(d)', 'borrowing the remainder of €259,200', 'not guaranteed as a source of income.', 10],
      ['8(e)', 'Apportionment is where overheads', 'per labour hour and per machine hour.', 12],
    ] as const;
    for (const [part, middle, end, marks] of cases) {
      const card = byId(`acc-2019-hl-q${part}`);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows![0].text).toContain(middle);
      expect(card.rubric.rows![0].text.endsWith(end)).toBe(true);
      expect(card.rubric.rows![0].inferred).toBeUndefined();
      expect(card.rubric.rows![0].marks).toBe(marks);
    }
  });

  it('keeps the unpriced 2019 investment-policy note visible outside the seven awards', () => {
    const card = byId('acc-2019-hl-q5(b)');
    expect(card.rubric.rows!.map(row => row.marks)).toEqual([2, 7, 7, 7, 7, 5, 5]);
    expect(card.rubric.rows![0].text).toContain('would be very satisfied');
    expect(card.rubric.rows![4].text.endsWith('payment of interest easier.')).toBe(true);
    expect(card.rubric.rows![5].text).toContain('renewable sources of energy.');
    expect(card.rubric.rows![6].text.endsWith('one ordinary share.')).toBe(true);
    render(<AccountingAssessment card={card} score={0} onScore={vi.fn()} onClaim={vi.fn()} />);
    expect(screen.getByText(/Investment Policy note without a separate printed allocation:/)).toHaveTextContent('increase of €40,000 (19%)');
    expect(screen.queryByRole('button', { name: /Investments which cost/ })).toBeNull();
    expect(rubricMarks(card, Object.fromEntries(card.rubric.rows!.map(row => [accountingRowScoreId(row.id), 1])))).toBe(40);
  });

  it('completes 2018 explanations and retains their unsplit published awards', () => {
    const cases = [
      ['2(d)', 'The reducing balance applies', 'percentage figure is often an approximation.', 8],
      ['3(b)', 'It reduces fraud', 'preparation of financial statements.', 8],
      ['4(c)', 'What security can she offer?', 'cover a loan of €150,000.', 6],
      ['5(c)', 'Period of credit received from creditors', 'should invest in this business.', 10],
      ['6(b)', 'thereby discouraging fraud.', 'responsible to them.', 10],
      ['7(e)', 'The relevant errors are corrected', 'the balance is then eliminated.', 6],
      ['8(a)(iii)', 'only realised profits', 'lower of cost or net realisable value.', 1],
      ['8(b)(iv)', '7. The valuation of closing stock', 'preparation of financial statements.', 6],
      ['9(c)', 'This allows corrective action to be taken.', 'costs at a different level of activity.', 5],
    ] as const;
    for (const [part, middle, end, marks] of cases) {
      const card = byId(`acc-2018-hl-q${part}`);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows).toHaveLength(1);
      expect(card.rubric.rows![0].text).toContain(middle);
      expect(card.rubric.rows![0].text.endsWith(end)).toBe(true);
      expect(card.rubric.rows![0].text).not.toContain('Workings');
      expect(card.rubric.rows![0].inferred).toBeUndefined();
      expect(card.rubric.rows![0].marks).toBe(marks);
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
    }
  });

  it('retains the complete 2018 investment assessment and candidate-own-figure rule', () => {
    const card = byId('acc-2018-hl-q5(b)');
    expect(card.rubric.rows!.map(row => row.marks)).toEqual([4, 7, 4, 7, 7, 6, 5]);
    expect(card.rubric.rows![0].text).toContain('would not be satisfied');
    expect(card.rubric.rows![1].text).toContain('18.86 cent in 2017');
    expect(card.rubric.rows![2].text).toContain('accept candidates own figure for dividend cover');
    expect(card.rubric.rows![4].text).toContain('would concern debenture holders.');
    expect(card.rubric.rows![5].text).toContain('poor investment decisions by management.');
    expect(card.rubric.rows![6].text.endsWith('this may prove difficult.')).toBe(true);
    expect(card.rubric.allocationNote).toContain('explicitly accepts candidates’ own dividend-cover figure');
    expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1, [accountingRowScoreId('r3')]: 1 })).toBe(8);
  });

  it('replaces 2018 numbered-heading placeholders with complete published notes', () => {
    const card = byId('acc-2018-hl-q6(a)-notes');
    expect(card.rubric.rows!.map(row => row.marks)).toEqual([6, 5, 4, 2, 7]);
    expect(card.rubric.rows![0].text).toContain('Stocks are valued on a first in first out basis');
    expect(card.rubric.rows![1].text).toContain('Directors’ fees €22,000');
    expect(card.rubric.rows![2].text).toContain('7.57 cent per share €45,400');
    expect(card.rubric.rows![2].text).toContain('8 cent per share €9,600');
    expect(card.rubric.rows![3].text).toContain('a cost of €120,000.');
    expect(card.rubric.rows![4].text).toContain('Columns: Land and Buildings; Delivery Vans; Total (€).');
    expect(card.rubric.rows![4].text.endsWith('850,000; 131,200; 981,200.')).toBe(true);
    expect(card.rubric.allocationNote).toContain('€22,000 while the paper and administration working specify €32,000');
    expect(rubricMarks(card, Object.fromEntries(['r2', 'r3', 'r4', 'r5'].map(id => [accountingRowScoreId(id), 1])))).toBe(0);
    expect(rubricMarks(card, { [accountingRowScoreId('operating-profit-note')]: 1 })).toBe(5);
  });

  it('restores complete 2017 explanations without creating item tariffs', () => {
    const cases = [
      ['hl-q2(b)', 'A Financial Reporting Standard', 'additional loan finance.', 8],
      ['hl-q3(b)', 'Factors that influence the price of property', 'credit from financial institutions.', 8],
      ['hl-q5(c)', 'To assess pension security.', 'the revenue, competitors, directors.', 10],
      ['hl-q6(e)', 'or €150,000 from shares and €75,000 from investments', 'higher future profits.', 10],
      ['hl-q9(e)', 'Adverse variances can be investigated', 'it does not happen again.', 6],
      ['ol-q7(e)', 'expenses due/prepaid', 'the receipts and payments account.', 8],
    ] as const;
    for (const [part, middle, end, marks] of cases) {
      const card = byId(`acc-2017-${part}`);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows).toHaveLength(1);
      expect(card.rubric.rows![0].text).toContain(middle);
      expect(card.rubric.rows![0].text.endsWith(end)).toBe(true);
      expect(card.rubric.rows![0].text).not.toContain('Workings');
      expect(card.rubric.rows![0].inferred).toBeUndefined();
      expect(card.rubric.rows![0].marks).toBe(marks);
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
    }
  });

  it('keeps eight complete 2017 loan-assessment blocks at their printed prices', () => {
    const card = byId('acc-2017-hl-q5(b)');
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(card.rubric.rows!.map(row => row.marks)).toEqual([7, 6, 6, 6, 5, 5, 3, 2]);
    const endings = ['on the loan.', 'interest of €18,000.', '8.1 times in 2016.',
      'security for the new loan is adequate.', 'more easily repaid.', 'good health.',
      'repay and service the loan.', 'should grant the loan.'];
    card.rubric.rows!.forEach((row, i) => expect(row.text.endsWith(endings[i])).toBe(true));
    expect(card.rubric.rows!.map(row => row.text).join(' ')).not.toContain('As an employee');
    expect(rubricMarks(card, { [accountingRowScoreId('r2')]: 1, [accountingRowScoreId('r8')]: 1 })).toBe(8);
  });

  it('restores all 2016 Higher explanations at their whole-task boundaries', () => {
    const cases = [
      ['2(c)', 'Limitations of control accounts', 'errors of original entry.', 8],
      ['3(c)', 'Life Membership', 'income over a stated number of years.', 8],
      ['4(b)', 'a detailed cash book and general ledger', 'net worth to ascertain profit.', 8],
      ['5(c)', 'Benefits of low gearing', 'Convert long-term debt to ordinary shares.', 15],
      ['6(e)', 'Errors of original entry:', 'to Long’s account.', 6],
      ['7(b)', 'Good regulation makes fraud less likely', 'An example would be the fourth directive.', 12],
    ] as const;
    for (const [part, middle, end, marks] of cases) {
      const card = byId(`acc-2016-hl-q${part}`);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows).toHaveLength(1);
      expect(card.rubric.rows![0].text).toContain(middle);
      expect(card.rubric.rows![0].text.endsWith(end)).toBe(true);
      expect(card.rubric.rows![0].text).not.toContain('Workings');
      expect(card.rubric.rows![0].inferred).toBeUndefined();
      expect(card.rubric.rows![0].marks).toBe(marks);
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
    }
    expect(byId('acc-2016-hl-q4(b)').rubric.rows![0].text).not.toContain('Goodwill');
  });

  it('discloses the inconsistent 2016 error example alongside the unchanged original source', () => {
    const card = byId('acc-2016-hl-q6(e)');
    expect(card.rubric.rows![0].text).toContain('a cash payment of €550');
    expect(card.rubric.rows![0].text).toContain('repairs entered as €55');
    expect(card.rubric.allocationNote).toContain('This conflicts with the distinction from original-entry errors');
    render(<AccountingAssessment card={card} score={0} onScore={vi.fn()} onClaim={vi.fn()} />);
    expect(screen.getByText(/Its example under “Compensating errors” uses one wrong amount/)).toBeInTheDocument();
    expect(screen.getByRole('spinbutton', { name: 'Your marks out of 6' })).toHaveAttribute('max', '6');
  });

  it('restores all four 2015 interpretation calculations under the one published forty-mark award', () => {
    const card = byId('acc-2015-ol-q5(a)');
    expect(card.rubric.sourceOnlyAssessment).toBe(true);
    expect(card.rubric.rows).toHaveLength(1);
    expect(card.rubric.rows![0].marks).toBe(40);
    for (const result of ['40.63%', '17.27 times', '16.37%', '80,000 shares']) {
      expect(card.rubric.rows![0].text).toContain(result);
    }
    expect(card.rubric.rows![0].inferred).toBeUndefined();
    expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
    expect(rubricMarks(card, { [accountingScoreId]: 18 })).toBe(18);
  });

  it('completes 2015 definitions and interpretations while keeping printed discrepancies visible', () => {
    const cases = [
      ['(b)(i)', 'Debentures are long term loans.', 'a Debenture loan of €80,000'],
      ['(b)(ii)', 'Goods are sold on credit to Debtors', 'trade creditors of €32,000'],
      ['(b)(iii)', 'wear and tear or the passage of time', '€30,000 in the above Balance Sheet.'],
      ['(b)(iv)', 'It is the cost of borrowing money.', '€9,000 interest at a rate of 9%'],
      ['(c)', '= 1.26 : 1.', 'better than the recommended ratio of 1 : 1.'],
      ['(d)', 'decreased from 19% in 2013 to 16.37% in 2014', 'bank or risk free investments.'],
    ];
    for (const [part, start, end] of cases) {
      const card = byId(`acc-2015-ol-q5${part}`);
      expect(card.rubric.rows![0].text).toContain(start);
      expect(card.rubric.rows![0].text.endsWith(end)).toBe(true);
      expect(card.rubric.rows![0].marks).toBe(10);
      expect(card.rubric.rows![0].inferred).toBeUndefined();
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
    }
    expect(byId('acc-2015-ol-q5(b)(ii)').rubric.allocationNote).toContain('refer to trade debtors');
    expect(byId('acc-2015-ol-q5(b)(iv)').rubric.allocationNote).toContain('paper specifies €7,200 interest');
    expect(byId('acc-2015-ol-q5(c)').rubric.rows![0].text).toContain('This ratio tells us that for every €1 they owe');
  });

  it('preserves the complete 2015 whole-task theory answers and stops at neighbouring task boundaries', () => {
    const endings = [
      ['4(e)', 'individual enterprise towards total profit can be seen.'],
      ['8(a)(iii)', 'Therefore, the higher the better.'],
      ['8(b)(iii)', 'local authority are uncontrollable.'],
      ['9(c)(i)', 'bank overdraft accommodation to cover such deficits.'],
    ];
    for (const [part, ending] of endings) {
      const card = byId(`acc-2015-hl-q${part}`);
      expect(card.rubric.rows![0].text.endsWith(ending)).toBe(true);
      expect(card.rubric.rows![0].text).not.toContain('Production overheads');
      expect(card.rubric.rows![0].text).not.toContain('Retro Ltd should');
      expect(card.rubric.rows![0].inferred).toBeUndefined();
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
    }
  });

  it('restores all four published-account notes without claiming the unrelated task or inventing cell prices', () => {
    const card = byId('acc-2014-hl-q3(a)-notes');
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(card.rubric.rows!.map(row => [row.id, row.marks])).toEqual([
      ['r3', 4], ['r4', 2], ['financial-fixed-assets', 2], ['tangible-fixed-assets', 7],
    ]);
    expect(card.rubric.rows![0].text).toMatch(/lower of cost and net realisable value\.$/);
    expect(card.rubric.rows![2].text).toContain('280,000; 280,000');
    expect(card.rubric.rows![2].text).toContain('€60,000.');
    expect(card.rubric.allocationNote).toContain('correct arithmetic 320,000');
    expect(card.rubric.rows![3].text).toMatch(/900,000; 167,000; 1,067,000\.$/);
    expect(card.rubric.rows!.every(row => row.page === 10 && row.block)).toBe(true);
    expect(card.rubric.rows!.some(row => /Exceptional Item|Dep\. Vehicles/.test(row.text))).toBe(false);
    expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1, [accountingRowScoreId('r2')]: 1 })).toBe(0);
    expect(rubricMarks(card, { [accountingRowScoreId('financial-fixed-assets')]: 1, [accountingRowScoreId('tangible-fixed-assets')]: 1 })).toBe(9);
  });

  it('keeps complete 2014 loan advice and the two independently priced ratio definitions', () => {
    const advice = byId('acc-2014-hl-q5(b)');
    expect(advice.rubric.rows!.map(row => row.marks)).toEqual([6, 6, 6, 6, 5, 5, 4, 2]);
    expect(advice.rubric.rows![0].text).toMatch(/only 8\.21%\.$/);
    expect(advice.rubric.rows![1].text).toMatch(/€31,500$/);
    expect(advice.rubric.rows![2].text).toMatch(/€350,000 is given\.$/);
    expect(advice.rubric.rows![5].text).toMatch(/demand is\/will be greater than supply\.$/);
    const definitions = byId('acc-2014-hl-q5(c)');
    expect(definitions.rubric.rows!.map(row => [row.id, row.marks])).toEqual([['liquidity', 5], ['solvency', 5]]);
    expect(definitions.rubric.rows![0].text).toMatch(/^Liquidity measures.*cash and debtors\.$/);
    expect(definitions.rubric.rows![1].text).toMatch(/^Solvency is the ability.*total assets are good guides\.$/);
    expect(rubricMarks(definitions, { [accountingRowScoreId('r1')]: 1, [accountingRowScoreId('r2')]: 1 })).toBe(0);
    expect(rubricMarks(definitions, { [accountingRowScoreId('liquidity')]: 1 })).toBe(5);
  });

  it('ends the 2014 whole-task answers at the source boundary and retains their unsplit awards', () => {
    const cases = [
      ['2(b)(ii)', 'as well as the published accounts.', 3],
      ['3(b)(i)', 'share holdings and dealings during the year.', 3],
      ['6(e)', 'Its return on capital employed is 17.1%.', 6],
    ] as const;
    for (const [part, ending, marks] of cases) {
      const card = byId(`acc-2014-hl-q${part}`);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows![0].text.endsWith(ending)).toBe(true);
      expect(card.rubric.rows![0].text).not.toContain('Workings');
      expect(card.rubric.rows![0].text).not.toContain('Exceptional Item');
      expect(card.rubric.rows![0].inferred).toBeUndefined();
      expect(card.rubric.rows![0].marks).toBe(marks);
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
    }
  });

  it('keeps both loan-advice alternatives within the one published five-mark allocation', () => {
    const card = byId('acc-2011-hl-q5(b)');
    const rows = card.rubric.rows!;
    expect(rows.map(row => row.marks)).toEqual([7, 7, 6, 6, 5, 5, 4]);
    expect(rows[0].text).toContain('This is less than the 8% interest');
    expect(rows[2].text).toContain('56%');
    expect(rows[3].text).toContain('The security is not adequate.');
    expect(rows[4].text).toContain('jeopardise the repayment of the loan.');
    expect(rows[5].text).toContain('OR Purpose for which loan is required');
    expect(rows[5].text).toContain('extra income to service the loan.');
    expect(rows[6].text).toBe('Conclusion');
    expect(rubricMarks(card, { [accountingRowScoreId(rows[5].id)]: 1 })).toBe(5);
    render(<SessionScreen cards={[card]} subjectLabel="Accounting" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal/ }));
    expect(screen.getAllByRole('button', { name: /Purpose for which loan is required/ })).toHaveLength(1);
    fireEvent.click(screen.getByRole('button', { name: /Purpose for which loan is required/ }));
    expect(screen.getByText(/5 of 40 marks claimed/)).toBeInTheDocument();
  });

  it('stops completed theory blocks before other-task workings and retains unsplit marks', () => {
    const recordKeeping = byId('acc-2011-hl-q4(b)');
    expect(recordKeeping.rubric.rows![0].text).toMatch(/avoid reliance on estimates\.$/);
    expect(recordKeeping.rubric.rows![0].text).not.toContain('Workings');
    const advice = byId('acc-2011-hl-q6(d)(ii)');
    expect(advice.rubric.rows![0].text).toContain('Net available 59,580');
    expect(advice.rubric.rows![0].text).toMatch(/regular income sources\.$/);
    expect(advice.rubric.rows![0].text).not.toContain('Bar Trading account');
    expect(byId('acc-2011-hl-q6(d)(i)').rubric.rows![0].text).toMatch(/current year and other years$/);
    for (const card of [recordKeeping, advice]) {
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
      expect(rubricMarks(card, { [accountingScoreId]: 2.5 })).toBe(2.5);
    }
  });

  it('restores complete 2016 interpretation answers without inventing substep allocations', () => {
    const cases = [
      ['(a)(i)', '680,000 − 300,000 = 380,000', '396,000'],
      ['(a)(ii)', '300,000 / 380,000', '78.95%'],
      ['(a)(iii)', '80,000 / 680,000', '11.76%'],
      ['(a)(iv)', '20,000 / 680,000', '10.73 days'],
      ['(b)(i)', 'wear and tear or the passage of time', '€50,000'],
      ['(b)(ii)', 'real value and can be seen', '€450,000'],
      ['(b)(iii)', 'Issued share capital 342,000', 'Retained profit 80,000'],
      ['(b)(iv)', 'The amount of shares that McBreen Ltd can issue', '€600,000'],
      ['(c)', '(210,000 − 58,000) : 88,000 = 1.73 : 1', 'recommended ratio of 1 : 1'],
      ['(d)', '(80,000 + 9,000) / 572,000', '15.56%'],
    ];
    for (const [part, first, last] of cases) {
      const card = byId(`acc-2016-ol-q5${part}`);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows).toHaveLength(1);
      expect(card.rubric.rows![0].text).toContain(first);
      expect(card.rubric.rows![0].text).toContain(last);
      expect(card.rubric.rows![0].marks).toBe(10);
      expect(card.rubric.rows![0].inferred).toBeUndefined();
      expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
      expect(rubricMarks(card, { [accountingScoreId]: 4.5 })).toBe(4.5);
    }
    expect(byId('acc-2016-ol-q5(c)').rubric.rows![0].text).not.toContain('Authorised Share Capital');
    expect(byId('acc-2016-ol-q5(c)').rubric.rows![0].id).toBe('acid-test-source');
    expect(byId('acc-2016-ol-q5(d)').rubric.rows![0].text).toMatch(/risk free investment\.$/);
  });

  it('restores the six individually priced investment-advice paragraphs and retires the old combined claim', () => {
    const card = byId('acc-2012-hl-q5(b)');
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(card.rubric.rows!.map(row => [row.id, row.marks, row.page])).toEqual([
      ['profitability', 6, 13], ['dividend-policy', 6, 13], ['liquidity', 6, 14],
      ['market-price', 6, 14], ['gearing', 6, 14], ['sector', 5, 14],
    ]);
    expect(card.rubric.rows![0].text).toMatch(/resources in 2011\.$/);
    expect(card.rubric.rows![1].text).toMatch(/rise to 16 to 1 in 2012$/);
    expect(card.rubric.rows![5].text).toMatch(/rising oil prices$/);
    expect(rubricMarks(card, { [accountingRowScoreId('r1')]: 1 })).toBe(0);
    expect(rubricMarks(card, { [accountingRowScoreId('profitability')]: 1, [accountingRowScoreId('sector')]: 1 })).toBe(11);
  });

  it('completes the remaining 2012 theory blocks at their printed boundaries', () => {
    const endings = [
      ['2(c)', 'credit entry is on the debit'],
      ['4(e)', 'amount owed by and owed to the farmer'],
      ['5(c)(ii)', 'without corresponding drop in cost of sales'],
      ['6(e)', 'non-recurring and non-trading items.'],
      ['7(b)', 'Directors’ report Auditor’s Report Financial Statements'],
      ['8(b)(iii)', 'rates to the local authority are uncontrollable.'],
    ];
    for (const [part, ending] of endings) {
      const card = byId(`acc-2012-hl-q${part}`);
      expect(card.rubric.rows![0].text.endsWith(ending), card.id).toBe(true);
      expect(card.rubric.rows![0].text, card.id).not.toContain('Workings');
      expect(card.rubric.sourceOnlyAssessment, card.id).toBe(true);
    }
    expect(byId('acc-2012-hl-q2(c)').rubric.rows![0].text).toContain('Errors of commission');
    expect(byId('acc-2012-hl-q6(e)').rubric.rows![0].text).toContain('Sell remaining shares 50,000 Borrow 60,000 150,000');
    expect(byId('acc-2012-hl-q7(b)').rubric.rows![0].text).toContain('Responsibility of Directors');
  });

  it('restores the missing income and trading figures without pricing account subtotals', () => {
    expect(byId('acc-2022-ol-q7(c)').rubric.rows!.map(row => [row.figure, row.marks])).toEqual([
      ['19,400', 2], ['62,700', 7], ['1,200', 3], ['18,000', 3], ['17,000', 4],
      ['26,200', 2], ['3,600', 4], ['13,600', 4], ['8,000', 4], ['66,900', 1],
    ]);
    expect(byId('acc-2022-ol-q7(c)').rubric.rows![1].text).toBe('Subscriptions (64,200+2,100-3,600) 62,700');
    expect(byId('acc-2024-hl-q8(b)(ii)').rubric.rows!.map(row => [row.figure, row.marks])).toEqual([
      ['179,800', 3], ['40,000', 2], ['131,000', 3], ['(51,600)', 2], ['60,400', 3],
    ]);
  });

  it('restores the Higher club expenses and surplus instead of balance-sheet liabilities', () => {
    const card = byId('acc-2022-hl-q7(b)');
    expect(card.rubric.rows).toHaveLength(14);
    expect(card.rubric.rows!.slice(-5).map(row => [row.figure, row.marks])).toEqual([
      ['64,360', 1], ['11,750', 3], ['7,375', 1], ['19,000', 1], ['329,845', 2],
    ]);
    expect(card.rubric.rows!.every(row => row.page === 30)).toBe(true);
    expect(card.totalMarks).toBe(35);
  });

  it('retains the seven 2013 investment awards and the single Sector OR Investment Policy award', () => {
    const card = byId('acc-2013-hl-q5(b)');
    const rows = card.rubric.rows!;
    expect(card.rubric.sourceOnlyAssessment).toBeUndefined();
    expect(rows.map(row => [row.id, row.marks])).toEqual([
      ['r1', 3], ['r2', 8], ['r3', 8], ['r4', 6], ['r5', 6], ['r6', 6], ['r7', 3],
    ]);
    expect(rows[0].text).toBe('I would advise my friend not to borrow money to purchase 200,000 shares in Dantzig plc.');
    expect(rows[1].text).toMatch(/seeking a quick return on investment\.$/);
    expect(rows[2].text).toContain('annual shortfall of €5,620');
    expect(rows[4].text).toMatch(/even though it had made a profit\.$/);
    expect(rows[6].text).toContain('Or Investment Policy and Long-term liability.');
    expect(rows[6].text).toMatch(/borrowing or sale of fixed assets\.$/);
    expect(rubricMarks(card, { [accountingRowScoreId('r7')]: 1 })).toBe(3);
    expect(rubricMarks(card, Object.fromEntries(rows.map(row => [accountingRowScoreId(row.id), 1])))).toBe(40);
  });

  it('restores complete 2013 theory answers and excludes the next task and workings', () => {
    const endings = [
      ['2(d)(ii)', 'based on the matching concept.'],
      ['4(c)(i)', 'transferred to the income and expenditure account.'],
      ['4(c)(ii)', 'Encourage increased advertising income'],
      ['5(c)', 'My advice to Dantzig plc is to purchase XY Traders'],
      ['6(b)(ii)-audit', 'financial position of the business.'],
      ['6(b)(ii)-qualified-report', 'The report will state the elements of the accounts that are unsatisfactory.'],
      ['7(c)', 'Discounts allowed or received'],
      ['9(e)', 'Carrying out of the capital budget is the responsibility of the Financial Controller.'],
    ];
    for (const [part, ending] of endings) {
      const card = byId(`acc-2013-hl-q${part}`);
      expect(card.rubric.sourceOnlyAssessment).toBe(true);
      expect(card.rubric.rows![0].text.endsWith(ending), part).toBe(true);
      expect(card.rubric.rows![0].text, part).not.toContain('Workings');
    }
    expect(byId('acc-2013-hl-q4(c)(ii)').rubric.rows![0].text).toContain('Investments 30,000 Building society 28,000 Cash 4,310 62,310');
    expect(byId('acc-2013-hl-q5(c)').rubric.rows![0].text).toContain('XY Traders The Return on Capital Employed of 6%');
    expect(byId('acc-2013-hl-q6(b)(ii)-qualified-report').rubric.rows![0].text).toContain('The net assets are more than 50% of the called up capital.');
    expect(byId('acc-2013-hl-q9(e)').rubric.rows![0].text).toContain('Closing cash shortage is €4,850.');
    expect(byId('acc-2013-hl-q7(c)').rubric.rows![0].inferred).toBeUndefined();
  });

  it('keeps each deferred cash-budget claim attached to its printed month and allocation', () => {
    const card = byId('acc-2023-hl-deferred-q9(a)');
    const rows = card.rubric.rows!;
    expect(rows).toHaveLength(54);
    expect(rows.every(row => /^(January|February|March|April|May|June) — /.test(row.text))).toBe(true);
    expect(rows.filter(row => row.id.startsWith('credit-receipts-one-month')).map(row => [row.text, row.marks])).toEqual([
      ['February — Credit Sales Receipts (1 month) 36,000', 2],
      ['March — Credit Sales Receipts (1 month) 54,000', 1],
      ['April — Credit Sales Receipts (1 month) 72,000', 1],
      ['May — Credit Sales Receipts (1 month) 50,400', 1],
      ['June — Credit Sales Receipts (1 month) 45,000', 1],
    ]);
    expect(rows.filter(row => row.id.startsWith('credit-receipts-two-months')).map(row => [row.figure, row.marks])).toEqual([
      ['36,000', 1], ['54,000', 1], ['72,000', 1], ['50,400', 1],
    ]);
    expect(rows.filter(row => row.text.includes('Fixed O/Hs')).map(row => row.text)).toEqual(['January — Fixed O/Hs (-depr) 21,000']);
    expect(rows.some(row => row.text === 'February — Variable O/Hs 30,000')).toBe(false);
    expect(rows.every(row => row.page === 19)).toBe(true);
    expect(card.totalMarks).toBe(58);
    expect(card.rubric.allocationNote).toContain('Its heading says July to December 2023');
  });

  it.each(['acc-2019-hl-q5(a)(iii)', 'acc-2026-hl-q8(b)(ii)'])(
    'shows the original scheme and assessed scope, never the wrong-task extract: %s', id => {
      const card = byId(id);
      render(<AccountingAssessment card={card} score={0} onScore={vi.fn()} onClaim={vi.fn()} />);
      expect(screen.getByRole('region', { name: 'Worked solution and mark allocation — original print' })).toBeInTheDocument();
      expect(screen.getByText(`Assess ${card.questionRef} only. The printed pages may also show other parts.`)).toBeInTheDocument();
      expect(screen.queryByRole('list', { name: 'Scheme rows' })).not.toBeInTheDocument();
      for (const row of card.rubric.rows!) expect(screen.queryByText(row.text)).not.toBeInTheDocument();
      expect(screen.getByRole('spinbutton', { name: `Your marks out of ${card.totalMarks}` })).toHaveValue(0);
    },
  );

  it('ignores every saved row claim in the fallback scope and uses only bounded manual task marks', () => {
    for (const id of sourceOnlyIds) {
      const card = byId(id);
      const saved = Object.fromEntries(card.rubric.rows!.map(row => [accountingRowScoreId(row.id), 1]));
      expect(accountingMarks(card, saved), id).toBe(0);
      expect(rubricMarks(card, saved), id).toBe(0);
      for (const [entered, expected] of [[0, 0], [0.5, 0.5], [card.totalMarks, card.totalMarks], [1000, card.totalMarks], [-1, 0], [NaN, 0]]) {
        expect(rubricMarks(card, { ...saved, [accountingScoreId]: entered }), id).toBe(expected);
      }
    }
  });

  it('reveals the scheme before manual marking and records partial credit through the real session', () => {
    const card = byId('acc-2019-hl-q5(a)(iii)');
    render(<SessionScreen cards={[card]} subjectLabel="Accounting" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('region', { name: 'Worked solution and mark allocation — original print' })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Reveal/ }));
    expect(screen.getByRole('region', { name: 'Worked solution and mark allocation — original print' })).toBeInTheDocument();
    const score = screen.getByRole('spinbutton', { name: 'Your marks out of 10' });
    fireEvent.change(score, { target: { value: '4.5' } });
    expect(score).toHaveValue(4.5);
    fireEvent.click(screen.getByRole('button', { name: 'Add half a mark' }));
    expect(score).toHaveValue(5);
    fireEvent.change(score, { target: { value: '20' } });
    expect(score).toHaveValue(10);
    expect(screen.getByRole('button', { name: 'Add half a mark' })).toBeDisabled();
  });
});
