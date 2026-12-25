// CERTLE is an anonymous browser game, independent of the signed-in account.
// Keep only its documented keys on an unauthenticated boot, never on logout,
// password reset or account deletion. Do not preserve arbitrary namespace keys.
const isPublicGameKey = (key: string): boolean =>
  ['nextstepuni.certle.v2', 'nextstepuni.certle.stats.v1', 'landing.today.v1'].includes(key)
  || /^nextstepuni\.certle\.draft:\d{4}-\d{2}-\d{2}:[a-z0-9_-]+$/i.test(key);

/** The longest start-up or sign-out waits for the browser to delete the oral practice recordings. */
export const ORAL_TAKES_CLEAR_WAIT_MS = 1500;

/**
 * The sign-in passed from one account to another with no moment signed out between (it changed in another tab, which
 * emptied the device as it did). Only this tab still holds the first account's things. The device's own storage may
 * already be the second account's, and is left alone.
 */
export function clearTabSessionData(): void {
  window.dispatchEvent(new Event('nextstepuni:session-cleared'));
  try { window.sessionStorage.clear(); } catch { /* Storage may be unavailable. */ }
}

/** Clear account-linked browser state when a person leaves a shared device. */
export async function clearLocalSessionData(
  { preservePublicGames = false }: { preservePublicGames?: boolean } = {},
): Promise<void> {
  window.dispatchEvent(new Event('nextstepuni:session-cleared'));
  try {
    if (preservePublicGames) {
      const storage = window.localStorage;
      for (let i = storage.length - 1; i >= 0; i--) {
        const key = storage.key(i);
        if (key !== null && !isPublicGameKey(key)) storage.removeItem(key);
      }
    } else {
      window.localStorage.clear();
    }
  } catch { /* Storage may be unavailable. */ }
  try { window.sessionStorage.clear(); } catch { /* Storage may be unavailable. */ }

  // Oral practice audio is intentionally device-only and therefore must not
  // remain available to the next person using the same browser profile.
  // Never hold up start-up or sign-out for it: where the browser's database refuses (it throws) or never answers (a
  // private window, a home-screen web app), the app started blank and stayed blank, because start-up waits for this
  // before it shows the sign-in screen (found in real Safari, 7 December 2026). Give up after a moment.
  if (typeof indexedDB !== 'undefined') {
    await new Promise<void>(resolve => {
      const timer = setTimeout(resolve, ORAL_TAKES_CLEAR_WAIT_MS);
      const done = () => { clearTimeout(timer); resolve(); };
      try {
        const request = indexedDB.deleteDatabase('oral-trainer-takes');
        request.onsuccess = done;
        request.onerror = done;
        request.onblocked = done;
      } catch {
        done();
      }
    });
  }
}
