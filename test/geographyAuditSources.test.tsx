import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { geographyMarks } from '../components/MarkBank/SessionScreen';
import { geographyRowScoreId, geographyScoreId, geographySrpScoreId, type GeographyScores } from '../components/MarkBank/geographyScoring';
import { CARDS as HIGHER } from '../components/MarkBank/cards/geography/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/geography/ordinary';
import { parseGeographyCriterionAllocation } from '../components/MarkBank/cards/geography/allocation';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import type { GeographyCriterion } from '../types/markBank';
import evidence from '../scripts/markbank/audit-20261130/geography-original-issues.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) =>
  <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(() => { cleanup(); vi.mocked(vaultPdf).mockClear(); });
const card = (id: string) => {
  const c = [...HIGHER, ...ORDINARY].find(c => c.id === id);
  if (!c || c.rubric.system !== 'geography') throw new Error(`Missing Geography card ${id}`);
  return c as typeof c & { rubric: Extract<typeof c.rubric, { system: 'geography' }> };
};
const show = (id: string) => render(<SessionScreen cards={[card(id)]} subjectLabel="Geography" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);

describe('Geography original-source audit', () => {
  it.each(evidence.cards)('$cardId shows the exact task source and keeps schemes behind reveal', async item => {
    const c = card(item.cardId);
    show(c.id);
    expect(screen.getByTestId('mark-bank-question-text').textContent?.replace(/\s/g, '')).toBe(c.questionText.replace(/\s/g, ''));
    expect(screen.queryByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/i })).not.toBeInTheDocument();
    if (!c.sourceMaterial?.displayInline) fireEvent.click(screen.getByRole('button', { name: new RegExp(`Read ${c.sourceMaterial!.label}`, 'i') }));
    expect(await screen.findByTestId('original-region')).toHaveTextContent(JSON.stringify(item.after.sourceMaterial.regions));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`/geography/${c.year}/paper/${c.paperFileid}.pdf`))).toBe(true);
    expect(c.sourceMaterial?.pages).toEqual([item.before.paperPage]);
  });

  it.each(evidence.cards.filter(item => item.after.additionalSourceMaterials))('$cardId opens the correct task-specific scheme document', async item => {
    const c = card(item.cardId);
    show(c.id);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/i }));
    const source = item.after.additionalSourceMaterials![0];
    expect(await within(screen.getByRole('dialog')).findByTestId('original-region')).toHaveTextContent(JSON.stringify(source.regions));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`/geography/${c.year}/scheme/${source.sourceFileid}.pdf`))).toBe(true);
  });

  it('flags missing country guidance without inventing a model or changing its award', () => {
    const c = card('geography-2011-ol-p2-q10a-ii');
    expect(c.rubric.criteria[0].guidance).toEqual(['Country named · 6 marks']);
    expect(c.rubric.criteria[0].permittedMarks).toEqual([0, 6]);
    show(c.id);
    expect(screen.queryByText(/The scheme prints no answer for this part/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText(/The scheme prints no answer for this part/)).toHaveTextContent('Answer verification is required');
    expect(evidence.cards.find(item => item.cardId === c.id)?.archiveVerification?.status).toBe('recheck_unavailable');
  });

  it('retains the single five-mark trend and explains that synonyms are alternatives', () => {
    const c = card('geography-2010-hl-p2-q7a-iii');
    const criterion = c.rubric.criteria[0];
    expect(criterion.guidance).toEqual(['Four answers @ 5 marks each:', '(iii) Increasing / Rising / Growing / Upward']);
    expect(criterion.maxMarks).toBe(5);
    expect(c.rubric.markingGuideNote).toContain('This card asks part (iii) only');
    expect(c.rubric.markingGuideNote).toContain('alternative answers to the same five-mark question');
  });

  it('honours both reciprocal SRP routes, a one-sided cap and the shared maximum without changing score keys', () => {
    const c = card('geography-2024-hl-deferred-p2-q5b');
    const criterion = c.rubric.criteria[2];
    const original = evidence.cards.find(item => item.cardId === c.id)!.before.criteria[2];
    expect(c.level).toBe('higher');
    const oldAllocation = parseGeographyCriterionAllocation({ level: 'higher', questionText: c.questionText }, original as GeographyCriterion);
    const srps = criterion.allocation!.groups.flatMap(group => group.srp);
    expect(srps.map(srp => srp.id)).toEqual(oldAllocation!.groups.flatMap(group => group.srp).map(srp => srp.id));
    expect(criterion.guidance).toContain('Examination of impact · 6//7 x SRP’s');
    expect(criterion.allocation?.srpPool).toEqual({ count: 13, marks: 2 });
    expect(srps.map(srp => [srp.min, srp.count, srp.marks])).toEqual([[6, 7, 2], [6, 7, 2]]);
    const claim = (cause: number, impact: number) => ({
      [geographySrpScoreId('c3', srps[0].id)]: cause,
      [geographySrpScoreId('c3', srps[1].id)]: impact,
    });
    expect(geographyMarks(c, claim(7, 6))).toBe(26);
    expect(geographyMarks(c, claim(6, 7))).toBe(26);
    expect(geographyMarks(c, claim(9, 0))).toBe(14);
    expect(geographyMarks(c, claim(0, 9))).toBe(14);
    expect(geographyMarks(c, claim(9, 9))).toBe(26);
    expect(c.rubric.markingGuideNote).toContain('not extra marks');
  });

  it.each(evidence.cards)('$cardId preserves criterion identities and the full published award', item => {
    const c = card(item.cardId);
    expect([c.questionRef, c.totalMarks, c.rubric.criteria.map(({ id, maxMarks, permittedMarks }) => ({ id, maxMarks, permittedMarks }))]).toEqual([
      item.before.questionRef, item.before.totalMarks, item.before.criteria.map(({ id, maxMarks, permittedMarks }) => ({ id, maxMarks, permittedMarks })),
    ]);
    const scores: GeographyScores = {};
    for (const criterion of c.rubric.criteria) {
      if (!criterion.allocation) scores[geographyScoreId(criterion.id)] = criterion.maxMarks;
      else for (const group of criterion.allocation.groups) {
        for (const row of group.rows) scores[geographyRowScoreId(criterion.id, row.id)] = row.marks;
        for (const srp of group.srp) scores[geographySrpScoreId(criterion.id, srp.id)] = srp.count;
      }
    }
    expect(geographyMarks(c, scores)).toBe(c.totalMarks);
  });
});
