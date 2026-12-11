/** @license SPDX-License-Identifier: Apache-2.0 */
import { fireEvent, render, screen, within } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import SessionScreen, { rubricMarks } from '../components/MarkBank/SessionScreen';
import { accountingRowScoreId } from '../components/MarkBank/AccountingAssessment';
import { accountingCardsForLevel } from '../components/MarkBank/cards/accounting/factory';
import confirmed from '../scripts/markbank/audit-20261130/accounting-confirmed.json';
import fixture from '../scripts/markbank/audit-20261130/accounting-reviewed-release-20261203/source-scale-20261211/expected-runtime-cards.json';
import type { AccountingRubric, SecRubricCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

type Card = SecRubricCard & { rubric: AccountingRubric };
const cards = [...accountingCardsForLevel('higher'), ...accountingCardsForLevel('ordinary')]
  .filter(card => fixture.reviewIds.includes(card.id)) as Card[];

describe('the 24 source-reviewed Accounting tasks in the current production components', () => {
  it('covers exactly the frozen source successor fixtures', () => {
    expect(cards.map(card => card.id).sort()).toEqual([...fixture.reviewIds].sort());
    expect(cards).toHaveLength(24);
    for (const card of cards) {
      expect(card).toEqual(fixture.cards.find(item => item.id === card.id));
      expect(card.rubric.rows?.length).toBeGreaterThan(0);
      expect(card.rubric).not.toHaveProperty('sourceOnlyAssessment');
      expect(card.rubric.unprintedAnswer).toBeUndefined();
    }
  });

  for (const card of cards) {
    it(`${card.id}: reveals all guidance and distinguishes untouched, partial, cleared and full`, async () => {
      const onGrade = vi.fn();
      render(<SessionScreen cards={[card]} subjectLabel="Accounting" onGrade={onGrade}
        onFinish={vi.fn()} onExit={vi.fn()} />);
      expect(screen.queryByRole('list', { name: 'Scheme rows' })).not.toBeInTheDocument();
      expect(screen.queryByRole('button', { name: /Open worked solution/ })).not.toBeInTheDocument();
      expect(screen.getByRole('button', { name: /Open accounting data/ })).toBeEnabled();
      fireEvent.click(screen.getByRole('button', { name: /Reveal/ }));
      const list = await screen.findByRole('list', { name: 'Scheme rows' });
      const buttons = within(list).getAllByRole('button');
      expect(buttons).toHaveLength(card.rubric.rows!.length);
      for (const [index, row] of card.rubric.rows!.entries()) {
        expect(buttons[index]).toHaveAccessibleName(`${row.text} · ${row.marks}m`);
        expect(buttons[index]).toHaveAttribute('aria-pressed', 'false');
      }
      expect(screen.getByText('No Accounting allocation placement selected yet.', { exact: false })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /Open worked solution/ })).toBeEnabled();
      expect(screen.queryByRole('spinbutton')).not.toBeInTheDocument();
      expect(onGrade).not.toHaveBeenCalled();

      fireEvent.click(buttons[0]);
      expect(buttons[0]).toHaveAttribute('aria-pressed', 'true');
      expect(screen.getByText(`${card.rubric.rows![0].marks} of ${card.totalMarks} marks claimed`, { exact: false })).toBeInTheDocument();
      expect(screen.queryByText('No Accounting allocation placement selected yet.', { exact: false })).not.toBeInTheDocument();
      fireEvent.click(buttons[0]);
      expect(buttons[0]).toHaveAttribute('aria-pressed', 'false');
      expect(screen.getByText(`Your Accounting allocation placement is 0 of ${card.totalMarks} marks`, { exact: false })).toBeInTheDocument();
      expect(screen.queryByText('No Accounting allocation placement selected yet.', { exact: false })).not.toBeInTheDocument();

      for (const button of buttons) fireEvent.click(button);
      expect(buttons.every(button => button.getAttribute('aria-pressed') === 'true')).toBe(true);
      expect(screen.getByText(`${card.totalMarks} of ${card.totalMarks} marks claimed`, { exact: false })).toBeInTheDocument();
      expect(onGrade).not.toHaveBeenCalled();
      fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
      expect(onGrade).toHaveBeenCalledExactlyOnceWith({
        cardId: card.id, grade: 'got', marksClaimed: card.totalMarks, marksAvailable: card.totalMarks,
      });
    });

    it(`${card.id}: restores exact row claims without credit for retired rows`, () => {
      const rows = card.rubric.rows!;
      const repair = confirmed.find(item => item.cardId === card.id);
      const retired = repair && 'retiredRowIds' in repair ? repair.retiredRowIds : [];
      const stale = Object.fromEntries((retired ?? []).map(id => [accountingRowScoreId(id), 1]));
      expect(rubricMarks(card, stale)).toBe(0);
      const partial = { ...stale, [accountingRowScoreId(rows[0].id)]: 1 };
      expect(rubricMarks(card, JSON.parse(JSON.stringify(partial)))).toBe(rows[0].marks);
      const all = { ...stale, ...Object.fromEntries(rows.map(row => [accountingRowScoreId(row.id), 1])) };
      expect(rubricMarks(card, JSON.parse(JSON.stringify(all)))).toBe(card.totalMarks);
      expect(rubricMarks(card, Object.fromEntries(Object.keys(all).map(id => [id, 0])))).toBe(0);
    });
  }
});
