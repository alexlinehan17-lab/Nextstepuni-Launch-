import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { isUnlistedOnlyGroup, groupSourceClaims } from '../scripts/markbank/unlistedAnswerGroup.mjs';
import { claimMatches, comparableScheme } from '../scripts/markbank/schemeText.mjs';
import type { MarkRow, SecQuestionCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

// Source contract only, not a new authored card. SEC2010 Ordinary physical
// scheme p18, Topic10(iii)(c), has three responses at9+8+8 and no examples.
const guidance = '25 marks. (9,8,8) Three significant differences required.';
const row: MarkRow = { id: 'differences', kind: 'anyN', verbatim: guidance,
  marks: 25, openList: true,
  group: { claimMax: 3, perOption: 9, perOptionSteps: [9, 8, 8], options: [], unlistedAnswersOnly: true } };
const card: SecQuestionCard = { id: 'unlisted-only-contract', source: 'sec', kind: 'question',
  subjectId: 'classical-studies', year: 2010, level: 'ordinary', section: 'B', paperFileid: null,
  topicId: 'fixture', conceptId: 'fixture', specVersion: 'fixture', questionRef: 'Source contract',
  questionText: 'How does the Colosseum in Rome differ from the amphitheatre shown in Photograph G?',
  schemeCitation: 'SEC2010 Ordinary scheme, physical p18, Topic10(iii)(c)',
  totalMarks: 25, tariffModel: { kind: 'fixed' }, rows: [row],
  qa: { gates: [], humanReviewedBy: 'source contract fixture', humanReviewedAt: '2026-12-02' } };

describe('published response allocations without example answers', () => {
  it('requires explicit open answers and traces the full published requirement', () => {
    expect(isUnlistedOnlyGroup(row)).toBe(true);
    expect(groupSourceClaims(row)).toEqual([guidance]);
    expect(claimMatches(comparableScheme('(c)\n25 marks.  (9,8,8)  Three significant differences required.'), groupSourceClaims(row)[0])).toBe(true);
    expect(claimMatches(comparableScheme(guidance), groupSourceClaims({ ...row, verbatim: 'An invented model answer.' })[0])).toBe(false);
  });

  it.each([
    { openList: false }, { exactTermRequired: true },
    { group: { ...row.group!, unlistedAnswersOnly: undefined } },
    { group: { ...row.group!, options: ['An incomplete named list'] } },
    { group: { ...row.group!, optionMarks: [] } },
    { group: { ...row.group!, optionOf: [] } },
    { group: { ...row.group!, claimMax: 0 } },
  ])('does not exempt restricted or incomplete groups: %j', patch => {
    expect(isUnlistedOnlyGroup({ ...row, ...patch })).toBe(false);
  });

  it('awards0,9,17,25 only for distinct supported response slots', () => {
    expect([[], [-1], [-1, -2], [-1, -2, -3]].map(picks => marksClaimed(card, {}, { differences: picks })))
      .toEqual([0, 9, 17, 25]);
    expect(marksClaimed(card, {}, { differences: [-1, -1, 0, 999, -4, 1.5, NaN] })).toBe(9);
    expect(marksClaimed(card, {}, { differences: [-3, -1, -2, -99] })).toBe(25);
  });

  it('shows complete guidance and lets all three unlisted answers be claimed without inventing examples', () => {
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Source contract" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByText(guidance)).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: /^Other valid answer/ })).toHaveLength(3);
    for (const [index, total] of [9, 17, 25].entries()) {
      fireEvent.click(screen.getByRole('button', { name: `Other valid answer ${index + 1}` }));
      expect(screen.getByText(new RegExp(`You claimed ${total} of 25 marks`))).toBeInTheDocument();
    }
    fireEvent.click(screen.getByRole('button', { name: 'Other valid answer 2' }));
    expect(screen.getByText(/You claimed 17 of 25 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Other valid answer 2' }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 25, marksAvailable: 25 });
  });
});
