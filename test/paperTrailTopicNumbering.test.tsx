import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterAll, afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import Viewer from '../components/PaperTrail/Viewer';
import { PAPER_TOPIC_TAGS } from '../data/paperTrail/topicTags';
import type * as PdfjsLoader from '../components/PaperTrail/pdfjsLoader';

vi.mock('../components/PaperTrail/pdfjsLoader', async importOriginal => {
  const real = await importOriginal<typeof PdfjsLoader>();
  const page = {
    getViewport: ({ scale }: { scale: number }) => ({ width: 1000 * scale, height: 1414 * scale }),
    render: () => ({ promise: Promise.resolve(), cancel: () => {} }),
    cleanup: () => {},
  };
  const doc = { numPages: 1, getPage: () => Promise.resolve(page), destroy: () => Promise.resolve() };
  return { ...real, loadPdfjs: () => Promise.resolve({
    version: 'test', getDocument: () => ({ promise: Promise.resolve(doc), destroy: () => Promise.resolve() }),
  }) };
});
vi.mock('../components/PaperTrail/pdfCache', () => ({ fetchPdfCached: () => Promise.resolve(new ArrayBuffer(8)) }));

const scrollToDescriptor = Object.getOwnPropertyDescriptor(Element.prototype, 'scrollTo');
beforeAll(() => Object.defineProperty(Element.prototype, 'scrollTo', { configurable: true, value: () => {} }));
afterAll(() => {
  if (scrollToDescriptor) Object.defineProperty(Element.prototype, 'scrollTo', scrollToDescriptor);
  else delete (Element.prototype as unknown as Record<string, unknown>).scrollTo;
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); vi.restoreAllMocks(); localStorage.clear(); });

function mockQuestion(n: string, topicN?: string) {
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue(null);
  vi.stubGlobal('fetch', vi.fn(() => Promise.resolve({ ok: true, json: () => Promise.resolve({ v: 1, q: [
    { n, topicN, label: 'Selected task', pP: 1, pY: [0.2, 0.6], sP: 1, sY: [0.2, 0.6], mode: 'crop' },
  ] }) })));
}

describe('full-paper reading parts retain their containing Atlas question', () => {
  it.each([
    ['bio-1-4', 'genetic inheritance'],
    ['biology-higher-new-course-14-information-of-life-genetic-inheritance', 'genetic inheritance'],
    ['bio-1-2', 'biomolecules'],
  ])('keeps the selected part of a mixed question opened from %s', async (focusTopicId, expected) => {
    mockQuestion('13');
    const topics = PAPER_TOPIC_TAGS.find(t => t.subjectId === 'biology' && t.year === 2026 && t.fileid === 'LC025ALP040EV.pdf')!;
    const jump = vi.fn();
    render(<Viewer title="Biology" paper={{ url: '/paper.pdf', label: 'Paper', bytes: 8 }} topics={topics}
      answersUrl="/answers.json" focusQuestion="13" focusTopicId={focusTopicId} onCrossYear={jump} onClose={() => {}} />);
    fireEvent.click(await screen.findByRole('button', { name: new RegExp(`^Explore .*${expected} across years$`, 'i') }));
    const list = await screen.findByRole('list', { name: /across the years$/ });
    expect(within(list).getByText('you’re here').closest('li')).toHaveTextContent(/2026\s*HL .*Question 13\s*you’re here/);
    fireEvent.click(within(list).getAllByRole('button')[0]);
    expect(jump).toHaveBeenCalledWith(expect.objectContaining({ focusTopicId: expected === 'biomolecules' ? 'bio-1-2' : 'bio-1-4' }));
  });

  it('opens the current topic for a moved question and keeps the printed row selected', async () => {
    mockQuestion('1');
    const topics = PAPER_TOPIC_TAGS.find(t => t.subjectId === 'arabic' && t.year === 2026 && t.fileid === 'LC059ALP000EV.pdf')!;
    expect(topics.q.find(t => t.n === '1')?.primary).toBe('arabic-7-0');
    render(<Viewer title="Arabic" paper={{ url: '/paper.pdf', label: 'Paper', bytes: 8 }}
      topics={topics} answersUrl="/answers.json" focusQuestion="1" onClose={() => {}} />);
    fireEvent.click(await screen.findByRole('button', { name: 'Explore Reception across years' }));
    const list = await screen.findByRole('list', { name: 'Reception across the years' });
    expect(within(list).getByText('you’re here').closest('li')).toHaveTextContent(/2026\s*HL .*Question 1\s*you’re here/);
  });

  it.each([
    { n: '3', topicN: '1', expected: '1' },
    { n: '22', topicN: '3', expected: '3' },
    { n: '3', topicN: undefined, expected: '3' },
  ])('links full-paper $n to Atlas $expected, including its current-row marker', async ({ n, topicN, expected }) => {
    mockQuestion(n, topicN);
    const topics = PAPER_TOPIC_TAGS.find(t => t.subjectId === 'lithuanian' && t.year === 2025 && t.fileid === 'LC550ALP000IV.pdf')!;
    render(<Viewer title="Lithuanian" paper={{ url: '/paper.pdf', label: 'Paper', bytes: 8 }}
      topics={topics} answersUrl="/answers.json" focusQuestion={n} onClose={() => {}} />);
    const explore = await screen.findByRole('button', { name: /^Explore .* across years$/ });
    fireEvent.click(explore);
    // The design system's viewer opens the topic in its sheet: the sittings are a list named "... across the
    // years", and the sitting you are on is a row that cannot be pressed, marked "you're here".
    const sittings = await screen.findByRole('list', { name: /across the years$/ });
    const here = within(sittings).getAllByText('you’re here');
    expect(here).toHaveLength(1);
    const current = here[0].closest('li')!;
    expect(current).toHaveTextContent(new RegExp(`2025\\s*HL · Gaeilge · Question ${expected}\\s*you’re here`));
    expect(within(current).queryByRole('button')).toBeNull();
  });
});
