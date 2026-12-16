/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * An instruction that names parts ("Read parts (c), (d), (e) and (f) below ...", 2018 Ordinary Q8) is printed
 * once, above the parts. Copied into every part, its letters read on the card as more parts: (d) "Read parts
 * (c), (d)," (e) "and" (f) "below ...", with the real (d), (e) and (f) run together under the last.
 */

import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/jc-english/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/jc-english/ordinary';

const LETTER_LIST = /\([a-h]\),? (?:and |or )?\([a-h]\)/;

describe('Junior Cycle English part text', () => {
  it('no part of a card carries a list of part letters', () => {
    const inParts = [...HIGHER, ...ORDINARY].flatMap((card) => card.questionText.split('\n')
      .filter((line) => LETTER_LIST.test(line)).map((line) => `${card.id}: ${line}`));
    expect(inParts).toEqual([]);
  });

  it('2018 Ordinary Q8 prints its instruction once, then (a) to (f)', () => {
    const card = ORDINARY.find((c) => c.id === 'jc-english-2018-ol-q8');
    expect(card && 'stem' in card ? card.stem : undefined)
      .toBe('Read parts (c), (d), (e) and (f) below and then choose a novel or a short story you have studied.');
    expect(card?.questionText.match(/^\([a-h]\)/gm)).toEqual(['(a)', '(b)', '(c)', '(d)', '(e)', '(f)']);
    expect(card?.questionText.split('\n')[1]).toBe('(b) Author:');
  });
});
