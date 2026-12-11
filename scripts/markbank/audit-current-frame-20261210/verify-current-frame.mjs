/* global document, window, requestAnimationFrame */
// Review-only capture of actual Accounting rows and original source readers.
// Automation records separate content and control-state coverage. Actual rendered review is recorded separately.
import assert from 'node:assert/strict';

import { assertApprovedSourceReader } from './assert-approved-source-reader.mjs';
import { spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdir, readFile, readdir, statfs, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.AUDIT_BROWSER_OUTPUT);
await mkdir(output, { recursive: true });
const manifest = JSON.parse(await readFile('scripts/markbank/audit-current-frame-20261210/review-cases.json', 'utf8'));
assert.equal(manifest.cards.length, 24);
assert.equal(manifest.scaleReviewIds.length, 9);
assert.equal(new Set(manifest.scaleReviewIds).size, 9);
assert.equal(new Set(manifest.cards.map(card => card.id)).size, 24);
const batch = Number(process.env.AUDIT_CARD_BATCH);
assert.ok(Number.isInteger(batch) && batch >= 0 && batch < 6, 'Select one of six bounded four-card batches');
const items = manifest.cards.slice(batch * 4, (batch + 1) * 4);
assert.equal(items.length, 4);
const expectedPreviewHashes = Object.fromEntries(items.flatMap(card =>
  Object.values(card.sourceMaterial.previewImages ?? {}).map(preview => {
    assert.ok(preview.src in manifest.previewHashes, preview.src + ': bound preview');
    return [preview.src, manifest.previewHashes[preview.src]];
  })));
const expectedRenderedPdfKeys = new Set(items.flatMap(card => [
  `papers/lc/accounting/${card.year}/paper/${card.paperFileid.replace(/\.pdf$/, '')}.pdf`,
  `papers/lc/accounting/${card.year}/scheme/${card.rubric.solution.sourceFileid.replace(/\.pdf$/, '')}.pdf`,
]));
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const frozenPdfs = new Map(), renderedOriginals = new Map();
for (const [file, hash] of Object.entries(manifest.pdfs)) {
  const [, folder, year, filename] = file.split('/');
  const kind = /markingschemes$/.test(folder) ? 'scheme' : 'paper';
  const remoteName = folder.startsWith('deferred') ? filename.replace(/\.pdf$/, '-deferred.pdf') : filename;
  const key = `papers/lc/accounting/${year}/${kind}/${remoteName}`;
  const bytes = await readFile(file);
  assert.equal(sha(bytes), hash, file);
  frozenPdfs.set(key, { file, hash, bytes });
}
assert.equal(frozenPdfs.size, 32);
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--config', '.audit-accounting-vite.config.ts', '--host', '127.0.0.1', '--port', '8327', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverOutput = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverOutput = (serverOutput + data).slice(-12000); });
const browser = await chromium.launch({ headless: true, ...(process.env.AUDIT_CHROME_CHANNEL ? { channel: process.env.AUDIT_CHROME_CHANNEL } : {}) });
const results = [], errors = [], writes = [], previewChecks = [];
const loadedPreviews = {};
let page;
try {
  let ready = false;
  for (let attempt = 0; attempt < 100; attempt++) {
    try { ready = (await fetch('http://127.0.0.1:8327/.audit-accounting-current.html')).ok; } catch { /* Server startup. */ }
    if (ready) break;
    await new Promise(done => setTimeout(done, 500));
  }
  assert.ok(ready, serverOutput);
  page = await browser.newPage({ reducedMotion: 'reduce', serviceWorkers: 'block' });
  // This is a source-bound render review. Serve only the already inspected,
  // hash-verified originals; public delivery is a separate release check.
  await page.route(url => decodeURIComponent(url.href).includes('papers/lc/accounting/')
    && decodeURIComponent(url.href).split('?')[0].endsWith('.pdf'), async route => {
    const decoded = decodeURIComponent(route.request().url());
    const key = decoded.slice(decoded.indexOf('papers/lc/accounting/')).split('?')[0];
    const source = frozenPdfs.get(key);
    if (!source) {
      errors.push(`Unexpected source document ${key}`);
      await route.abort();
      return;
    }
    renderedOriginals.set(key, { file: source.file, sha256: source.hash });
    await route.fulfill({ status: 200, contentType: 'application/pdf', body: source.bytes });
  });
  page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('response', response => {
    const path = new URL(response.url()).pathname;
    if (!(path in expectedPreviewHashes)) return;
    previewChecks.push((async () => {
      assert.equal(response.status(), 200, path + ': preview delivery');
      const actual = sha(await response.body());
      assert.equal(actual, expectedPreviewHashes[path], path + ': delivered committed preview bytes');
      loadedPreviews[path] = actual;
    })().catch(error => { errors.push(error.stack); }));
  });
  page.on('request', request => {
    if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url());
  });
  const sourcePanels = source => source.regions?.length || source.pages.length;
  async function captureReader(button, name, source, zoom = 100, preserveScale = false) {
    await button.click();
    const dialog = page.locator('.mb-source-reader-dialog');
    await dialog.waitFor({ state: 'visible' });
    const frame = await assertApprovedSourceReader(page, name);
    if (source.title) assert.equal(await dialog.locator('h2').innerText(), source.title);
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
    let printedScale;
    if (preserveScale) {
      printedScale = await dialog.locator('canvas').evaluateAll(nodes => nodes.map(node => ({
        pixels: node.width, css: node.getBoundingClientRect().width,
      })));
      assert.equal(printedScale.length, sourcePanels(source));
      assert.ok(printedScale.every(size => size.css > 0 && Math.abs(size.pixels - printedScale[0].pixels) <= 1
        && Math.abs(size.css - printedScale[0].css) <= 1), name + ': original common printed scale ' + JSON.stringify(printedScale));
    }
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
    return { frame, pages: source.pages, regions: source.regions, zoom, printedScale };
  }
  async function captureCard(name, phase) {
    const coverage = [];
    for (const selector of ['.mb-session-workspace', '[data-testid="mark-bank-question-pane"]', '.mb-scheme-pane']) {
      const scroll = page.locator(selector);
      if (await scroll.count() !== 1) continue;
      const dim = await scroll.evaluate(el => ({ h: el.clientHeight, total: el.scrollHeight }));
      if (dim.h <= 0) continue;
      const completeContent = phase === 'question' || phase === 'answer-untouched';
      const steps = completeContent ? Math.max(1, Math.ceil(dim.total / (dim.h * 0.8))) : 2;
      assert.ok(steps < 30, name + ': bounded card');
      const positions = [];
      for (let i = 0; i < steps; i++) {
        await scroll.evaluate((el, y) => { el.scrollTop = y; }, completeContent ? i * dim.h * 0.8 : i * dim.total);
        await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
        positions.push(await scroll.evaluate(el => ({ top: el.scrollTop, total: el.scrollHeight, height: el.clientHeight })));
        const pane = selector.includes('workspace') ? 'workspace' : selector.includes('question') ? 'question' : 'answer';
        await page.screenshot({ path: resolve(output, `${name}-${phase}-${pane}-${i}.png`), animations: 'disabled' });
      }
      assert.ok(positions.every(pos => pos.total === dim.total), name + ': no crops arriving after scroll measurement');
      const last = positions.at(-1);
      assert.ok(last.top + last.height >= last.total - 1, name + ': complete vertical coverage');
      coverage.push({ selector, dimensions: dim, positions, coverage: completeContent ? 'complete content' : 'control state at top and bottom; exact rows checked in DOM' });
      await scroll.evaluate(el => { el.scrollTop = 0; });
    }
    return coverage;
  }
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const card of items) {
      const disk = await statfs(output);
      assert.ok(disk.bavail * disk.bsize >= 8 * 1024 ** 3, 'Keep the shared 8 GiB disk reserve');
      const id = card.id, name = `${id}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-accounting-current.html?card=${encodeURIComponent(id)}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForFunction(() => [...document.querySelectorAll('.mb-paper-session img')]
        .every(img => img.complete && img.naturalWidth > 0));
      assert.deepEqual(await page.evaluate(() => JSON.parse(JSON.stringify(window.auditCard))), card, name + ': exact complete serialized reviewed object');
      await page.waitForFunction(count => {
        const printed = document.querySelector('.mb-printed-source');
        if (!printed || [...printed.querySelectorAll('[role="status"]')].some(el => /Loading|failed|could not/i.test(el.textContent))) return false;
        const images = [...printed.querySelectorAll('img')];
        const canvases = [...printed.querySelectorAll('canvas')];
        return images.length + canvases.length === count && images.every(img => img.complete && img.naturalWidth > 0)
          && canvases.every(canvas => canvas.width > 0 && canvas.height > 0);
      }, sourcePanels(card.sourceMaterial));
      assert.equal(await page.locator('.mb-printed-source').count(), 1, name + ': required original context visible before answer');
      let inlinePrintedScale;
      if (manifest.scaleReviewIds.includes(id)) {
        inlinePrintedScale = await page.locator('.mb-printed-source').evaluate(printed =>
          [...printed.querySelectorAll('img, canvas')].map(node => ({
            width: (node.tagName === 'IMG' ? node.parentElement : node).getBoundingClientRect().width,
          })));
        assert.equal(inlinePrintedScale.length, sourcePanels(card.sourceMaterial));
        assert.ok(inlinePrintedScale.every(size => size.width > 0 && Math.abs(size.width - inlinePrintedScale[0].width) <= 1),
          name + ': inline original common printed scale ' + JSON.stringify(inlinePrintedScale));
      }
      const geometry = await page.evaluate(() => ({ viewport: innerWidth, scroll: document.documentElement.scrollWidth,
        dark: document.documentElement.classList.contains('dark') }));
      assert.equal(geometry.dark, theme === 'dark');
      assert.ok(geometry.scroll <= geometry.viewport + 1, name + ': no page overflow');
      assert.equal(await page.getByRole('region', { name: 'Accounting assessment', exact: true }).count(), 0);
      assert.equal(await page.getByRole('button', { name: /^Open worked solution/ }).count(), 0);
      const hidden = await captureCard(name, 'question');
      const questionReader = [await captureReader(page.getByRole('button', { name: 'Enlarge printed pages', exact: true }),
        name + '-question', card.sourceMaterial, 100, manifest.scaleReviewIds.includes(id))];
      if (viewport.width === 390) questionReader.push(await captureReader(page.getByRole('button', { name: 'Enlarge printed pages', exact: true }),
        name + '-question', card.sourceMaterial, 200, manifest.scaleReviewIds.includes(id)));
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      const assessment = page.getByRole('region', { name: 'Accounting assessment', exact: true });
      await assessment.waitFor({ state: 'visible' });
      const rows = assessment.getByRole('list', { name: 'Scheme rows', exact: true }).getByRole('button');
      assert.equal(await rows.count(), card.rubric.rows.length);
      for (let i = 0; i < card.rubric.rows.length; i++) {
        assert.equal(await rows.nth(i).locator('.mb-claim-text [dir="auto"]').textContent(), card.rubric.rows[i].text,
          name + ': exact complete source row ' + i);
        assert.equal(await rows.nth(i).getAttribute('aria-pressed'), 'false');
      }
      async function expectScore(value) {
        assert.ok((await assessment.innerText()).includes(`${value} of ${card.totalMarks} marks claimed.`));
      }
      await expectScore(0);
      const untouched = await captureCard(name, 'answer-untouched');
      const schemeReader = [await captureReader(assessment.getByRole('button', { name: /^Open worked solution/ }),
        name + '-scheme', card.rubric.solution, 100)];
      if (viewport.width === 390) schemeReader.push(await captureReader(assessment.getByRole('button', { name: /^Open worked solution/ }),
        name + '-scheme', card.rubric.solution, 200));
      await rows.first().click();
      const partialMarks = card.rubric.rows[0].marks;
      await expectScore(partialMarks);
      const partial = await captureCard(name, 'first-priced-row');
      await rows.first().click();
      await expectScore(0);
      const cleared = await captureCard(name, 'cleared-to-zero');
      for (let i = 0; i < card.rubric.rows.length; i++) await rows.nth(i).click();
      await expectScore(card.totalMarks);
      for (let i = 0; i < card.rubric.rows.length; i++) assert.equal(await rows.nth(i).getAttribute('aria-pressed'), 'true');
      const full = await captureCard(name, 'all-published-rows');
      assert.equal(await page.getByText(/could not load|could not be rendered|did not load/i).count(), 0);
      await page.getByRole('button', { name: 'Got it', exact: true }).click();
      const grade = await page.evaluate(() => window.auditGrades);
      assert.deepEqual(grade, [{ cardId: id, grade: 'got', marksClaimed: card.totalMarks, marksAvailable: card.totalMarks }]);
      results.push({ cardId: id, viewport, theme, geometry, hidden, untouched, partialMarks, partial, cleared, full,
        questionReader, schemeReader, grade, inlinePrintedScale, visualAcceptance: 'Requires actual screenshot and original-boundary inspection' });
      console.log(`ACCOUNTING ${name}: hidden/untouched/partial/cleared/full and original readers`);
    }
  }
  assert.equal(results.length, items.length * 4);
  await Promise.all(previewChecks);
  assert.deepEqual(Object.keys(loadedPreviews).sort(), Object.keys(expectedPreviewHashes).sort());
  assert.deepEqual([...renderedOriginals.keys()].sort(), [...expectedRenderedPdfKeys].sort());
  assert.deepEqual(errors, []);
  assert.deepEqual(writes, []);
} catch (error) {
  errors.push(error.stack);
  if (page) await page.screenshot({ path: resolve(output, 'failure.png'), animations: 'disabled' });
  throw error;
} finally {
  const captures = [];
  for (const file of (await readdir(output)).filter(file => file.endsWith('.png')).sort()) {
    const bytes = await readFile(resolve(output, file));
    captures.push({ file, sha256: sha(bytes), bytes: bytes.length });
  }
  await writeFile(resolve(output, 'review.json'), JSON.stringify({ manifest,
    batch: { index: batch, count: 6, cardIds: items.map(card => card.id), expectedCases: 16,
      completeReviewRequires: 'All six matching-source batches: 24 unique card IDs and 96 unique card/viewport/theme cases' },
    results, errors, writes, serverOutput,
    renderedOriginals: Object.fromEntries(renderedOriginals), loadedPreviews, captures,
    sourceDeliveryScope: 'Frozen hash-verified original PDFs supplied to the unchanged reader; not a public delivery acceptance.' }, null, 2) + '\n');
  await browser.close();
  server.kill('SIGTERM');
}
