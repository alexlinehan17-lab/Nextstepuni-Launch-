import { readFileSync } from 'node:fs';
import { expect } from 'vitest';

interface SourceRow { id: string; contextNote?: string }
interface Slice { answer?: [number, number] | string; note?: string }
type Slices = Record<string, { rows: Record<string, Slice> }>;
const { reviews } = JSON.parse(readFileSync(
  'scripts/markbank/printed-answers/construction-studies.json', 'utf8',
)) as { reviews: Slices };

// Only the location of the printed answer changes. Derive the remaining
// instructions from the old text, independently of the deck compiler.
export function reviewedConstructionRows(id: string, rows: readonly SourceRow[]) {
  const review = reviews[id];
  if (!review) return rows;
  return rows.map(source => {
    const change = review.rows[source.id];
    if (!change) return source;
    const { contextNote, ...original } = source;
    if (!contextNote) throw new Error(`Missing Construction note on ${id} / ${source.id}`);
    if (!Array.isArray(change.answer)) {
      // Verify the complete 2020 Higher Q2(b) scheme menu in place of three abbreviated illustrations.
      expect(id).toMatch(/^cons-2020-hl-q2-(?:b|complete)$/);
      expect(source.id).toMatch(/^(?:b-)?responsibility-[123]$/);
      const note = contextNote.split(' Such as:')[0];
      if (!source.id.endsWith('-1')) {
        expect(change.answer).toBeUndefined();
        expect(change.note).toBe(note);
        return { ...original, contextNote: note };
      }
      expect(change.answer?.split('\n')).toEqual([
        'carrying out safety inspections and risk assessments on site',
        'reviewing site procedures e.g. safety statement',
        'completing induction training of all new workers on the site',
        'investigating, recording and reporting all accidents that may occur on a site',
        'providing accident information when required',
        'identifying new and ongoing safety training requirements of workers',
        'ensuring that all correct PPE is availed of at all times by workers',
        'the enforcement of Health and Safety polices on site.',
      ]);
      expect(change.note).toBe(note + '\nOther relevant information');
      return { ...original, printedAnswer: change.answer, contextNote: change.note };
    }
    const [start, end] = change.answer;
    const printedAnswer = contextNote.slice(start, end);
    const before = contextNote.slice(0, start).trim().replace(/(?:Such as|Marking menu):$/, '').trim();
    const after = contextNote.slice(end).trim();
    const note = [before, after].filter(Boolean).join('\n') || undefined;
    expect(printedAnswer.trim(), id).not.toBe('');
    expect(change.note, id).toBe(note);
    return { ...original, printedAnswer, ...(note ? { contextNote: note } : {}) };
  });
}
