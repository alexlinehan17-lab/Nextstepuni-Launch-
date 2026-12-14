/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The Study session set-up on a laptop uses the room (Alex, 29 Nov 2026: "it takes up too little of the
 * screen with space on the left and right"), but its subject cards stay exactly today's: "I still wants
 * this part of study session to look like this, it's too big card wise otherwise"; of the neighbours only
 * the empty edge peeks in ("I prefer it like this").
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, test } from 'vitest';

const css = readFileSync(join(process.cwd(), 'components/study/study-setup.css'), 'utf8');
const rule = (selector: string) => {
  const at = css.indexOf(`${selector} {`);
  expect(at, `${selector} has a rule`).toBeGreaterThanOrEqual(0);
  return css.slice(at, css.indexOf('}', at));
};

describe('the Study session set-up on a laptop', () => {
  test('the page is the laptop page', () => {
    expect(rule('.sset--desk .sset-page')).toMatch(/width:\s*var\(--page-w\)/);
  });

  test('Your session grows a little: about a third of the page, 352px to 440px', () => {
    expect(rule('.sset--desk .sset-cols')).toMatch(/grid-template-columns:\s*minmax\(0, 1fr\) clamp\(352px, 32%, 440px\)/);
    expect(rule('.sset-aside')).toMatch(/position:\s*sticky/);
  });

  test('the subject cards keep today\'s size and window, centred', () => {
    expect(rule('.sset--desk .ks-carousel .ks-carousel-item')).toMatch(/flex:\s*0 0 316px/);
    expect(rule('.sset--desk .sset-subj')).toMatch(/height:\s*256px/);
    expect(rule('.sset--desk .sset-subj .ks-subject-art')).toMatch(/width:\s*152px/);
    expect(rule('.sset--desk .sset-picker')).toMatch(/--sset-cards-w:\s*536px/);
    expect(rule('.sset--desk .sset-picker > .ks-carousel, .sset--desk .sset-carnav')).toMatch(/max-width:\s*var\(--sset-cards-w\);[^}]*margin-inline:\s*auto/);
  });

  test('the names sit three across and the three ways of working side by side, name over its line', () => {
    expect(rule('.sset--desk .sset-names')).toMatch(/repeat\(3, minmax\(0, 1fr\)\)/);
    expect(rule('.sset--desk .sset-methods')).toMatch(/repeat\(3, minmax\(0, 1fr\)\)/);
    expect(rule('.sset--desk .sset-methods .sset-method .ui-choice-body')).toMatch(/flex-direction:\s*column/);
  });
});
