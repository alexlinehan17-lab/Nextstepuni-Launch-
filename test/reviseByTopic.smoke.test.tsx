/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Render smoke for the Topic Vault surface (ReviseByTopic) — the 3-level
 * navigator: subject picker → topic list (type-to-filter) → question feed
 * (level + year filters). Reads the real committed tags; `fetch` is stubbed to
 * reject so the feed's VaultQuestionCards degrade to their honest fallback row
 * (no network / pdf.js in jsdom). Guards the feature additions (search, year
 * chips, per-level counts, filter-aware header) against render regressions.
 */
import { describe, test, expect, beforeAll, beforeEach, vi } from 'vitest';
import { loadAllAtlasModels } from '@/components/PaperTrail/atlasModel';
import { render, screen, fireEvent } from '@testing-library/react';
import ReviseByTopic from '@/components/PaperTrail/ReviseByTopic';
import { taggedSubjects, topicsForSubject } from '@/components/PaperTrail/topics';

const label = (id: string) => id.charAt(0).toUpperCase() + id.slice(1);
const noop = vi.fn();

// A subject with the most topics — exercises the type-to-filter search path.
const richestSubject = () =>
  [...taggedSubjects()].sort((a, b) => topicsForSubject(b).length - topicsForSubject(a).length)[0];

beforeEach(() => {
  localStorage.clear();
  vi.stubGlobal('fetch', vi.fn(() => Promise.reject(new Error('no network in jsdom'))));
});

// Subjects in the single model show their topics once their filing has loaded (ReviseByTopic loads it on open).
beforeAll(() => loadAllAtlasModels());

describe('Topic Vault — ReviseByTopic', () => {
  test('keeps the subject selected in Paper Trail ahead of the saved Atlas subject', () => {
    localStorage.setItem('atlas.subject:guest', 'accounting');
    render(<ReviseByTopic
      subjects={[{ id: 'accounting', label: 'Accounting' }, { id: 'japanese', label: 'Japanese' }]}
      mineIds={[]} subjectLabel={label} initialSubjectId="japanese"
      onOpenQuestion={noop} onBack={noop}
    />);
    expect(screen.getByRole('button', { name: 'Choose a subject' })).toHaveTextContent('Japanese');
    expect(screen.getByRole('heading', { name: 'Basic Communicative Proficiency' })).toBeInTheDocument();
    expect(screen.queryByRole('heading', { name: 'Common Level' })).not.toBeInTheDocument();
  });

  test.each(['latin-0-0', 'latin-3-4'])('keeps printed questions without practice cards available from %s', async subtopicId => {
    const { container } = render(<ReviseByTopic
      subjects={[{ id: 'latin', label: 'Latin' }]}
      mineIds={[]} subjectLabel={label} restore={{ subjectId: 'latin', subtopicId }}
      onOpenQuestion={noop} onBack={noop}
    />);
    fireEvent.click(screen.getByRole('button', { name: /Paper section.*All sections/ }));
    fireEvent.click(await screen.findByRole('menuitemradio', { name: 'Question 2' }));
    fireEvent.click(screen.getByRole('button', { name: /Year.*All years/ }));
    fireEvent.click(await screen.findByRole('menuitemradio', { name: '2010' }));
    expect(container.querySelector('.ta-topic-head')).toHaveTextContent(/2 of [0-9]+ questions/);
    const years = container.querySelectorAll('.ta-year-head');
    expect(years).toHaveLength(1);
    expect(years[0]).toHaveTextContent('2010');
  });

  test('retains the saved subject when the handoff does not name an available subject', () => {
    localStorage.setItem('atlas.subject:guest', 'accounting');
    render(<ReviseByTopic
      subjects={[{ id: 'accounting', label: 'Accounting' }, { id: 'japanese', label: 'Japanese' }]}
      mineIds={[]} subjectLabel={label} initialSubjectId="unavailable-subject"
      onOpenQuestion={noop} onBack={noop}
    />);
    expect(screen.getByRole('button', { name: 'Choose a subject' })).toHaveTextContent('Accounting');
  });

  test('opens directly on a topic map with a subject picker', () => {
    render(
      <ReviseByTopic
        subjects={[{ id: richestSubject(), label: label(richestSubject()) }]}
        mineIds={[]}
        subjectLabel={label}
        onOpenQuestion={noop}
        onBack={noop}
      />,
    );
    // The black card is gone; the tool's own sentence is the headline (area 6a).
    expect(screen.getByRole('heading', { name: 'Every question, mapped by topic.' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Choose a subject' })).toBeInTheDocument();
  });

  test('drills subject → topic list → question feed without crashing', () => {
    const sid = richestSubject();
    render(
      <ReviseByTopic
        subjects={[{ id: sid, label: label(sid) }]}
        mineIds={[]}
        subjectLabel={label}
        onOpenQuestion={noop}
        onBack={noop}
      />,
    );
    // Level 0 → 1: pick the subject tile.
    // The volume header band prints real stats: questions, topics, and a sane year span.
    expect(screen.getByText(/[\d,]+ .+ questions from \d{4} to \d{4}\./)).toBeInTheDocument();

    // The first topic renders as a row; drill into its first course-specific
    // occurrence. Overlapping specifications may intentionally reuse a label.
    const busiest = topicsForSubject(sid)[0];
    const topicBtn = screen.getAllByRole('button', { name: new RegExp(busiest.label.slice(0, 12).replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i') })[0];
    expect(topicBtn).toBeDefined();
    fireEvent.click(topicBtn);

    // Level 2: the feed summary (unique to the feed) renders; cards fall back (no net).
    // The record is said once, as a sentence over the year marks (area 6a; it was three figures).
    expect(screen.getByLabelText(/\d+ questions across \d+ years, marking scheme beneath each/)).toHaveTextContent(/asked in \d+ of the last \d+ years/);
  });

  test('type-to-filter narrows the topic list when a subject has many topics', () => {
    const sid = richestSubject();
    if (topicsForSubject(sid).length <= 8) return; // search only shows past 8 topics
    render(
      <ReviseByTopic
        subjects={[{ id: sid, label: label(sid) }]}
        mineIds={[]}
        subjectLabel={label}
        onOpenQuestion={noop}
        onBack={noop}
      />,
    );
    const search = screen.getByLabelText(/Search topics/i);
    fireEvent.change(search, { target: { value: 'zzzznotatopiczzz' } });
    expect(screen.getByText(/No topics match/i)).toBeInTheDocument();
  });

  test('says plainly that no paper has asked a topic, such as an oral', () => {
    render(
      <ReviseByTopic
        subjects={[{ id: 'japanese', label: 'Japanese' }]}
        mineIds={[]}
        subjectLabel={label}
        restore={{ subjectId: 'japanese', subtopicId: 'japanese-common-oral-exam' }}
        onOpenQuestion={noop}
        onBack={noop}
      />,
    );
    expect(screen.getByText('No past paper questions are filed under this topic.')).toBeInTheDocument();
    expect(screen.queryByText(/pending|No questions match/i)).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Show all/i })).not.toBeInTheDocument();
  });
});
