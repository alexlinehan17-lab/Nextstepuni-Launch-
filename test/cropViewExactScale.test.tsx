import React from 'react';
import { cleanup, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { PDFDocumentProxy } from 'pdfjs-dist';
import CropView from '../components/PaperTrail/CropView';
import type { PaperAnswerSeg } from '../types/paperTrail';

afterEach(() => { cleanup(); vi.restoreAllMocks(); });
const exact: PaperAnswerSeg[] = [{ p: 18, r: [0.2, 0.1, 0.22, 0.13] }, { p: 18, r: [0.3, 0.1, 0.5, 0.13] }];
function documentFixture() {
  const paint = vi.fn().mockReturnValue({ promise: Promise.resolve(), cancel: vi.fn() });
  const page = { rotate: 0, getViewport: ({ scale }: { scale: number }) => ({ width: 600 * scale, height: 800 * scale }), render: paint, cleanup: vi.fn() };
  return { pdf: { getPage: vi.fn().mockResolvedValue(page) } as unknown as PDFDocumentProxy, paint };
}

describe('exact source fragments keep their native scale and complete bounds', () => {
  it('keeps a tiny mark glyph and its separate name readable without trimming or broadening either region', async () => {
    const { pdf, paint } = documentFixture();
    const result = render(<CropView pdf={pdf} region={exact} maxScale={1.75} />);
    await waitFor(() => expect(screen.getAllByRole('img')).toHaveLength(2));
    const images = screen.getAllByRole('img') as HTMLCanvasElement[];
    expect(images[0].width).toBeLessThanOrEqual(21);
    expect(images[0].height).toBe(42);
    expect(images[1].width).toBe(210);
    expect(images[1].height).toBe(42);
    expect(paint.mock.calls[0][0].transform).toEqual([1, 0, 0, 1, -210, -140]);
    expect(paint.mock.calls[1][0].transform).toEqual([1, 0, 0, 1, -315, -140]);
    // The modal widens its host and explicitly raises the native-scale cap.
    result.rerender(<CropView pdf={pdf} region={exact} maxScale={3.5} />);
    await waitFor(() => expect((screen.getAllByRole('img')[0] as HTMLCanvasElement).height).toBe(84));
    expect(paint.mock.calls.at(-2)![0].transform).toEqual([1, 0, 0, 1, -420, -280]);
  });

  it('retains existing width fitting for callers without an exact-region cap', async () => {
    const { pdf } = documentFixture();
    render(<CropView pdf={pdf} region={exact.slice(0, 1)} />);
    const image = await screen.findByRole('img') as HTMLCanvasElement;
    expect(image.width).toBe(320);
    expect(image.height).toBeGreaterThan(600);
  });

  it('continues fitting a full-width page within a phone panel', async () => {
    const { pdf } = documentFixture();
    render(<CropView pdf={pdf} region={[{ p: 18, r: [0, 0, 1, 1] }]} maxScale={1.75} />);
    const image = await screen.findByRole('img') as HTMLCanvasElement;
    expect(image.width).toBe(320);
    expect(image.height).toBe(426);
  });
});
