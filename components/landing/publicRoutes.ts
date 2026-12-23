// Some installed app workers predate /faq and /tools. They serve the student
// dashboard for those URLs until their update finishes. All of them pass
// /landing through to the site, including its query string.
const guidePath = /^\/(?:faq|tools\/[a-z-]+)$/;

export function publicHref(path: string, dark: boolean, controlled = !!navigator.serviceWorker?.controller) {
  const theme = dark ? '' : '?light';
  if (!controlled) return path + theme;
  if (guidePath.test(path)) return '/landing?guide=' + path.slice(1) + (dark ? '' : '&light');
  // Explicit theme parameters also bypass a previous worker's clean-URL
  // precache of research.html and certle.html. usePublicTheme normalises them.
  return path + (dark ? '?dark' : '?light');
}

export function canonicalGuide(url: URL) {
  const path = '/' + url.searchParams.get('guide');
  if (url.pathname !== '/landing' || !guidePath.test(path)) return;
  const canonical = new URL(url.href);
  canonical.pathname = path;
  canonical.searchParams.delete('guide');
  return canonical;
}
