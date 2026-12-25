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

it('keeps printed answer fields with the first request on Ordinary English cards', () => {
  const fields = {
    '2022-ol-q10': ['Title of novel:', 'Author:'],
    '2022-ol-q13': ['Title of poem:', 'Name of poet:'],
    '2023-ol-q10': ['Name of novel:', 'Author:'],
    '2023-ol-q14': ['Title of film:', 'Director of film:'],
    '2024-ol-q7': ['Title of novel:', 'Author:', 'Name of an important character in your chosen novel:'],
    '2025-ol-q10': ['Play:', 'Playwright:'],
    '2026-ol-q6': ['Name of novel or short story:', 'Name of author:'],
  };
  for (const [id, labels] of Object.entries(fields)) {
    const card = ORDINARY.find((c) => c.id === 'jc-english-' + id);
    expect(card?.questionText.split('\n(b)')[0].split('\n').slice(1), id).toEqual(labels);
  }
});

it('places each response label after its own part, including repeated requests', () => {
  const prompt = (id: string) => ORDINARY.find((c) => c.id === 'jc-english-' + id)?.questionText;
  const characters = prompt('2019-ol-q10');
  expect(characters).toMatch(/\(a\) [^\n]+\nTitle of novel or play:\nName of character:\n\(b\)/);
  expect(characters).toMatch(/\(c\) [^\n]+\nTitle of novel or play:\nName of character:\n\(d\)/);
  expect(prompt('2019-ol-q13')).toContain('\nTitle of poem:\nName of poet:\n(b)');
  expect(prompt('2022-ol-q8')).toContain('\nTitle of play or film:\nName of character:\n(b)');
  expect(prompt('2022-ol-q11')).toMatch(/\nTitle of novel or film or play:$/);
  expect(prompt('2023-ol-q4')).toContain('\nTitle of Poem:\nName of Poet:\n(b)');
  expect(prompt('2023-ol-q8')).toMatch(/\nThe picture I have chosen is:$/);
  expect(prompt('2023-ol-q10')).toContain("\nCharacter's name:\n(d)");
  expect(prompt('2024-ol-q6')).toMatch(/\nChosen picture:\nTitle:\nArticle:$/);
  expect(prompt('2024-ol-q10')).toMatch(/\nChosen destination:$/);
});
