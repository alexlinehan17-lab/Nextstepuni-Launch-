/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The Mark Bank "Leave session?" box (SessionScreen.tsx, className "mb-exit"). Alex, 4 Dec 2026, on the
 * new design: "This needs to be changed design wise, very faint." Both buttons' words came out 11px, grey
 * and spaced like the small label above them, in light and dark: the box's label rule matched every span
 * in the box (`.mb-exit span`), and the shared Button puts its words in a span. The rule now names the
 * label alone. A style for the box must never reach into its buttons.
 */
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, test } from 'vitest';

const css = readFileSync(resolve(__dirname, '../components/MarkBank/practice-card.css'), 'utf8');
const session = readFileSync(resolve(__dirname, '../components/MarkBank/SessionScreen.tsx'), 'utf8');
const selectors = (text: string) => [...text.replace(/\/\*[\s\S]*?\*\//g, '').matchAll(/([^{}]+)\{/g)]
  .flatMap(match => match[1].split(',').map(part => part.trim()))
  .filter(Boolean);

describe('the Mark Bank leave box', () => {
  test('styles its small label by the label\'s own class, never every span in the box', () => {
    const exit = selectors(css).filter(selector => /\.mb-exit\b/.test(selector));
    expect(exit).toContain('.mb-practice .mb-exit .mb-scheme-label');
    for (const selector of exit) expect(selector, selector).not.toMatch(/\.mb-exit\b[^,]*\bspan\b/);
  });

  test('its label carries that class, and its two choices are the shared buttons', () => {
    const box = session.slice(session.indexOf('className="mb-exit"'), session.indexOf('Leave review</UiButton>') + 30);
    expect(box).toContain('<span className="mb-scheme-label">Leave session?</span>');
    expect(box).toMatch(/<UiButton[^>]*kind="main"[^>]*>Keep reviewing<\/UiButton>/);
    expect(box).toMatch(/<UiButton[^>]*>Leave review<\/UiButton>/);
  });
});
