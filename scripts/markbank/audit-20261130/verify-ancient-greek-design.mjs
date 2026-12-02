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
const evidence = JSON.parse(await readFile('scripts/markbank/audit-20261130/ancient-greek-original-issues.json', 'utf8'));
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
  const sourcePanels = source => source.regions?.length || source.pages.length;
  async function captureReader(button, name, source, zoom = 100) {
    await button.click();
    const dialog = page.locator('.mb-source-reader-dialog');
    await dialog.waitFor({ state: 'visible' });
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
      await page.screenshot({ path: resolve(output, `${name}-${phase}-${i}.png`), animations: 'disabled' });
    }
    await scroll.evaluate(el => { el.scrollTop = 0; });
  }
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const item of evidence.cards) {
      const id = item.cardId, name = `${id}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForFunction(() => [...document.querySelectorAll('.mb-paper-session img')].every(img => img.complete && img.naturalWidth > 0));
      await settledSources(item.binding.displayInline ? item.binding.regions.length : 0);
      const geometry = await page.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      assert.equal(await page.getByText('ORIGINAL MARKING GUIDANCE', { exact: true }).count(), 0);
      await captureScrolls(name, 'question');
      const pane = page.getByTestId('mark-bank-question-pane');
      const bounds = await pane.evaluate(el => ({ height: el.clientHeight, total: el.scrollHeight }));
      const steps = Math.max(1, Math.ceil(bounds.total / Math.max(1, bounds.height * 0.8)));
      assert.ok(steps < 25);
      for (let step = 0; step < steps; step++) {
        await pane.evaluate((el, y) => { el.scrollTop = y; }, step * bounds.height * 0.8);
        await page.screenshot({ path: resolve(output, `${name}-question-pane-${step}.png`), animations: 'disabled' });
      }
      await pane.evaluate(el => { el.scrollTop = 0; });
      if (id !== 'agr-2023-hl-q4-viii') {
        const question = await page.getByTestId('mark-bank-question-text').textContent();
        if (id.endsWith('-metre')) assert.equal(question.trim(), 'and name the metre.');
        else assert.equal(question.trim(), 'Scan the first line in the passage above. Mark the quantities');
        assert.equal(await pane.locator('img[src*="first-line-20261202"]').count(), 1);
      }
      const opener = item.binding.displayInline ? page.getByRole('button', { name: 'Enlarge printed pages', exact: true })
        : page.getByRole('button', { name: /Read OFFICIAL SOURCE/i });
      await captureReader(opener, `${name}-question`, item.binding, viewport.width === 390 ? 200 : 100);
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      await captureScrolls(name, 'answer-untouched');
      await captureReader(page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/i }), `${name}-guidance`, item.correction.set.additionalSourceMaterials[0], viewport.width === 390 ? 200 : 100);
      if (id === 'agr-2023-hl-q4-viii') {
        const rubric = page.locator('.mb-language-rubric');
        for (const letter of ['A', 'C']) await rubric.getByRole('button', { name: `Photograph ${letter}`, exact: true }).click();
        assert.equal(await rubric.getByRole('button', { name: 'Photograph B', exact: true }).isDisabled(), true);
        await rubric.getByRole('button', { name: 'Set Type of building to 5 marks', exact: true }).click();
        await rubric.getByRole('button', { name: 'Set Features and their functions to 5 marks', exact: true }).click();
        await rubric.getByText('10 / 30', { exact: true }).waitFor();
        await captureScrolls(name, 'answer-partial');
        await rubric.getByRole('button', { name: 'Set Features and their functions to 10 marks', exact: true }).click();
        await rubric.getByRole('button', { name: 'Set Period to 5 marks', exact: true }).click();
        await rubric.getByRole('button', { name: 'Set Opinion and explanation to 10 marks', exact: true }).click();
        await rubric.getByText('30 / 30', { exact: true }).waitFor();
        await captureScrolls(name, 'answer-complete');
        await rubric.getByRole('button', { name: 'Photograph A', exact: true }).click();
        await rubric.getByText('15 / 30', { exact: true }).waitFor();
        assert.equal(await rubric.getByRole('button', { name: 'Photograph B', exact: true }).isDisabled(), false);
        await captureScrolls(name, 'answer-selection-change');
      } else {
        const answer = id.endsWith('-metre') ? /Iambic Trimeter/ : /– – u –/;
        await page.getByRole('button', { name: answer }).click();
        const marks = id.endsWith('-metre') ? 4 : 6;
        await page.getByText(new RegExp(`You claimed ${marks} of ${marks} marks`)).waitFor();
        await captureScrolls(name, 'answer-complete');
      }
      assert.equal(await page.evaluate(() => window.auditGrades.length), 0);
      results.push({ cardId: id, viewport, theme, geometry, sourceScope: 'Own task, necessary shared context and own scheme only', visualAcceptance: 'Requires actual screenshot inspection' });
      console.log(`REVIEW ${name}: original source, own question and published scoring states checked`);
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
