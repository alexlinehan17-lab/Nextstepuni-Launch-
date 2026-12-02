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
const { cases } = JSON.parse(await readFile('test/fixtures/atlasCoveredParentNavigation.json', 'utf8'));
const origin = 'http://127.0.0.1:5272';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5272', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverOutput = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverOutput = (serverOutput + data).slice(-12000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [];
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
  page.on('request', request => {
    if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url());
  });
  let appHref = '/', dark = false, phone = false;
  await page.route(`${origin}/__serving-parent`, route => route.fulfill({ contentType: 'text/html', body:
    `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe title="Atlas parent serving review" data-demo-account="true" data-app-preview="${phone ? 'mobile' : 'desktop'}"></iframe><script>const settings=JSON.stringify({darkMode:${dark}});localStorage.setItem('nextstep-settings',settings);localStorage.setItem('nextstep-settings:demo-student',settings);document.querySelector('iframe').src=${JSON.stringify(appHref)};</script></body></html>` }));
  async function open(href) {
    appHref = href;
    await page.goto(`${origin}/__serving-parent`);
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
  for (const width of [1440, 390]) for (const theme of ['light', 'dark']) {
    dark = theme === 'dark'; phone = width === 390;
    await page.setViewportSize({ width, height: phone ? 844 : 1000 });
    for (const c of cases) {
      const name = `${c.subjectId}-${c.year}-${c.level}-${c.n}-${width}-${theme}`;
      const query = new URLSearchParams({ view: 'innovation-zone', tool: 'paper-trail', subject: c.atlasId,
        topic: c.topicId, year: String(c.year), level: c.level, q: c.n, fileid: c.fileid });
      const frame = await open(`/?${query}`);
      const parts = frame.getByTestId('atlas-parts-on-topic').first();
      await parts.waitFor();
      if (process.env.SERVING_APPROVED_DESIGN === 'true') {
        assert.ok(await parts.evaluate(element => element.classList.contains('ta-parts')), 'approved Topic Atlas frame is active');
      }
      const practice = parts.getByRole('link', { name: /Practise .* in the Mark Bank/ });
      const href = await practice.getAttribute('href');
      const target = new URL(href, origin);
      assert.equal(target.searchParams.get('mbsubject'), c.subjectId, name);
      assert.equal(target.searchParams.get('mblevel'), c.level, name);
      assert.deepEqual(target.searchParams.get('cards').split(',').sort(), c.selectedCards, name);
      // The visible eyebrow is styled uppercase; textContent retains its
      // exact authored wording while the count and selected IDs stay strict.
      assert.ok(normal(await parts.textContent() ?? '').includes(`On this topic: ${c.selectedCards.length} of ${c.allCount} parts`), name);
      await parts.getByText(c.firstQuestionText, { exact: true }).waitFor();
      assert.equal(await parts.locator('ol > li').count(), c.selectedCards.length, name);
      if (process.env.SERVING_APPROVED_DESIGN === 'true') {
        assert.equal(await parts.locator('.ta-parts-text').count(), c.selectedCards.length);
      }
      await parts.scrollIntoViewIfNeeded();
      const atlasTheme = await verifyTheme(frame);
      const geometry = await frame.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      const partGeometry = await parts.getByTestId('atlas-part-question').evaluateAll(elements => elements.map(element => {
        const text = element.getBoundingClientRect(), row = element.parentElement.getBoundingClientRect();
        return { rowWidth: row.width, textWidth: text.width, left: text.left - row.left, right: text.right - row.right,
          clippedText: element.scrollWidth > element.clientWidth + 1 };
      }));
      assert.equal(partGeometry.length, c.selectedCards.length);
      for (const part of partGeometry) {
        assert.ok(!part.clippedText && part.left >= -1 && part.right <= 1, `${name}: every question fits inside its row`);
        if (phone) assert.ok(part.textWidth >= part.rowWidth - 1, `${name}: a long reference cannot squeeze the phone question`);
      }
      await page.screenshot({ path: resolve(destination, `${name}-atlas.png`), animations: 'disabled' });
      await parts.screenshot({ path: resolve(destination, `${name}-parts.png`), animations: 'disabled' });
      // Whole-element captures can be clipped by the app's own scroll area.
      // Capture each part in view as well, retaining the panel capture as context.
      const rows = parts.locator('ol > li');
      const partVisibility = [];
      for (let index = 0; index < c.selectedCards.length; index++) {
        const row = rows.nth(index);
        // A row can be inside the viewport yet covered by the fixed phone
        // navigation. Centre it and prove that the captured pixels are clear.
        await row.evaluate(async element => {
          element.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' });
          await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        });
        const visible = await row.evaluate(element => {
          const box = element.getBoundingClientRect();
          const xs = [box.left + 2, box.left + box.width / 2, box.right - 2];
          const ys = [box.top + 2, box.top + box.height / 2, box.bottom - 2];
          return { top: box.top, bottom: box.bottom, height: box.height,
            unobscured: xs.every(x => ys.every(y => element.contains(document.elementFromPoint(x, y)))) };
        });
        assert.ok(visible.unobscured, `${name}: part ${index + 1} is fully visible above fixed controls`);
        partVisibility.push(visible);
        await row.screenshot({ path: resolve(destination, `${name}-part-${index + 1}.png`), animations: 'disabled' });
      }
      await practice.scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(destination, `${name}-practice-link.png`), animations: 'disabled' });
      // The approved frame opens practice in place. Exercise its actual click;
      // the older release frame uses a new tab, whose exact URL is reopened in
      // the same documented sample-account harness to retain its local login.
      let bank;
      const inPlace = process.env.SERVING_APPROVED_DESIGN === 'true';
      if (inPlace) {
        assert.equal(await practice.getAttribute('target'), null);
        await practice.click();
        bank = frame;
      } else {
        bank = await open(href);
      }
      const question = bank.getByTestId('mark-bank-question-pane');
      await question.waitFor();
      if (inPlace) assert.equal(page.context().pages().length, 1, 'approved practice opens without a new tab');
      if (c.firstQuestionFigure) {
        // This frozen Maths fixture presents the complete printed question in
        // its source image. Verify that exact asset, its own wording and its
        // decoded pixels instead of expecting duplicated DOM question text.
        const figure = question.locator(`img[src="${c.firstQuestionFigure}"]`);
        await figure.waitFor();
        assert.ok(normal(await figure.getAttribute('alt') ?? '').includes(normal(c.firstQuestionText)), `${name}: the exact printed task opens`);
        await figure.evaluate(async img => { await img.decode(); });
        assert.ok(await figure.evaluate(img => img.naturalWidth > 0 && img.naturalHeight > 0), `${name}: the printed task is decoded`);
      } else {
        assert.ok(normal(await question.innerText()).includes(normal(c.firstQuestionText)), `${name}: the linked reviewed task opens`);
      }
      const practiceTheme = await verifyTheme(bank);
      await page.screenshot({ path: resolve(destination, `${name}-practice.png`), animations: 'disabled' });
      results.push({ ...c, width, theme, opened: true, exactPracticeLink: true, practiceOpened: true, actualInPlaceClick: inPlace, geometry, partGeometry, partVisibility, atlasTheme, practiceTheme });
      console.log(`ATLAS ${name}: parent parts and exact Mark Bank task opened`);
    }
  }
  assert.equal(results.length, 24);
  assert.deepEqual(writes, [], 'no production student writes');
  assert.deepEqual(errors, [], 'no uncaught browser errors');
} catch (error) {
  errors.push(error.stack);
  if (page) await page.screenshot({ path: resolve(destination, 'atlas-parent-failure.png'), animations: 'disabled' });
  throw error;
} finally {
  await writeFile(resolve(destination, 'atlas-parent-browser.json'), JSON.stringify({ results, errors, writes, serverOutput }, null, 2) + '\n');
  await browser.close();
  server.kill('SIGTERM');
}
