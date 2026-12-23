import { useLayoutEffect, useState } from 'react';

// Returning app users may already have a worker controlling this document.
// Refresh its routing rules here too, without installing the offline app for
// first-time marketing visitors.
if (import.meta.env.PROD && 'serviceWorker' in navigator) {
  void navigator.serviceWorker.getRegistration()
    .then(registration => registration?.update())
    .catch(() => {});
}

// site-theme.js sets the initial class before the public documents render.
export function usePublicTheme() {
  const [dark, setDark] = useState(() => document.documentElement.classList.contains('dark'));
  useLayoutEffect(() => {
    const root = document.documentElement;
    root.classList.toggle('dark', dark);
    root.style.colorScheme = dark ? 'dark' : 'light';
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', dark ? '#181818' : '#ffffff');
    try { localStorage.setItem('nsu.publicTheme', dark ? 'dark' : 'light'); } catch { /* Use the URL when storage is disabled. */ }
    const url = new URL(location.href);
    url.searchParams.delete('dark');
    if (dark) url.searchParams.delete('light');
    else url.searchParams.set('light', '');
    if (url.href !== location.href) history.replaceState(history.state, '', url);
  }, [dark]);
  return [dark, setDark] as const;
}
