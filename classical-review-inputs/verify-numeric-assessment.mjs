/* global document, window, location, process, fetch, setTimeout, URL, URLSearchParams, console, requestAnimationFrame */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.CLASSICAL_BROWSER_OUTPUT, 'numeric-completeness');
await mkdir(output, { recursive: true });
const origin = 'http://127.0.0.1:5275';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5275', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverLog = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverLog = (serverLog + data).slice(-20000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [], images = [];
let page;
const states = [
  { name: 'untouched', awards: [], got: 0, available: 0 },
  { name: 'partial', awards: [1], got: 0, available: 0 },
  { name: 'deliberate-zero', awards: [0, 0], got: 0, available: 6 },
  { name: 'complete', awards: [1, 2], got: 3, available: 6 },
];
const capture = async name => {
  await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
  const file = `${name}.png`;
  await page.screenshot({ path: resolve(output, file), animations: 'disabled' });
  images.push({ file, sha256: createHash('sha256').update(await readFile(resolve(output, file))).digest('hex') });
};
try {
  let ready = false;
  for (let n = 0; n < 100; n++) {
    try { ready = (await fetch(origin)).ok; } catch { /* Startup. */ }
    if (ready) break;
    await new Promise(done => setTimeout(done, 500));
  }
  assert.ok(ready, serverLog);
  page = await browser.newPage({ reducedMotion: 'reduce' });
  page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => { if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url()); });
  await page.route(`${origin}/__numeric-frame?*`, route => {
    const q = new URL(route.request().url()).searchParams;
    const href = '/numeric-assessment-review.html?' + new URLSearchParams({ flow: q.get('flow'), theme: q.get('theme') });
    return route.fulfill({ contentType: 'text/html', body: `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe title="Isolated approved assessment callback review" data-app-preview="${q.get('device')}" src="${href}"></iframe></body></html>` });
  });
  for (const width of [1280, 390]) for (const theme of ['light', 'dark']) for (const flow of ['normal', 'study']) for (const state of states) {
    const name = `clas-2023-hl-q10b-${width}-${theme}-${flow}-${state.name}`;
    await page.setViewportSize({ width, height: width === 390 ? 844 : 900 });
    await page.goto(`${origin}/__numeric-frame?${new URLSearchParams({ device: width === 390 ? 'mobile' : 'desktop', theme, flow })}`);
    const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    await frame.getByTestId('mark-bank-question-pane').waitFor();
    assert.equal(await frame.evaluate(() => document.documentElement.classList.contains('dark')), theme === 'dark');
    assert.ok((await frame.getByTestId('mark-bank-question-text').innerText()).includes('Text A'));
    if (state.name === 'untouched') await capture(`${name}-question`);
    await frame.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
    const groups = frame.getByRole('group', { name: /^Marks for / });
    assert.equal(await groups.count(), 2);
    for (let i = 0; i < 2; i++) assert.equal(await groups.nth(i).locator('button[aria-pressed="true"]').count(), 0);
    for (const [index, mark] of state.awards.entries()) await groups.nth(index).getByRole('button', { name: new RegExp(`^Award ${mark} marks for `) }).click();
    for (let i = 0; i < 2; i++) {
      assert.equal(await groups.nth(i).locator('button[aria-pressed="true"]').count(), i < state.awards.length ? 1 : 0);
      await groups.nth(i).scrollIntoViewIfNeeded();
      await capture(`${name}-control-${i + 1}`);
    }
    const guidance = flow === 'normal' ? frame.locator('#mark-bank-grade-guidance') : frame.locator('.sq-question-actions > span');
    const words = await guidance.innerText();
    if (state.available === 0) {
      assert.ok(words.includes(state.name === 'untouched' && flow === 'normal' ? 'No marks selected yet.' : flow === 'normal' ? 'Your assessment is not finished.' : 'Assessment not finished.'), words);
      assert.equal(await frame.locator('button[data-suggested="true"]').count(), 0);
      assert.ok(!words.includes('You claimed ') && !words.includes('self-assessed marks'), words);
    } else assert.ok(words.includes(flow === 'normal' ? `You claimed ${state.got} of 6 marks` : `${state.got} / 6 self-assessed marks`), words);
    await guidance.scrollIntoViewIfNeeded();
    const placement = await guidance.evaluate(el => {
      const box = el.getBoundingClientRect();
      const hit = document.elementFromPoint(box.left + Math.min(box.width / 2, 70), box.top + box.height / 2);
      return { top: box.top, bottom: box.bottom, height: window.innerHeight, unobscured: Boolean(hit && el.contains(hit)), overflow: document.documentElement.scrollWidth > window.innerWidth + 1 };
    });
    assert.ok(placement.top >= 0 && placement.bottom <= placement.height && placement.unobscured && !placement.overflow, JSON.stringify(placement));
    await capture(`${name}-guidance`);
    await frame.getByRole('button', { name: flow === 'normal' ? 'Got it' : 'See review summary', exact: true }).click();
    const grade = flow === 'normal' ? 'got' : state.available === 0 ? 'shaky' : state.got === 0 ? 'missed' : 'shaky';
    const expected = { cardId: 'clas-2023-hl-q10b', grade, marksClaimed: state.got, marksAvailable: state.available };
    const callbacks = await frame.evaluate(() => window.__numericReview);
    assert.deepEqual(callbacks, { grades: [expected], finishes: [[expected]] });
    results.push({ name, width, theme, flow, state: state.name, guidance: words, placement, callbacks });
    await writeFile(resolve(output, 'progress.json'), JSON.stringify({ results, errors, writes, images }, null, 2));
  }
  assert.equal(results.length, 32);
  assert.deepEqual(errors, []); assert.deepEqual(writes, []);
} catch (error) {
  errors.push(error.stack || String(error));
  if (page) await page.screenshot({ path: resolve(output, 'failure.png') }).catch(() => {});
  throw error;
} finally {
  await writeFile(resolve(output, 'results.json'), JSON.stringify({ results, errors, writes, images, serverLog, scope: 'Exact generated card in approved SessionScreen, normal and Study props, isolated callback sink. No production or native-device claim.' }, null, 2));
  await browser.close(); server.kill('SIGTERM');
}
console.log(`Verified ${results.length} approved numeric callback states; ${images.length} actual viewport captures.`);
