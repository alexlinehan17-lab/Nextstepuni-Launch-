/* global document, window, localStorage, getComputedStyle */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

// Repository browser regression using the existing localhost-only sample
// account. Production authentication and student records are never changed.
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const destination = resolve(process.env.SERVING_BROWSER_OUTPUT);
const { cases } = JSON.parse(await readFile('test/fixtures/atlasOwnQuestionPractice.json', 'utf8'));
const origin = 'http://127.0.0.1:5273';
// The isolated approved checkout shares its parent's node_modules. Allow that
// exact dependency directory so PDF.js can load its real worker, keeping the
// normal app config and all assets/source files inside the review checkout.
const server = spawn(process.execPath, ['--input-type=module', '-e', `
  import { createServer } from 'vite';
  import { realpathSync } from 'node:fs';
  const server = await createServer({ server: { host: '127.0.0.1', port: 5273, strictPort: true,
    fs: { allow: [process.cwd(), realpathSync('node_modules')] } } });
  await server.listen();
  server.printUrls();
`], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverOutput = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverOutput = (serverOutput + data).slice(-12000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [], failedRequests = [], consoleErrors = [];
const normal = text => text.replace(/\s+/gu, ' ').trim();
let page;
try {
  let ready = false;
  for (let attempt = 0; attempt < 100; attempt++) {
    try { ready = (await fetch(origin)).ok; } catch { /* Wait for Vite. */ }
    if (ready) break;
    await new Promise(done => setTimeout(done, 500));
  }
  assert.ok(ready, serverOutput);
  page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, reducedMotion: 'reduce' });
  page.setDefaultTimeout(60000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('requestfailed', request => failedRequests.push({ url: request.url(), error: request.failure()?.errorText }));
  page.on('console', message => { if (message.type() === 'error') consoleErrors.push(message.text()); });
  page.on('request', request => {
    if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url());
  });
  let appHref = '/', dark = false, phone = false;
  await page.route(`${origin}/__serving-own-question`, route => route.fulfill({ contentType: 'text/html', body:
    `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe title="Atlas own-question Practice review" data-demo-account="true" data-app-preview="${phone ? 'mobile' : 'desktop'}"></iframe><script>const settings=JSON.stringify({darkMode:${dark}});localStorage.setItem('nextstep-settings',settings);localStorage.setItem('nextstep-settings:demo-student',settings);document.querySelector('iframe').src=${JSON.stringify(appHref)};</script></body></html>` }));
  async function open(href) {
    appHref = href;
    await page.goto(`${origin}/__serving-own-question`);
    const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    await frame.locator('body').waitFor();
    const tour = frame.getByRole('dialog', { name: 'Quick tour', exact: true });
    if (await tour.isVisible()) await tour.getByRole('button', { name: 'Skip', exact: true }).click();
    return frame;
  }
  async function verifyTheme(frame) {
    // Let the real settings hook apply the localhost demo preference. A
    // one-off class toggle on iframe load can be overwritten by that hook.
    await frame.waitForFunction(expected => document.documentElement.classList.contains('dark') === expected, dark);
    const actual = await frame.evaluate(() => ({
      dark: document.documentElement.classList.contains('dark'),
      savedDark: JSON.parse(localStorage.getItem('nextstep-settings:demo-student')).darkMode,
      bodyColor: getComputedStyle(document.body).color,
      bodyBackground: getComputedStyle(document.body).backgroundColor,
    }));
    assert.equal(actual.dark, dark, 'the app applies the requested theme');
    assert.equal(actual.savedDark, dark, 'the demo settings match the requested theme');
    return actual;
  }
  const inPlace = process.env.SERVING_APPROVED_DESIGN === 'true';
  for (const width of [1440, 390]) for (const theme of ['light', 'dark']) {
    dark = theme === 'dark'; phone = width === 390;
    await page.setViewportSize({ width, height: phone ? 844 : 1000 });
    for (const c of cases) {
      const name = `own-${c.subjectId}-${c.year}-${width}-${theme}`;
      const query = new URLSearchParams({ view: 'innovation-zone', tool: 'paper-trail', subject: c.atlasId,
        topic: c.topicId, year: String(c.year), level: c.level, q: c.n, fileid: c.fileid });
      const frame = await open(`/?${query}`);
      const practice = frame.locator(`a[href*="${c.selectedCards[0]}"]`).filter({ hasText: /Practise .* in the Mark Bank/ }).first();
      await practice.waitFor();
      const href = await practice.getAttribute('href');
      const target = new URL(href, origin);
      assert.equal(target.searchParams.get('mbsubject'), c.subjectId, name);
      assert.equal(target.searchParams.get('mblevel'), c.level, name);
      assert.deepEqual(target.searchParams.get('cards').split(',').sort(), c.selectedCards, name);
      const card = inPlace ? practice.locator('xpath=ancestor::div[contains(concat(" ",normalize-space(@class)," ")," ta-card ")][1]')
        : practice.locator('xpath=../..');
      assert.equal(await card.getByTestId('atlas-parts-on-topic').count(), 0, 'same-topic print is not replaced by a parts list or summed alternative marks');
      assert.equal(await card.getByRole('button', { name: 'Show the whole printed question', exact: true }).count(), 0);
      // Wait for real printed ink, not merely an allocated canvas. Reading the
      // pixels also flushes the drawing before the screenshot is composed.
      const printedPixels = await card.evaluate(async element => {
        const deadline = performance.now() + 30000;
        while (performance.now() < deadline) {
          const canvas = element.querySelector('canvas');
          if (canvas?.width > 0 && canvas.height > 0) {
            const data = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
            const stride = Math.max(1, Math.floor(data.length / 4 / 8192)) * 4;
            let ink = 0, paper = 0;
            for (let i = 0; i < data.length; i += stride) {
              if (data[i + 3] < 250) continue;
              if (Math.max(data[i], data[i + 1], data[i + 2]) < 180) ink++;
              if (Math.min(data[i], data[i + 1], data[i + 2]) > 240) paper++;
            }
            if (ink > 20 && paper > 100) {
              await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
              return { width: canvas.width, height: canvas.height, ink, paper };
            }
          }
          await new Promise(resolve => setTimeout(resolve, 100));
        }
        throw new Error('Printed crop did not render visible ink on paper');
      });
      await card.getByRole('button', { name: 'Full paper', exact: true }).waitFor();
      await practice.evaluate(async element => {
        element.scrollIntoView({ block: 'center', behavior: 'instant' });
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      });
      const hit = await practice.evaluate(element => {
        const box = element.getBoundingClientRect();
        const style = getComputedStyle(element);
        const radius = Math.max(...['borderTopLeftRadius', 'borderTopRightRadius', 'borderBottomLeftRadius', 'borderBottomRightRadius'].map(key => parseFloat(style[key]) || 0));
        // Sample the actual rounded hit area, not transparent corner pixels.
        const ix = Math.min(box.width / 4, Math.max(4, radius));
        const iy = Math.min(box.height / 4, Math.max(4, radius));
        const samples = [box.left + ix, box.left + box.width / 2, box.right - ix].flatMap(x =>
          [box.top + iy, box.top + box.height / 2, box.bottom - iy].map(y => ({ x, y, clear: element.contains(document.elementFromPoint(x, y)) })));
        return { width: box.width, height: box.height, radius, samples,
          clear: box.left >= 0 && box.right <= window.innerWidth && box.top >= 0 && box.bottom <= window.innerHeight && samples.every(point => point.clear) };
      });
      assert.ok(hit.clear, `${name}: Practice link unobscured`);
      if (inPlace) {
        assert.ok(hit.height >= 44, 'approved target meets the shared minimum');
        assert.ok(await practice.evaluate(element => element.classList.contains('ui-btn')));
        assert.equal(await practice.getAttribute('target'), null);
      }
      const atlasTheme = await verifyTheme(frame);
      const geometry = await frame.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: no horizontal overflow`);
      await page.screenshot({ path: resolve(destination, `${name}-atlas.png`), animations: 'disabled' });
      let bank;
      if (inPlace) { await practice.click(); bank = frame; }
      else { bank = await open(href); }
      const question = bank.getByTestId('mark-bank-question-pane');
      await question.waitFor();
      assert.ok(normal(await question.innerText()).includes(normal(c.firstQuestionText)), `${name}: exact first own task opens`);
      if (inPlace) assert.equal(page.context().pages().length, 1, 'approved practice opens in place');
      const practiceTheme = await verifyTheme(bank);
      await page.screenshot({ path: resolve(destination, `${name}-practice.png`), animations: 'disabled' });
      results.push({ ...c, width, theme, exactPracticeLink: true, printedQuestionRetained: true,
        practiceOpened: true, actualInPlaceClick: inPlace, printedPixels, geometry, hit, atlasTheme, practiceTheme });
      console.log(`OWN ${name}: exact practice and printed question retained`);
    }
  }
  assert.equal(results.length, 8);
  assert.deepEqual(writes, [], 'no production student writes');
  assert.deepEqual(errors, [], 'no uncaught browser errors');
} catch (error) {
  errors.push(error.stack);
  if (page) await page.screenshot({ path: resolve(destination, 'own-question-failure.png'), animations: 'disabled' });
  throw error;
} finally {
  await writeFile(resolve(destination, 'own-question-browser.json'), JSON.stringify({ results, errors, writes, failedRequests, consoleErrors, serverOutput }, null, 2) + '\n');
  await browser.close();
  server.kill('SIGTERM');
}
