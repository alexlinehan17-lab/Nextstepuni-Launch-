import React from 'react';
import { createHash } from 'node:crypto';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { politicsMarks } from '../components/MarkBank/PoliticsRubricPanel';
import { politicsPartScoreId, politicsRowScoreId, politicsPlacementComplete } from '../components/MarkBank/politicsScoring';
import { CARDS as HIGHER } from '../components/MarkBank/cards/politics-and-society/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/politics-and-society/ordinary';
import authored from '../components/MarkBank/cards/politics-and-society/authored.json';
import printedParts from '../components/MarkBank/cards/politics-and-society/printedParts.json';
import { parsePoliticsBlock, politicsAnswerSource } from '../components/MarkBank/cards/politics-and-society/answers';
import { withSchemeCorrections } from '../components/MarkBank/cards/politics-and-society/corrections';
import { OWN_QUESTION_REPAIRS, withOwnQuestionSources } from '../components/MarkBank/cards/politics-and-society/ownQuestions';
import evidence from '../scripts/markbank/audit-20261130/politics-own-questions-20261202.json';
import wholeLines from '../scripts/markbank/audit-20261130/politics-whole-lines-20261224.json';
import type { PoliticsRubric, SecRubricCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="own-source-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
type Card = SecRubricCard & { rubric: PoliticsRubric };
const cards = [...HIGHER, ...ORDINARY] as Card[];
// Reconstruct the unscoped block for the original deployment hashes. The
// independently reviewed part is the only allocation allowed to differ below.
const oldCards = (authored.cards as Card[]).map(card => {
  const corrected = withSchemeCorrections(card);
  const old = parsePoliticsBlock(politicsAnswerSource(corrected));
  return old.ok ? { ...corrected, rubric: { ...corrected.rubric, allocation: old.allocation } } : corrected;
});
const oldById = new Map(oldCards.map(card => [card.id, card]));
const get = (id: string) => {
  const card = cards.find(card => card.id === id);
  if (!card) throw new Error(id);
  return card;
};
const stable = (value: unknown): unknown => Array.isArray(value) ? value.map(stable)
  : value && typeof value === 'object' ? Object.fromEntries(Object.entries(value).sort(([a], [b]) => a.localeCompare(b)).map(([key, item]) => [key, stable(item)])) : value;
const hash = (value: unknown) => createHash('sha256').update(JSON.stringify(stable(value))).digest('hex');
const normal = (value: string) => value.replace(/\s+/g, ' ').trim();
const show = (card: Card) => render(<SessionScreen cards={[card]} subjectLabel="Politics and Society" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);

describe('Politics own questions, original context and published assessment', () => {
  it('retains all 623 live identities and every other full card', () => {
    expect(cards.map(card => card.id)).toEqual(evidence.liveBefore.cards.map(card => card.id));
    // The 52 cards whose scheme points were made whole on 24 Dec 2026, each pinned before and after.
    const repaired = new Map(wholeLines.cards.map(card => [card.id, card]));
    expect(repaired.size).toBe(52);
    let unchanged = 0;
    for (const card of cards) {
      const old = oldById.get(card.id)!;
      const live = evidence.liveBefore.cards.find(item => item.id === card.id)!;
      const repair = repaired.get(card.id);
      if (repair) expect(repair.before, `${card.id}: before the repair`).toBe(live.sha256);
      // 2022 Higher Q2(d): its last printed bullet is a rule for the examiner, read as a direction since 26 Dec 2026.
      const mended = card.id === 'politics-2022-hl-q2-d' ? 'fe0c2d647223154801d2e5f6d7efd574e566230012fc4f7bdd8a8f91c6d5b76f' : undefined;
      expect(hash(old), `${card.id}: original deployed object`).toBe(mended ?? repair?.after ?? live.sha256);
      if (card.id in printedParts) {
        const { allocation, ...rubric } = card.rubric;
        expect(allocation, card.id).toBeDefined();
        expect(allocation, card.id).not.toEqual(old.rubric.allocation);
        expect(allocation!.parts.reduce((sum, p) => sum + p.max, 0), card.id).toBe(card.totalMarks);
        expect({ ...card, rubric: { ...rubric, allocation: old.rubric.allocation } }).toEqual(old);
      } else if (!OWN_QUESTION_REPAIRS[card.id]) { expect(card).toEqual(old); unchanged += 1; }
    }
    expect(unchanged).toBe(495);
    const entries = Object.entries(printedParts);
    const allocations = (headings: boolean) => Object.fromEntries(entries
      .filter(([, entry]) => ('heading' in entry) === headings)
      .map(([id]) => [id, get(id).rubric.allocation]));
    const reviewed = allocations(false);
    const captions = allocations(true);
    expect(Object.keys(reviewed)).toHaveLength(102);
    expect(hash(reviewed)).toBe('78ed137002fcd85326b7c32dbc5a6d944068adb64f0cbf4bddac3472ecf77dec');
    expect(Object.keys(captions)).toHaveLength(21);
    expect(hash(captions)).toBe('30c3d954028143cffdc752b6c00d93b3bf036acf704cb17e0887aab1de4167c8');
  });

  it.each(evidence.scope)('%s keeps its identity, wording, complete criteria and claim prices', id => {
    const card = get(id), old = oldById.get(id)!;
    for (const key of ['id', 'topicId', 'conceptId', 'totalMarks', 'kind', 'year', 'level', 'questionRef', 'paperFileid', 'specVersion'] as const)
      expect(card[key], key).toEqual(old[key]);
    expect(normal(card.questionText)).toBe(normal(old.questionText));
    expect(card.rubric.criteria).toEqual(old.rubric.criteria);
    expect(card.rubric.allocation!.parts).toEqual(old.rubric.allocation!.parts);
    expect(card.rubric.allocation!.examples).toEqual(old.rubric.allocation!.examples);
    if (id !== 'politics-2018-ol-q1-e-i') expect(card.rubric.schemeGuidance).toEqual(old.rubric.schemeGuidance);
    expect(card.sourceMaterial!.pages).toHaveLength(1);
  });

  it('binds every question, document and scheme reader to actually inspected own regions', () => {
    const names = new Set<string>();
    for (const id of evidence.scope) {
      const card = get(id);
      const sources = [card.sourceMaterial!, ...(card.additionalSourceMaterials ?? []), card.rubric.schemeSource!, ...(card.rubric.answerFromPaper ? [card.rubric.answerFromPaper.source] : [])];
      for (const source of sources) {
        expect(source.regions!.length).toBeGreaterThan(0);
        expect(source.pages).toEqual([...new Set(source.regions!.map(region => Array.isArray(region) ? 0 : region.p))]);
        for (const region of source.regions!) {
          expect(Array.isArray(region)).toBe(false);
          if (Array.isArray(region)) continue;
          const match = evidence.ownCrops.records.find(item => item.year === card.year && item.page === region.p
            && (item.kind === 'markingschemes') === (source.documentKind === 'scheme') && JSON.stringify(item.region) === JSON.stringify(region.r));
          expect(match, `${id}: inspected region`).toBeTruthy();
          expect(match!.actuallyViewed).toBe(true);
          names.add(match!.name);
        }
      }
    }
    expect(names.size).toBe(23);
    expect(evidence.publishedOriginals.records.every(record => record.matchesOriginal)).toBe(true);
  });

  it('keeps needed documents inline after the question with reviewed reading copies', async () => {
    for (const id of ['politics-2018-ol-q1-e-i', 'politics-2021-hl-q2-e', 'politics-2024-ol-q3-e']) {
      const card = get(id), source = card.additionalSourceMaterials![0];
      expect(source.displayInline).toBe(true);
      expect(source.transcriptInitiallyOpen).toBe(true);
      expect(source.transcripts![source.pages[0]]).toBeTruthy();
      expect(source.title).not.toContain('Document B');
    }
    const card = get('politics-2024-ol-q3-e');
    show(card);
    const transcript = await screen.findByText(/I find life very hard/);
    const question = screen.getByTestId('mark-bank-question-text');
    expect(question.textContent).toBe(card.questionText);
    expect(question.compareDocumentPosition(transcript) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(screen.queryByText(/Points the scheme lists/)).toBeNull();
  });

  it('attributes the census answer to the paper and requires both names for the single mark', () => {
    const card = get('politics-2018-ol-q1-e-i');
    const part = card.rubric.allocation!.parts[0], row = part.rows![0];
    expect(card.rubric.schemeGuidance).toEqual(['Top two non-Irish nationalities\nBoth non-Irish nationalities must be named 1M']);
    expect(card.rubric.allocation!.directions).toEqual([]);
    expect(row.text).toBe('Both non-Irish nationalities must be named');
    expect(row.marks).toBe(1);
    expect(politicsMarks(card, {})).toBe(0);
    expect(politicsMarks(card, { [politicsRowScoreId(part.id, row.id)]: 1 })).toBe(1);
    show(card);
    expect(screen.queryByText('Polish and UK.')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const answer = screen.getByRole('region', { name: 'Answer from the question’s data' });
    expect(within(answer).getByText('Polish and UK.')).toBeTruthy();
    expect(screen.queryByText(/One strength and one limitation/)).toBeNull();
    expect(screen.queryByText('Points the scheme lists')).toBeNull();
  });

  it('retains every mark in the two published bands-only ladders without adding invented content', () => {
    for (const id of ['politics-2021-hl-q2-e', 'politics-2024-ol-q3-e']) {
      const card = get(id), part = card.rubric.allocation!.parts[0];
      expect(card.rubric.answerFromPaper).toBeUndefined();
      expect(card.rubric.allocation!.examples).toEqual([]);
      for (let mark = 0; mark <= card.totalMarks; mark += 1)
        expect(politicsMarks(card, { [politicsPartScoreId(part.id)]: mark })).toBe(mark);
      expect(politicsMarks(card, { [politicsPartScoreId(part.id)]: card.totalMarks + 1 })).toBe(0);
    }
  });

  it('distinguishes an untouched band from explicitly choosing zero or its printed lower bound', () => {
    const card = get('politics-2021-hl-q2-e');
    show(card);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const zero = screen.getByRole('button', { name: 'Claim 0 marks for Weak' });
    expect(zero).toHaveAttribute('aria-pressed', 'false');
    expect(screen.getByText('No marks selected')).toBeTruthy();
    expect(screen.getByText('Not placed')).toBeTruthy();
    fireEvent.click(zero);
    expect(screen.getByRole('button', { name: 'Clear 0 marks for Weak' })).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(screen.getByRole('button', { name: 'Claim 16 marks for Very good' }));
    expect(screen.getByRole('button', { name: 'Claim 0 marks for Weak' })).toHaveAttribute('aria-pressed', 'false');
    expect(screen.getByRole('button', { name: 'Clear 16 marks for Very good' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByText('16 / 20')).toBeTruthy();
  });

  it('keeps an essay assessment pending until each published criterion has been placed', () => {
    const card = get('politics-2020-hl-q4');
    expect(politicsPlacementComplete(card.rubric, {})).toBe(false);
    const first = card.rubric.allocation!.parts[0];
    expect(politicsPlacementComplete(card.rubric, { [politicsPartScoreId(first.id)]: 10 })).toBe(false);
    const zeroes = Object.fromEntries(card.rubric.allocation!.parts.map(part => [politicsPartScoreId(part.id), 0]));
    expect(politicsPlacementComplete(card.rubric, zeroes)).toBe(true);
    expect(politicsPlacementComplete(card.rubric, { ...zeroes, [politicsPartScoreId(first.id)]: 11 })).toBe(false);
    show(card);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const introduction = screen.getByRole('region', { name: 'Introduction' });
    expect(within(introduction).getByRole('button', { name: 'Claim 0 marks for Weak' })).toHaveAttribute('aria-pressed', 'false');
    fireEvent.click(within(introduction).getByRole('button', { name: 'Claim 10 marks for Excellent' }));
    expect(screen.getByText(/Place each remaining part on its bands/)).toBeTruthy();
    expect(screen.getAllByText('Not placed')).toHaveLength(5);
  });

  it.each([false, true])('submits only a complete Politics band assessment, study=%s', study => {
    const card = get('politics-2020-hl-q4');
    const parts = card.rubric.allocation!.parts;
    for (const [values, available, scored] of [
      [[], 0, 0], [[0], 0, 0], [[10], 0, 0],
      [[0, 0, 0, 0, 0, 0], 100, 0], [[6, 12, 12, 9, 9, 12], 100, 60], [[10, 20, 20, 15, 15, 20], 100, 100],
    ] as [number[], number, number][]) {
      const onGrade = vi.fn(), onFinish = vi.fn();
      render(<SessionScreen cards={[card]} subjectLabel="Politics and Society" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()}
        studyReview={study ? { banner: null, topicTitle: () => 'Politics and Society', onCue: vi.fn(), onResponse: vi.fn() } : undefined} />);
      fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
      values.forEach((value, index) => {
        const part = parts[index], band = part.bands!.find(item => item.marks.includes(value))!;
        fireEvent.click(within(screen.getByRole('region', { name: part.label })).getByRole('button', { name: `Claim ${value} marks for ${band.label}` }));
      });
      if (study && available === 0) expect(screen.getByText('Assessment not finished. You can continue without assessed marks.')).toBeInTheDocument();
      fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Got it' }));
      const grade = study ? available === 0 ? 'shaky' : scored === 100 ? 'got' : scored === 0 ? 'missed' : 'shaky' : 'got';
      const result = { cardId: card.id, grade, marksClaimed: scored, marksAvailable: available };
      expect(onGrade).toHaveBeenCalledExactlyOnceWith(result);
      expect(onFinish).toHaveBeenCalledExactlyOnceWith([result]);
      cleanup();
    }
  });

  it('reports an embedded Politics assessment only after every band is explicitly placed', () => {
    const card = get('politics-2020-hl-q4'), onAssessment = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Politics and Society" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} embedded={{ onAssessment }} />);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: 0, touched: false });
    card.rubric.allocation!.parts.forEach((part, index) => {
      const band = part.bands!.find(item => item.marks.includes(part.max))!;
      fireEvent.click(within(screen.getByRole('region', { name: part.label })).getByRole('button', { name: `Claim ${part.max} marks for ${band.label}` }));
      expect(onAssessment.mock.lastCall![0]).toMatchObject(index < 5
        ? { marksClaimed: 0, marksAvailable: 0, touched: true, assessmentPending: true }
        : { marksClaimed: 100, marksAvailable: 100, touched: true });
    });
  });

  it('reflows PDF wraps while keeping the essay quote, byline and response requirements separate', () => {
    expect(get('politics-2026-hl-q3-a').questionText.split('\n\n')).toHaveLength(3);
    expect(get('politics-2026-hl-q3-a').questionText).toContain('”\nIrish Examiner, 13 March 2025');
    expect(get('politics-2020-hl-q4').questionText.split('\n\n')).toHaveLength(2);
    for (const id of ['politics-2020-hl-q4', 'politics-2026-hl-q3-a']) {
      const card = get(id);
      expect(card.rubric.allocation!.parts.map(part => part.max)).toEqual([10, 20, 20, 15, 15, 20]);
      const scores = Object.fromEntries(card.rubric.allocation!.parts.map(part => [politicsPartScoreId(part.id), part.max]));
      expect(politicsMarks(card, scores)).toBe(100);
    }
  });

  it('fails closed if a selected source changes and leaves unselected cards untouched', () => {
    const selected = oldById.get('politics-2018-ol-q1-e-i')!;
    expect(() => withOwnQuestionSources({ ...selected, questionText: 'Changed source' })).toThrow(/preimage changed/);
    const other = oldCards.find(card => !OWN_QUESTION_REPAIRS[card.id])!;
    expect(withOwnQuestionSources(other)).toBe(other);
  });
});
