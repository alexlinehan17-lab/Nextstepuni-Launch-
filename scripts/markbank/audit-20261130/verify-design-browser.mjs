/* global document, window */
// Review-only branch: the real approved SessionScreen and official source routes.
// No production student data, writes, style overrides or mocked question images.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.AUDIT_BROWSER_OUTPUT);
await mkdir(output, { recursive: true });
const evidence = JSON.parse(await readFile('scripts/markbank/audit-20261130/agricultural-science-original-issues.json', 'utf8'));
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
  async function settledSources(expected) {
    await page.waitForFunction(count => document.querySelectorAll('.mb-printed-source canvas').length >= count && [...document.querySelectorAll('.mb-printed-source')].every(section =>
      !/Loading printed page/.test(section.textContent)
      && [...section.querySelectorAll('canvas')].every(canvas => canvas.width > 0 && canvas.height > 0)
      && [...section.querySelectorAll('img')].every(img => img.complete && img.naturalWidth > 0)), expected);
    const failed = await page.getByText(/could not load|could not be rendered|did not load/i).count();
    assert.equal(failed, 0, 'Every required source must actually render');
  }
  async function captureReader(button, name) {
    await button.click();
    const dialog = page.locator('.mb-source-reader-dialog');
    await dialog.waitFor({ state: 'visible' });
    await page.waitForFunction(() => [...document.querySelectorAll('.mb-source-reader-dialog canvas')].some(canvas => canvas.width > 0 && canvas.height > 0));
    await page.screenshot({ path: resolve(output, `${name}-reader.png`), animations: 'disabled' });
    await page.locator('.mb-source-reader-close').click();
  }
  async function captureScrolls(name, phase) {
    const scroll = page.locator('.mb-session-workspace');
    const dimensions = await scroll.evaluate(el => ({ height: el.clientHeight, total: el.scrollHeight }));
    const steps = Math.max(1, Math.ceil(dimensions.total / Math.max(1, dimensions.height * 0.8)));
    assert.ok(steps < 25, `${name}: unexpectedly unbounded card`);
    for (let i = 0; i < steps; i++) {
      await scroll.evaluate((el, y) => { el.scrollTop = y; }, i * dimensions.height * 0.8);
      await page.screenshot({ path: resolve(output, `${name}-${phase}-${i}.png`), animations: 'disabled' });
    }
    await scroll.evaluate(el => { el.scrollTop = 0; });
  }
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const item of evidence.cards) {
      const name = `${item.cardId}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${item.cardId}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.getByTestId('mark-bank-question-pane').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      const questionImages = item.bindingAfter.displayInline ? item.bindingAfter.pages.length : 0;
      await settledSources(questionImages);
      const geometry = await page.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      assert.equal(await page.getByRole('region', { name: 'Health-plan recommendations and conditions — original print' }).count(), 0, 'Answer hidden before reveal');
      await captureScrolls(name, 'question');
      await captureReader(page.getByRole('button', { name: questionImages ? 'Enlarge printed pages' : /Read OFFICIAL SOURCE/i }), `${name}-question`);
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      await settledSources(questionImages + (item.cardId === 'agsci-2021-hl-q14civ' ? 1 : 0));
      if (item.cardId === 'agsci-2021-hl-q14civ') {
        const group = page.getByRole('group', { name: 'Marks for Provide health plan with three recommendations' });
        for (const marks of [0, 2, 4, 6]) assert.equal(await group.getByRole('button', { name: `Award ${marks} marks for Provide health plan with three recommendations`, exact: true }).count(), 1);
        await group.getByRole('button', { name: 'Award 4 marks for Provide health plan with three recommendations', exact: true }).click();
        await page.getByText(/You claimed 4 of 6 marks/).waitFor();
      }
      if (item.cardId === 'agsci-2025-hl-q1a') {
        await page.getByRole('button', { name: 'B: Hereford', exact: true }).click();
        await page.getByText(/You claimed 5 of 6 marks/).waitFor();
        await page.getByRole('button', { name: 'A: Aberdeen Angus', exact: true }).click();
        await page.getByText(/You claimed 6 of 6 marks/).waitFor();
        await captureReader(page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/i }), `${name}-answer`);
      }
      await captureScrolls(name, 'answer');
      results.push({ cardId: item.cardId, viewport, theme, geometry, sourceRegions: item.bindingAfter.regions, revealed: true });
      console.log(`REVIEW ${name}: question, answer and scoring checked`);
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
