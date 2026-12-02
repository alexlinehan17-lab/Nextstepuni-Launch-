/* global document, window */
// Review-only branch: the real approved SessionScreen and official source routes.
// No production student data, writes, style overrides or mocked question images.
import assert from 'node:assert/strict';
import { assertApprovedSourceReader } from './assert-approved-source-reader.mjs';
import { spawn } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.AUDIT_BROWSER_OUTPUT);
await mkdir(output, { recursive: true });
const items = JSON.parse(await readFile('scripts/markbank/audit-20261130/dcg-own-questions-20261202.json', 'utf8')).cards;
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '8327', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverOutput = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverOutput = (serverOutput + data).slice(-12000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [];
let page;
try {
  let ready = false;
  for (let attempt = 0; attempt < 100; attempt++) {
    try { ready = (await fetch('http://127.0.0.1:8327/.audit-markbank.html')).ok; } catch { /* Server startup. */ }
    if (ready) break;
    await new Promise(done => setTimeout(done, 500));
  }
  assert.ok(ready, serverOutput);
  page = await browser.newPage({ reducedMotion: 'reduce' });
  page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => {
    if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url());
  });
  const sourcePanels = source => source.regions?.length || source.pages.length;
  async function captureReader(button, name, source, zoom = 100) {
    await button.click();
    const dialog = page.locator('.mb-source-reader-dialog');
    await dialog.waitFor({ state: 'visible' });
    await assertApprovedSourceReader(page, name);
    for (let current = 100; current < zoom; current += 25) {
      await dialog.getByRole('button', { name: 'Zoom in', exact: true }).click();
    }
    // A same-page source can contain several separated regions. The first
    // canvas does not prove that the shared context and own task both rendered.
    await page.waitForFunction(count => {
      const reader = document.querySelector('.mb-source-reader-dialog');
      const canvases = [...reader.querySelectorAll('canvas')];
      return !reader.querySelector('.mb-source-reader-loading, .mb-source-reader-failed')
        && canvases.length === count && canvases.every(canvas => canvas.width > 0 && canvas.height > 0);
    }, sourcePanels(source));
    for (let index = 0; index < source.pages.length; index++) {
      if (index) await dialog.getByRole('button', { name: `Go to source page ${index + 1}`, exact: true }).click();
      // The reader animates its real page strip. A selected navigation dot is
      // not proof that the requested page has reached the viewport.
      await page.waitForFunction(index => {
        const track = document.querySelector('.mb-source-reader-dialog .mb-source-reader-track');
        const slide = track?.querySelectorAll('.mb-source-reader-slide')[index];
        return track && slide && Math.abs(track.scrollLeft - index * track.clientWidth) < 1
          && Math.abs(slide.getBoundingClientRect().left - track.getBoundingClientRect().left) < 1;
      }, index);
      const pan = dialog.locator('.mb-source-reader-page-pan').nth(index);
      const bounds = await pan.evaluate(el => ({ height: el.clientHeight, total: el.scrollHeight, width: el.scrollWidth - el.clientWidth }));
      const steps = Math.max(1, Math.ceil(bounds.total / Math.max(1, bounds.height * 0.8)));
      assert.ok(steps < 35, `${name}: unexpectedly unbounded reader`);
      for (let step = 0; step < steps; step++) for (const edge of bounds.width > 1 ? ['left', 'right'] : ['left']) {
        await pan.evaluate((el, pos) => { el.scrollTop = pos.y; el.scrollLeft = pos.x; },
          { y: step * bounds.height * 0.8, x: edge === 'right' ? bounds.width : 0 });
        await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
        await page.screenshot({ path: resolve(output, `${name}-reader-${zoom}-page${index + 1}-${step}-${edge}.png`), animations: 'disabled' });
      }
    }
    await page.locator('.mb-source-reader-close').click();
  }
  async function captureScrolls(name, phase) {
    const scroll = page.locator('.mb-session-workspace');
    const dimensions = await scroll.evaluate(el => ({ height: el.clientHeight, total: el.scrollHeight }));
    const steps = Math.max(1, Math.ceil(dimensions.total / Math.max(1, dimensions.height * 0.8)));
    assert.ok(steps < 25, `${name}: unexpectedly unbounded card`);
    for (let i = 0; i < steps; i++) {
      await scroll.evaluate((el, y) => { el.scrollTop = y; }, i * dimensions.height * 0.8);
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      await page.screenshot({ path: resolve(output, `${name}-${phase}-${i}.png`), animations: 'disabled' });
    }
    await scroll.evaluate(el => { el.scrollTop = 0; });
  }

  async function waitInline(count) {
    await page.waitForFunction(count => {
      const sources = [...document.querySelectorAll('.mb-printed-source')];
      const canvases = sources.flatMap(source => [...source.querySelectorAll('canvas')]);
      return canvases.length === count && canvases.every(canvas => canvas.width > 0 && canvas.height > 0)
        && sources.every(source => !/Loading printed page|could not load|could not be rendered/.test(source.textContent));
    }, count);
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  }
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const item of items) {
      const id = item.cardId, name = `${id}-${viewport.width}-${theme}`;
      const own = item.correction.set.sourceMaterial, [guidance, solution] = item.correction.set.additionalSourceMaterials;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      await waitInline(sourcePanels(own));
      const geometry = await page.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      assert.equal(await page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }).count(), 0);
      assert.equal(await page.getByRole('region', { name: `${solution.title} — original print` }).count(), 0);
      const text = await page.getByRole('region', { name: `${own.title} — original print` }).innerText();
      assert.ok(text.includes(item.authoredBefore.questionText), `${name}: complete readable task`);
      if (item.authoredBefore.year === 2017) await page.getByText(/LCD Mount Bracket only — 3 marks/).waitFor();
      await captureScrolls(name, 'question');
      await captureReader(page.getByRole('button', { name: 'Enlarge printed pages', exact: true }), `${name}-question`, own, viewport.width === 390 ? 200 : 100);
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      await waitInline(sourcePanels(own) + sourcePanels(solution));
      assert.equal(await page.locator('.mb-pt[aria-pressed="true"], .mb-mark-buttons button[aria-pressed="true"]').count(), 0);
      await captureScrolls(name, 'answer-untouched');
      await captureReader(page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }), `${name}-guidance`, guidance, viewport.width === 390 ? 200 : 100);
      await captureReader(page.getByRole('button', { name: 'Enlarge printed pages', exact: true }).nth(1), `${name}-solution`, solution, viewport.width === 390 ? 200 : 100);
      if (item.authoredBefore.year === 2024) {
        const last = item.authoredBefore.rows.at(-1);
        await page.getByRole('button', { name: `Award 1 marks for ${last.verbatim}`, exact: true }).click();
        await page.getByText(/You claimed 1 of 12 marks/).waitFor();
        await captureScrolls(name, 'answer-curve-one');
        await page.getByRole('button', { name: `Award 0 marks for ${last.verbatim}`, exact: true }).click();
      }
      const first = item.authoredBefore.rows[0];
      await page.getByRole('button').filter({ hasText: first.verbatim }).click();
      await page.getByText(new RegExp(`You claimed ${first.marks} of ${item.authoredBefore.totalMarks} marks`)).waitFor();
      await captureScrolls(name, 'answer-partial');
      await page.getByRole('button', { name: /Select all — I had them all|Select full marks/ }).click();
      await page.getByText(new RegExp(`You claimed ${item.authoredBefore.totalMarks} of ${item.authoredBefore.totalMarks} marks`)).waitFor();
      await captureScrolls(name, 'answer-full');
      await page.getByRole('button', { name: 'Got it', exact: true }).click();
      const result = { cardId: id, grade: 'got', marksClaimed: item.authoredBefore.totalMarks, marksAvailable: item.authoredBefore.totalMarks };
      assert.deepEqual(await page.evaluate(() => window.auditGrades), [result]);
      assert.deepEqual(await page.evaluate(() => window.auditFinishes), [[result]]);
      results.push({ cardId: id, viewport, theme, geometry, completeOwnSourcePanels: true, partialMarks: first.marks, total: item.authoredBefore.totalMarks, noNeighbouringQuestionText: true, visualAcceptance: 'Requires actual screenshot inspection' });
      console.log(`REVIEW ${name}: own-source readers and original partial/full awards checked`);
    }
  }
  assert.deepEqual(errors, [], 'No uncaught application errors');
  assert.deepEqual(writes, [], 'No production student writes');
} catch (error) {
  errors.push(error.stack);
  if (page) await page.screenshot({ path: resolve(output, 'failure.png'), animations: 'disabled' });
  throw error;
} finally {
  await writeFile(resolve(output, 'review.json'), JSON.stringify({ results, errors, writes, serverOutput }, null, 2) + '\n');
  await browser.close();
  server.kill('SIGTERM');
}
