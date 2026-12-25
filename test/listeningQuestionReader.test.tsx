import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/russian/higher';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import { paperStoragePath, paperUrl } from '../components/PaperTrail/storage';

// These test the page around a recording or video that loaded, or failed to; one with no copy in the app has its own tests.
vi.mock('../components/MarkBank/audioStorage', async original => ({ ...await original<object>(), playsInApp: () => true }));
vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div>Original listening question</div> }));
afterEach(() => { cleanup(); vi.clearAllMocks(); });

describe('the printed listening question remains reachable without exposing a transcript', () => {
  const card = CARDS.find(candidate => candidate.id === 'ru-2010-hl-l1-1-i')!;

  it.each([false, true])('opens the exact Russian question before reveal, paper layout=%s', async paperLayout => {
    expect(card.sourceMaterial?.kind).toBe('source-question');
    expect(card.sourceMaterial?.pages).toEqual([2]);
    const { baseElement } = render(<SessionScreen cards={[card]} paperLayout={paperLayout} subjectLabel="Russian"
      onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(baseElement.querySelectorAll('audio')).toHaveLength(1);
    expect(screen.getByText(card.questionText)).toBeVisible();
    fireEvent.click(screen.getByRole('button', { name: /2010 Higher Russian — L1/ }));
    await screen.findByText('Original listening question');
    expect(screen.getByText('PDF page 2')).toBeVisible();
    const url = paperUrl(paperStoragePath('lc', 'russian', 2010, 'paper', `${card.paperFileid}.pdf`));
    expect(vaultPdf).toHaveBeenCalledWith(url);
    expect(screen.getByRole('link', { name: 'Open the original paper' })).toHaveAttribute('href', `${url}#page=2`);
  });

  it('does not expose an additional transcript or scheme with the safe question reader', () => {
    // Synthetic extra sources exercise the boundary; no examination data is changed.
    const fixture = { ...card, additionalSourceMaterials: [
      { ...card.sourceMaterial!, kind: 'source-text' as const, label: 'Transcript fixture', title: 'Transcript fixture' },
      { ...card.sourceMaterial!, kind: 'marking-scheme' as const, label: 'Scheme fixture', title: 'Scheme fixture' },
    ] };
    render(<SessionScreen cards={[fixture]} subjectLabel="Russian"
      onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.getByRole('button', { name: /2010 Higher Russian — L1/ })).toBeVisible();
    expect(screen.queryByRole('button', { name: /Transcript fixture|Scheme fixture/ })).not.toBeInTheDocument();
  });
});
