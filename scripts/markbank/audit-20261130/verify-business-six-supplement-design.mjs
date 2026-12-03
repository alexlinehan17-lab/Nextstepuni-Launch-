/* global document, window, requestAnimationFrame */
// Supplemental evidence only. Keep the original fa0b1 review and captures intact.
// Check every inline crop before measuring scrolls; also exercise calculation-only credit.
import assert from 'node:assert/strict';
import './verify-business-six-design-fixtures.mjs';
import { spawn } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.AUDIT_BROWSER_OUTPUT);
await mkdir(output, { recursive: true });
const manifest = JSON.parse(await readFile('scripts/markbank/audit-20261130/business-earlier-six-review-cases-20261203.json', 'utf8'));
const items = manifest.cards.filter(card => card.sourceMaterial?.displayInline || card.id === 'bus-2023-hl-s3-q8c');
assert.equal(items.length, 3);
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
  async function captureCard(name, phase) {
    const coverage = [];
    for (const selector of ['.mb-session-workspace', '[data-testid="mark-bank-question-pane"]', '.mb-scheme-pane']) {
      const scroll = page.locator(selector);
      if (await scroll.count() !== 1) continue;
      const dim = await scroll.evaluate(el => ({ h: el.clientHeight, total: el.scrollHeight }));
      if (dim.h <= 0) continue;
      const steps = Math.max(1, Math.ceil(dim.total / (dim.h * 0.8)));
      assert.ok(steps < 30, name + ': bounded card');
      const positions = [];
      for (let i = 0; i < steps; i++) {
        await scroll.evaluate((el, y) => { el.scrollTop = y; }, i * dim.h * 0.8);
        await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
        positions.push(await scroll.evaluate(el => ({ top: el.scrollTop, total: el.scrollHeight, height: el.clientHeight })));
        const pane = selector.includes('workspace') ? 'workspace' : selector.includes('question') ? 'question' : 'answer';
        await page.screenshot({ path: resolve(output, `${name}-${phase}-${pane}-${i}.png`), animations: 'disabled' });
      }
      assert.ok(positions.every(pos => pos.total === dim.total), name + ': no crops arriving after scroll measurement');
      const last = positions.at(-1);
      assert.ok(last.top + last.height >= last.total - 1, name + ': complete vertical coverage');
      coverage.push({ selector, dimensions: dim, positions });
      await scroll.evaluate(el => { el.scrollTop = 0; });
    }
    return coverage;
  }
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const card of items) {
      const id = card.id, name = `${id}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      const expectedCrops = card.sourceMaterial?.displayInline ? card.sourceMaterial.regions.length : 0;
      await page.waitForFunction(count => {
        const canvases = [...document.querySelectorAll('.mb-printed-source canvas')];
        return canvases.length === count && canvases.every(c => c.width > 0 && c.height > 0 && c.getBoundingClientRect().height > 0)
          && [...document.querySelectorAll('.mb-paper-session img')].every(img => img.complete && img.naturalWidth > 0)
          && ![...document.querySelectorAll('.mb-printed-source')].some(el => /Loading printed page/.test(el.textContent));
      }, expectedCrops);
      assert.equal(await page.getByText(/could not load|could not be rendered|did not load/i).count(), 0);
      assert.deepEqual(await page.evaluate(() => window.auditCard), card, name + ': exact full card');
      assert.equal(await page.getByRole('button', { name: /^Read OFFICIAL MARKING SCHEME/i }).count(), 0);
      const geometry = await page.evaluate(() => ({ viewport: innerWidth, scroll: document.documentElement.scrollWidth, dark: document.documentElement.classList.contains('dark') }));
      assert.equal(geometry.dark, theme === 'dark');
      assert.ok(geometry.scroll <= geometry.viewport + 1);
      const hiddenCoverage = await captureCard(name, 'hidden-settled');
      let calculationCoverage = null;
      if (id === 'bus-2023-hl-s3-q8c') {
        await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
        const allocations = card.rubric.responses;
        assert.deepEqual(allocations.map(response => response.label), ['Chart construction', 'Indicators']);
        for (const response of allocations) for (const allocation of response.allocations) {
          const marks = response.label === 'Indicators' ? allocation.maxMarks : 0;
          const button = page.getByRole('button', { name: `Set ${response.label} ${allocation.label} to ${marks} marks`, exact: true });
          await button.click();
          assert.equal(await button.getAttribute('aria-pressed'), 'true');
        }
        assert.equal((await page.locator('.mb-scheme-total').last().locator('strong').innerText()).trim(), '12 / 25');
        calculationCoverage = await captureCard(name, 'calculations-only-12');
        await page.getByRole('button', { name: 'Shaky', exact: true }).click();
        assert.deepEqual(await page.evaluate(() => window.auditGrades), [{ cardId: id, grade: 'shaky', marksClaimed: 12, marksAvailable: 25 }]);
      }
      results.push({ cardId: id, viewport, theme, expectedCrops, geometry, hiddenCoverage, calculationCoverage, assessment: await page.evaluate(() => window.auditGrades), visualAcceptance: 'Requires actual screenshot inspection' });
      console.log(`SUPPLEMENT ${name}: settled hidden question${calculationCoverage ? ' and calculation-only 12/25' : ''}`);
    }
  }
  assert.equal(results.length, 12);
  assert.deepEqual(errors, []);
  assert.deepEqual(writes, []);
} catch (error) {
  errors.push(error.stack);
  if (page) await page.screenshot({ path: resolve(output, 'failure.png'), animations: 'disabled' });
  throw error;
} finally {
  await writeFile(resolve(output, 'review.json'), JSON.stringify({ results, errors, writes, serverOutput }, null, 2) + '\n');
  await browser.close();
  server.kill('SIGTERM');
}
