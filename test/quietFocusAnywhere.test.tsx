/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Area 9, Part 2 (kind e): focus that arrives without a key is quiet everywhere, not only through the
 * modal hook: a screen focusing its own heading, a sheet's Close as it opens, the control a closed layer
 * returns to. After a key press the ring is back.
 */
import { afterEach, describe, expect, test } from 'vitest';
import '@/hooks/useModal';

afterEach(() => { document.body.innerHTML = ''; });

describe('focus that arrives without a key', () => {
  test('after a pointer press, a control focused by the app is quiet until a key is pressed', () => {
    document.body.innerHTML = '<button id="pressed">Back</button><button id="door">Open Mind</button><input id="field" />';
    const pressed = document.getElementById('pressed') as HTMLButtonElement;
    const door = document.getElementById('door') as HTMLButtonElement;
    pressed.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
    pressed.remove();
    door.focus();
    expect(door).toHaveAttribute('data-quiet-focus');
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab' }));
    expect(door).not.toHaveAttribute('data-quiet-focus');
  });

  test('after a key, a control focused by the app keeps its ring, and fields keep their own edge', () => {
    document.body.innerHTML = '<button id="door">Open Mind</button><input id="field" />';
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab' }));
    const door = document.getElementById('door') as HTMLButtonElement;
    door.focus();
    expect(door).not.toHaveAttribute('data-quiet-focus');
    door.blur();
    window.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
    const field = document.getElementById('field') as HTMLInputElement;
    field.focus();
    expect(field).not.toHaveAttribute('data-quiet-focus');
  });
});
