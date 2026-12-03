/* global document, window, requestAnimationFrame */
import assert from 'node:assert/strict';
import { spawn, execFileSync } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const integration = JSON.parse(await readFile('studio-review-inputs/integration.json'));
const hash = data => createHash('sha256').update(data).digest('hex');
for (const [file, expected] of Object.entries({ ...integration.frame, ...integration.application })) assert.equal(hash(await readFile(file)), expected, file);
for (const [file, expected] of Object.entries(integration.sources)) if (!integration.application[file]) assert.equal(hash(await readFile(file)), expected, file);
const changed = execFileSync('git', ['diff', '--name-only', integration.qaBaseline, '--', 'components', 'types', 'design', 'index.css'], { encoding: 'utf8' }).trim().split('\n').filter(Boolean);
assert.ok(changed.every(file => integration.application[file]), JSON.stringify(changed));

const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.STUDIO_BROWSER_OUTPUT);
await mkdir(output, { recursive: true });
const origin = 'http://127.0.0.1:5338';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5338', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverLog = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverLog = (serverLog + data).slice(-20000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [], images = [];
let page;
const states = [
  { name: 'untouched', draft: false }, { name: 'typed-unassessed', draft: true },
  { name: 'zero', draft: true, award: 0 }, { name: 'partial', draft: true, award: 2 },
  { name: 'full', draft: true, award: 4 }, { name: 'synthetic-components-pending', draft: true, fixture: 'components' },
];
const capture = async name => {
  await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
  const file = `${name}.png`;
  await page.screenshot({ path: resolve(output, file), animations: 'disabled' });
  images.push({ file, sha256: hash(await readFile(resolve(output, file))) });
};
try {
  let ready = false;
  for (let n = 0; n < 100; n++) {
    try { ready = (await fetch(origin + '/studio-assessment-review.html')).ok; } catch { /* Startup. */ }
    if (ready) break;
    await new Promise(done => setTimeout(done, 500));
  }
  assert.ok(ready, serverLog);
  page = await browser.newPage({ reducedMotion: 'reduce' });
  page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => { if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url()); });
  await page.route(`${origin}/__studio-frame?*`, route => {
    const q = new URL(route.request().url()).searchParams;
    const href = '/studio-assessment-review.html?' + new URLSearchParams({ theme: q.get('theme'), fixture: q.get('fixture') || '' });
    return route.fulfill({ contentType: 'text/html', body: `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe title="Isolated approved Studio assessment review" data-app-preview="${q.get('device')}" src="${href}"></iframe></body></html>` });
  });
  for (const width of [390, 1280]) for (const theme of ['light', 'dark']) for (const state of states) {
    const name = `music-q5-${width}-${theme}-${state.name}`;
    await page.setViewportSize({ width, height: width === 390 ? 844 : 800 });
    await page.goto(`${origin}/__studio-frame?${new URLSearchParams({ device: width === 390 ? 'mobile' : 'desktop', theme, fixture: state.fixture || '' })}`);
    const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    await frame.getByRole('dialog', { name: 'Listening Studio: Music 2025 Higher, Question 5' }).waitFor();
    await frame.getByRole('button', { name: 'Next: Excerpt 2', exact: true }).click();
    await frame.getByRole('button', { name: 'Next: Excerpt 3', exact: true }).click();
    if (state.draft) await frame.getByRole('textbox', { name: 'Your answer to part (f)' }).fill('Traditional melody with a modern accompaniment.');
    // Load the actual published recording. Do not manufacture readiness.
    await frame.waitForFunction(() => { const audio = document.querySelector('audio'); return audio && audio.readyState >= 3 && audio.duration > 0; });
    const media = await frame.locator('audio').evaluate(audio => ({ src: audio.currentSrc, duration: audio.duration, readyState: audio.readyState }));
    await frame.getByRole('button', { name: 'Mark my answers', exact: true }).click();
    await frame.getByLabel('0 of 15 marks', { exact: true }).waitFor();
    assert.equal(await frame.getByText(/checked without marks/).count(), 0);
    const firstSave = frame.getByRole('button', { name: 'Save 0 of 15 to Mark Bank', exact: true });
    assert.equal(await firstSave.getAttribute('aria-disabled'), 'true');
    // Deliberately challenge the disabled action; normal Playwright clicks
    // correctly refuse aria-disabled controls before reaching the save guard.
    await firstSave.click({ force: true });
    assert.deepEqual(await frame.evaluate(() => window.__studioReview.grades), []);
    if (state.award !== undefined) await frame.getByRole('button', { name: `Award ${state.award} marks for The scheme prints no answer for this part.`, exact: true }).click();
    if (state.fixture) await frame.getByRole('button', { name: 'Award 1 marks for Synthetic first component', exact: true }).click();
    await frame.getByRole('button', { name: /Sean-nós/ }).click();
    const got = 1 + (state.award ?? 0);
    await frame.getByLabel(`${got} of 15 marks`, { exact: true }).waitFor();
    const pending = state.award === undefined && (state.draft || Boolean(state.fixture));
    assert.equal(await frame.getByText('1 part has an unfinished assessment and will not be saved.', { exact: true }).count(), pending ? 1 : 0);
    const sheet = frame.locator('.ls-sheet');
    const bounds = await sheet.evaluate(el => ({ height: el.clientHeight, total: el.scrollHeight }));
    const steps = Math.max(1, Math.ceil(bounds.total / Math.max(1, bounds.height * 0.8)));
    assert.ok(steps < 25, JSON.stringify(bounds));
    for (let step = 0; step < steps; step++) {
      await sheet.evaluate((el, y) => { el.scrollTop = y; }, step * bounds.height * 0.8);
      await capture(`${name}-mark-${step}`);
    }
    const save = frame.getByRole('button', { name: `Save ${got} of 15 to Mark Bank`, exact: true });
    const geometry = await save.evaluate(el => {
      const box = el.getBoundingClientRect(), hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
      return { top: box.top, bottom: box.bottom, height: window.innerHeight, font: getComputedStyle(el).fontFamily, unobscured: Boolean(hit && el.contains(hit)), overflow: document.documentElement.scrollWidth > window.innerWidth + 1 };
    });
    assert.ok(geometry.top >= 0 && geometry.bottom <= geometry.height && geometry.unobscured && !geometry.overflow, JSON.stringify(geometry));
    assert.match(geometry.font, /Diatype/);
    await save.click();
    const expected = [{ cardId: 'mus-2025-hl-l-q5-a-a', grade: 'got', marksClaimed: 1, marksAvailable: 1 }];
    if (state.award !== undefined) expected.push({ cardId: 'mus-2025-hl-l-q5-a-f', grade: state.award === 0 ? 'missed' : state.award === 4 ? 'got' : 'shaky', marksClaimed: state.award, marksAvailable: 4 });
    assert.deepEqual(await frame.evaluate(() => window.__studioReview.grades), expected);
    const saved = await frame.getByRole('status').innerText();
    if (pending) assert.ok(saved.includes('1 unfinished part was not saved.'), saved);
    await capture(`${name}-saved`);
    results.push({ name, media, pending, expected, geometry, screenshots: steps + 1 });
  }
  assert.equal(results.length, 24);
  assert.deepEqual(errors, []); assert.deepEqual(writes, []);
} finally {
  await writeFile(resolve(output, 'results.json'), JSON.stringify({ integration, results, errors, writes, images, serverLog }, null, 2));
  await browser.close(); server.kill('SIGTERM');
}
console.log(JSON.stringify({ cases: results.length, images: images.length, errors, writes }));
