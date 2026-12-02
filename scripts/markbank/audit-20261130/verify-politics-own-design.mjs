/* global document, window, Node, requestAnimationFrame, getComputedStyle */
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
const items = JSON.parse(await readFile('scripts/markbank/audit-20261130/politics-browser-cases-20261202.json', 'utf8'));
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
    assert.equal(await dialog.locator('h2').innerText(), source.title, `${name}: exact own source title`);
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


  const normal = text => text.replace(/\s+/g, ' ').trim();
  const escape = text => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const openSource = source => source.displayInline
    ? page.getByRole('button', { name: 'Enlarge printed pages', exact: true })
    : page.getByRole('button', { name: new RegExp(`^${source.kind === 'marking-scheme' || source.kind === 'exam-material' ? 'Open' : 'Read'} ${escape(source.label)}`) });
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const item of items) {
      const { id, repair, allocation } = item, name = `${id}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      const actualTheme = await page.evaluate(() => ({ dark: document.documentElement.classList.contains('dark'), background: getComputedStyle(document.querySelector('.mb-paper-session')).backgroundColor }));
      assert.equal(actualTheme.dark, theme === 'dark');
      const geometry = await page.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      assert.equal(normal(await page.getByTestId('mark-bank-question-text').innerText()), normal(repair.questionText));
      assert.equal(await openSource(repair.schemeSource).count(), 0, 'Scheme must wait for reveal');
      assert.equal(await page.getByRole('region', { name: 'Answer from the question’s data', exact: true }).count(), 0);
      for (const source of repair.additionalSourceMaterials) {
        const transcript = Object.values(source.transcripts || {}).join('\n\n');
        if (transcript) {
          const detail = page.locator('details[open]').filter({ hasText: transcript.slice(0, 40) });
          await detail.waitFor({ state: 'visible' });
          assert.ok(normal(await detail.innerText()).includes(normal(transcript)), `${name}: complete reading copy`);
          assert.ok(await detail.evaluate(el => Boolean(document.querySelector('[data-testid="mark-bank-question-text"]').compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING)));
        }
      }
      await captureScrolls(name, 'question');
      for (const [index, source] of [repair.sourceMaterial, ...repair.additionalSourceMaterials].entries()) {
        await captureReader(openSource(source), `${name}-question-source${index + 1}`, source, viewport.width === 390 ? 200 : 100);
      }
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      await captureScrolls(name, 'answer-untouched');
      await captureReader(openSource(repair.schemeSource), `${name}-scheme`, repair.schemeSource, viewport.width === 390 ? 200 : 100);
      if (repair.answerFromPaper) {
        const answer = page.getByRole('region', { name: 'Answer from the question’s data', exact: true });
        assert.ok((await answer.innerText()).includes('Polish and UK.'));
        assert.equal(await page.getByText(/One strength and one limitation/).count(), 0);
        await captureReader(openSource(repair.answerFromPaper.source), `${name}-paper-answer`, repair.answerFromPaper.source, viewport.width === 390 ? 200 : 100);
        const row = allocation.parts[0].rows[0];
        const answerRow = page.getByRole('region', { name: allocation.parts[0].label, exact: true })
          .getByRole('button', { name: `${row.text} · ${row.marks}m`, exact: true });
        assert.equal(await answerRow.getAttribute('aria-pressed'), 'false');
        await answerRow.click();
        assert.equal(await answerRow.getAttribute('aria-pressed'), 'true');
      } else {
        assert.equal(await page.getByRole('region', { name: 'Points the scheme lists', exact: true }).count(), 0, 'No invented model answers');
        assert.equal(await page.getByText('Not placed', { exact: true }).count(), allocation.parts.length);
        const first = allocation.parts[0], region = page.getByRole('region', { name: first.label, exact: true });
        const zeroBand = first.bands.find(band => band.marks.includes(0));
        const zero = region.getByRole('button', { name: `Claim 0 marks for ${zeroBand.label}`, exact: true });
        assert.equal(await zero.getAttribute('aria-pressed'), 'false');
        await zero.click();
        assert.equal(await region.getByRole('button', { name: `Clear 0 marks for ${zeroBand.label}`, exact: true }).getAttribute('aria-pressed'), 'true');
        await captureScrolls(name, 'answer-explicit-zero');
        for (const part of allocation.parts) {
          const section = page.getByRole('region', { name: part.label, exact: true });
          const band = part.bands.find(band => band.marks.includes(part.max));
          for (const guidance of part.bands) {
            const row = section.locator('.mb-claim-row').filter({ has: page.getByText(guidance.label, { exact: true }) });
            assert.equal(await row.count(), 1, `${name}: exact original band row`);
            assert.equal(normal(await row.locator('.mb-claim-text span[dir]').innerText()), normal(guidance.label), `${name}: complete original band label`);
            const note = row.locator('.mb-claim-text small');
            assert.equal(await note.count(), guidance.descriptor ? 1 : 0, `${name}: only published band descriptors`);
            if (guidance.descriptor) assert.equal(normal(await note.innerText()), normal(guidance.descriptor), `${name}: complete original band descriptor`);
          }
          await section.getByRole('button', { name: `Claim ${part.max} marks for ${band.label}`, exact: true }).click();
          if (part === first && allocation.parts.length > 1) {
            await page.getByText(/Place each remaining part on its bands/).waitFor();
            await captureScrolls(name, 'answer-partial');
          }
        }
      }
      await page.locator('.mb-politics-total').getByText(`${item.totalMarks} / ${item.totalMarks}`, { exact: true }).waitFor();
      await captureScrolls(name, 'answer-full');
      await page.getByRole('button', { name: 'Got it', exact: true }).click();
      const expected = { cardId: id, grade: 'got', marksClaimed: item.totalMarks, marksAvailable: item.totalMarks };
      assert.deepEqual(await page.evaluate(() => window.auditGrades), [expected]);
      assert.deepEqual(await page.evaluate(() => window.auditFinishes), [[expected]]);
      results.push({ cardId: id, viewport, theme, actualTheme, geometry, ownReaderRegions: [repair.sourceMaterial, ...repair.additionalSourceMaterials, repair.schemeSource].flatMap(source => source.regions), completeGuidance: true, explicitZeroAndFullAwards: !repair.answerFromPaper, paperAnswerAttributed: Boolean(repair.answerFromPaper), visualAcceptance: 'Requires actual screenshot inspection' });
      console.log(`REVIEW ${name}: own-source readers, complete original bands and original scoring checked`);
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
