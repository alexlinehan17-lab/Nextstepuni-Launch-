/** @license SPDX-License-Identifier: Apache-2.0 */
import React from 'react';
import { UNPRINTED_ANSWER, type AccountingRubric, type SecRubricCard } from '../../types/markBank';
import SourceMaterialReader from './SourceMaterialReader';
import { ClaimRow } from './ClaimRows';

export const accountingScoreId = 'accounting:allocation' as const;
export type AccountingScoreId = typeof accountingScoreId | `accounting:row:${string}`;
/** A claimed row of a task's lifted scheme rows (cards/accounting/rows.json): 1 when claimed. */
export const accountingRowScoreId = (rowId: string): AccountingScoreId => `accounting:row:${rowId}`;
/** Half marks occur in the published non-transfer convention. Clamp persisted
 * and entered scores as well as the controls; never reward invalid values. */
export function accountingMark(maximum: number, value = 0): number {
  return Number.isFinite(value)
    ? Math.max(0, Math.min(maximum, Math.round(value * 2) / 2)) : 0;
}
/** The task's marks: the claimed rows' marks, never above the task. A task without rows, or a session saved
 * before its rows existed (no row claimed, a stepper figure kept), keeps the stepper's figure. */
export function accountingMarks(card: SecRubricCard & { rubric: AccountingRubric }, scores: Partial<Record<string, number>>): number {
  // Incomplete or misassociated extracts cannot award credit, including claims
  // restored from a session saved before the source-only repair.
  if (card.rubric.sourceOnlyAssessment) return accountingMark(card.totalMarks, scores[accountingScoreId]);
  const rows = card.rubric.rows ?? [];
  const claimed = rows.filter(row => (scores[accountingRowScoreId(row.id)] ?? 0) > 0);
  if (!claimed.length) return accountingMark(card.totalMarks, scores[accountingScoreId]);
  return Math.min(card.totalMarks, claimed.reduce((sum, row) => sum + row.marks, 0));
}
const AccountingAssessment: React.FC<{
  card: SecRubricCard & { rubric: AccountingRubric };
  score: number;
  onScore: (marks: number) => void;
  /** Row claims by score id, on a task whose scheme rows were lifted. */
  scores?: Partial<Record<string, number>>;
  onClaim?: (id: AccountingScoreId, value: number) => void;
}> = ({ card, score, onScore, scores = {}, onClaim }) => {
  const selected = accountingMark(card.totalMarks, score);
  const rows = card.rubric.rows;
  if (card.rubric.unprintedAnswer) {
    // A task the deferred scheme sets out no solution for: the fixed line, then the SEC's note it rests on, and
    // nothing to claim. Even neutral border, no accent (as English's unprintedAnswer).
    return (
      <section aria-label="Accounting assessment">
        <div style={{ margin: '0 0 16px', padding: '11px 12px', borderRadius: 11, border: '1px solid var(--mb-border)' }}>
          <p style={{ margin: 0, fontWeight: 600, fontSize: 13 }}>{UNPRINTED_ANSWER}</p>
          <p style={{ margin: '4px 0 0', color: 'var(--mb-muted)', fontSize: 12 }}>{card.rubric.unprintedAnswer.citation}</p>
        </div>
        <p style={{ color: 'var(--mb-muted)', margin: '0 0 8px', fontSize: 13 }}>{card.rubric.allocationNote}</p>
        <SourceMaterialReader source={card.rubric.solution} subjectId={card.subjectId}
          year={card.year} paperFileid={card.paperFileid!} />
      </section>
    );
  }
  if (rows?.length && onClaim && !card.rubric.sourceOnlyAssessment) {
    const claimed = accountingMarks(card, scores);
    return (
      <section aria-label="Accounting assessment">
        <p style={{ fontWeight: 700, margin: '0 0 4px' }}>Claim each figure the scheme prices.</p>
        <p style={{ color: 'var(--mb-muted)', margin: '0 0 12px', fontSize: 13 }}>
          The scheme’s own lines with their marks, as printed; {claimed} of {card.totalMarks} marks claimed.
        </p>
        <div role="list" aria-label="Scheme rows">
          {rows.map(row => {
            const on = (scores[accountingRowScoreId(row.id)] ?? 0) > 0;
            return (
              <ClaimRow key={row.id} text={row.text} marks={row.marks} claimed={on}
                tag={row.inferred ? 'section total' : row.block ? 'block' : undefined}
                onToggle={() => onClaim(accountingRowScoreId(row.id), on ? 0 : 1)} />
            );
          })}
        </div>
        <p style={{ color: 'var(--mb-muted)', margin: '16px 0 8px', fontSize: 13 }}>{card.rubric.allocationNote}</p>
        <SourceMaterialReader source={card.rubric.solution} subjectId={card.subjectId}
          year={card.year} paperFileid={card.paperFileid!} />
      </section>
    );
  }
  const control: React.CSSProperties = {
    border: '2px solid var(--mb-ink)', borderRadius: 8,
    background: 'var(--mb-paper)', color: 'var(--mb-ink)',
    padding: '9px 14px', minHeight: 44, fontWeight: 700,
  };
  return (
    <section aria-label="Accounting assessment">
      <p style={{ fontWeight: 700, margin: '0 0 8px' }}>Compare your workings with the SEC solution.</p>
      <p style={{ color: 'var(--mb-muted)', margin: '0 0 16px', fontSize: 13 }}>
        {card.rubric.allocationNote}
      </p>
      {card.rubric.sourceOnlyAssessment && (
        <p style={{ margin: '0 0 12px', fontSize: 13 }}>
          Assess {card.questionRef} only. The printed pages may also show other parts.
        </p>
      )}
      <SourceMaterialReader source={card.rubric.solution} subjectId={card.subjectId}
        year={card.year} paperFileid={card.paperFileid!} embedded={card.rubric.sourceOnlyAssessment} />
      <p style={{ color: 'var(--mb-muted)', margin: '16px 0', fontSize: 13 }}>
        Use the printed marks and any calculation or transfer penalties. Record the marks
        earned for this task, including partial credit for workings.
      </p>
      <label htmlFor={`accounting-score-${card.id}`} style={{ display: 'block', fontWeight: 700, marginBottom: 8 }}>
        Your marks out of {card.totalMarks}
      </label>
      <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
        <button type="button" aria-label="Subtract half a mark" disabled={selected === 0}
          style={{ ...control, cursor: selected === 0 ? 'default' : 'pointer' }}
          onClick={() => onScore(accountingMark(card.totalMarks, selected - 0.5))}>−</button>
        <input id={`accounting-score-${card.id}`} type="number" inputMode="decimal"
          min={0} max={card.totalMarks} step={0.5} value={selected}
          style={{ ...control, width: 100, textAlign: 'center' }}
          onChange={event => onScore(accountingMark(card.totalMarks, Number(event.currentTarget.value)))} />
        <button type="button" aria-label="Add half a mark" disabled={selected === card.totalMarks}
          style={{ ...control, cursor: selected === card.totalMarks ? 'default' : 'pointer' }}
          onClick={() => onScore(accountingMark(card.totalMarks, selected + 0.5))}>+</button>
      </div>
    </section>
  );
};

export default AccountingAssessment;
