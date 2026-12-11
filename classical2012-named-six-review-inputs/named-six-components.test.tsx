/** Runner-only proposal checks against the pinned, unmodified product. */
import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, numericPlacementComplete, partClaimId, type SessionResponse } from '../components/MarkBank/SessionScreen';
import { tariffReconciles, type SecQuestionCard } from '../types/markBank';
import proposals from './classical2012-named-six-inputs/named-six-cards-proposal.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const cards = proposals.map(({ coversAsks: _count, ...source }) => ({
  ...source, source: 'sec', kind: 'question', paperFileid: source.sourceMaterial.sourceFileid,
  specVersion: 'independently-reviewed-source-proposal', schemeCitation: `SEC 2012 ${source.level} Classical Studies`,
  qa: { gates: [], humanReviewedBy: 'source proposal review; component checks pending', humanReviewedAt: '2026-12-11' },
})) as unknown as SecQuestionCard[];
const norm = (value: string) => value.replace(/\s+/g, ' ').trim();
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));

describe('Six independently source-accepted 2012 named proposals in the current component', () => {
  it('retains the six source-approved tasks and all sixteen distinct named awards', () => {
    expect(cards).toHaveLength(6);
    expect(new Set(cards.map(c => c.id)).size).toBe(6);
    expect(cards.every(c => c.answerPresentation !== 'reference' && c.rows.length === 1 && c.rows[0].parts)).toBe(true);
    expect(cards.flatMap(c => c.rows[0].parts!)).toHaveLength(16);
    expect(cards.map(c => c.totalMarks)).toEqual([10, 10, 15, 15, 10, 10]);
  });

  it.each(cards)('$id retains full question, guidance and source-reader region inputs', async c => {
    expect(tariffReconciles(c)).toBe(true);
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    const question = screen.getByTestId('mark-bank-question-text');
    const parts = Array.from(question.querySelectorAll('[data-question-depth="0"]'));
    const displayed = parts.length ? parts.map(part => Array.from(part.children).map(cell => cell.textContent ?? '').join(' ')).join('\n') : question.textContent ?? '';
    expect(norm(displayed)).toBe(norm(c.questionText));
    if (c.stem) expect(norm(document.body.textContent ?? '')).toContain(norm(c.stem));
    reveal();
    for (const row of c.rows) for (const text of [row.verbatim, row.contextNote].filter(Boolean)) {
      expect(norm(document.body.textContent ?? '')).toContain(norm(text!));
    }
    fireEvent.click(screen.getByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ }));
    const scheme = c.additionalSourceMaterials!.find(s => s.documentKind === 'scheme')!;
    const dialog = screen.getByRole('dialog');
    await waitFor(() => expect(within(dialog).getAllByTestId('original-region').map(e => e.textContent))
      .toEqual(scheme.pages.map(page => JSON.stringify(scheme.regions!.filter(region => !Array.isArray(region) && region.p === page)))));
  });

  describe.each(cards)('$id marks and callbacks', c => {
    it.each([false, true])('preserves actual assessment states and saved review, study=%s', study => {
      const row = c.rows[0], reference = c.answerPresentation === 'reference';
      const numeric = !reference && Boolean(row.permittedMarks);
      const maxima = numeric ? row.parts ? row.parts.map(p => p.marks) : [c.totalMarks] : [];
      const numericStates = [[], ...(maxima.length > 1 ? [maxima.slice(0, -1)] : []), maxima.map(() => 0), maxima.map(m => Math.floor(m / 2)), maxima];
      const states = reference ? [[]] : numeric ? numericStates : [[], [1], [1, 0]];
      for (const values of states) {
        const onGrade = vi.fn(), onFinish = vi.fn(), onResponse = vi.fn();
        render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()}
          studyReview={study ? { banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse } : undefined} />);
        reveal();
        const groups = screen.queryAllByRole('group', { name: /^Marks for / });
        expect(groups).toHaveLength(maxima.length);
        let expectedClaims: Record<string, number | 'yes' | 'no'> = {};
        if (reference) {
          const answer = screen.getByLabelText('Published answer guidance');
          expect(within(answer).queryAllByRole('button')).toHaveLength(0);
          expect(within(answer).queryAllByRole('checkbox')).toHaveLength(0);
          expect(screen.queryByRole('button', { name: 'Select full marks' })).not.toBeInTheDocument();
          expect(document.body.textContent).not.toMatch(/unscored/i);
        } else if (numeric) {
          for (let i = 0; i < maxima.length; i++) {
            expect(within(groups[i]).getAllByRole('button').map(b => Number(b.getAttribute('aria-label')?.match(/^Award (\d+) marks/)?.[1])))
              .toEqual(Array.from({ length: maxima[i] + 1 }, (_, n) => n));
            if (row.parts) expect(groups[i].getAttribute('aria-label')).toBe(`Marks for ${row.parts[i].verbatim} · ${row.verbatim}`);
          }
          values.forEach((value, i) => fireEvent.click(within(groups[i]).getByRole('button', { name: new RegExp(`^Award ${value} marks for `) })));
          expectedClaims = Object.fromEntries(values.map((value, i) => [row.parts ? partClaimId(row.id, row.parts[i].id) : row.id, value]));
        } else {
          const buttons = Array.from(document.querySelectorAll<HTMLButtonElement>('.mb-claim-row'));
          expect(buttons).toHaveLength(1);
          expect(norm(buttons[0].textContent ?? '')).toContain(norm(row.verbatim));
          for (const _click of values) fireEvent.click(buttons[0]);
          if (values.length) expectedClaims = { [row.id]: values.length === 1 ? 'yes' : 'no' };
          expect(buttons[0]).toHaveAttribute('aria-pressed', String(values.length === 1));
        }
        const complete = !reference && (!numeric || values.length === maxima.length);
        const available = complete ? c.totalMarks : 0;
        const scored = !complete ? 0 : numeric ? values.reduce((a, b) => a + b, 0) : values.length === 1 ? c.totalMarks : 0;
        expect(onGrade).not.toHaveBeenCalled();
        if (numeric && complete) expect(screen.getByText(new RegExp(study ? `${scored} / ${available} self-assessed marks` : `You claimed ${scored} of ${available} marks`))).toBeInTheDocument();
        fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Got it' }));
        const grade = study ? !available ? 'shaky' : scored === available ? 'got' : scored === 0 ? 'missed' : 'shaky' : 'got';
        const result = { cardId: c.id, grade, marksClaimed: scored, marksAvailable: available };
        expect(onGrade).toHaveBeenCalledExactlyOnceWith(result);
        expect(onFinish).toHaveBeenCalledExactlyOnceWith([result]);
        if (study) {
          expect(onResponse).toHaveBeenCalledTimes(1);
          const [id, saved] = onResponse.mock.calls[0] as [string, SessionResponse];
          expect(id).toBe(c.id); expect(saved.claims).toEqual(expectedClaims);
          cleanup();
          const revisited = vi.fn(), revisitFinish = vi.fn(), resaved = vi.fn();
          render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={revisited} onFinish={revisitFinish} onExit={vi.fn()}
            studyReview={{ banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse: resaved, revisit: true, responses: { [c.id]: saved } }} />);
          const restored = screen.queryAllByRole('group', { name: /^Marks for / });
          expect(restored).toHaveLength(maxima.length);
          for (let i = 0; i < maxima.length; i++) {
            const selected = within(restored[i]).queryAllByRole('button', { pressed: true });
            expect(selected).toHaveLength(i < values.length ? 1 : 0);
            if (i < values.length) expect(selected[0]).toHaveAccessibleName(new RegExp(`^Award ${values[i]} marks for `));
          }
          if (!reference && !numeric) expect(document.querySelector('.mb-claim-row')).toHaveAttribute('aria-pressed', String(values.length === 1));
          fireEvent.click(screen.getByRole('button', { name: 'Back to summary' }));
          expect(revisitFinish).toHaveBeenCalledExactlyOnceWith([]);
          expect(revisited).not.toHaveBeenCalled(); expect(resaved).not.toHaveBeenCalled();
        }
        cleanup();
      }
    });
  });

  it.each(cards)('$id requires every named award and preserves its own maximum', c => {
    const row = c.rows[0];
    expect(row.publishedAllocations).toBeUndefined();
    expect(row.parts!.reduce((sum, p) => sum + p.marks, 0)).toBe(c.totalMarks);
    for (let i = 0; i < row.parts!.length; i++) for (let n = 0; n <= row.parts![i].marks; n++) {
      const claims = Object.fromEntries(row.parts!.map((p, index) => [partClaimId(row.id, p.id), index === i ? n : 0]));
      expect(marksClaimed(c, claims, {})).toBe(n);
      expect(numericPlacementComplete(c, claims)).toBe(true);
    }
    const full = Object.fromEntries(row.parts!.map(p => [partClaimId(row.id, p.id), p.marks]));
    for (const part of row.parts!) {
      const pending = { ...full }; delete pending[partClaimId(row.id, part.id)];
      expect(numericPlacementComplete(c, pending)).toBe(false);
    }
  });

  it('keeps map aa as one feature and alternative names inside one second-figure award', () => {
    const map = cards.find(c => c.id === 'clas-2012-hl-t10ia')!;
    expect(map.rows[0].parts!.map(p => [p.verbatim, p.marks])).toEqual([['aa',3], ['c',3], ['f',3], ['g',3], ['k',3]]);
    const two = cards.find(c => c.id === 'clas-2012-ol-t10iiia')!, row = two.rows[0];
    expect(row.parts!.map(p => [p.verbatim, p.marks])).toEqual([['Achilles',5], ['Diomedes (or Odysseus)',5]]);
    const claims = Object.fromEntries(row.parts!.map(p => [partClaimId(row.id, p.id), p.marks]));
    expect(marksClaimed(two, { ...claims, [partClaimId(row.id, 'odysseus')]: 5, [partClaimId(row.id, 'diomedes')]: 5 }, {})).toBe(10);
    const gods = cards.find(c => c.id === 'clas-2012-ol-t8iiia')!;
    expect(gods.rows[0].parts!.map(p => [p.verbatim, p.marks])).toEqual([['Hermes',5], ['Dionysos',5]]);
  });
});
