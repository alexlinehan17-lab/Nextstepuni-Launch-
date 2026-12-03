import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { anyNHeading, menuLabel } from '../components/MarkBank/sessionText';
import { isResponseSlotsOnlyGroup, isUnlistedOnlyGroup, groupSourceClaims } from '../scripts/markbank/unlistedAnswerGroup.mjs';
import { claimMatches, comparableScheme } from '../scripts/markbank/schemeText.mjs';
import type { MarkRow, SecQuestionCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

// Original SEC2010 Higher, physical scheme p19, Topic10(ii)(c). This is a
// contract fixture, not an authored card. Punctuation is not a mark boundary.
const guidance = '30 marks. (8,8,7,7) If candidates agree, they should point to a number of features: the dome and its circular opening and coffered ceiling once spectacularly painted; the niches with their statuary, the floor.';
const row: MarkRow = { id: 'responses', kind: 'anyN', verbatim: guidance,
  marks: 30, openList: true,
  contextNote: 'N.B. Answers may contain valid points other than those listed.',
  group: { claimMax: 4, perOption: 8, perOptionSteps: [8, 8, 7, 7], options: [], responseSlotsOnly: true } };
const card: SecQuestionCard = { id: 'prose-response-contract', source: 'sec', kind: 'question',
  subjectId: 'classical-studies', year: 2010, level: 'higher', section: 'B', paperFileid: null,
  topicId: 'fixture', conceptId: 'fixture', specVersion: 'fixture', questionRef: 'Source contract',
  questionText: 'Do you agree with Wheeler when he writes, “As an interior the Pantheon is unsurpassed.”? Explain your answer.',
  schemeCitation: 'SEC2010 Higher scheme, physical p19, Topic10(ii)(c)', totalMarks: 30,
  tariffModel: { kind: 'fixed' }, rows: [row],
  qa: { gates: [], humanReviewedBy: 'source contract fixture', humanReviewedAt: '2026-12-02' } };

describe('published response allocation with conditional prose guidance', () => {
  it('requires its own explicit contract and validates the whole original guidance', () => {
    expect(isResponseSlotsOnlyGroup(row)).toBe(true);
    expect(isUnlistedOnlyGroup(row)).toBe(false);
    expect(groupSourceClaims(row)).toEqual([guidance]);
    expect(claimMatches(comparableScheme(guidance), groupSourceClaims(row)[0])).toBe(true);
    expect(claimMatches(comparableScheme(guidance), groupSourceClaims({ ...row, verbatim: 'An invented negative model.' })[0])).toBe(false);
    expect(menuLabel(row)).toBe(guidance);
    expect(anyNHeading(row.group!)).toBe('4 valid points — 8 then 8 then 7 then 7 marks');
  });

  it.each([
    { openList: false }, { exactTermRequired: true },
    { group: { ...row.group!, responseSlotsOnly: undefined } },
    { group: { ...row.group!, unlistedAnswersOnly: true as const } },
    { group: { ...row.group!, options: ['the dome', 'its circular opening'] } },
    { group: { ...row.group!, optionMarks: [] } },
    { group: { ...row.group!, optionOf: [] } },
    { group: { ...row.group!, claimMax: 0 } },
    { group: { ...row.group!, claimMax: 1.5 } },
  ])('does not exempt incomplete, restricted or mixed contracts: %j', patch => {
    expect(isResponseSlotsOnlyGroup({ ...row, ...patch })).toBe(false);
  });

  it('awards the four original steps and ignores duplicate, stale and invalid picks', () => {
    expect([[], [-1], [-1, -2], [-1, -2, -3], [-1, -2, -3, -4]]
      .map(picks => marksClaimed(card, {}, { responses: picks }))).toEqual([0, 8, 16, 23, 30]);
    expect(marksClaimed(card, {}, { responses: [-1, -1, 0, 1, 2, 999, -5, 1.5, NaN] })).toBe(8);
    expect(marksClaimed(card, {}, { responses: [-4, -2, -1, -3, -99] })).toBe(30);
    expect(marksClaimed(card, { responses: 'yes' }, { responses: [0, 1, 2] })).toBe(0);
  });

  it('keeps complete conditional guidance and four neutral slots without an agreement gate or priced fragments', () => {
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Source contract" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByText(guidance)).toBeInTheDocument();
    expect(screen.getByText(row.contextNote!)).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: /^Valid point \d$/ })).toHaveLength(4);
    expect(screen.queryByRole('button', { name: /Other valid answer|^the dome|^the niches|^the floor|^Agree$|^Disagree$/ })).not.toBeInTheDocument();
    for (const button of screen.getAllByRole('button', { name: /^Valid point \d$/ })) {
      expect(button).toHaveAttribute('aria-pressed', 'false');
    }
    expect(onGrade).not.toHaveBeenCalled();
    for (const [index, total] of [8, 16, 23, 30].entries()) {
      fireEvent.click(screen.getByRole('button', { name: `Valid point ${index + 1}` }));
      expect(screen.getByText(new RegExp(`You claimed ${total} of 30 marks`))).toBeInTheDocument();
    }
    fireEvent.click(screen.getByRole('button', { name: 'Valid point 2' }));
    expect(screen.getByText(/You claimed 23 of 30 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Valid point 2' }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 30, marksAvailable: 30 });
  });
});
