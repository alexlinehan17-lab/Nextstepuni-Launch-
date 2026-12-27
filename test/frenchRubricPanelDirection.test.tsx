/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The marking-grid panel sets each scheme line with dir="auto" (29 Nov 2026), as the question paragraph and the
 * claim rows already are. A browser then takes each line's direction from its first strong character: a line
 * the scheme prints in Arabic is laid out right to left, its bullet, colon and full stop where Arabic puts them
 * (before this, the Arabic grid cards showed them on the wrong side), while a French, German or English line
 * resolves to left to right exactly as before. The text and order of every line are unchanged.
 */

import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { FRENCH_LISTENING_CARDS } from '../components/MarkBank/cards/french/listening';
import { FRENCH_READING_CARDS } from '../components/MarkBank/cards/french/reading';
import { frenchRowScoreId } from '../components/MarkBank/frenchRubric';
import FrenchRubricPanel from '../components/MarkBank/FrenchRubricPanel';
import { CARDS as GERMAN_HIGHER } from '../components/MarkBank/cards/german/higher';
import type { FrenchRubric, SecRubricCard } from '../types/markBank';

type GridCard = SecRubricCard & { rubric: FrenchRubric };

/** The direction dir="auto" resolves to: the first strong character's (HTML, Unicode bidi rules P2-P3). */
const resolved = (text: string): 'rtl' | 'ltr' | 'none' => {
  for (const ch of text) {
    if (/[\u0590-\u08FF\uFB1D-\uFDFF\uFE70-\uFEFF]/.test(ch)) return 'rtl';
    if (/\p{L}/u.test(ch)) return 'ltr';
  }
  return 'none';
};

// Lines of the 2026 Higher Arabic scheme, Question 7 (أ), as the lane's grid card carries them.
const ARABIC_LINES = [
  'تجدر الإشارة إلى:',
  '• التفكير قبل التصرف.',
  '• ميزة العقل.',
  '(Responses require appropriate development or elaboration beyond mere textual transcription)',
];

const arabicCard = {
  id: 'ara-test-grid',
  source: 'sec',
  kind: 'rubric',
  subjectId: 'arabic',
  level: 'higher',
  year: 2026,
  totalMarks: 35,
  rubric: {
    system: 'french',
    taskRequirements: ARABIC_LINES,
    criteria: [
      { id: 'communication', label: 'Communication and Content', maxMarks: 24, permittedMarks: [...Array(25).keys()], guidance: ['حسب رأي الطالب.'] },
      { id: 'knowledge', label: 'Knowledge and Application of Language', maxMarks: 6, permittedMarks: [...Array(7).keys()], guidance: [] },
      { id: 'accuracy', label: 'Accuracy of Language', maxMarks: 5, permittedMarks: [...Array(6).keys()], guidance: [] },
    ],
    markingGuideNote: '',
  },
} as unknown as GridCard;

describe('marking-grid panel: each scheme line takes its own direction', () => {
  it('sets an Arabic scheme line in an element with dir="auto", which resolves right to left', () => {
    const { container } = render(<FrenchRubricPanel card={arabicCard} scores={{}} onScore={() => undefined} />);
    const items = [...container.querySelectorAll('.mb-french-requirements li')];
    expect(items.map(li => li.textContent)).toEqual(ARABIC_LINES);
    for (const li of items) expect(li.getAttribute('dir')).toBe('auto');
    expect(items.map(li => resolved(li.textContent ?? ''))).toEqual(['rtl', 'rtl', 'rtl', 'ltr']);
    const guidance = [...container.querySelectorAll('.mb-french-criterion p')].find(p => p.textContent === 'حسب رأي الطالب.');
    expect(guidance?.getAttribute('dir')).toBe('auto');
  });

  it('leaves a German grid card as it was: same lines, same order, each resolving left to right', () => {
    const card = GERMAN_HIGHER.find(c => c.id === 'de-2024-hl-at-a') as GridCard | undefined;
    expect(card?.rubric.system).toBe('french');
    const { container } = render(<FrenchRubricPanel card={card!} scores={{}} onScore={() => undefined} />);
    const items = [...container.querySelectorAll('.mb-french-requirements li')];
    expect(items.map(li => li.textContent)).toEqual(card!.rubric.taskRequirements);
    for (const li of items) {
      expect(li.getAttribute('dir')).toBe('auto');
      expect(resolved(li.textContent ?? '')).not.toBe('rtl');
    }
    const lines = [...container.querySelectorAll('.mb-french-criterion p, .mb-french-band li')];
    for (const el of lines) {
      if (el.closest('.mb-french-lower')) continue;
      expect(resolved(el.textContent ?? '')).not.toBe('rtl');
    }
  });
});

describe('French printed deductions', () => {
  it('associates the deduction with the selected listening detail', () => {
    const card = FRENCH_LISTENING_CARDS.find(c => c.id === 'fr-2011-hl-listening-ld-q3') as GridCard;
    const onScore = vi.fn();
    const { getByRole } = render(
      <FrenchRubricPanel card={card} scores={{ [frenchRowScoreId('r2')]: 1 }} onScore={onScore} />,
    );
    fireEvent.click(getByRole('button', { name: /Incorrect number/ }));
    expect(onScore).toHaveBeenCalledWith('french:row:r2:deduction-1', 1);
  });

  it('offers the three printed penalties and records the number of excess words', () => {
    const card = FRENCH_READING_CARDS.find(c => c.id === 'fr-2011-ol-reading-a4-q4') as GridCard;
    const onScore = vi.fn();
    const { getByRole, queryByRole } = render(<FrenchRubricPanel card={card} scores={{}} onScore={onScore} />);
    fireEvent.click(getByRole('button', { name: /Claim -2 marks for Deduct/ }));
    expect(onScore).toHaveBeenCalledWith('french:row:deduction-1', 2);
    expect(queryByRole('button', { name: /Claim -4 marks/ })).toBeNull();
  });
});
