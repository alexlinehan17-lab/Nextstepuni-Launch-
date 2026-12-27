import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/chemistry/ordinary';
import { CARDS as HIGHER } from '../components/MarkBank/cards/chemistry/higher';
import type { SecQuestionCard } from '../types/markBank';
import evidence from '../scripts/markbank/audit-20261130/chemistry-strong-base.json';
import soapEvidence from '../scripts/markbank/audit-20261130/chemistry-soap.json';
import primaryEvidence from '../scripts/markbank/audit-20261130/chemistry-primary-standard.json';
import kcEvidence from '../scripts/markbank/audit-20261130/chemistry-kc.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = CARDS.find(c => c.id === evidence.cardId) as SecQuestionCard;

describe('Chemistry equilibrium expression stays with the revealed answer', () => {
  it('keeps the complete equation and own ask before reveal, with a focussed original fraction afterwards', async () => {
    const kc = CARDS.find(c => c.id === kcEvidence.cardId) as SecQuestionCard;
    expect(kc.questionText).toBe(kcEvidence.authoredBefore.questionText);
    expect(kc.stem).toBe(kcEvidence.authoredBefore.stem);
    expect(kc.rows.map(row => [row.id, row.verbatim, row.marks])).toEqual(kcEvidence.authoredBefore.rows.map(row => [row.id, row.verbatim, row.marks]));
    expect(kc.totalMarks).toBe(6);
    expect(kc.figure?.solution).toBe(true);
    expect(kc.figure?.src).toBe('/exam-figures/chemistry/markbank/chemistry-2015-OL-scheme-q11b-kc-fraction.png');
    expect(kc.sourceMaterial?.regions).toEqual(kcEvidence.regions.slice(0, 2).map(region => region.region));
    const onGrade = vi.fn();
    render(<SessionScreen cards={[kc]} subjectLabel="Chemistry" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    const summary = await screen.findByText('Read this printed content as text');
    expect(summary.closest('details')).toHaveAttribute('open');
    expect(summary.closest('details')?.textContent).toContain('N₂ + 3H₂ ⇌ 2NH₃');
    expect(summary.closest('details')?.textContent).not.toContain('What effect would an increase in pressure');
    expect(screen.queryByRole('img', { name: kc.figure!.alt })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    await waitFor(() => expect(screen.getByRole('img', { name: kc.figure!.alt })).toBeVisible());
    fireEvent.click(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => expect(screen.getAllByTestId('original-region').some(el => el.textContent === JSON.stringify([kcEvidence.regions[3].region]))).toBe(true));
    fireEvent.click(screen.getByRole('button', { name: 'Close marking scheme' }));
    expect(screen.queryByText(/which its text cannot carry/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Write the equilibrium constant/ }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: kc.id, grade: 'got', marksClaimed: 6, marksAvailable: 6 });
  });
});

describe('Chemistry primary-standard question remains readable with original emphasis', () => {
  const primary = HIGHER.find(c => c.id === primaryEvidence.cardId) as SecQuestionCard;
  it('preserves the original task and five-mark total with its readable exact source', async () => {
    expect(primary.questionText).toBe(primaryEvidence.authoredBefore.questionText);
    expect(primary.stem).toBe(primaryEvidence.authoredBefore.stem);
    expect(primary.totalMarks).toBe(5);
    expect(primary.tariffModel).toEqual({ kind: 'fixed' });
    expect(primary.rows[0].group?.options).toEqual(primaryEvidence.authoredBefore.rows.map(row => row.verbatim));
    expect(primary.questionFigure).toBeUndefined();
    expect(primary.sourceMaterial?.regions).toEqual([primaryEvidence.regions[0].region]);
    render(<SessionScreen cards={[primary]} subjectLabel="Chemistry" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    const summary = await screen.findByText('Read this printed content as text');
    expect(summary.closest('details')).toHaveAttribute('open');
    const reading = summary.closest('details')!;
    expect(within(reading).getByText('primary standard').tagName).toBe('U');
    expect(reading.textContent).toContain('2HCl + Na₂CO₃ → 2NaCl + H₂O + CO₂');
    expect(reading.textContent).toContain('(a) Explain the underlined term. (5)');
    expect(reading.textContent).not.toContain('Describe how the student');
    // Retired unpriced claims cannot acquire the new point-group meaning.
    expect(marksClaimed(primary, { 'r-1': 'yes' })).toBe(0);
    expect(marksClaimed(primary, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(0);
  });

  it('awards either source group three marks and both five without multiplying its alternatives', () => {
    expect(primary.rows).toHaveLength(1);
    expect(primary.rows[0].group?.options).toHaveLength(2);
    expect(primary.rows[0].group?.perOptionSteps).toEqual([3, 2]);
    const onGrade = vi.fn();
    render(<SessionScreen cards={[primary]} subjectLabel="Chemistry" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const [definition, property] = primaryEvidence.authoredBefore.rows.map(row => row.verbatim);
    fireEvent.click(screen.getByRole('button', { name: property }));
    expect(screen.getByText(/You claimed 3 of 5 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: property }));
    fireEvent.click(screen.getByRole('button', { name: definition }));
    expect(screen.getByText(/You claimed 3 of 5 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: property }));
    expect(screen.getByText(/You claimed 5 of 5 marks/)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'pure' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Other valid answer/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: primary.id, grade: 'got', marksClaimed: 5, marksAvailable: 5 });
  });
});

describe('Chemistry 2024 strong-base definitions are alternative complete routes', () => {
  it('preserves the published task and two three-mark units in each definition', () => {
    expect(card.questionText).toBe(evidence.authoredBefore.questionText);
    expect(card.totalMarks).toBe(6);
    expect(card.tariffModel).toEqual({ kind: 'fixed' });
    expect(card.topicId).toBe(evidence.authoredBefore.topicId);
    expect(card.rows.map(r => [r.verbatim, r.marks, r.route])).toEqual([
      ['good tendency to', 3, 'a'], ['accept H⁺', 3, 'a'],
      ['fully dissociates (in water)', 3, 'b'], ['to produce OH⁻', 3, 'b'],
    ]);
  });

  it('awards each complete definition once and cannot combine incompatible halves or stale claims', () => {
    const [a, b, c, d] = card.rows.map(r => r.id);
    expect(marksClaimed(card, {})).toBe(0);
    for (const id of [a, b, c, d]) expect(marksClaimed(card, { [id]: 'yes' })).toBe(3);
    expect(marksClaimed(card, { [a]: 'yes', [b]: 'yes' })).toBe(6);
    expect(marksClaimed(card, { [c]: 'yes', [d]: 'yes' })).toBe(6);
    expect(marksClaimed(card, { [a]: 'yes', [d]: 'yes' })).toBe(3);
    expect(marksClaimed(card, { [b]: 'yes', [c]: 'yes' })).toBe(3);
    expect(marksClaimed(card, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(0);
    expect(marksClaimed(card, Object.fromEntries(card.rows.map(r => [r.id, 'yes'])))).toBe(6);
  });

  it('locks the competing definition and records only the selected six-mark route', () => {
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Chemistry" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByText('ORIGINAL MARKING GUIDANCE')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /good tendency to/ }));
    expect(screen.getByRole('button', { name: /to produce OH⁻/ })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: 'Select all in Route B' }));
    expect(screen.getByRole('button', { name: /accept H⁺/ })).toHaveAttribute('aria-pressed', 'false');
    expect(screen.getByRole('button', { name: /to produce OH⁻/ })).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 6, marksAvailable: 6 });
  });

  it('opens only the own question and reveals only its exact scheme region', async () => {
    expect(card.sourceMaterial?.regions).toEqual([evidence.regions[0].region]);
    expect(card.additionalSourceMaterials?.[0].regions).toEqual([evidence.regions[1].region]);
    render(<SessionScreen cards={[card]} subjectLabel="Chemistry" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Read OFFICIAL SOURCE/ }));
    expect(await screen.findByTestId('original-region')).toHaveTextContent(JSON.stringify([evidence.regions[0].region]));
    fireEvent.click(screen.getByRole('button', { name: 'Close source text' }));
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    await waitFor(() => expect(screen.getAllByTestId('original-region').some(el => el.textContent === JSON.stringify([evidence.regions[1].region]))).toBe(true));
  });
});

describe('Chemistry soap practice preserves conflicting original guidance without an invented score', () => {
  const soap = HIGHER.find(c => c.id === soapEvidence.cardId) as SecQuestionCard;
  it('retains the complete task, fifteen-mark total and every answer in its own four-part structure', () => {
    expect(soap.questionText.replace(/\s+/g, ' ')).toBe(soapEvidence.authoredBefore.questionText);
    expect(soap.stem).toBe(soapEvidence.authoredBefore.stem);
    expect(soap.totalMarks).toBe(15);
    expect(soap.tariffModel).toEqual({ kind: 'questionTotal' });
    expect(soap.answerPresentation).toBe('reference');
    expect(soap.rows).toHaveLength(4);
    expect(soap.rows[3].verbatim).toBe('reference to using brine //\nreference to filtration');
    expect(soap.rows.every(row => row.marks === null)).toBe(true);
    expect(soap.sourceMaterial?.regions).toEqual([soapEvidence.regions[0].region]);
    expect(soap.additionalSourceMaterials?.map(source => source.regions)).toEqual([
      [soapEvidence.regions[1].region], [soapEvidence.regions[2].region],
    ]);
    expect(marksClaimed(soap, Object.fromEntries(soapEvidence.retiredRowIds.map(id => [id, 'yes'])))).toBe(0);
    expect(marksClaimed(soap, Object.fromEntries(soap.rows.map(row => [row.id, 'yes'])))).toBe(0);
  });

  it('reveals original guidance without mark controls and records only the student’s confidence', async () => {
    const onGrade = vi.fn();
    render(<SessionScreen cards={[soap]} subjectLabel="Chemistry" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByText('ORIGINAL MARKING GUIDANCE')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const guide = screen.getByRole('region', { name: 'Published answer guidance' });
    expect(within(guide).queryAllByRole('button')).toHaveLength(0);
    expect(within(guide).getByText(/reference to using brine.*reference to filtration/s)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Select all|Select full marks/ })).not.toBeInTheDocument();
    expect(screen.getByText(/Marks are not calculated for this task/)).toBeInTheDocument();
    expect(screen.queryByText(/15-mark scale/)).not.toBeInTheDocument();
    await waitFor(() => expect(screen.getAllByTestId('original-region').some(el => el.textContent === JSON.stringify([soapEvidence.regions[1].region]))).toBe(true));
    fireEvent.click(screen.getByRole('button', { name: 'Shaky' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: soap.id, grade: 'shaky', marksClaimed: 0, marksAvailable: 0 });
  });
});

describe('Chemistry printed awards and conditions', () => {
  const decks = [...HIGHER, ...CARDS];
  const question = (id: string) => decks.find(c => c.id === `chem-${id}`) as SecQuestionCard;

  it('counts the 2023 deferred answer or its working once and prices four separate entries', () => {
    const d = question('2023-hl-deferred-q4-d');
    expect(d.totalMarks).toBe(6);
    expect(marksClaimed(d, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(6);
    expect(marksClaimed(d, { 'r-2': 'yes', 'r-3': 'yes' })).toBe(4);
    expect(marksClaimed(d, { 'r-2': 'yes', 'r-3': 'yes', 'r-4': 'yes' })).toBe(6);
    const b = question('2023-hl-deferred-q5-b');
    expect(b.totalMarks).toBe(12);
    expect(b.rows[0].permittedMarks).toEqual([0, 3, 6, 9, 12]);
    expect(marksClaimed(b, { 'r-1': 9 })).toBe(9);
    expect(marksClaimed(b, { 'r-1': 10 })).toBe(0);
    expect(question('2023-hl-deferred-q4-c').rows[0].contextNote).toContain('²⁰⁴₈₂Pb');
  });

  it('keeps the calculation methods and alternative awards separate', () => {
    const ph = question('2022-hl-deferred-q11-c-iv');
    expect(marksClaimed(ph, { 'r-result': 'yes' })).toBe(6);
    expect(marksClaimed(ph, { 'r-1': 'yes', 'r-alt-2': 'yes' })).toBe(3);
    expect(marksClaimed(ph, { 'r-alt-1': 'yes', 'r-alt-2': 'yes' })).toBe(6);
    const radical = question('2017-hl-q11-c-b-i');
    expect(marksClaimed(radical, { 'r-short': 'yes' })).toBe(5);
    expect(marksClaimed(radical, { 'r-2': 'yes', 'r-short': 'yes' })).toBe(4);
    const halogens = question('2018-hl-q4-g');
    expect(marksClaimed(halogens, { 'r-1': 3, 'r-2': 'yes' })).toBe(3);
    expect(marksClaimed(halogens, { 'r-2': 'yes', 'r-3': 'yes' })).toBe(6);
    const chromatography = question('2016-ol-q10-a');
    expect(chromatography.rows.map(r => r.route)).toEqual(['a', 'b', 'c']);
    expect(marksClaimed(chromatography, {}, { 'r-1': [0, 1], 'r-2': [0, 1] })).toBe(9);
  });

  it('retains the drawing instruction and the safety criterion under the printed joint tariffs', () => {
    expect(question('2022-ol-deferred-q6-c-i-iii').rows[0]).toMatchObject({
      verbatim: '(i) DRAW:', contextNote: '[Hs and Cs need not be explicitly shown.]', marks: null,
    });
    expect(question('2026-ol-q1-a-i-v').rows[3].verbatim).toMatch(/one appropriate safety/);
    expect(question('2024-hl-q8-c-iii').figure?.alt).toContain('Q8(c)(iii)');
  });

  it('enforces only the printed prerequisite, including a menu and both columns of the table', () => {
    const ester = question('2017-hl-q8-e');
    expect(marksClaimed(ester, {}, { 'identify-a': [0, 1] })).toBe(0);
    expect(marksClaimed(ester, { 'ester-a': 'yes' }, { 'identify-b': [0, 1] })).toBe(6);
    expect(marksClaimed(ester, { 'ester-b': 'yes' }, { 'identify-b': [0, 1] })).toBe(11);
    const colour = question('2012-hl-q1-d');
    expect(marksClaimed(colour, { 'before-b': 'yes', 'after-b': 'yes' })).toBe(0);
    expect(marksClaimed(colour, { 'indicator-b': 'yes', 'before-b': 'yes', 'after-b': 'yes' })).toBe(9);
    const edta = question('2022-hl-deferred-q9-a-ii');
    expect(marksClaimed(edta, { 'r-2': 'yes', 'r-3': 'yes' })).toBe(3);
    expect(marksClaimed(edta, { 'r-2': 'yes', 'r-4': 'yes' })).toBe(6);
    expect(question('2017-hl-q7-e').rows[1].dependsOn).toBeUndefined();
  });

  it('drops the justification when the student withdraws its prerequisite', () => {
    const kc = question('2022-hl-deferred-q7-f-i');
    expect(marksClaimed(kc, { 'r-2': 'yes' })).toBe(0);
    expect(marksClaimed(kc, { 'r-1': 0, 'r-2': 'yes' })).toBe(0);
    render(<SessionScreen cards={[kc]} subjectLabel="Chemistry" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const answer = screen.getByRole('button', { name: /Kc decreases/i });
    const justify = screen.getByRole('button', { name: /increased temperature favours/i });
    expect(justify).toBeDisabled();
    fireEvent.click(answer);
    fireEvent.click(justify);
    expect(screen.getByText(/You claimed 6 of 6 marks/)).toBeInTheDocument();
    fireEvent.click(answer);
    expect(justify).toBeDisabled();
    fireEvent.click(answer);
    expect(justify).toHaveAttribute('aria-pressed', 'false');
    expect(screen.getByText(/You claimed 3 of 6 marks/)).toBeInTheDocument();
  });
});
