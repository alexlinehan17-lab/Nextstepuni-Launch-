/** @license SPDX-License-Identifier: Apache-2.0 */
import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { accountingCardsForLevel } from '../components/MarkBank/cards/accounting/factory';
import authored from '../components/MarkBank/cards/accounting/authored.json';
import sourceOnlyIds from '../components/MarkBank/cards/accounting/source-only.json';
import discovery from '../scripts/markbank/audit-20261130/accounting-restored.json';
import evidence from '../scripts/markbank/audit-20261130/accounting-source-only.json';
import additional from '../scripts/markbank/audit-20261130/accounting-additional-mismatches.json';
import AccountingAssessment, { accountingMarks, accountingRowScoreId, accountingScoreId } from '../components/MarkBank/AccountingAssessment';
import SessionScreen, { rubricMarks } from '../components/MarkBank/SessionScreen';
import type { AccountingRubric, SecRubricCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

type Card = SecRubricCard & { rubric: AccountingRubric };
const cards = [...accountingCardsForLevel('higher'), ...accountingCardsForLevel('ordinary')] as Card[];
const byId = (id: string) => cards.find(card => card.id === id)!;
const completed = ['acc-2010-hl-q6(e)', 'acc-2011-hl-q2(c)', 'acc-2019-hl-q2(c)'];

describe('Accounting original-source fallback', () => {
  it('covers the complete remaining discovery scope without changing card identities or task totals', () => {
    const truncated = [...new Set(discovery.rows.map(row => row.cardId))].filter(id => !completed.includes(id));
    expect(truncated).toHaveLength(122);
    expect(additional.cards).toHaveLength(8);
    const expected = [...truncated, ...additional.cards.map(card => card.cardId)].sort();
    expect(expected).toHaveLength(130);
    expect(sourceOnlyIds).toEqual(expected);
    expect(cards.filter(card => card.rubric.sourceOnlyAssessment).map(card => card.id).sort()).toEqual(expected);
    expect(evidence.cards.map(card => card.cardId)).toEqual(expected);
    expect(cards).toHaveLength(authored.cards.length);
    for (const task of authored.cards) {
      const card = byId(task.id);
      expect(card.totalMarks, task.id).toBe(task.totalMarks);
      expect(card.rubric.solution.pages, task.id).toEqual([...new Set(task.schemeRegions.map(region => region.p))]);
    }
    for (const id of completed) expect(byId(id).rubric.sourceOnlyAssessment).toBeUndefined();
  });

  it('does not let any active Accounting row claim marks from outside its bound solution pages', () => {
    for (const card of cards.filter(card => !card.rubric.sourceOnlyAssessment)) {
      for (const row of card.rubric.rows ?? []) {
        expect(card.rubric.solution.pages, `${card.id}: ${row.id}`).toContain(row.page);
      }
    }
  });

  it.each(['acc-2019-hl-q5(a)(iii)', 'acc-2026-hl-q8(d)'])(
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
