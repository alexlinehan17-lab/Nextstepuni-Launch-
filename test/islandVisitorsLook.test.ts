/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * My Island's visitors in the system (area 12d, piece 3). Alex, 29 Nov 2026, of Wisp's card: "This feels AI and
 * looks wrong in dark mode, like I think we missed these cards in the first design pass." The frame only: one
 * typeface, labels in ink-muted small capitals, the wish on the sheet under a hairline (no box), one surface (no
 * darker block inside the sheet), the charcoal main action with the forward arrow, a box you press with a thin line
 * and no shadow. The drawings, the island tiles, the wonder and every word stay as they are.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, test } from 'vitest';

const read = (path: string) => readFileSync(join(process.cwd(), path), 'utf8');
const frame = read('components/journey/journey-frame.css').replace(/\/\*[\s\S]*?\*\//g, ' ');
const SHEET = '.island-sheet .journey-paper.jm-sheet-inner .visitor-panel';
const BOOK = '.journey-paper.journey-paper.jm-frame .jm-page';
const ruleIn = (selector: string) => {
  const at = frame.indexOf(`${selector} {`);
  expect(at, `${selector} has a rule`).toBeGreaterThanOrEqual(0);
  return frame.slice(at, frame.indexOf('}', at));
};

describe('a visitor\'s card on the sheet', () => {
  test('one surface: the card lies on the sheet itself, no darker block and no padding of its own', () => {
    expect(ruleIn(SHEET)).toMatch(/padding:\s*0;\s*background:\s*none;\s*color:\s*var\(--ink-primary\);\s*font-family:\s*var\(--font-ui\)/);
  });

  test('their little wish lies on the sheet under a hairline, not in a box', () => {
    expect(ruleIn(`${SHEET} .visitor-wish`)).toMatch(/background:\s*none;\s*border:\s*0;\s*border-top:\s*1px solid var\(--hairline\);\s*border-radius:\s*0/);
  });

  test('the names and headings in the one typeface, regular weight; the labels in ink-muted small capitals', () => {
    expect(frame).toMatch(new RegExp(`${SHEET.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')} :is\\(h2, h3, \\.visitor-letter-signature, \\.crew-sticker > span, \\.visitor-wonder-preview strong\\) \\{ font-family: var\\(--font-ui\\); font-weight: 400;`));
    expect(frame).toMatch(/:is\(\.eyebrow, \.visitor-role, \.visitor-wonder-preview small, \.visitor-gift-includes, \.crew-sticker > small\) \{\s*color: var\(--ink-muted\); font: 400 11px\/14px var\(--font-ui\); letter-spacing: 0\.1em; text-transform: uppercase;/);
    expect(ruleIn(`${SHEET} .visitor-letter`)).toMatch(/font:\s*400 21px\/30px var\(--font-ui\)/);
  });

  test('the main action is the charcoal button (white in dark), no hard shadow; the sticker a thin line, no shadow', () => {
    expect(ruleIn(`${SHEET} .visitor-action`)).toMatch(/background:\s*var\(--action\);\s*color:\s*var\(--action-ink\);\s*box-shadow:\s*none/);
    expect(ruleIn(`${SHEET} .crew-sticker`)).toMatch(/border:\s*1px solid var\(--outline-soft\);[^}]*box-shadow:\s*none/);
  });
});

describe('the visitors\' book and the Wonder tiles', () => {
  test('a card you press: a thin line, no shadow and no lift; the chosen filter is the ink outline', () => {
    expect(frame).toMatch(/\.jm-page \.visitor-collection-card:hover \{ background: var\(--surface-paper\); border: 1px solid var\(--outline-soft\); border-radius: var\(--r-box\); box-shadow: none; transform: none; \}/);
    expect(ruleIn(`${BOOK} .visitor-filters button[aria-pressed=true]::before`)).toMatch(/border-color:\s*var\(--ink-primary\)/);
  });

  test('the counter keeps the readout mono', () => {
    expect(ruleIn(`${BOOK} .visitors-book-count`)).toMatch(/"Departure Mono"/);
  });
});

describe('arrows that stay in the app', () => {
  test('no up-right arrow (it means "leaves the app") on a visitor\'s card or in the book', () => {
    for (const file of ['components/journey/visitors/VisitorPanel.tsx', 'components/journey/visitors/VisitorsBook.tsx']) {
      expect(read(file)).not.toMatch(/ArrowUpRight/);
      expect(read(file)).toMatch(/ArrowRight/);
    }
  });
});
