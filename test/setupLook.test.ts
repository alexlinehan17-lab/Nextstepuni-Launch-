/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Set-up in the system's look (area 12d piece 7; area 13 pieces 1 and 2).
 * The last page's "Choose your view." was in a serif face and its two little pictures drew the old app (a serif
 * headline, an orange "Start studying" button): the system has one typeface and no orange button (SKILL.md,
 * "Never ship"). The heading now takes the set-up's own heading style, and the pictures draw the app as it is
 * now: the one typeface, the charcoal main button (white in dark), orange only as the wordmark's full stop.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, test } from 'vitest';

const read = (path: string) => readFileSync(join(process.cwd(), path), 'utf8').replace(/\/\*[\s\S]*?\*\//g, ' ');
const ruleIn = (css: string, selector: string) => {
  const at = css.indexOf(`${selector} {`);
  expect(at, `${selector} has a rule`).toBeGreaterThanOrEqual(0);
  return css.slice(at, css.indexOf('}', at));
};

describe('the last page: "Choose your view." and the two little pictures of the app', () => {
  const css = read('components/onboarding/appearance.css');

  test('no serif anywhere in the choice; the heading is the set-up\'s own heading style', () => {
    expect(css).not.toMatch(/Source Serif|Georgia|serif/);
    expect(ruleIn(css, '.setup-appearance legend')).toMatch(/font:\s*400 21px\/26px var\(--font-ui\);\s*letter-spacing:\s*-\.03em/);
    expect(ruleIn(css, '.desk-flow .setup-appearance legend')).toMatch(/font:\s*400 22px\/1\.3 var\(--font-ui\)/);
  });

  test('the pictures: a regular headline, ink marks, the main button in ink on its paper (charcoal, white in dark)', () => {
    expect(ruleIn(css, '.setup-appearance-mini-content > strong')).toMatch(/font:\s*400 20px\/1\.1 var\(--font-ui\)/);
    expect(ruleIn(css, '.setup-appearance-mini-action')).toMatch(/background:\s*var\(--mini-ink\);\s*color:\s*var\(--mini-paper\)/);
    expect(ruleIn(css, '.setup-appearance-mini-subjects i')).toMatch(/background:\s*currentColor/);
    expect(ruleIn(css, '.setup-appearance-preview[data-mode=dark]')).toMatch(/--mini-paper:\s*#181818;\s*--mini-ink:\s*#fff/);
  });

  test('orange only as the wordmark\'s full stop (and the set-up\'s own chosen mark)', () => {
    const orange = css.split('\n').filter(line => /--nsu-orange/.test(line));
    expect(orange.map(line => line.trim().split(' {')[0].split(' ').slice(0, 3).join(' '))).toEqual([
      'background: var(--nsu-orange);',
      'border-color: var(--nsu-orange);',
      '.setup-appearance-mini-nav > i',
    ]);
  });

  test('the main button carries the forward arrow, not the one that means "leaves the app"', () => {
    const tsx = readFileSync(join(process.cwd(), 'components/onboarding/AppearanceChoice.tsx'), 'utf8');
    expect(tsx).toMatch(/Start studying <ArrowRight size=\{12\} \/>/);
    expect(tsx).not.toMatch(/ArrowUpRight/);
  });
});
