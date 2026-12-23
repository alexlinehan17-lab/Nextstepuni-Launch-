/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle English's older running footer (schemeText.mjs JC_ENGLISH_FOOTER): the 2017-2019 schemes print
 * "Junior Cycle 23" over "English – Ordinary level" at the foot of each page, so a marking point carried over a
 * page has the footer between its halves. 2019 OL Q15 prints "... can create interest and encourage" at the foot
 * of page 23 and "readers to read further." at the head of page 24.
 */

import { describe, expect, test } from 'vitest';
import { readFileSync } from 'node:fs';
import { claimMatches, comparableScheme } from '../scripts/markbank/schemeText.mjs';

const CARRIED = 'Reward candidates who show creativity and understanding of how language use / content can create '
  + 'interest and encourage readers to read further.';

describe('the Junior Cycle English running footer', () => {
  test('a point carried over a page traces whole (2019 OL Q15)', () => {
    const raw = readFileSync('examiner-reports/jc-english/schemes/2019-ol.md', 'utf8');
    expect(raw).toContain('encourage\nJunior Cycle 23\nEnglish – Ordinary level\n');
    expect(claimMatches(comparableScheme(raw), CARRIED)).toBe(true);
  });

  test('only the footer goes: the cover title and another subject keep their words', () => {
    const cover = 'State Examinations Commission\nJunior Cycle 2019\nMarking Scheme\nfirst words';
    expect(claimMatches(comparableScheme(cover), 'Junior Cycle 2019 Marking Scheme')).toBe(true);
    const maths = 'one half\nJunior Cycle 7\nMathematics – Higher level\nother half';
    expect(claimMatches(comparableScheme(maths), 'one half other half')).toBe(false);
    const english = 'one half\nJunior Cycle 7\nEnglish – Higher level\nother half';
    expect(claimMatches(comparableScheme(english), 'one half other half')).toBe(true);
  });
});
