import React from 'react';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { loadAllAtlasModels } from '../components/PaperTrail/atlasModel';
import ReviseByTopic from '../components/PaperTrail/ReviseByTopic';
import { siblingsFor, topicsForSubject } from '../components/PaperTrail/topics';
import { queueTopicPractice, peekTopicPractice, clearTopicPractice } from '../utils/topicLaunch';
import { __resetVaultDeepLinkForTest } from '../components/PaperTrail/vaultDeepLink';
import inputs from '../scripts/markbank/authoring/reviews/classical-2010-higher-roman-20261202/inputs.json';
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

  it.each([false, true])('preserves the linked Roman year and later menu selection, strict=%s', async strict => {
    boot.params = { subject: 'classical-studies', topic: inputs.filings.find(filing => filing.topicId.endsWith('-power-and-identity'))!.topicId, year: '2010', level: 'higher', q: '10' };
    const props = { subjects: [{ id: 'classical-studies', label: 'Classical Studies' }], mineIds: [], subjectLabel: () => 'Classical Studies', onOpenQuestion: vi.fn(), onBack: vi.fn() };
    const wrap = () => strict ? <React.StrictMode><ReviseByTopic {...props} /></React.StrictMode> : <ReviseByTopic {...props} />;
    const view = render(wrap());
    const year = screen.getByRole('button', { name: /^Year:\s*2010$/ });
    expect(screen.getAllByRole('button', { name: /^Open \d/ }).every(button => button.textContent?.startsWith('Open 2010 higher '))).toBe(true);
    expect(screen.getByRole('button', { name: 'Open 2010 higher 10' })).toBeVisible();
    fireEvent.click(year);
    fireEvent.click(await screen.findByRole('menuitemradio', { name: 'All years' }));
    await waitFor(() => expect(screen.getByRole('button', { name: /^Year:\s*All years$/ })).toBeVisible());
    view.rerender(wrap());
    expect(screen.getByRole('button', { name: /^Year:\s*All years$/ })).toBeVisible();
    expect(screen.getAllByRole('button', { name: /^Open \d/ }).some(button => !button.textContent?.startsWith('Open 2010 '))).toBe(true);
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
