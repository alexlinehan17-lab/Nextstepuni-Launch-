/** @license SPDX-License-Identifier: Apache-2.0 */
import React from 'react';
import { Button } from '../approved-ui-runtime';
import { UNPRINTED_ANSWER, type AccountingRubric, type SecRubricCard } from '../../types/markBank';
import SourceMaterialReader from './SourceMaterialReader';
import { ClaimRow } from './ClaimRows';

export const accountingScoreId = 'accounting:allocation' as const;
export type AccountingScoreId = typeof accountingScoreId | `accounting:row:${string}`;
/** A claimed row of a task's lifted scheme rows (cards/accounting/rows.json): 1 when claimed. */
export const accountingRowScoreId = (rowId: string): AccountingScoreId => `accounting:row:${rowId}`;
// Claims for both methods may be saved. Only the selected method contributes.
export const accountingAlternativeId = accountingRowScoreId('alternative');
function methodRows(rubric: AccountingRubric, scores: Partial<Record<string, number>>) {
  return rubric.alternativeRows && scores[accountingAlternativeId] === 1 ? rubric.alternativeRows : rubric.rows;
}
/** Half marks occur in the published non-transfer convention. Clamp persisted
 * and entered scores as well as the controls; never reward invalid values. */
export function accountingMark(maximum: number, value = 0): number {
  return Number.isFinite(value)
    ? Math.max(0, Math.min(maximum, Math.round(value * 2) / 2)) : 0;
}
/** The task's marks: the claimed rows' marks, never above the task. A task without rows, or a session saved
 * before its rows existed (no row claimed, a stepper figure kept), keeps the stepper's figure. */
export function accountingMarks(card: SecRubricCard & { rubric: AccountingRubric }, scores: Partial<Record<string, number>>): number {
  const rows = methodRows(card.rubric, scores) ?? [];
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
  const rows = methodRows(card.rubric, scores);
  const alternative = scores[accountingAlternativeId] === 1;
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
  if (rows?.length && onClaim) {
    const claimed = accountingMarks(card, scores);
    return (
      <section aria-label="Accounting assessment">
        <p className="mb-scheme-title">Claim each figure the scheme prices.</p>
        <p className="mb-scheme-sub">
          The scheme’s own lines with their marks, as printed; {claimed} of {card.totalMarks} marks claimed.
        </p>
        {card.rubric.alternativeRows && (
          <div role="group" aria-label="Calculation method"
            style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-3)', marginBlock: 'var(--space-4)' }}>
            <Button type="button" variant="outline" className="mb-mark-btn" aria-pressed={!alternative}
              onClick={() => onClaim(accountingAlternativeId, 0)}>First method</Button>
            <Button type="button" variant="outline" className="mb-mark-btn" aria-pressed={alternative}
              onClick={() => onClaim(accountingAlternativeId, 1)}>Alternative</Button>
          </div>
        )}
        <div role="list" aria-label="Scheme rows" className="mb-anyn-options mb-accounting-rows">
          {rows.map(row => {
            const on = (scores[accountingRowScoreId(row.id)] ?? 0) > 0;
            return (
              <ClaimRow key={row.id} text={row.text} marks={row.marks} claimed={on}
                tag={row.inferred ? 'section total' : row.block ? 'block' : undefined}
                onToggle={() => onClaim(accountingRowScoreId(row.id), on ? 0 : 1)} />
            );
          })}
        </div>
        {card.rubric.result && (
          <p className="mb-scheme-sub" style={{ whiteSpace: 'pre-line', marginTop: 16 }}>{card.rubric.result}</p>
        )}
        <p className="mb-scheme-sub" style={{ marginTop: 16 }}>{card.rubric.allocationNote}</p>
        <SourceMaterialReader source={card.rubric.solution} subjectId={card.subjectId}
          year={card.year} paperFileid={card.paperFileid!} />
      </section>
    );
  }
  return (
    <section aria-label="Accounting assessment">
      <p className="mb-scheme-title">Compare your workings with the SEC solution.</p>
      <p className="mb-scheme-sub">
        {card.rubric.allocationNote}
      </p>
      <SourceMaterialReader source={card.rubric.solution} subjectId={card.subjectId}
        year={card.year} paperFileid={card.paperFileid!} />
      <p className="mb-scheme-sub" style={{ marginTop: 16 }}>
        Use the printed marks and any calculation or transfer penalties. Record the marks
        earned for this task, including partial credit for workings.
      </p>
      <label htmlFor={`accounting-score-${card.id}`} style={{ display: 'block', marginBottom: 8, font: '400 15px/21px var(--font-ui)' }}>
        Your marks out of {card.totalMarks}
      </label>
      <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
        <button type="button" className="mb-mark-btn mb-mark-btn--step" aria-label="Subtract half a mark" disabled={selected === 0}
          onClick={() => onScore(accountingMark(card.totalMarks, selected - 0.5))}>−</button>
        <input id={`accounting-score-${card.id}`} type="number" inputMode="decimal"
          min={0} max={card.totalMarks} step={0.5} value={selected}
          className="mb-mark-field"
          onChange={event => onScore(accountingMark(card.totalMarks, Number(event.currentTarget.value)))} />
        <button type="button" className="mb-mark-btn mb-mark-btn--step" aria-label="Add half a mark" disabled={selected === card.totalMarks}
          onClick={() => onScore(accountingMark(card.totalMarks, selected + 0.5))}>+</button>
      </div>
    </section>
  );
};

export default AccountingAssessment;
