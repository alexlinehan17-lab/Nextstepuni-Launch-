/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Smoke test for the Paper Trail daily-review session (feature A2): an empty deck
 * shows the invitation, a due card renders its question reference and rating row,
 * and grading it advances the session to the caught-up state. Exercises the real
 * localStorage-backed reviewStore end-to-end (jsdom provides localStorage).
 */
import { describe, test, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import ReviewSession from '@/components/PaperTrail/ReviewSession';
import { addCard, gradeCard, loadDeck } from '@/components/PaperTrail/reviewStore';
import { setMark } from '@/components/PaperTrail/attemptStore';
import { PAPER_TOPIC_TAGS } from '@/data/paperTrail/topicTags';

const NOW = 1_700_000_000_000;
const noop = vi.fn();
const label = (id: string) => id.toUpperCase();

describe('Paper Trail — daily review session', () => {
  beforeEach(() => localStorage.clear());

  test('a saved review without marks shows its current heading without changing the saved card', async () => {
    const address = { subjectId: 'ancient-greek', year: 2013, level: 'higher' as const, lang: 'ev' as const, fileid: 'LC007ALP000EV.pdf', n: '3' };
    addCard('u1', address, 'ancient-greek-0-5', NOW);
    const original = loadDeck('u1');
    render(<ReviewSession uid="u1" now={NOW} subjectLabel={label} onOpenQuestion={noop} onBack={noop} />);
    const heading = /Developing language awareness and analytical skills/;
    expect(await screen.findByText(heading)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Manage deck/i }));
    expect(screen.getByText(heading)).toBeInTheDocument();
    expect(screen.queryByText(/ancient-greek-0-5/i)).toBeNull();
    expect(loadDeck('u1')).toEqual(original);
  });

  test('empty deck invites the student to build one', () => {
    render(<ReviewSession uid="u1" now={NOW} subjectLabel={label} onOpenQuestion={noop} onBack={noop} />);
    expect(screen.getByText(/Daily review/i)).toBeInTheDocument();
    expect(screen.getByText(/review deck is empty/i)).toBeInTheDocument();
  });

  test('a due card renders and grading it advances to caught-up', () => {
    addCard('u1', { subjectId: 'business', year: 2022, level: 'higher', lang: 'ev', fileid: 'f1', n: '3' }, undefined, NOW);
    render(<ReviewSession uid="u1" now={NOW} subjectLabel={label} onOpenQuestion={noop} onBack={noop} />);
    // Card front shows the real question reference.
    expect(screen.getByText(/Question 3/)).toBeInTheDocument();
    expect(screen.getByText('1 / 1')).toBeInTheDocument();
    // Grade it — the only due card leaves the due set, so we're caught up.
    fireEvent.click(screen.getByRole('button', { name: /^Good/ }));
    expect(screen.getByText(/Reviewed 1 card/i)).toBeInTheDocument();
  });

  test('caught up with future-due cards offers "Review ahead"', () => {
    const id = { subjectId: 'business', year: 2022, level: 'higher' as const, lang: 'ev' as const, fileid: 'f1', n: '7' };
    addCard('u1', id, undefined, NOW);
    gradeCard('u1', id, 'good', NOW); // reschedules into the future → nothing due now
    render(<ReviewSession uid="u1" now={NOW} subjectLabel={label} onOpenQuestion={noop} onBack={noop} />);
    // No due cards → caught-up state with the review-ahead affordance.
    const ahead = screen.getByRole('button', { name: /Review ahead/i });
    expect(ahead).toBeInTheDocument();
    fireEvent.click(ahead);
    expect(screen.getByText(/Question 7/)).toBeInTheDocument();
  });

  test('the deck manager lists cards and removes them', () => {
    addCard('u1', { subjectId: 'business', year: 2022, level: 'higher', lang: 'ev', fileid: 'f1', n: '9' }, undefined, NOW);
    render(<ReviewSession uid="u1" now={NOW} subjectLabel={label} onOpenQuestion={noop} onBack={noop} />);
    fireEvent.click(screen.getByRole('button', { name: /Manage deck/i }));
    expect(screen.getByText(/Your review deck/i)).toBeInTheDocument();
    expect(screen.getByText(/Q9/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Remove from deck/i }));
    expect(screen.getByText(/Your deck is empty/i)).toBeInTheDocument();
  });

  test('a direct visit tops up from a saved mark and points at the weakest topic once caught up', async () => {
    // A weak self-mark on a real tagged question → computeProgress finds a topic
    // (which also tops the daily set up with that topic's questions).
    const p = PAPER_TOPIC_TAGS[0];
    const q = p.q[0];
    setMark(`u1|${p.subjectId}|${p.year}|${p.level}|${p.lang}|${p.fileid}`, q.n, { score: 2, max: 20, ts: NOW });
    addCard('u1', { subjectId: 'business', year: 2022, level: 'higher', lang: 'ev', fileid: 'f1', n: '1' }, undefined, NOW);
    render(<ReviewSession uid="u1" now={NOW} subjectLabel={label} onOpenQuestion={noop} onBack={noop} />);
    await screen.findByRole('button', { name: /^Good/ });
    expect(loadDeck('u1').some(card => card.subjectId === p.subjectId)).toBe(true);
    // Grade the whole of today's set (due card + weakest-topic top-up).
    let guard = 0;
    while (screen.queryByRole('button', { name: /^Good/ }) && guard++ < 60) {
      fireEvent.click(screen.getByRole('button', { name: /^Good/ }));
    }
    expect(screen.getByText(/Drill your weakest topic/i)).toBeInTheDocument();
  });

  test('keyboard: pressing 3 grades the current card "good"', () => {
    addCard('u1', { subjectId: 'business', year: 2022, level: 'higher', lang: 'ev', fileid: 'f1', n: '4' }, undefined, NOW);
    render(<ReviewSession uid="u1" now={NOW} subjectLabel={label} onOpenQuestion={noop} onBack={noop} />);
    expect(screen.getByText(/Question 4/)).toBeInTheDocument();
    fireEvent.keyDown(window, { key: '3' });
    expect(screen.getByText(/Reviewed 1 card/i)).toBeInTheDocument();
  });

  test('grading "again" re-queues the card within the session', () => {
    addCard('u1', { subjectId: 'business', year: 2022, level: 'higher', lang: 'ev', fileid: 'f1', n: '5' }, undefined, NOW);
    render(<ReviewSession uid="u1" now={NOW} subjectLabel={label} onOpenQuestion={noop} onBack={noop} />);
    fireEvent.click(screen.getByRole('button', { name: /^Again/ }));
    // Still in-session on the re-queued card (2 of 2), not caught up.
    expect(screen.getByText('2 / 2')).toBeInTheDocument();
    expect(screen.getByText(/Question 5/)).toBeInTheDocument();
  });
});
