import React from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react';
import { beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { loadAllAtlasModels } from '../components/PaperTrail/atlasModel';
import ReviseByTopic from '../components/PaperTrail/ReviseByTopic';
import { siblingsFor, topicsForSubject } from '../components/PaperTrail/topics';
import { queueTopicPractice, peekTopicPractice, clearTopicPractice } from '../utils/topicLaunch';
import { __resetVaultDeepLinkForTest } from '../components/PaperTrail/vaultDeepLink';
import parentNavigation from './fixtures/atlasCoveredParentNavigation.json';
import type { TopicSibling } from '../components/PaperTrail/topics';

const boot = vi.hoisted(() => ({ params: {} as Record<string, string> }));
vi.mock('../utils/bootParams', () => ({ getBootParam: (name: string) => boot.params[name] ?? null }));

// Keep the real topic feed and filters; rendering PDFs belongs to the reader tests.
vi.mock('../components/PaperTrail/VaultQuestionCard', () => ({
  default: ({ sibling, onOpenInPaper }: { sibling: TopicSibling; onOpenInPaper: () => void }) =>
    <button data-paper-level={sibling.level} onClick={onOpenInPaper}>Open {sibling.year} {sibling.level} {sibling.n}</button>,
}));

beforeEach(() => { boot.params = {}; __resetVaultDeepLinkForTest(); localStorage.clear(); clearTopicPractice('one'); clearTopicPractice('two'); });

// Latin is in the single model: ReviseByTopic shows its topics once the filing has loaded.
beforeAll(() => loadAllAtlasModels());

describe('topic practice launch', () => {
  // The design's year filter is the shared menu button ("Year: 2024"), not a native select (main's test read a
  // combobox). The behaviour under test is main's: the linked year survives a replayed effect, and so does the
  // year the student then picks.
  it.each([false, true])('keeps a linked year through effect replay and later user selection, strict=%s', async strict => {
    const c = parentNavigation.cases[0];
    boot.params = { subject: c.atlasId, topic: c.topicId, year: String(c.year), level: c.level, q: c.n, fileid: c.fileid };
    const props = { subjects: [{ id: c.atlasId, label: 'Accounting' }], mineIds: [], subjectLabel: () => 'Accounting', onOpenQuestion: vi.fn(), onBack: vi.fn() };
    const wrap = () => strict ? <React.StrictMode><ReviseByTopic {...props} /></React.StrictMode> : <ReviseByTopic {...props} />;
    const view = render(wrap());
    const yearMenu = () => screen.getByRole('button', { name: /^Year\b/ });
    expect(yearMenu()).toHaveAccessibleName(/Year:\s*2024/);
    expect(screen.getAllByRole('button', { name: /^Open \d/ }).every(button => button.textContent?.startsWith('Open 2024 higher '))).toBe(true);
    expect(screen.getAllByRole('button', { name: /^Open \d/ })[0]).toHaveTextContent('Open 2024 higher 1');
    fireEvent.click(yearMenu());
    fireEvent.click(await screen.findByRole('menuitemradio', { name: '2026' }));
    await act(async () => { await new Promise(resolve => setTimeout(resolve, 0)); });
    view.rerender(wrap());
    expect(yearMenu()).toHaveAccessibleName(/Year:\s*2026/);
    expect(screen.getAllByRole('button', { name: /^Open \d/ }).every(button => button.textContent?.startsWith('Open 2026 higher '))).toBe(true);
  });

  it('scopes the subject, topic and level suggestion to the student', () => {
    queueTopicPractice('one', 'latin', 'latin-1-1', 'ordinary');
    expect(peekTopicPractice('two')).toBeUndefined();
    expect(peekTopicPractice('one')).toEqual({ subjectId: 'latin', subtopicId: 'latin-1-1', level: 'ordinary' });
    clearTopicPractice('one');
    expect(peekTopicPractice('one')).toBeUndefined();
  });

  it('opens the requested level and keeps it through the full-paper round trip', () => {
    const topic = topicsForSubject('latin').find(item => {
      const levels = new Set(siblingsFor('latin', item.subtopicId).map(question => question.level));
      return levels.has('higher') && levels.has('ordinary');
    })!;
    expect(topic).toBeDefined();
    const onOpenQuestion = vi.fn();
    const props = { subjects: [{ id: 'latin', label: 'Latin' }], mineIds: ['latin'], uid: 'one', subjectLabel: () => 'Latin', onOpenQuestion, onBack: vi.fn() };
    const first = render(<ReviseByTopic {...props} restore={{ subjectId: 'latin', subtopicId: topic.subtopicId, level: 'ordinary' }} />);
    const cards = screen.getAllByRole('button', { name: /^Open \d/ });
    expect(cards.every(card => card.dataset.paperLevel === 'ordinary')).toBe(true);
    fireEvent.click(cards[0]);
    expect(onOpenQuestion.mock.calls[0][1]).toEqual({ subjectId: 'latin', subtopicId: topic.subtopicId, level: 'ordinary' });
    first.unmount();
    render(<ReviseByTopic {...props} restore={onOpenQuestion.mock.calls[0][1]} />);
    expect(screen.getAllByRole('button', { name: /^Open \d/ }).every(card => card.dataset.paperLevel === 'ordinary')).toBe(true);
  });
});

it('can narrow the same reading skill to its one Section C question and then restore the other years', async () => {
  boot.params = { subject: 'jc-french', topic: 'jc-french-s1-e2', level: 'common' };
  render(<ReviseByTopic subjects={[{ id: 'jc-french', label: 'French' }]} mineIds={[]} subjectLabel={() => 'French'}
    onOpenQuestion={vi.fn()} onBack={vi.fn()} />);
  const list = () => screen.getAllByRole('button', { name: /^Open \d/ });
  const all = list().length;
  expect(all).toBeGreaterThan(1);
  fireEvent.click(screen.getByRole('button', { name: /^Paper section/ }));
  fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Section C' }));
  expect(list()).toHaveLength(1);
  expect(list()[0]).toHaveTextContent('Open 2026 common 15');
  fireEvent.click(screen.getByRole('button', { name: /^Paper section/ }));
  fireEvent.click(await screen.findByRole('menuitemradio', { name: 'All sections' }));
  expect(list()).toHaveLength(all);
});
