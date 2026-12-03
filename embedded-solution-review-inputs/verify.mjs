/* global document, window, requestAnimationFrame */
import assert from 'node:assert/strict';
import { spawn, execFileSync } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const integration = JSON.parse(await readFile('embedded-solution-review-inputs/integration.json'));
const replay = JSON.parse(await readFile('embedded-solution-review-inputs/replay.json'));
const hash = data => createHash('sha256').update(data).digest('hex');
for (const [file, expected] of Object.entries({ ...integration.frame, ...integration.application, ...integration.sourceModules })) assert.equal(hash(await readFile(file)), expected, file);
const file = 'components/MarkBank/SessionScreen.tsx';
const original = execFileSync('git', ['show', `${integration.qaBaseline}:${file}`], { encoding: 'utf8' });
assert.equal(original.split(replay.old).length, 2); assert.equal(original.replace(replay.old, replay.new), await readFile(file, 'utf8'));
for (const card of integration.sampleCards) assert.equal(hash(await readFile('public' + card.figure.src)), card.sha256);
const changed = execFileSync('git', ['diff', '--name-only', integration.qaBaseline, '--', 'components', 'types', 'design', 'index.css'], { encoding: 'utf8' }).trim().split('\n').filter(Boolean);
assert.deepEqual(changed, [file]);
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.SOLUTION_BROWSER_OUTPUT); await mkdir(output, { recursive: true });
const origin = 'http://127.0.0.1:5343';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5343', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverLog = ''; for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverLog = (serverLog + data).slice(-20000); });
const browser = await chromium.launch({ headless: true }); const results = [], images = [], errors = [], writes = []; let page;
const capture = async name => {
  await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
  const file = `${name}.png`; await page.screenshot({ path: resolve(output, file), animations: 'disabled' }); images.push({ file, sha256: hash(await readFile(resolve(output, file))) });
};
try {
  let ready = false; for (let n = 0; n < 100; n++) { try { ready = (await fetch(origin + '/embedded-solution-review.html')).ok; } catch {} if (ready) break; await new Promise(done => setTimeout(done, 500)); } assert.ok(ready, serverLog);
  page = await browser.newPage({ reducedMotion: 'reduce' }); page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => { if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url()); });
  await page.route(`${origin}/__solution-frame?*`, route => {
    const q = new URL(route.request().url()).searchParams; const href = '/embedded-solution-review.html?' + new URLSearchParams({ theme: q.get('theme'), card: q.get('card') });
    return route.fulfill({ contentType: 'text/html', body: `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe title="Isolated approved Studio solution review" data-app-preview="${q.get('device')}" src="${href}"></iframe></body></html>` });
  });
  for (const width of [390, 1280]) for (const theme of ['light', 'dark']) for (const card of integration.sampleCards) {
    const name = `${card.id}-${width}-${theme}`;
    await page.setViewportSize({ width, height: width === 390 ? 844 : 800 });
    await page.goto(`${origin}/__solution-frame?${new URLSearchParams({ theme, card: card.id, device: width === 390 ? 'mobile' : 'desktop' })}`);
    const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    await frame.getByRole('button', { name: 'Mark my answers', exact: true }).waitFor();
    assert.equal(await frame.getByAltText(card.figure.alt, { exact: true }).count(), 0); await capture(`${name}-before-reveal`);
    await frame.getByRole('button', { name: 'Mark my answers', exact: true }).click();
    const img = frame.getByAltText(card.figure.alt, { exact: true }); await img.waitFor();
    await img.evaluate(image => image.decode());
    const natural = await img.evaluate(image => ({ width: image.naturalWidth, height: image.naturalHeight, src: image.src }));
    assert.equal(natural.width, card.width); assert.equal(natural.height, card.height); assert.equal(await img.count(), 1);
    const response = await page.request.get(natural.src); assert.equal(response.status(), 200); assert.equal(hash(await response.body()), card.sha256);
    const sheet = frame.locator('.ls-sheet');
    const bounds = await sheet.evaluate(el => ({ h: el.clientHeight, sh: el.scrollHeight, w: el.clientWidth, sw: el.scrollWidth })); assert.ok(bounds.h > 100 && bounds.sw <= bounds.w + 2, JSON.stringify(bounds));
    for (let step = 0; step < Math.ceil(bounds.sh / (bounds.h * .8)); step++) { await sheet.evaluate((el, y) => { el.scrollTop = y; }, step * bounds.h * .8); await capture(`${name}-mark-${step}`); }
    await frame.getByRole('button', { name: 'Enlarge: Marking scheme', exact: true }).click();
    const viewer = frame.getByRole('dialog', { name: 'Marking scheme, enlarged', exact: true }); await viewer.waitFor();
    await viewer.getByAltText(card.figure.alt, { exact: true }).evaluate(image => image.decode());
    await capture(`${name}-enlarged-fit`);
    const stage = viewer.locator('.mb-figzoom-stage');
    for (const zoom of [150, 225]) {
      await viewer.getByRole('button', { name: 'Zoom in', exact: true }).click();
      await viewer.getByRole('button', { name: `Zoomed to ${zoom}%. Fit to screen`, exact: true }).waitFor();
      await stage.evaluate(el => { el.scrollLeft = 0; el.scrollTop = 0; }); await capture(`${name}-zoom-${zoom}-top-left`);
      await stage.evaluate(el => { el.scrollLeft = el.scrollWidth; el.scrollTop = el.scrollHeight; }); await capture(`${name}-zoom-${zoom}-bottom-right`);
    }
    await viewer.getByRole('button', { name: 'Close enlarged figure', exact: true }).click();
    assert.equal(await frame.getByAltText(card.figure.alt, { exact: true }).count(), 1);
    await frame.getByRole('button', { name: 'Back to my answers', exact: true }).click();
    assert.equal(await frame.getByAltText(card.figure.alt, { exact: true }).count(), 0); assert.deepEqual(await frame.evaluate(() => window.__solutionReview.grades), []);
    await capture(`${name}-back-to-answer`); results.push({ name, width, theme, id: card.id, natural, bounds, sourceSha256: card.sha256, withholdingBeforeAndAfter: true, savedAttempts: 0 });
    await writeFile(resolve(output, 'progress.json'), JSON.stringify({ integration, results, errors, writes, images }, null, 2));
  }
  assert.equal(results.length, 16); assert.deepEqual(errors, []); assert.deepEqual(writes, []);
} catch (error) { errors.push(error.stack || String(error)); if (page) await page.screenshot({ path: resolve(output, 'failure.png') }).catch(() => {}); throw error;
} finally { await writeFile(resolve(output, 'results.json'), JSON.stringify({ integration, results, errors, writes, images, serverLog }, null, 2)); await browser.close(); server.kill('SIGTERM'); }
console.log(JSON.stringify({ cases: results.length, images: images.length, errors, writes }));
