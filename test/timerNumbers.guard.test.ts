/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The study clocks count in the app's own figures; every other readout keeps
 * the pixel-style numbers (Departure Mono).
 *
 * Alex chose the study timer "Rule" with pixel-style numbers on 24 Nov 2026
 * and held the countdown to them on 26 Nov ("I thought we were doing the kind
 * of pixelated text for the study timer?"). On 2 Dec 2026 he asked to see
 * other directions ("Let's see some different directions for the numbers in
 * the timer, as opposed to the pixel digits"), and on 3 Dec 2026 he chose A,
 * the app's own figures: "The Timer's numbers - I think A for this".
 *
 * So the room's countdown, the small timer over the app and set-up's "Your
 * session" box are one shared clock style, `t-clock` (ABC Diatype, tabular
 * figures, the colon in its own span), and no local rule sets their typeface.
 * Elapsed / planned under the Rule, the pause screen's line of time and every
 * other readout (`t-readout`, `ui-readout`) stay in the pixel-style face.
 */
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { expect, test } from 'vitest';

const source = (path: string) => readFileSync(resolve(__dirname, '..', path), 'utf8');
const read = (path: string) => source(path).replace(/\/\*[\s\S]*?\*\//g, '');

const rules = (css: string) => [...css.matchAll(/([^{}]+)\{([^{}]*)\}/g)].map(([, selector, body]) => ({ selector, body }));
const setsTypeface = (body: string) => /(^|[;\s])font(-family)?\s*:/.test(body);

/** The bodies of every rule whose selector names `className` and which sets a typeface. */
function typefaceRules(css: string, className: string): string[] {
  return rules(css)
    .filter(({ selector }) => new RegExp(`\\.${className}(?![\\w-])`).test(selector))
    .map(({ body }) => body)
    .filter(setsTypeface);
}

/** The bodies of every rule whose selector contains `part` and which sets a typeface. */
function typefaceRulesAt(css: string, part: string): string[] {
  return rules(css).filter(({ selector }) => selector.includes(part)).map(({ body }) => body).filter(setsTypeface);
}

test('the shared clock style is the app\'s own figures, tabular, with its colon kept to its own width', () => {
  const clock = typefaceRules(read('index.css'), 't-clock');
  expect(clock).toHaveLength(1);
  expect(clock[0]).toContain('ABC Diatype');
  expect(clock[0]).not.toContain('Departure Mono');
  expect(clock[0]).toMatch(/font-variant-numeric:\s*tabular-nums/);
  const colon = rules(read('index.css')).find(({ selector }) => /\.t-clock-colon(?![\w-])/.test(selector));
  expect(colon?.body).toMatch(/font-variant-numeric:\s*normal/);
  expect(source('components/study/StudySessionTimer.tsx')).toMatch(/export function ClockFigures[\s\S]*?className="t-clock-colon"/);
});

test.each([
  ['the room\'s countdown', 'components/study/StudySessionTimer.tsx', 'ss-timer-digits'],
  ['the small timer over the app', 'components/study/StudyMiniTimer.tsx', 'study-mini-digits'],
  ['set-up\'s "Your session" box', 'components/study/StudySessionSetup.tsx', 'sset-readout'],
])('%s is drawn in the shared clock style, its colon in its own span', (_name, file, className) => {
  const markup = source(file);
  const classNames = [...markup.matchAll(/className=(?:"([^"]*)"|\{`([^`]*)`\})/g)].map(([, plain, template]) => plain ?? template);
  const own = classNames.filter(value => new RegExp(`(^|\\s)${className}(?![\\w-])`).test(value));
  expect(own.length).toBeGreaterThan(0);
  for (const value of own) {
    expect(value).toMatch(/(^|\s)t-clock(?![\w-])/);
    expect(value).not.toMatch(/(^|\s)t-readout(?![\w-])/);
  }
  expect(markup).toContain('<ClockFigures time=');
});

test.each([
  ['components/study/study-room.css', 'ss-timer-digits'],
  ['components/study/study-session.css', 'ss-timer-digits'],
  ['components/study/study-mini-timer.css', 'study-mini-digits'],
  ['components/study/study-setup.css', 'sset-readout'],
])('no rule in %s sets the typeface of .%s: the clock style is made once', (file, className) => {
  expect(typefaceRules(read(file), className)).toEqual([]);
});

test('elapsed / planned under the Rule and the pause screen\'s line of time stay pixel-style', () => {
  const css = read('components/study/study-room.css');
  for (const part of ['.ss-timer-footer > div:last-child', '.study-break-context span']) {
    const found = typefaceRulesAt(css, part);
    expect(found.length).toBeGreaterThan(0);
    for (const body of found) expect(body).toContain('Departure Mono');
  }
});

test('the readout style every other counter shares is the pixel-style face', () => {
  for (const [file, className] of [['index.css', 't-readout'], ['components/ui/parts.css', 'ui-readout']]) {
    const found = typefaceRules(read(file), className);
    expect(found.length).toBeGreaterThan(0);
    for (const body of found) expect(body).toContain('Departure Mono');
  }
});
