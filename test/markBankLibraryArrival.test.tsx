import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeAll, expect, it, vi } from 'vitest';
import MarkBankLibrary, { type LibraryPage } from '../components/MarkBank/MarkBankLibrary';
import { markBankCurriculumMenu } from '../components/MarkBank/curriculumMenu';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import type { SecCard } from '../types/markBank';

const realMatchMedia = window.matchMedia;
afterEach(() => { cleanup(); window.matchMedia = realMatchMedia; });
let cards: SecCard[];
beforeAll(async () => {
  await loadAtlasModel('japanese');
  cards = (await loadCards('japanese', 'higher')).filter(card => !card.audioMaterial);
});

const EMPTY = 'No questions are available for this topic in the current corpus.';

// The fault this guards (main, #463): the library chose its topic when it mounted, before the questions
// had arrived, and froze on Japanese's first topic, which has none. In the design system's library
// (Structure A, 24 Nov 2026) a topic shows beside its strand's list on a laptop; the one shown when none
// is named is worked out from the questions that have arrived, and a topic the student picks is kept.
it('opens a populated topic when questions arrive, while preserving later student choices', () => {
  window.matchMedia = ((query: string) => ({ matches: true, media: query, addEventListener: vi.fn(), removeEventListener: vi.fn() })) as unknown as typeof window.matchMedia;
  const menu = markBankCurriculumMenu('japanese', 'higher', undefined, cards);
  const strand = menu.strands.find(item => item.topics.some(topic => /Oral Assessment/.test(topic.title)));
  if (!strand) throw new Error('Japanese has no oral exam topic');
  let pages: LibraryPage[] = [{ at: 'home' }, { at: 'strand', strandId: strand.id }];
  const props = {
    subjectId: 'japanese', level: 'higher' as const,
    state: { v: 1 as const, cards: {}, updatedAt: 0 }, now: () => Date.UTC(2026, 10, 30),
    chooseSubject: vi.fn(), chooseLevel: vi.fn(), canSelectSubject: () => true,
    onStart: vi.fn(), busy: false, error: false, onRetry: vi.fn(), online: true,
    onPagesChange: (next: LibraryPage[]) => { pages = next; },
  };
  const { rerender } = render(<MarkBankLibrary {...props} pages={pages} cards={[]} ready={false} loading />);
  rerender(<MarkBankLibrary {...props} pages={pages} cards={cards} ready loading={false} />);
  expect(screen.queryByText(EMPTY)).not.toBeInTheDocument();
  expect(screen.getByRole('button', { name: /^Practise \d+ questions?$/ })).toBeVisible();
  fireEvent.click(screen.getByRole('button', { name: /Oral Assessment/ }));
  expect(pages.at(-1)).toMatchObject({ at: 'strand', strandId: strand.id });
  rerender(<MarkBankLibrary {...props} pages={pages} cards={cards} ready loading={false} />);
  expect(screen.getByText(EMPTY)).toBeVisible();
  rerender(<MarkBankLibrary {...props} pages={pages} cards={[...cards]} ready loading={false} />);
  expect(screen.getByText(EMPTY)).toBeVisible();
});

it.each([
  ['jc-french', 'common', false],
  ['jc-english', 'higher', true],
] as const)('keeps %s practice inside the selected written section', async (subjectId, level, hasWrittenA) => {
  window.matchMedia = ((query: string) => ({ matches: true, media: query, addEventListener: vi.fn(), removeEventListener: vi.fn() })) as unknown as typeof window.matchMedia;
  await loadAtlasModel(subjectId);
  const written = (await loadCards(subjectId, level)).filter(card => !card.audioMaterial);
  const start = vi.fn();
  render(<MarkBankLibrary subjectId={subjectId} subjects={JUNIOR_SUBJECTS} level={level} cards={written}
    state={{ v: 1, cards: {}, updatedAt: 0 }} now={() => Date.UTC(2026, 11, 26)} chooseSubject={vi.fn()} chooseLevel={vi.fn()}
    canSelectSubject={() => true} onStart={start} busy={false} error={false} onRetry={vi.fn()} online ready loading={false} />);
  fireEvent.click(screen.getByRole('button', { name: /Paper section.*All sections/ }));
  expect(!!screen.queryByRole('menuitemradio', { name: 'Section A' })).toBe(hasWrittenA);
  fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Section C' }));
  fireEvent.click(screen.getByRole('button', { name: /^Practise \d/ }));
  const queue: SecCard[] = start.mock.calls[0][1];
  expect(queue.length).toBeGreaterThan(0);
  expect(queue.every(card => card.section === 'C')).toBe(true);
});
