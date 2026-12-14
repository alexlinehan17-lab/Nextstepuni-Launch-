/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The counsellor's student panel floats (Alex, 9 Dec 2026). On today's panel he saw it run to the top, right and
 * bottom edges, and the X and the three dots "too close the the edges of the box"; he asked for "a rounded
 * rectangle that doesn't touch the edges of the screen" and chose direction A, "the floating on the right".
 * - On an iPad or a laptop the panel is a card clear of the top, right and bottom edges by the frame's gap
 *   (measured from the safe box), every corner rounded at --r-float, a 1px line round it, sliding in from the right.
 * - Its bar sits inside the card: no inset of its own, the X and the three dots 20px in, the laptop bar's pull of
 *   the X 10px outwards undone (it put the X half outside the panel).
 * - The X "in a box" in his screenshot was the keyboard ring, brought back by the screenshot's keys: a modifier on
 *   its own, or a shortcut with Command or Control, now leaves a quiet focus quiet; Tab still brings the ring back.
 */
import { useState } from 'react';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, test } from 'vitest';
import { Sheet } from '@/components/ui/Sheet';
import { resetBodyScrollLock } from '@/utils/bodyScrollLock';

afterEach(() => { cleanup(); resetBodyScrollLock(); });

const read = (file: string) => readFileSync(join(process.cwd(), file), 'utf8');
const rule = (css: string, selector: string) => {
  const at = css.indexOf(`${selector} {`);
  expect(at, `${selector} has a rule`).toBeGreaterThan(-1);
  return css.slice(at, css.indexOf('}', at) + 1);
};

test('on an iPad or a laptop the student panel is a card floating at the right, clear of three edges', () => {
  const css = read('components/gc/gc-8a.css');
  const tray = rule(css, '.gc8-over.gc8-tray');
  expect(tray).toContain('top: calc(var(--frame-gap, 16px) + var(--safe-top));');
  expect(tray).toContain('right: calc(var(--frame-gap, 16px) + var(--safe-right));');
  expect(tray).toContain('bottom: calc(var(--frame-gap, 16px) + var(--safe-bottom));');
  expect(tray).toContain('left: auto !important;');
  expect(tray).toContain('width: min(640px, calc(100vw - 2 * var(--frame-gap, 16px) - var(--safe-left) - var(--safe-right)));');
  expect(tray).toContain('border: 1px solid var(--outline-soft);');
  expect(tray).toContain('border-radius: var(--r-float);');
  expect(tray).toContain('box-shadow: var(--float);');
  expect(tray).not.toContain('border-left');
  // It slides in from the right, as shown in direction A, and holds still with reduced motion.
  expect(tray).toContain('animation: gc8-tray-in var(--t-step) var(--ease-sheet) both;');
  expect(css).toMatch(/@keyframes gc8-tray-in \{ from \{ transform: translateX\(calc\(100% \+ var\(--frame-gap, 16px\) \+ var\(--safe-right\)\)\); \} to \{ transform: none; \} \}/);
  expect(css).toContain('@media (prefers-reduced-motion: reduce) { .gc8-over.gc8-tray, .gc8-scrim { animation: none; } }');
  expect(read('index.css')).toContain('--r-float: 32px;');
});

test('the X and the three dots sit inside the card, and the bar adds no inset of its own', () => {
  const css = read('components/gc/gc-8a.css');
  expect(rule(css, '.gc8-tray .gc8-sd-bar.ui-bar')).toContain('padding-top: 12px;');
  const row = rule(css, '.gc8-tray .gc8-sd-bar .ui-bar-row');
  expect(row).toContain('height: 52px;');
  expect(row).toContain('padding: 0 20px;');
  expect(rule(css, '.gc8-tray .gc8-sd-bar .ui-bar-row > .ui-bar-slot:first-child')).toContain('margin-left: 0;');
  // The laptop bar's row these beat: 72px, no side padding, the X pulled 10px out.
  expect(read('components/ui/parts.css')).toMatch(/\.ui-bar-row > \.ui-bar-slot:first-child \{ margin-left: -10px; \}/);
});

function OpensItself() {
  const [open, setOpen] = useState(true);
  return <Sheet open={open} title="Student profile" onClose={() => setOpen(false)}><button type="button">Send encouragement</button></Sheet>;
}

test('a screenshot\'s keys (a modifier alone, or a Command shortcut) leave a quiet focus quiet; Tab brings the ring back', async () => {
  fireEvent.pointerDown(window);
  render(<OpensItself />);
  const close = await screen.findByRole('button', { name: 'Close' });
  await waitFor(() => expect(document.activeElement).toBe(close));
  expect(close).toHaveAttribute('data-quiet-focus');
  for (const key of ['Meta', 'Shift', 'Control', 'Alt']) fireEvent.keyDown(window, { key });
  fireEvent.keyDown(window, { key: '4', metaKey: true, shiftKey: true });
  fireEvent.keyDown(window, { key: 'c', ctrlKey: true });
  expect(close).toHaveAttribute('data-quiet-focus');
  fireEvent.keyDown(window, { key: 'Tab' });
  expect(close).not.toHaveAttribute('data-quiet-focus');
});
