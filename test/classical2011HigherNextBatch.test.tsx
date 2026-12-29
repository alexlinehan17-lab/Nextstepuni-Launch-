import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import SessionScreen, { marksClaimed, numericPlacementComplete, partClaimId, type SessionResponse } from '../components/MarkBank/SessionScreen';
import { tariffReconciles, type SecQuestionCard } from '../types/markBank';
import { askRecord, askInTopic, atlasLinkForCard, loadAtlasModel, markBankLinkForCards } from '../components/PaperTrail/atlasModel';
import { isPublishedAllocationRow, publishedAllocationInstruction } from '../utils/markBankPublishedAllocations.mjs';
import proposals from '../scripts/markbank/authoring/reviews/classical-2011-higher-next28-20261203/cards.json';
import filings from '../scripts/markbank/authoring/reviews/classical-2011-higher-next28-20261203/filings.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const expectedHeading: Record<string, string> = {
  'clas-2011-hl-t2i': 'classical-studies-characterisation',
  'clas-2011-hl-t2iia': 'classical-studies-exploits',
  'clas-2011-hl-t2iib': 'classical-studies-exploits',
  'clas-2011-hl-t2iiia': 'classical-studies-exploits',
  'clas-2011-hl-t2iiib': 'classical-studies-exploits',
  'clas-2011-hl-t2iva': 'classical-studies-exploits',
  'clas-2011-hl-t2ivb': 'classical-studies-exploits',
  'clas-2011-hl-t3ia': 'former-classical-studies-c',
  'clas-2011-hl-t3ib': 'classical-studies-historical-context',
  'clas-2011-hl-t3iiia': 'former-classical-studies-c',
  'clas-2011-hl-t3iiib': 'former-classical-studies-c',
  'clas-2011-hl-t3iiic': 'former-classical-studies-c',
  'clas-2011-hl-t3iv': 'classical-studies-historical-context',
  'clas-2011-hl-t4ib': 'former-classical-studies-d',
  'clas-2011-hl-t4iiib': 'former-classical-studies-d',
  'clas-2011-hl-t5ib': 'classical-studies-tragedy',
  'clas-2011-hl-t5iii': 'classical-studies-tragedy',
  'clas-2011-hl-t6ia': 'classical-studies-heroic-narratives',
  'clas-2011-hl-t6ib': 'classical-studies-heroic-society',
  'clas-2011-hl-t6iia': 'classical-studies-hero-types',
  'clas-2011-hl-t9ia': 'former-classical-studies-i',
  'clas-2011-hl-t9ib': 'former-classical-studies-i',
  'clas-2011-hl-t9ic': 'former-classical-studies-i',
  'clas-2011-hl-t9iiia': 'former-classical-studies-i',
  'clas-2011-hl-t9iiib': 'former-classical-studies-i',
  'clas-2011-hl-t9iiic': 'former-classical-studies-i',
  'clas-2011-hl-t9iva': 'former-classical-studies-i',
  'clas-2011-hl-t9ivb': 'former-classical-studies-i',
};
const find = (id: string): SecQuestionCard => {
  const c = CARDS.find(card => card.id === id);
  if (!c || c.kind !== 'question') throw new Error(`Missing reviewed 2011 task ${id}`);
  return c;
};
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
const norm = (value: string) => value.replace(/\s+/g, ' ').trim();

describe('2011 Higher next28 exact original source and discovery routes', () => {
  it.each(proposals)('$id keeps its complete own task, guidance and source readers', async source => {
    const c = find(source.id);
    expect(tariffReconciles(c)).toBe(true);
    for (const [key, value] of Object.entries(source)) {
      if (key === 'coversAsks') expect(c).not.toHaveProperty(key);
      else if (key === 'rows' && c.id === 'clas-2011-hl-t2iiia') {
        const { printedAnswer, contextNote, ...control } = c.rows[0];
        const [allocation, advice] = contextNote!.split('\n');
        expect(contextNote).toBe([allocation, advice].join('\n'));
        expect(c.rows).toHaveLength(1);
        expect([{ ...control, contextNote: [allocation, printedAnswer, advice].join('\n\n') }]).toEqual(value);
      } else expect(c).toHaveProperty(key, value);
    }
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    const question = screen.getByTestId('mark-bank-question-text');
    // Printed labels occupy separate grid cells; textContent omits their visual gap.
    const parts = Array.from(question.querySelectorAll('[data-question-depth="0"]'));
    const displayed = parts.length ? parts.map(part => Array.from(part.children).map(cell => cell.textContent ?? '').join(' ')).join('\n') : question.textContent ?? '';
    expect(norm(displayed)).toBe(norm(source.questionText));
    if ('stem' in source && source.stem) expect(norm(document.body.textContent ?? '')).toContain(norm(source.stem));
    expect(screen.queryByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    reveal();
    for (const row of c.rows) for (const text of [row.verbatim, row.printedAnswer, row.contextNote].filter(Boolean)) {
      expect(norm(document.body.textContent ?? '')).toContain(norm(text!));
    }
    fireEvent.click(screen.getByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ }));
    const scheme = c.additionalSourceMaterials!.find(s => s.documentKind === 'scheme')!;
    await waitFor(() => expect(screen.getAllByTestId('original-region').map(e => e.textContent))
      .toEqual(scheme.pages.map(page => JSON.stringify(scheme.regions!.filter(region => !Array.isArray(region) && region.p === page)))));
  });

  it.each(filings)('$id resolves its original topic, current filing and exact Practice link', async filing => {
    await loadAtlasModel('classical-studies');
    const c = find(filing.id), ask = askRecord(c.id)!;
    for (const previous of filing.headings) expect(askInTopic(ask, previous)).toBe(true);
    const headings = [expectedHeading[filing.id]];
    expect(ask.topics.map(topic => topic.id)).toEqual(headings);
    expect(ask.year).toBe(2011); expect(ask.level).toBe('higher');
    expect(ask.n).toBe(c.section!.match(/^Topic (\d+)/)![1]);
    const link = atlasLinkForCard(c.id, c.questionRef)!;
    expect(link.heading.id).toBe(headings[0]);
    expect(new URL(markBankLinkForCards([c.id]), 'https://example.test').searchParams.get('cards')).toBe(c.id);
  });
});

describe.each(proposals)('$id own numeric or reference contract', source => {
  it('keeps printed allocations distinct from example prices and whole criteria', () => {
    const c = find(source.id), row = c.rows[0];
    if (row.publishedAllocations) {
      expect(isPublishedAllocationRow(row)).toBe(true);
      expect(row.parts!.reduce((sum, p) => sum + p.marks, 0)).toBe(c.totalMarks);
      expect(publishedAllocationInstruction(row)).toContain(row.parts!.map(p => p.marks).join(' + '));
      expect(publishedAllocationInstruction(row)).not.toMatch(/Cover all required events|combined treatment/);
      const placements = (values: number[]) => Object.fromEntries(values.map((value, i) => [partClaimId(row.id, row.parts![i].id), value]));
      for (let index = 0; index < row.parts!.length; index++) {
        for (let value = 0; value <= row.parts![index].marks; value++) {
          const values = row.parts!.map(() => 0); values[index] = value;
          expect(marksClaimed(c, placements(values), {})).toBe(value);
          expect(numericPlacementComplete(c, placements(values))).toBe(true);
        }
      }
      const last = row.parts!.length - 1;
      const incomplete = placements(row.parts!.slice(0, last).map(p => p.marks));
      expect(numericPlacementComplete(c, incomplete)).toBe(false);
      for (const invalid of [-1, 0.5, row.parts![last].marks + 1, NaN, Infinity]) {
        const values = row.parts!.map(p => p.marks); values[last] = invalid;
        expect(numericPlacementComplete(c, placements(values))).toBe(false);
      }
    } else if (c.answerPresentation === 'reference') {
      expect(c.tariffModel.kind).toBe('questionTotal');
      expect(c.rows.every(r => r.marks === null)).toBe(true);
      expect(c.totalMarks).toBe(source.totalMarks);
    } else {
      expect(c.id).toBe('clas-2011-hl-t2iiia');
      expect(row.verbatim).toBe('One developed point');
      expect(row.permittedMarks).toEqual(Array.from({ length: 11 }, (_, i) => i));
      expect(row.printedAnswer).toContain('Heracles had failed to capture it');
      for (let value = 0; value <= 10; value++) {
        expect(marksClaimed(c, { [row.id]: value }, {})).toBe(value);
        expect(numericPlacementComplete(c, { [row.id]: value })).toBe(true);
      }
    }
  });

  it.each([false, true])('preserves pending, zero, partial and full callbacks, study=%s', study => {
    const c = find(source.id), reference = c.answerPresentation === 'reference', row = c.rows[0];
    const maxima = reference ? [] : row.publishedAllocations ? row.parts!.map(p => p.marks) : [c.totalMarks];
    const states = reference ? [[]] : [[], maxima.slice(0, -1), maxima.map(() => 0), maxima.map(m => Math.floor(m / 2)), maxima];
    for (const values of states) {
      const onGrade = vi.fn(), onFinish = vi.fn(), onResponse = vi.fn();
      render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()}
        studyReview={study ? { banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse } : undefined} />);
      reveal();
      const groups = screen.queryAllByRole('group', { name: /^Marks for / });
      expect(groups).toHaveLength(maxima.length);
      if (reference) {
        const answer = screen.getByLabelText('Published answer guidance');
        expect(within(answer).queryAllByRole('button')).toHaveLength(0);
        expect(within(answer).queryAllByRole('checkbox')).toHaveLength(0);
        expect(screen.queryByRole('button', { name: 'Select full marks' })).not.toBeInTheDocument();
        expect(document.body.textContent).not.toMatch(/unscored/i);
      } else {
        for (let i = 0; i < maxima.length; i++) {
          const options = within(groups[i]).getAllByRole('button').map(button => Number(button.getAttribute('aria-label')?.match(/^Award (\d+) marks/)?.[1]));
          expect(options).toEqual(Array.from({ length: maxima[i] + 1 }, (_, value) => value));
        }
        values.forEach((value, i) => fireEvent.click(within(groups[i]).getByRole('button', { name: new RegExp(`^Award ${value} marks for `) })));
      }
      const complete = !reference && values.length === maxima.length;
      const available = complete ? c.totalMarks : 0, scored = complete ? values.reduce((sum, value) => sum + value, 0) : 0;
      expect(onGrade).not.toHaveBeenCalled();
      if (complete) expect(screen.getByText(new RegExp(study ? `${scored} / ${available} self-assessed marks` : `You claimed ${scored} of ${available} marks`))).toBeInTheDocument();
      fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Got it' }));
      const grade = study ? !available ? 'shaky' : scored === available ? 'got' : scored === 0 ? 'missed' : 'shaky' : 'got';
      const result = { cardId: c.id, grade, marksClaimed: scored, marksAvailable: available };
      expect(onGrade).toHaveBeenCalledExactlyOnceWith(result);
      expect(onFinish).toHaveBeenCalledExactlyOnceWith([result]);
      if (study) {
        expect(onResponse).toHaveBeenCalledTimes(1);
        const [savedId, saved] = onResponse.mock.calls[0] as [string, SessionResponse];
        expect(savedId).toBe(c.id);
        const expectedClaims = Object.fromEntries(values.map((value, i) => [row.publishedAllocations ? partClaimId(row.id, row.parts![i].id) : row.id, value]));
        expect(saved.claims).toEqual(expectedClaims);
        cleanup();
        const revisitGrade = vi.fn(), revisitResponse = vi.fn(), revisitFinish = vi.fn();
        render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={revisitGrade} onFinish={revisitFinish} onExit={vi.fn()}
          studyReview={{ banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse: revisitResponse, revisit: true, responses: { [c.id]: saved } }} />);
        const restoredGroups = screen.queryAllByRole('group', { name: /^Marks for / });
        expect(restoredGroups).toHaveLength(maxima.length);
        for (let i = 0; i < maxima.length; i++) {
          const selected = within(restoredGroups[i]).queryAllByRole('button', { pressed: true });
          expect(selected).toHaveLength(i < values.length ? 1 : 0);
          if (i < values.length) expect(selected[0]).toHaveAccessibleName(new RegExp(`^Award ${values[i]} marks for `));
        }
        fireEvent.click(screen.getByRole('button', { name: 'Back to summary' }));
        expect(revisitFinish).toHaveBeenCalledExactlyOnceWith([]);
        expect(revisitGrade).not.toHaveBeenCalled();
        expect(revisitResponse).not.toHaveBeenCalled();
      }
      cleanup();
    }
  });
});
