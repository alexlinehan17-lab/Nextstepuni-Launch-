import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { CARDS as HIGHER } from '../components/MarkBank/cards/music/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/music/ordinary';
import SessionScreen from '../components/MarkBank/SessionScreen';
import StudioSitting from '../components/ListeningStudio/StudioSitting';
import { listeningSittings } from '../components/ListeningStudio/model';
import { figureUrl } from '../utils/figureUrl';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/MarkBank/SourceMaterialReader', () => ({ default: () => null }));
const affected = [...HIGHER, ...ORDINARY].filter(card => card.audioMaterial && card.figure?.solution);
const example = affected.find(card => card.id === 'mus-2025-hl-l-q5-a-d')!;
beforeEach(() => {
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue();
  vi.spyOn(HTMLMediaElement.prototype, 'pause').mockImplementation(() => {});
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); });

describe('solution figures in Listening Studio', () => {
  it('reveals the time-signature notation only for marking and supports enlarged inspection', async () => {
    const sitting = listeningSittings([example])[0];
    const grade = vi.fn();
    render(<StudioSitting subjectLabel="Music" sittingLabel={sitting.title} section={sitting.sections[0]} onGrade={grade} onClose={vi.fn()} />);
    expect(screen.queryByAltText(example.figure!.alt)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Mark my answers' }));
    const image = await screen.findByAltText(example.figure!.alt);
    expect(image).toHaveAttribute('src', figureUrl(example.figure!.src));
    expect(screen.getAllByAltText(example.figure!.alt)).toHaveLength(1);
    const figure = image.closest('figure')!;
    expect(within(figure).getByText(example.figure!.attribution)).toBeInTheDocument();
    fireEvent.click(within(figure).getByRole('button', { name: 'Enlarge: Marking scheme' }));
    const viewer = screen.getByRole('dialog', { name: 'Marking scheme, enlarged' });
    fireEvent.click(within(viewer).getByRole('button', { name: 'Zoom in' }));
    expect(within(viewer).getByRole('button', { name: /Zoomed to 150%/ })).toBeInTheDocument();
    fireEvent.click(within(viewer).getByRole('button', { name: 'Close enlarged figure' }));
    fireEvent.click(screen.getByRole('button', { name: 'Back to my answers' }));
    expect(screen.queryByAltText(example.figure!.alt)).not.toBeInTheDocument();
    expect(grade).not.toHaveBeenCalled();
  });

  it('covers the 132 existing and eight deferred listening solution figures', () => {
    const deferred = affected.filter(card => card.id.includes('-deferred-'));
    expect(affected.filter(card => !card.id.includes('-deferred-'))).toHaveLength(132);
    expect(deferred.map(card => card.id).sort()).toEqual([
      'mus-2022-hl-deferred-l-q1-c',
      'mus-2022-hl-deferred-l-q5-a-c',
      'mus-2022-hl-deferred-l-q6-a',
      'mus-2023-hl-deferred-l-q1-j',
      'mus-2023-hl-deferred-l-q2-a',
      'mus-2023-hl-deferred-l-q4-d',
      'mus-2023-hl-deferred-l-q5-a-a',
      'mus-2023-hl-deferred-l-q6-c',
    ]);
    expect(new Set(affected.map(card => card.id)).size).toBe(140);
  });

  it.each(affected)('$id exposes its own complete solution crop once in embedded marking', card => {
    render(<SessionScreen cards={[card]} subjectLabel="Music" embedded={{ onAssessment: vi.fn() }} onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    const images = screen.getAllByAltText(card.figure!.alt);
    expect(images).toHaveLength(1);
    expect(images[0]).toHaveAttribute('src', figureUrl(card.figure!.src));
    expect(within(images[0].closest('figure')!).getByRole('button', { name: 'Enlarge: Marking scheme' })).toBeInTheDocument();
  });
});
