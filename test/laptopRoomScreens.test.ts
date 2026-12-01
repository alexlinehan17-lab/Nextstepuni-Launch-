/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Every other laptop screen uses the room (area 12d, piece 5). Alex, 29 Nov 2026, shown every student laptop
 * screen today and spread out: "I think wow, amazing they all look better in the Spread out view, so implement
 * that". The rule: the room beside the sidebar less 48px at each side, up to 1280px (index.css --page-w); the
 * extra room goes to more cards to a row, a character or cover at a real size, or two halves centred on each
 * other; no card or control grows; a bar spans the same width as its page. Phones and iPads do not change, so
 * each rule here is scoped to the laptop.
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

describe('the frame owns the laptop page', () => {
  const frame = read('components/ui/frame.css');

  test('.frame-laptop-page is the room less --page-m at each side, up to the cap, centred', () => {
    const rule = ruleIn(frame, '.frame-laptop-page');
    expect(rule).toMatch(/max-width:\s*var\(--page-max\)/);
    expect(rule).toMatch(/padding-inline:\s*var\(--page-m\)/);
    expect(rule).toMatch(/margin-inline:\s*auto/);
  });

  test('a tool\'s own column rules stand aside for it (today\'s columns stay for tools not yet on it, and iPads)', () => {
    expect(ruleIn(read('components/launchpad/launchpad.css'), '.launchpad-approved:not(.frame-laptop-page)')).toMatch(/max-width:\s*1140px/);
    expect(read('components/launchpad/catalogue.css')).toMatch(/\.lp7-host > main\.launchpad-approved:not\(\.frame-laptop-page\) \{ max-width: 952px !important; \}/);
  });
});

describe('the Launchpad (the survey\'s section 6)', () => {
  const css = read('components/launchpad/catalogue.css');

  test('four of today\'s boxes to a row once the page has the room, the card dealer a little larger', () => {
    expect(ruleIn(css, '.frame-laptop-page .lp7-catalogue')).toMatch(/container:\s*lp7-catalogue \/ inline-size/);
    expect(css).toMatch(/@container lp7-catalogue \(min-width: \d+px\) \{\s*\.frame-laptop-page \.lp7-tools \{ grid-template-columns: repeat\(4, minmax\(0, 1fr\)\); \}/);
    expect(ruleIn(css, '.frame-laptop-page .lp7-dealer')).toMatch(/width:\s*148px;\s*height:\s*148px/);
  });
});
