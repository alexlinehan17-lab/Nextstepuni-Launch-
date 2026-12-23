/* global URLSearchParams, location, localStorage, document, navigator, sessionStorage, setTimeout */
// Run before first paint on the public documents. The signed-in app has its own setting.
(() => {
  const params = new URLSearchParams(location.search);
  let dark = true;
  try { dark = localStorage.getItem('nsu.publicTheme') !== 'light'; } catch { /* Private storage may be disabled. */ }
  if (params.has('light')) dark = false;
  if (params.has('dark')) dark = true;
  const root = document.documentElement;
  root.classList.toggle('dark', dark);
  root.style.colorScheme = dark ? 'dark' : 'light';
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', dark ? '#181818' : '#ffffff');
})();

// Chrome can cancel requests for module dependencies on a worker-controlled
// navigation. The entry then fails before React can render its error boundary.
// Retry the initial document once per tab, resetting only on a successful load.
(() => {
  if (!navigator.serviceWorker?.controller) return;
  const key = 'nsu.publicEntryRetry';
  function handle(event) {
    const script = event.target;
    if (script.tagName !== 'SCRIPT' || script.type !== 'module' || !script.src) return;
    document.removeEventListener('error', handle, true);
    document.removeEventListener('load', handle, true);
    if (event.type === 'load') {
      try { sessionStorage.removeItem(key); } catch { /* Storage is optional. */ }
      return;
    }
    const root = document.getElementById('root');
    if (!root || root.childElementCount) return;
    try {
      if (sessionStorage.getItem(key) !== script.src) {
        sessionStorage.setItem(key, script.src);
        setTimeout(() => { if (!root.childElementCount) location.reload(); }, 250);
        return;
      }
    } catch { /* Without a retry guard, only offer a manual reload. */ }
    const retry = document.createElement('a');
    retry.href = location.href;
    retry.textContent = 'This page couldn’t load. Try again.';
    retry.style.cssText = 'display:block;padding:2rem;color:CanvasText;background:Canvas;font:1rem system-ui';
    root.appendChild(retry);
  }
  document.addEventListener('error', handle, true);
  document.addEventListener('load', handle, true);
})();
