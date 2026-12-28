/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The year-line added form of the scheme (schemeText.mjs comparableScheme):
 * a scheme line that is exactly a four-digit year, once its marks cell and the
 * page furniture are gone, traces on its own (2023 Portuguese Ordinary p6,
 * "2018 ⟨1 mark⟩"); every other single numeric line stays excluded as an
 * ambiguous mark or page cell.
 */

import { describe, expect, test } from 'vitest';
import { readFileSync } from 'node:fs';
import { claimMatches, comparableScheme } from '../scripts/markbank/schemeText.mjs';

describe('a scheme line that is only a year', () => {
  test('traces: Portuguese 2023 Ordinary Q2(a) "2018"', () => {
    const scheme = comparableScheme(readFileSync('examiner-reports/portuguese/schemes/2023-ol.md', 'utf8'));
    expect(claimMatches(scheme, '2018')).toBe(true);
  });

  test('traces once its marks cell is stripped', () => {
    expect(claimMatches(comparableScheme('Answer\n2018 ⟨1 mark⟩\nNext question'), '2018')).toBe(true);
    expect(claimMatches(comparableScheme('Answer\n1999\nNext question'), '1999')).toBe(true);
  });

  test('a single line of one to three digits still does not trace', () => {
    for (const n of ['7', '42', '123']) {
      expect(claimMatches(comparableScheme(`Answer\n${n} ⟨2 marks⟩\nNext question`), n), n).toBe(false);
    }
  });

  test('nothing longer than a year, and no other century, qualifies', () => {
    expect(claimMatches(comparableScheme('Answer\n12018\nNext question'), '12018')).toBe(false);
    expect(claimMatches(comparableScheme('Answer\n1850\nNext question'), '1850')).toBe(false);
  });
});

describe('Foundation workings with a number on its own line', () => {
  test('keeps the result with its sum and the two calculator methods with their fractions', () => {
    const read = (year: number) => comparableScheme(readFileSync(`examiner-reports/maths/schemes/${year}-fl.md`, 'utf8'));
    expect(claimMatches(read(2020), '900 + 400 + 600 = 1900')).toBe(true);
    expect(claimMatches(read(2026), '(i) (7 + 3)/5 = 10/5 = 2')).toBe(true);
    expect(claimMatches(read(2026), '(ii) (7·35 + 2·53) ÷ 4·6 = OR (7·35 + 2·53)/4·6 (or similar)')).toBe(true);
    expect(claimMatches(comparableScheme('900 + 400 + 600 =\n5\nScale'), '900 + 400 + 600 = 5')).toBe(false);
  });

  test('the Technology break-even quotient uses its printed denominator before the result', () => {
    const formula = 'BEQ (break-even quantity) = Fixed costs\nManual cost per unit – automated cost per unit';
    const claim = '= 500 ÷ (8.5 – 0.15) = 60';
    const lines = '= 500 = 60\n8.5 – 0.15';
    expect(claimMatches(comparableScheme(formula + '\n' + lines), claim)).toBe(true);
    expect(claimMatches(comparableScheme(lines), claim)).toBe(false);
    expect(claimMatches(comparableScheme(formula + '\n' + lines.replace('0.15', '0.25')), claim)).toBe(false);
  });

  test('matches the wrapped 2023 HL sustainability actions only across their own descriptions', () => {
    const source = readFileSync('examiner-reports/agricultural-science/schemes/2023-hl.md', 'utf8');
    for (const action of ['ASSAP (water) assessment', 'Increasing EBI of the herd', 'Improving soil health']) {
      expect(claimMatches(comparableScheme(source), action)).toBe(true);
    }
    const changed = source.replace('\nUse of LESS / sow multispecies swards\nhealth\n', '\nAnother row\nhealth\n');
    expect(claimMatches(comparableScheme(changed), 'Improving soil health')).toBe(false);
  });
});
