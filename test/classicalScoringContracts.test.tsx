import React from 'react';
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, partClaimId } from '../components/MarkBank/SessionScreen';
import { languageMarks, type LanguageScores } from '../components/MarkBank/languageScoring';
import { tariffReconciles, type MarkRow, type SecRubricCard, type SecQuestionCard, type LanguagePointsRubric } from '../types/markBank';
import { classicalScoringContractFault } from '../scripts/markbank/classicalScoringContracts.mjs';
import { comparableScheme } from '../scripts/markbank/schemeText.mjs';
import { isPublishedAllocationRow, publishedAllocationLabel } from '../utils/markBankPublishedAllocations.mjs';
import fixtures from './fixtures/classicalScoringContracts.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);
const cards = [...fixtures.named, ...fixtures.choices];
const scheme = (card: typeof cards[number]) => comparableScheme(readFileSync(
  new URL(`../examiner-reports/classical-studies/schemes/${card.year}-${card.level === 'higher' ? 'hl' : 'ol'}.md`, import.meta.url), 'utf8'));
const runtime = <T,>(card: T) => ({ source: 'sec', specVersion: 'fixture', paperFileid: null,
  schemeCitation: 'Source-format compatibility fixture; not a released card.', ...card });

describe('Classical named criteria and selected complete responses', () => {
  it('builds the 27 reviewed rubric fixtures in isolated output without touching live decks', () => {
    const root = fileURLToPath(new URL('../', import.meta.url));
    const scratch = mkdtempSync(join(tmpdir(), 'classical-builder-'));
    const isolated = new Set(['scripts', 'scripts/markbank', 'components', 'components/MarkBank',
      'components/MarkBank/cards', 'components/MarkBank/cards/classical-studies']);
    const copy = new Set(['scripts/markbank/build-deck.mjs', 'components/MarkBank/cards/sizes.json']);
    const mount = (relative: string) => {
      mkdirSync(join(scratch, relative), { recursive: true });
      for (const entry of readdirSync(join(root, relative))) {
        if (entry === '.git' || entry === 'node_modules') continue;
        const path = relative ? `${relative}/${entry}` : entry;
        if (path === 'components/MarkBank/cards/classical-studies') mkdirSync(join(scratch, path));
        else if (isolated.has(path)) mount(path);
        else if (copy.has(path)) copyFileSync(join(root, path), join(scratch, path));
        else symlinkSync(join(root, path), join(scratch, path));
      }
    };
    const protectedPaths = ['components/MarkBank/cards/classical-studies/higher.ts',
      'components/MarkBank/cards/classical-studies/ordinary.ts', 'components/MarkBank/cards/sizes.json'];
    const before = protectedPaths.map(path => readFileSync(join(root, path), 'utf8'));
    try {
      mount('');
      writeFileSync(join(scratch, 'contracts.json'), JSON.stringify(cards));
      const output = execFileSync(process.execPath, [join(scratch, 'scripts/markbank/build-deck.mjs'), join(scratch, 'contracts.json')], { cwd: scratch, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
      expect(output).not.toMatch(/dropped\s+[1-9]/i);
      const high = readFileSync(join(scratch, protectedPaths[0]), 'utf8');
      const ordinary = readFileSync(join(scratch, protectedPaths[1]), 'utf8');
      for (const card of cards) expect(high + ordinary).toContain(`id: "${card.id}"`);
      expect(high).not.toContain('stem: "undefined"');
      expect(JSON.parse(readFileSync(join(scratch, protectedPaths[2]), 'utf8'))['classical-studies']).toMatchObject({ higher: 24, ordinary: 3 });
    } finally {
      rmSync(scratch, { recursive: true, force: true });
    }
    expect(protectedPaths.map(path => readFileSync(join(root, path), 'utf8'))).toEqual(before);
  });

  it.each(cards)('$id retains its complete original guidance and exact reviewed scoring', card => {
    expect(classicalScoringContractFault(card, scheme(card))).toBeNull();
    expect(classicalScoringContractFault(card, comparableScheme('Unrelated scheme'))).toMatch(/absent/);
    expect(tariffReconciles(runtime(card) as unknown as SecRubricCard)).toBe(true);
  });

  it('refuses different questions, source passages, invented bands, component prices and choice counts', () => {
    for (const change of [
      (c: typeof fixtures.named[number]) => { c.id = 'clas-2020-hl-unreviewed'; },
      (c: typeof fixtures.named[number]) => { c.questionText += ' Invented question'; },
      (c: typeof fixtures.named[number]) => { c.totalMarks = 60; },
      (c: typeof fixtures.named[number]) => { c.rubric.taskRequirements[0] += ' Invented guidance'; },
      (c: typeof fixtures.named[number]) => { c.rubric.criteria[0].guidance[0] = 'Invented descriptor'; },
      (c: typeof fixtures.named[number]) => { c.rubric.criteria[0].permittedMarks = [0, 20]; },
      (c: typeof fixtures.named[number]) => { Object.assign(c.rubric.criteria[0], { automaticAward: { marks: 20 } }); },
    ]) {
      const card = structuredClone(fixtures.named[0]); change(card);
      expect(classicalScoringContractFault(card, scheme(fixtures.named[0]))).not.toBeNull();
    }
    for (const change of [
      (c: typeof fixtures.choices[number]) => { c.rubric.count = 3; },
      (c: typeof fixtures.choices[number]) => { c.rubric.groups[0].criteria[0].maxMarks = 25; },
      (c: typeof fixtures.choices[number]) => { c.rubric.taskRequirements.pop(); },
      (c: typeof fixtures.choices[number]) => { Object.assign(c.rubric.groups[0].criteria[0], { guidance: ['An individually priced example'] }); },
    ]) {
      const card = structuredClone(fixtures.choices[0]); change(card);
      expect(classicalScoringContractFault(card, scheme(fixtures.choices[0]))).not.toBeNull();
    }
  });

  it.each(fixtures.choices)('$id scores only two selected responses, including partial and zero awards', source => {
    const card = runtime(source) as unknown as SecRubricCard & { rubric: LanguagePointsRubric };
    const scores: LanguageScores = {};
    for (const group of card.rubric.groups) for (const criterion of group.criteria!) scores[`language:${criterion.id}`] = criterion.maxMarks;
    expect(languageMarks(card, scores)).toBe(0); // Saved awards do not select a response.
    for (const group of card.rubric.groups) scores[`language:group:${group.id}`] = 1;
    expect(languageMarks(card, scores)).toBe(50); // A forged third selection cannot score 75.
    for (let omitted = 0; omitted < 3; omitted++) {
      const placed = { ...scores };
      card.rubric.groups.forEach((g, index) => { placed[`language:group:${g.id}`] = Number(index !== omitted); });
      expect(languageMarks(card, placed)).toBe(50);
      const first = card.rubric.groups.find((_, index) => index !== omitted)!;
      placed[`language:${first.criteria![0].id}`] = 4;
      expect(languageMarks(card, placed)).toBe(45);
      for (const g of card.rubric.groups) for (const criterion of g.criteria!) placed[`language:${criterion.id}`] = 0;
      expect(languageMarks(card, placed)).toBe(0);
    }
  });

  it('uses the existing choice controls, keeps all guidance behind reveal and disables a third response', () => {
    const card = runtime(fixtures.choices[0]) as unknown as SecRubricCard & { rubric: LanguagePointsRubric };
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: 'Cleon', exact: true })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: 'Cleon', exact: true }));
    fireEvent.click(screen.getByRole('button', { name: 'Pericles', exact: true }));
    expect(screen.getByRole('button', { name: 'Archidamus', exact: true })).toBeDisabled();
    for (const group of card.rubric.groups.slice(0, 2)) for (const criterion of group.criteria!) {
      fireEvent.click(screen.getByRole('button', { name: `Set ${criterion.label} to ${criterion.maxMarks} marks`, exact: true }));
    }
    expect(screen.getByText('50 / 50')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Cleon', exact: true }));
    expect(screen.getByRole('button', { name: 'Archidamus', exact: true })).toBeEnabled();
    expect(screen.getByText('25 / 50')).toBeInTheDocument();
  });

  it.each([40, 50])('places every named criterion at a %i-mark total without invented bands', maximum => {
    const source = fixtures.named.find(card => card.totalMarks === maximum)!;
    const card = runtime(source) as unknown as SecRubricCard;
    const scores = Object.fromEntries(source.rubric.criteria.map(c => [`language:${c.id}`, c.maxMarks]));
    expect(languageMarks(card as Parameters<typeof languageMarks>[0], scores)).toBe(maximum);
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    for (const c of source.rubric.criteria) fireEvent.click(screen.getByRole('button', { name: `Set ${c.label} to ${c.maxMarks} marks`, exact: true }));
    expect(screen.getByText(`${maximum} / ${maximum}`)).toBeInTheDocument();
  });
});

describe('additional printed closing allocation forms', () => {
  it('accepts the exact doubled full stop without rewriting the source', () => {
    const source = fixtures.arch.rows[0] as unknown as MarkRow;
    const row = { ...source, marks: 35, permittedMarks: Array.from({ length: 36 }, (_, i) => i),
      verbatim: 'Three points (12, 12, 11.). (35 marks)',
      parts: [12, 12, 11].map((marks, i) => ({ id: `a-${i}`, marks, verbatim: String(marks), permittedMarks: Array.from({ length: marks + 1 }, (_, m) => m) })) };
    expect(isPublishedAllocationRow(row)).toBe(true);
    expect(isPublishedAllocationRow({ ...row, verbatim: row.verbatim + '\nUnrelated later text.' })).toBe(false);
  });

  it('keeps the eight allocations in the printed 3/3/2 groups and rejects reordered or ungrouped lists', () => {
    const row = fixtures.arch.rows[0] as unknown as MarkRow;
    expect(isPublishedAllocationRow(row)).toBe(true);
    expect(isPublishedAllocationRow({ ...row, verbatim: 'A description of both arches. (5, 5, 4, 5, 5, 4, 4, 3.) (35 marks)' })).toBe(false);
    expect(isPublishedAllocationRow({ ...row, verbatim: 'A description of both arches. (5, 5, 4. and 5, 4, 5. and 4, 3.) (35 marks)' })).toBe(false);
    expect(isPublishedAllocationRow({ ...row, verbatim: row.verbatim.replace('(35 marks)', '(36 marks)') })).toBe(false);
  });

  it('renders all eight controls and gives the exact 35-mark total', () => {
    const card = runtime({ ...fixtures.arch, kind: 'question' }) as unknown as SecQuestionCard;
    const claims = Object.fromEntries(card.rows[0].parts!.map(p => [partClaimId(card.rows[0].id, p.id), p.marks]));
    expect(tariffReconciles(card)).toBe(true);
    expect(marksClaimed(card, claims)).toBe(35);
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    for (let i = 0; i < 8; i++) {
      const part = card.rows[0].parts![i];
      const group = screen.getByRole('group', { name: new RegExp(`^Marks for ${publishedAllocationLabel(i)} ·`) });
      fireEvent.click(within(group).getByRole('button', { name: new RegExp(`^Award ${part.marks} marks for `) }));
    }
    expect(screen.getByText('Eighth published allocation', { exact: true })).toBeInTheDocument();
  });
});
