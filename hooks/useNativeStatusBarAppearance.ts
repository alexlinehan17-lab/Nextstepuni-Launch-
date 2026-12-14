import { useLayoutEffect } from 'react';

/** Full-screen experiences can own a palette independently of account settings. Null: the screen
 *  owns none just now, so the status bar follows the theme (the Listening Studio side by side, whose
 *  top is the page in light and in dark). */
export function useNativeStatusBarAppearance(appearance: 'light' | 'dark' | null) {
  useLayoutEffect(() => {
    const root = document.documentElement;
    if (!appearance || !root.classList.contains('native-ios')) return;
    const previous = root.dataset.nativeStatusBarAppearance;
    root.dataset.nativeStatusBarAppearance = appearance;
    return () => {
      if (previous === undefined) delete root.dataset.nativeStatusBarAppearance;
      else root.dataset.nativeStatusBarAppearance = previous;
    };
  }, [appearance]);
}
