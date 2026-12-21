import { describe, expect, it } from 'vitest';
import { NavigationRoute } from 'workbox-routing/NavigationRoute.js';
import { canonicalGuide, publicHref } from '../components/landing/publicRoutes';
import { standaloneDocumentRoutes } from '../utils/pwaNavigation';

// Use the real Workbox matcher: it tests pathname + search, rather than just
// pathname. Ignoring search in a hand-written matcher hid the iframe outage.
const fallback = new NavigationRoute(async () => new Response('App shell'), {
  denylist: standaloneDocumentRoutes,
});
const usesAppShell = (path: string, origin = 'https://nextstepuni.com', route = fallback) => {
  const url = new URL(path, origin);
  const request = new Request(url);
  Object.defineProperty(request, 'mode', { value: 'navigate' });
  return route.match({ url, request, sameOrigin: true, event: {} as never });
};

describe('Standalone documents under an installed app worker', () => {
  it.each(['innovation-zone', 'module', 'papertrail'])('never puts the app shell in the %s chapter window', view => {
    for (const origin of ['https://nextstepuni.com', 'https://nextstepuni-app.web.app']) {
      expect(usesAppShell(`/landing-demo.html?view=${view}`, origin)).toBe(false);
      expect(usesAppShell(`/landing-demo.html?view=${view}&ref=chapter`, origin)).toBe(false);
    }
  });
  it.each(['/components', '/components/', '/components/index.html', '/markbank-audit', '/markbank-audit/', '/markbank-audit/index.html', '/landing', '/faq', '/faq/', '/landing-dev.html', '/tools/paper-trail', '/tools/planner?light', '/landing-demo.html', '/certle', '/certle/', '/certle.html', '/research', '/research/', '/research.html', '/research/around-the-corner', '/research-around-the-corner.html', '/privacy', '/privacy.html', '/terms', '/terms.html', '/legal/2026-09-24/privacy.html', '/legal/2026-09-24/terms.html', '/legal/2026-10-04/privacy.html'])('preserves %s with and without query parameters', path => {
    expect(usesAppShell(path)).toBe(false);
    expect(usesAppShell(`${path}?from=landing`)).toBe(false);
  });
  it.each(['/', '/?view=innovation-zone', '/?from=landing', '/landing-tools', '/faq-tools', '/certle-results', '/research-tools', '/components-tools', '/markbank-audit-tools'])('retains the app navigation fallback for %s', path => {
    expect(usesAppShell(path)).toBe(true);
  });
});

describe('Links while an older app worker is updating', () => {
  const origin = 'https://nextstepuni.com';
  const previous = new NavigationRoute(async () => new Response('App shell'), {
    denylist: [/^\/landing(?:-dev\.html|-demo\.html)?(?:\?|$)/, /^\/(?:research|certle)(?:\.html|\/)?(?:\?|$)/],
  });

  it.each(['/faq', '/tools/school-dashboards', '/tools/topic-atlas'])('opens %s through the public entry and restores the URL', path => {
    expect(usesAppShell(path, origin, previous)).toBe(true);
    for (const dark of [true, false]) {
      const href = publicHref(path, dark, true);
      expect(usesAppShell(href, origin, previous)).toBe(false);
      const url = new URL(href, origin);
      url.searchParams.set('mode', 'ecology');
      url.hash = 'example';
      const restored = canonicalGuide(url)!;
      expect(restored.pathname).toBe(path);
      expect(restored.searchParams.has('guide')).toBe(false);
      expect(restored.searchParams.has('light')).toBe(!dark);
      expect(restored.searchParams.get('mode')).toBe('ecology');
      expect(restored.hash).toBe('#example');
      expect(publicHref(path, dark, false)).toBe(path + (dark ? '' : '?light'));
    }
  });

  it.each(['/research', '/certle'])('avoids the previous clean-URL precache for %s', path => {
    for (const dark of [true, false]) {
      const href = publicHref(path, dark, true);
      expect(href).toBe(path + (dark ? '?dark' : '?light'));
      expect(usesAppShell(href, origin, previous)).toBe(false);
    }
  });

  it.each(['/landing?guide=//example.com', '/landing?guide=app', '/certle?guide=faq'])('ignores invalid guide links on %s', path => {
    expect(canonicalGuide(new URL(path, origin))).toBeUndefined();
  });
});
