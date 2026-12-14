/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Arabic letters in the one typeface (11 Dec 2026). Build 20's simulator checks found every Arabic word in a Mark Bank
 * question drawn as one box with a "?" on iPhone and iPad (already so in 2.0.2): ABC Diatype has no Arabic, and the
 * next font in the list, system-ui, cannot draw it in the app's web view. Measured in the iOS simulator, two Arabic
 * words were 434 and 62 px wide (boxes); with this face in the family they are 44 and 13 px (letters), and an English
 * line is the same width with or without it. Alex chose to fix it before build 20 went to Apple ("Fix it first").
 * - One more face of the "ABC Diatype" family covers the Arabic ranges only, from the device's own Arabic font.
 * - Its unicode-range holds nothing outside Arabic, so no other character can change.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, test } from 'vitest';

const css = readFileSync(join(process.cwd(), 'index.css'), 'utf8');
const faces = [...css.matchAll(/@font-face\s*\{([^}]*)\}/g)].map(m => m[1]);
const arabic = faces.find(body => /unicode-range:[^;]*U\+0600-06FF/.test(body));

test('the "ABC Diatype" family has a face for the Arabic letters, taken from the device\'s own Arabic font', () => {
  expect(arabic, 'an @font-face with the Arabic range in index.css').toBeDefined();
  expect(arabic).toMatch(/font-family:\s*"ABC Diatype";/);
  expect(arabic).toMatch(/src:\s*local\("Geeza Pro"\)/);
  expect(arabic).toMatch(/font-weight:\s*100 900;/);
  expect(arabic).not.toMatch(/url\(/);
});

test('the face covers Arabic and nothing else', () => {
  const ranges = /unicode-range:\s*([^;]*);/.exec(arabic ?? '')?.[1].split(',').map(r => r.trim()) ?? [];
  expect(ranges).toEqual(['U+0600-06FF', 'U+0750-077F', 'U+0870-089F', 'U+08A0-08FF', 'U+FB50-FDFF', 'U+FE70-FEFF']);
  for (const range of ranges) {
    const [from, to] = range.slice(2).split('-').map(hex => parseInt(hex, 16));
    const arabicBlocks = [[0x0600, 0x08ff], [0xfb50, 0xfdff], [0xfe70, 0xfeff]];
    expect(arabicBlocks.some(([lo, hi]) => from >= lo && to <= hi), `${range} lies inside the Arabic blocks`).toBe(true);
  }
});

test('the app\'s font list still starts with ABC Diatype, so the Arabic face is reached first', () => {
  expect(css).toContain('--font-ui: "ABC Diatype", "DM Sans", system-ui, sans-serif;');
});
