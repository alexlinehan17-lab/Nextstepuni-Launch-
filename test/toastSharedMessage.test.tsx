/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The saved message (area 15, 2 Dec 2026): useToast().showToast draws through the system's one message
 * (components/ui/Message), not the old tinted box with an icon, a hard shadow and its own X. Every caller's words
 * show as they are; the same words do not show twice; an error is read out at once; a save error from the data
 * layer still shows; a second host (a staff dashboard's own) never draws the message twice.
 */
import React from 'react';
import { act, cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { ToastProvider, useToast } from '../components/Toast';
import { MessageHost, dismissMessage } from '../components/ui/Message';
import { SAVE_ERROR_EVENT } from '../utils/logError';

afterEach(() => { act(() => dismissMessage()); cleanup(); vi.useRealTimers(); });

let show: ReturnType<typeof useToast>['showToast'] = () => {};
const Caller = () => { show = useToast().showToast; return null; };

describe('the saved message', () => {
  it('shows the caller\'s words as the system\'s one charcoal line, with no icon, X or shadow box', async () => {
    render(<ToastProvider><Caller /></ToastProvider>);
    act(() => show('Subjects updated.', 'success'));
    const line = await screen.findByText('Subjects updated.', { selector: '.ui-toast-text' });
    const toast = line.closest('.ui-toast')!;
    expect(toast).toHaveClass('frame-float', 'frame-float-bottom');
    expect(toast.querySelector('button, svg')).toBeNull();
    expect(toast.outerHTML).not.toMatch(/shadow-\[|bg-emerald|bg-red|border-\[#/);
    expect(screen.getByRole('status')).toHaveTextContent('Subjects updated.');
  });

  it('reads an error out at once, and shows a save error from the data layer', async () => {
    render(<ToastProvider><Caller /></ToastProvider>);
    act(() => { window.dispatchEvent(new CustomEvent(SAVE_ERROR_EVENT, { detail: { message: "Couldn't save your plan." } })); });
    expect(await screen.findByRole('alert')).toHaveTextContent("Couldn't save your plan.");
    expect(document.querySelector('.ui-toast-text')).toHaveTextContent("Couldn't save your plan.");
  });

  it('shows one message at a time, does not repeat the same words, and leaves after its time', async () => {
    vi.useFakeTimers();
    render(<ToastProvider><Caller /></ToastProvider>);
    act(() => { show('First.', 'info'); });
    act(() => { vi.advanceTimersByTime(50); });
    act(() => { show('First.', 'info'); show('Second.', 'info', 4000); });
    act(() => { vi.advanceTimersByTime(50); });
    expect(document.querySelectorAll('.ui-toast')).toHaveLength(1);
    expect(document.querySelector('.ui-toast-text')).toHaveTextContent('Second.');
    act(() => { vi.advanceTimersByTime(4500); });
    act(() => { vi.advanceTimersByTime(300); });
    expect(document.querySelector('.ui-toast')).toBeNull();
  });

  it('draws once when a staff dashboard mounts its own host inside the app\'s', async () => {
    render(<ToastProvider><Caller /><MessageHost /></ToastProvider>);
    act(() => show('Saved.', 'success'));
    await screen.findByText('Saved.', { selector: '.ui-toast-text' });
    expect(document.querySelectorAll('.ui-toast')).toHaveLength(1);
  });
});
