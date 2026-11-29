/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Onboarding follows the phone's dark setting (r5-onboarding, agreed 26 Nov
 * 2026; until then it was always light): true when the device prefers dark,
 * or the app is already in dark mode. The orange pages stay orange either way.
 * The summary is the exception: there the student's own pick is the page
 * (useSummaryAppearance, below).
 */
import { useEffect, useLayoutEffect, useState } from 'react';

const QUERY = '(prefers-color-scheme: dark)';

/** While the summary holds <html> to the student's pick, the app's own class (null otherwise). */
let appClassHeld: boolean | null = null;

function read(): boolean {
  if (typeof window === 'undefined') return false;
  const prefers = typeof window.matchMedia === 'function' && window.matchMedia(QUERY).matches;
  return prefers || (appClassHeld ?? document.documentElement.classList.contains('dark'));
}

export function useFlowDark(): boolean {
  const [dark, setDark] = useState(read);
  useEffect(() => {
    if (typeof window === 'undefined') return undefined;
    const update = () => setDark(read());
    const media = typeof window.matchMedia === 'function' ? window.matchMedia(QUERY) : null;
    media?.addEventListener?.('change', update);
    const observer = new MutationObserver(update);
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    return () => {
      media?.removeEventListener?.('change', update);
      observer.disconnect();
    };
  }, []);
  return dark;
}

/**
 * On the summary the student's Light or Dark pick is the whole page, at once on
 * the tap (owner, 29 Nov 2026: "Fix"). The app's theme is the `dark` class on
 * <html> (hooks/useSettings.ts), and the flow inherits it: the tokens, every
 * `.dark` rule and Tailwind's `dark:` styles key off an ancestor's class, so a
 * light scope inside a dark document cannot undo them. While the summary shows,
 * <html> carries the pick, and keeps it if the app's settings set the class again.
 * When the summary goes (Back, an Edit, leaving set-up) <html> gets the app's own
 * setting back (`appDark`; the class as found where there is no settings context).
 * Meanwhile useFlowDark reads that setting, not the pick, so the white step Back
 * returns to is drawn as it was from its first render. Finishing saves the pick
 * through the settings, so the app then keeps it.
 */
export function useSummaryAppearance(pick: 'dark' | 'light' | null, appDark?: boolean) {
  useLayoutEffect(() => {
    if (pick === null || typeof document === 'undefined') return undefined;
    const root = document.documentElement;
    const had = root.classList.contains('dark');
    const want = pick === 'dark';
    appClassHeld = appDark ?? had;
    const keep = () => { if (root.classList.contains('dark') !== want) root.classList.toggle('dark', want); };
    keep();
    const observer = typeof MutationObserver === 'undefined' ? null : new MutationObserver(keep);
    observer?.observe(root, { attributes: true, attributeFilter: ['class'] });
    return () => {
      observer?.disconnect();
      appClassHeld = null;
      root.classList.toggle('dark', appDark ?? had);
    };
  }, [pick, appDark]);
}
