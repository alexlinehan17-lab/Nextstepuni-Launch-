/* global URLSearchParams, location, localStorage, document */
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
