/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Area 12b, piece 3 (the owner, 29 Nov 2026: "The calander icon should be white in dark mode here", the
 * Study profile's "Exam start date"). A date, time or month box is partly drawn by the browser: its
 * calendar mark and the picker it opens follow the box's colour-scheme, not the app's colours. In dark the
 * box tells the browser it is dark; in light nothing changes; a surface that stays light inside a dark app
 * (onboarding's orange pages, the sign-in pages) keeps its boxes light. The scheme is a token, so it is
 * decided where the field colours are.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const ROOT = resolve(__dirname, '..');
const read = (file: string) => readFileSync(resolve(ROOT, file), 'utf8');
const css = read('index.css');

function tokensIn(selector: string): Map<string, string> {
  const re = new RegExp(String.raw`(?:^|\})\s*${selector}\s*\{([\s\S]*?)\n\}`, 'm');
  const body = css.match(re)?.[1] ?? '';
  const out = new Map<string, string>();
  for (const m of body.matchAll(/(--[a-z0-9-]+)\s*:\s*([^;]+);/g)) out.set(m[1], m[2].trim());
  return out;
}

describe('date, time and month boxes follow the theme', () => {
  it('the field scheme is a token: light in the light set, dark in the dark set', () => {
    expect(tokensIn(':root').get('--field-scheme')).toBe('light');
    expect(tokensIn(String.raw`\.dark`).get('--field-scheme')).toBe('dark');
  });

  it('every date, time, month and date-time box takes its colour-scheme from that token', () => {
    const rule = css.match(/input:is\(([^)]*)\)\s*\{\s*color-scheme:\s*var\(--field-scheme\);\s*\}/);
    expect(rule).not.toBeNull();
    for (const type of ['date', 'time', 'month', 'datetime-local']) expect(rule?.[1]).toContain(`[type="${type}"]`);
  });

  it('a surface that stays light inside a dark app keeps its boxes light', () => {
    expect(read('components/onboarding/onboarding.css')).toMatch(/\.setup-flow\[data-surface=orange\]\{[^}]*--field-scheme:light/);
    expect(read('components/account-entry.css')).toMatch(/\.account-entry\{[^}]*--field-scheme:light/);
  });
});
