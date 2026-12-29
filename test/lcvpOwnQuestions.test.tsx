import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, partClaimId, reportableTotal } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/lcvp/common';
import { audioPlaybackUrl } from '../components/MarkBank/audioStorage';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import { type SecQuestionCard } from '../types/markBank';
import evidence from '../scripts/markbank/audit-20261130/lcvp-own-questions-20261202.json';

// These test the page around a recording or video that loaded, or failed to; one with no copy in the app has its own tests.
vi.mock('../components/MarkBank/audioStorage', async original => ({ ...await original<object>(), playsInApp: () => true }));
vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="own-source-region">{JSON.stringify(region)}</div> }));
afterEach(() => { cleanup(); vi.mocked(vaultPdf).mockClear(); });
const getCard = (id: string) => {
  const card = CARDS.find(candidate => candidate.id === id);
  if (!card || card.kind !== 'question') throw new Error(id);
  return card as SecQuestionCard;
};
const show = (card: SecQuestionCard, grade = vi.fn()) => {
  const result = render(<SessionScreen cards={[card]} subjectLabel="Link Modules" onGrade={grade} onFinish={vi.fn()} onExit={vi.fn()} />);
  const video = result.container.querySelector('video') ?? document.querySelector('video');
  if (video) fireEvent.canPlay(video);
  return result;
};

describe('LCVP own-source readers and published response allocations', () => {
  it.each(evidence.cards)('$cardId preserves its original identity, question, tariff and media', item => {
    const card = getCard(item.cardId), old = item.authoredBefore;
    for (const key of ['id', 'questionText', 'totalMarks', 'tariffModel', 'topicId', 'conceptId', 'videoMaterial'] as const)
      expect(card[key], key).toEqual(old[key as keyof typeof old]);
    expect(card.rows.map(row => [row.id, row.marks, row.group, row.parts, row.permittedMarks]))
      .toEqual(old.rows.map(row => [row.id, row.marks, 'group' in row ? row.group : undefined, 'parts' in row ? row.parts : undefined, 'permittedMarks' in row ? row.permittedMarks : undefined]));
  });

  it('keeps the complete six-paragraph case inline after the question without opening the paper', async () => {
    const card = getCard('lcvp-2020-cl-b1');
    const original = evidence.cards.find(item => item.cardId === card.id)!.authoredBefore;
    expect(card.stem).toBeUndefined();
    const caseText = card.sourceMaterial!.transcripts!['9'];
    expect(caseText.split('\n\n')).toHaveLength(7);
    expect(caseText.replace(/\s+/g, ' ')).toBe(original.stem);
    show(card);
    expect(screen.getByText(/Explain three of the following terms/)).toBeInTheDocument();
    const reading = await screen.findByText(/In June 2019, the Government/);
    expect(reading.closest('details')).toHaveAttribute('open');
    expect(reading).toHaveTextContent('Initially, he decided that he would set up as a sole-trader');
    expect(screen.getByText(/Explain three of the following terms/).compareDocumentPosition(reading) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Enlarge printed pages' }));
    await waitFor(() => expect(screen.getAllByTestId('own-source-region').map(el => el.textContent)).toEqual([JSON.stringify(card.sourceMaterial!.regions), JSON.stringify(card.sourceMaterial!.regions)]));
    expect(screen.getByText('PDF page 9')).toBeInTheDocument();
  });

  it.each(['lcvp-2020-cl-b1', 'lcvp-2021-cl-c6d'])('%s shows the complete original models as separate paragraphs', id => {
    const card = getCard(id);
    const note = card.rows[0].printedAnswer!;
    expect(note.split('\n\n')).toHaveLength(card.year === 2020 ? 4 : 9);
    expect(note).not.toMatch(/\s\|\s|Complete original|full pool|component ladder/);
    show(card);
    expect(screen.queryByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByText(note, { normalizer: value => value })).toHaveStyle({ whiteSpace: 'pre-line' });
    expect(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).toBeInTheDocument();
    const row = card.rows[0], parts = row.parts!;
    expect(marksClaimed(card, {})).toBe(0);
    expect(marksClaimed(card, { [partClaimId(row.id!, parts[0].id)]: 1 })).toBe(1);
    expect(marksClaimed(card, Object.fromEntries(parts.map(part => [partClaimId(row.id!, part.id), part.marks])))).toBe(card.totalMarks);
  });

  it('shows the historical universal award as reference guidance without awarding practice marks', () => {
    const card = getCard('lcvp-2023-cl-a6'), grade = vi.fn();
    expect(card.answerPresentation).toBe('reference');
    expect(marksClaimed(card, Object.fromEntries(card.rows.map(row => [row.id!, 'yes' as const])))).toBe(0);
    expect(reportableTotal(card)).toBe(0);
    show(card, grade);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const guide = screen.getByLabelText('Published answer guidance');
    expect(guide).toHaveTextContent('Award 6 marks to all candidates');
    expect(guide).toHaveTextContent('Three valid reasons 2 x 3 marks (0/3)');
    expect(guide).toHaveTextContent('Provide a variety of tasks to broaden the experience');
    expect(within(guide).queryAllByRole('checkbox')).toHaveLength(0);
    expect(within(guide).queryAllByRole('button')).toHaveLength(0);
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(grade).toHaveBeenCalledWith(expect.objectContaining({ cardId: card.id, marksClaimed: 0, marksAvailable: 0 }));
  });

  it('keeps the 2026 three-response tariff and resolves to its already verified hosted original video', () => {
    const card = getCard('lcvp-2026-cl-a6'), row = card.rows[0];
    expect(card.videoMaterial!.canonicalUrl).toBe('https://www.examinations.ie/archive/exampapers/2026/LC462CLP031EV.mov');
    expect(audioPlaybackUrl(card.videoMaterial!)).toContain('video%2F2026%2FLC462CLP031EV.mov?alt=media');
    expect(marksClaimed(card, {}, { [row.id!]: [0] })).toBe(2);
    expect(marksClaimed(card, {}, { [row.id!]: [0, 1, 2] })).toBe(6);
    expect(marksClaimed(card, {}, { [row.id!]: [0, 0, 0] })).toBe(2);
  });

  it('does not save a confidence result when the original video cannot play', () => {
    const card = getCard('lcvp-2023-cl-a6'), grade = vi.fn(), finish = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Link Modules" onGrade={grade} onFinish={finish} onExit={vi.fn()} />);
    fireEvent.error(document.querySelector('video')!);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByLabelText('Published answer guidance')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Got it' })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Skip question' }));
    expect(grade).not.toHaveBeenCalled();
    expect(finish).toHaveBeenCalledWith([]);
  });
});
