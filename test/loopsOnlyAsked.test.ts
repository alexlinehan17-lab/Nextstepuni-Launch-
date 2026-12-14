/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Only the two loops Alex asked for (area 13, piece 3; register RULA-094). His words, 26 Nov 2026: the breathing
 * guide, "we should keep the smooth animation" (ten seconds, four in and six out), and College Compass's chosen
 * stage, which "should pulsate smaller and bigger". The no-looping rule stands everywhere else. A checker read two
 * more in the code: an amber pulse in My Island's old shop drawer (a component nothing renders) and an 8 s
 * "is-breathing" scale on the study room's break picture (a class no element takes). Both were decoration that
 * could come back on screen with one class or one import, so both are gone; the asked-for breath stays.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, test } from 'vitest';

const read = (path: string) => readFileSync(join(process.cwd(), path), 'utf8');

describe('nothing loops unless he asked for it', () => {
  test('the break picture in the study room does not breathe on its own', () => {
    const css = read('components/study/study-crew.css');
    expect(css).not.toMatch(/is-breathing|@keyframes study-breathe\b|infinite/);
  });

  test('the old island shop drawer carries no amber pulse', () => {
    const shop = read('components/journey/IslandShopDrawer.tsx');
    expect(shop).not.toMatch(/pulse-subtle|infinite/);
  });

  test('the breathing guide he asked for keeps its ten-second breath, four in and six out', () => {
    const studyBreak = read('components/study/StudyBreak.tsx');
    expect(studyBreak).toMatch(/\{ duration: 10000, iterations: Infinity \}/);
    expect(studyBreak).toMatch(/% 10000 < 4000/);
  });
});
