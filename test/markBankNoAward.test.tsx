import React from 'react';
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { claimableTotal, marksClaimed, reportableTotal } from '../components/MarkBank/SessionScreen';
import { isQuizCard } from '../components/study/quiz/studyQuizPlan';
import { waysInSourceFromMarkBank } from '../components/WaysIn/sources';
import { isNoAwardCard, isUnscoredReviewCard, tariffReconciles, type SecQuestionCard } from '../types/markBank';
import { noAwardFault } from '../utils/markBankNoAward.mjs';
import fixture from './fixtures/markBankNoAward.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);
const card = fixture.card as SecQuestionCard;

describe('the explicitly unawarded Arabic 2012 Higher Q12(d)', () => {
  it('accepts only the source-reviewed zero-total reference', () => {
    expect(tariffReconciles(card)).toBe(true);
    expect(noAwardFault(card)).toBeNull();
    expect(isNoAwardCard(card)).toBe(true);
    expect(isUnscoredReviewCard(card)).toBe(true);
    const { noAward: _rule, ...missing } = card;
    expect(tariffReconciles(missing)).toBe(false);
  });

  const mutations: Array<[string, (c: typeof fixture.card) => void]> = [
    ['unreviewed ID', c => { c.id += '-other'; }],
    ['different year', c => { c.year = 2013; }],
    ['different level', c => { c.level = 'ordinary'; }],
    ['different subject', c => { c.subjectId = 'latin'; }],
    ['different question', c => { c.questionText += ' Invented question'; }],
    ['positive total', c => { c.totalMarks = 4; }],
    ['negative total', c => { c.totalMarks = -1; }],
    ['missing total', c => { Reflect.deleteProperty(c, 'totalMarks'); }],
    ['unreviewed instruction', c => { c.noAward.sourceText = 'No answer found'; }],
    ['wrong source page', c => { c.noAward.schemePages = [7]; }],
    ['no source page', c => { c.noAward.schemePages = []; }],
    ['additional source page', c => { c.noAward.schemePages = [8, 9]; }],
    ['missing reference presentation', c => { Reflect.deleteProperty(c, 'answerPresentation'); }],
    ['numeric tariff', c => { c.tariffModel.kind = 'fixed'; }],
    ['rubric card', c => { c.kind = 'rubric'; }],
    ['unpriced section', c => { Object.assign(c, { unpricedSection: { label: 'Grammar', totalMarks: 15 } }); }],
    ['no scheme', c => { Object.assign(c, { noScheme: true }); }],
    ['claimable row', c => { Object.assign(c.rows[0], { marks: 4 }); }],
    ['criterion row', c => { c.rows[0].kind = 'criterion'; }],
    ['different answer', c => { c.rows[0].verbatim += ' Invented answer'; }],
    ['missing answer', c => { c.rows = []; }],
    ['additional answer', c => { c.rows.push({ ...c.rows[0] }); }],
    ['route', c => { Object.assign(c.rows[0], { route: 'a' }); }],
    ['partial marks', c => { Object.assign(c.rows[0], { permittedMarks: [0, 4] }); }],
    ['conditional marks', c => { Object.assign(c, { conditionalMarks: {} }); }],
    ['bonus', c => { Object.assign(c, { questionBonus: { marks: 4 } }); }],
    ['alternate answer', c => { Object.assign(c, { answerVariants: [] }); }],
    ['language rule', c => { Object.assign(c, { answerLanguageRule: {} }); }],
  ];
  it.each(mutations)('rejects %s in both authoring and runtime gates', (_name, mutate) => {
    const changed = structuredClone(fixture.card); mutate(changed);
    expect(noAwardFault(changed)).not.toBeNull();
    expect(tariffReconciles(changed as SecQuestionCard)).toBe(false);
  });

  it('cannot create marks, a quiz question or a Ways In denominator', () => {
    expect(claimableTotal(card)).toBe(0);
    expect(reportableTotal(card)).toBe(0);
    expect(marksClaimed(card, { 'r-1': 'yes' })).toBe(0);
    expect(isQuizCard(card)).toBe(false);
    expect(waysInSourceFromMarkBank(card, 'Arabic').answerShape).toEqual({});
  });

  it.each([false, true])('preserves the answer and instruction without marking controls, paper layout=%s', paperLayout => {
    const onGrade = vi.fn();
    render(<SessionScreen paperLayout={paperLayout} cards={[card]} subjectLabel="Arabic"
      onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.getByText('No marks awarded')).toBeInTheDocument();
    expect(screen.queryByText(card.rows[0].verbatim)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByText(card.rows[0].verbatim)).toBeInTheDocument();
    expect(screen.getAllByText(card.noAward!.sourceText)).toHaveLength(1);
    expect(within(screen.getByTestId('mark-bank-no-award')).getByText(/excluded from mark totals and accuracy/)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: new RegExp(card.rows[0].verbatim) })).not.toBeInTheDocument();
    expect(screen.queryByText(/0 marks|0m|carries 0|0-mark total|0 \/ 0/)).not.toBeInTheDocument();
    expect(document.querySelector('[data-suggested]')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ cardId: card.id, marksClaimed: 0, marksAvailable: 0 }));
  });

  it('builds the reviewed reference in isolated output and rejects a missing source instruction', () => {
    const root = resolve(__dirname, '..');
    const scratch = mkdtempSync(join(tmpdir(), 'no-award-builder-'));
    const isolated = new Set(['scripts', 'scripts/markbank', 'components', 'components/MarkBank',
      'components/MarkBank/cards', 'components/MarkBank/cards/arabic']);
    const copy = new Set(['scripts/markbank/build-deck.mjs', 'components/MarkBank/cards/sizes.json',
      'scripts/markbank/card-corrections.json', 'scripts/markbank/card-source-bindings.json']);
    const mount = (relative: string) => {
      mkdirSync(join(scratch, relative), { recursive: true });
      for (const entry of readdirSync(join(root, relative))) {
        if (['.git', 'node_modules', 'examiner-reports', 'tmp'].includes(entry)) continue;
        const path = relative ? `${relative}/${entry}` : entry;
        if (path === 'components/MarkBank/cards/arabic') mkdirSync(join(scratch, path));
        else if (isolated.has(path)) mount(path);
        else if (copy.has(path)) copyFileSync(join(root, path), join(scratch, path));
        else symlinkSync(join(root, path), join(scratch, path));
      }
    };
    const protectedPaths = ['components/MarkBank/cards/arabic/higher.ts',
      'components/MarkBank/cards/arabic/ordinary.ts', 'components/MarkBank/cards/sizes.json'];
    const before = protectedPaths.map(path => readFileSync(join(root, path), 'utf8'));
    try {
      mount('');
      // This fixture contains one unreleased question, not the live subject
      // catalogue to which existing corrections and bindings apply.
      writeFileSync(join(scratch, 'scripts/markbank/card-corrections.json'), '{}');
      writeFileSync(join(scratch, 'scripts/markbank/card-source-bindings.json'), '{}');
      const source = join(scratch, 'examiner-reports/arabic/schemes/2012-hl.md');
      mkdirSync(join(scratch, 'examiner-reports/arabic/schemes'), { recursive: true });
      // Exact reviewed excerpt tests tracing/serialization; this does not stand
      // in for the source owner's complete scheme or card-release acceptance.
      writeFileSync(source, `${card.noAward!.sourceText}\n${card.rows[0].verbatim}\n`);
      writeFileSync(join(scratch, 'cards.json'), JSON.stringify([card]));
      const build = () => spawnSync(process.execPath,
        [join(scratch, 'scripts/markbank/build-deck.mjs'), join(scratch, 'cards.json')],
        { cwd: scratch, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
      const built = build();
      expect(built.error).toBeUndefined();
      expect(built.status, built.stderr).toBe(0);
      expect(built.stderr).toContain('built 1 cards, dropped 0');
      const output = readFileSync(join(scratch, protectedPaths[0]), 'utf8');
      expect(output).toContain(`noAward: ${JSON.stringify(card.noAward)}`);
      expect(output).toContain('answerPresentation: "reference"');
      expect(output).toContain(card.rows[0].verbatim);
      writeFileSync(source, card.rows[0].verbatim);
      const missing = build();
      expect(missing.stderr).toContain('explicit no-award instruction is not found in the scheme');
      expect(readFileSync(join(scratch, protectedPaths[0]), 'utf8')).not.toContain(`id: "${card.id}"`);
    } finally { rmSync(scratch, { recursive: true, force: true }); }
    expect(protectedPaths.map(path => readFileSync(join(root, path), 'utf8'))).toEqual(before);
  });
});
