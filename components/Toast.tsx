/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { createContext, useContext, useCallback, useEffect } from 'react';
import { MessageHost, isMessageShowing, showMessage } from './ui/Message';
import { SAVE_ERROR_EVENT, type SaveErrorDetail } from '../utils/logError';

// ── Types ──────────────────────────────────────────────────

type ToastType = 'error' | 'success' | 'warning' | 'info';

interface ToastContextValue {
  showToast: (message: string, type?: ToastType, duration?: number) => void;
}

// ── Context ────────────────────────────────────────────────

const ToastContext = createContext<ToastContextValue>({
  showToast: () => {},
});

export const useToast = () => useContext(ToastContext);

// ── Provider ───────────────────────────────────────────────

/** Every save's message is the system's one message (components/ui/Message: one charcoal line above the tab bar,
 *  four seconds, one at a time; area 15, 2 Dec 2026). It was a tinted box with an icon, a hard offset shadow and its
 *  own X. The words are the caller's, unchanged; the same words are not shown twice while they show; an error is
 *  read out at once (it was role alert), the rest politely. */
export const ToastProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const showToast = useCallback((message: string, type: ToastType = 'error', duration: number = 4000) => {
    if (isMessageShowing(message)) return;
    showMessage(message, { duration, urgent: type === 'error' });
  }, []);

  // Bridge: the data layer (hooks, contexts, plain async fns) reports save
  // failures via a window event (see utils/logError.ts → reportSaveError) so it
  // can surface a toast without holding this context. The dedupe in showToast
  // keeps a burst of failures to a single visible toast.
  useEffect(() => {
    const onSaveError = (e: Event) => {
      const detail = (e as CustomEvent<SaveErrorDetail>).detail;
      showToast(detail?.message ?? "Couldn't save — check your connection", 'error');
    };
    window.addEventListener(SAVE_ERROR_EVENT, onSaveError);
    return () => window.removeEventListener(SAVE_ERROR_EVENT, onSaveError);
  }, [showToast]);

  return (
    <ToastContext.Provider value={{ showToast }}>
      {children}

      {/* Offline: one notice, the shared message (components/OfflineBanner.tsx). */}
      <MessageHost />
    </ToastContext.Provider>
  );
};
