/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { lockBodyScroll } from '../utils/bodyScrollLock';
import { useEffect, useRef, type RefObject } from 'react';

interface ModalOptions {
  closeDisabled?: boolean;
  initialFocus?: 'first' | 'dialog';
}
const activeModals: symbol[] = [];

/** True while a dialog or sheet that takes Escape for itself is open (area 8a: an over-screen
 *  under it leaves the key to it, as OverScreen's contract says). */
export function hasOpenModal(): boolean {
  return activeModals.length > 0;
}
/** Whether the student's last act was a key press. A dialog or sheet that opens by itself (the island
 *  welcome on a first visit) or from a tap still takes focus, but quietly: the ring is for the
 *  keyboard, so it shows again on the next key press (area 9; SWEEP, the ring on a sheet's Close). */
let keyboardLast = false;
const QUIET = 'data-quiet-focus';
const MODIFIER_KEYS = new Set(['Shift', 'Meta', 'Control', 'Alt', 'AltGraph', 'CapsLock', 'Fn', 'OS']);
if (typeof window !== 'undefined') {
  window.addEventListener('pointerdown', () => { keyboardLast = false; }, true);
  window.addEventListener('keydown', event => {
    // A modifier on its own, or a shortcut held with Command or Control (Command-Shift-4 for a screenshot, Command-C),
    // is not moving round the page with the keys, so a quiet focus stays quiet (Alex's screenshot of the counsellor's
    // student panel, 9 Dec 2026, showed the X "in a box": the ring came back for the screenshot's keys).
    if (MODIFIER_KEYS.has(event.key) || event.metaKey || event.ctrlKey) return;
    keyboardLast = true;
    document.querySelectorAll(`[${QUIET}]`).forEach(el => el.removeAttribute(QUIET));
  }, true);
  // Focus that arrives without a key (a screen focusing its own heading, a sheet's Close on opening, the
  // control a closed layer returns to, after a tap or a click) is quiet too: the ring is for the keyboard.
  // Chrome otherwise draws it when the pressed control has gone before focus moves (area 9 Part 2, kind e).
  // Fields keep their own focus edge (design/quiet-focus.css).
  document.addEventListener('focusin', event => {
    const target = event.target;
    if (keyboardLast || !(target instanceof HTMLElement) || target.matches('input, textarea, select, [contenteditable="true"]')) return;
    target.setAttribute(QUIET, '');
    target.addEventListener('blur', () => target.removeAttribute(QUIET), { once: true });
  }, true);
}
/** For a control that takes focus by itself on arrival (autoFocus): the attribute that keeps its
 *  ring quiet until a key is pressed, or nothing when the student is using the keyboard. */
export function quietFocus(): '' | undefined {
  return keyboardLast ? undefined : '';
}
/** Moves focus to a control the student did not press (a dialog's first control, the control a closed
 *  layer returns to): quietly after a tap, with the ring after a key. */
export function placeFocus(target: HTMLElement, options?: FocusOptions) {
  if (!keyboardLast) {
    target.setAttribute(QUIET, '');
    target.addEventListener('blur', () => target.removeAttribute(QUIET), { once: true });
  }
  target.focus(options);
}
const focusableSelector = 'button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

/** One focus owner, scroll lock and dismissal contract for every modal. */
export function useModal(isOpen: boolean, onClose: () => void, dialogRef?: RefObject<HTMLElement | null>, options: ModalOptions = {}) {
  const latest = useRef({ onClose, ...options });
  latest.current = { onClose, ...options };
  useEffect(() => {
    if (!isOpen) return;
    const token = Symbol('modal');
    const previousFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    const releaseScroll = lockBodyScroll();
    activeModals.push(token);
    const isTop = () => activeModals.at(-1) === token;
    const getDialog = () => dialogRef?.current ?? Array.from(document.querySelectorAll<HTMLElement>('[role="dialog"][aria-modal="true"]')).at(-1);
    const controls = (dialog: HTMLElement) => Array.from(dialog.querySelectorAll<HTMLElement>(focusableSelector)).filter(el => {
      const style = getComputedStyle(el);
      return !el.closest('[hidden], [inert], [aria-hidden="true"]') && style.display !== 'none' && style.visibility !== 'hidden';
    });
    let focusFrame = 0;
    const portalFrame = requestAnimationFrame(() => {
      focusFrame = requestAnimationFrame(() => {
        if (!isTop()) return;
        const dialog = getDialog();
        if (dialog?.contains(document.activeElement)) return;
        if (dialog) placeFocus(latest.current.initialFocus === 'dialog' ? dialog : controls(dialog)[0] ?? dialog);
      });
    });
    const handleKeyDown = (event: KeyboardEvent) => {
      if (!isTop() || event.defaultPrevented) return;
      if (event.key === 'Escape') {
        event.preventDefault();
        event.stopPropagation();
        if (!latest.current.closeDisabled) latest.current.onClose();
        return;
      }
      if (event.key !== 'Tab') return;
      const dialog = getDialog();
      if (!dialog) return;
      const focusable = controls(dialog);
      if (!focusable.length) { event.preventDefault(); dialog.focus(); return; }
      const first = focusable[0], last = focusable[focusable.length - 1];
      const active = document.activeElement;
      if (active === dialog || !dialog.contains(active)) {
        event.preventDefault(); (event.shiftKey ? last : first).focus();
      } else if (event.shiftKey && active === first) {
        event.preventDefault(); last.focus();
      } else if (!event.shiftKey && active === last) {
        event.preventDefault(); first.focus();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => {
      const wasTop = isTop();
      activeModals.splice(activeModals.indexOf(token), 1);
      window.removeEventListener('keydown', handleKeyDown);
      cancelAnimationFrame(portalFrame);
      cancelAnimationFrame(focusFrame);
      releaseScroll();
      if (wasTop && previousFocus?.isConnected) previousFocus.focus();
    };
  }, [dialogRef, isOpen]);
}
