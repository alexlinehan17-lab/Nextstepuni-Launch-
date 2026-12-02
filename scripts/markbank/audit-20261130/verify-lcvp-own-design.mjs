/* global document, window, Node */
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
const items = JSON.parse(await readFile('scripts/markbank/audit-20261130/lcvp-own-questions-20261202.json', 'utf8')).cards;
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

  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const item of items) {
      const id = item.cardId, name = `${id}-${viewport.width}-${theme}`;
      const own = item.correction.set.sourceMaterial, extra = item.correction.set.additionalSourceMaterials;
      const guidance = extra.find(source => source.documentKind === 'scheme');
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      const actualTheme = await page.evaluate(() => ({ dark: document.documentElement.classList.contains('dark'), background: getComputedStyle(document.querySelector('.mb-paper-session')).backgroundColor }));
      assert.equal(actualTheme.dark, theme === 'dark', `${name}: actual root mode`);
      const geometry = await page.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      assert.equal(await page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }).count(), 0);
      assert.equal(await page.getByTestId('mark-bank-question-text').innerText(), item.authoredBefore.questionText);
      if (item.authoredBefore.year === 2020) {
        const reading = page.getByText(/In June 2019, the Government/);
        await reading.waitFor({ state: 'visible' });
        assert.equal(await reading.evaluate(el => el.closest('details').open), true);
        assert.equal((await reading.innerText()).split('\n\n').length, 7);
        assert.ok(await reading.evaluate(el => Boolean(document.querySelector('[data-testid="mark-bank-question-text"]').compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING)));
      }
      let media = null;
      if (item.authoredBefore.videoMaterial) {
        const video = page.locator('video');
        // Request real playback: preload=metadata alone need not emit canplay.
        await video.evaluate(el => {
          el.muted = true;
          void el.play().catch(error => { el.dataset.auditPlayFailure = `${error.name}: ${error.message}`; });
        });
        await page.waitForFunction(() => {
          const video = document.querySelector('video');
          return video && (video.readyState >= 3 || video.error || video.dataset.auditPlayFailure || document.body.textContent.includes('This video could not be played here'));
        });
        media = await video.evaluate(el => ({ src: el.currentSrc, readyState: el.readyState, duration: Number.isFinite(el.duration) ? el.duration : null, error: el.error?.code || null, playFailure: el.dataset.auditPlayFailure || null }));
        if (media.readyState >= 3) {
          await page.waitForFunction(() => document.querySelector('video').currentTime >= 1);
          media.playedTo = await video.evaluate(el => { el.pause(); return el.currentTime; });
          assert.ok(media.playedTo >= 1, `${name}: original media actually advanced`);
        } else {
          assert.equal(item.authoredBefore.year, 2023, `${name}: the hosted 2026 original must play`);
          assert.equal(await page.getByRole('button', { name: 'Got it', exact: true }).count(), 0);
        }
      }
      await captureScrolls(name, 'question');
      for (const source of [own, ...extra.filter(source => source.documentKind !== 'scheme')]) {
        await captureReader(source.displayInline ? page.getByRole('button', { name: 'Enlarge printed pages', exact: true }) : page.getByRole('button').filter({ hasText: source.title }), `${name}-${source.label.toLowerCase().replace(/\s+/g, '-')}`, source, viewport.width === 390 ? 200 : 100);
      }
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      await captureScrolls(name, 'answer-untouched');
      await captureReader(page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }), `${name}-guidance`, guidance, viewport.width === 390 ? 200 : 100);
      const blocked = media && !media.playedTo;
      let expected;
      if (item.correction.set.answerPresentation === 'reference') {
        const guide = page.getByRole('region', { name: 'Published answer guidance' });
        assert.equal(await guide.getByRole('button').count(), 0);
        assert.equal(await guide.getByRole('checkbox').count(), 0);
        for (const row of item.correction.set.rows) {
          assert.ok((await guide.innerText()).replace(/\s+/g, ' ').includes(row.verbatim.replace(/\s+/g, ' ')), `${name}: complete published guidance`);
        }
        assert.ok((await guide.innerText()).includes('This practice question is unscored.'));
        if (blocked) {
          await page.getByRole('button', { name: 'Skip question', exact: true }).click();
          assert.deepEqual(await page.evaluate(() => window.auditGrades), []);
          assert.deepEqual(await page.evaluate(() => window.auditFinishes), [[]]);
        } else {
          await page.getByRole('button', { name: 'Got it', exact: true }).click();
          expected = { cardId: id, grade: 'got', marksClaimed: 0, marksAvailable: 0 };
        }
      } else {
        assert.ok(!blocked, `${name}: no unavailable required media`);
        const row = item.correction.set.rows?.[0] || item.authoredBefore.rows[0];
        if (row.parts) {
          const note = page.getByText(row.contextNote, { exact: true });
          assert.equal(await note.evaluate(el => getComputedStyle(el).whiteSpace), 'pre-line');
          assert.equal((await note.innerText()).split('\n\n').length, item.authoredBefore.year === 2020 ? 4 : 9);
          await page.getByRole('button', { name: `Award 1 marks for ${row.parts[0].verbatim} · ${row.verbatim}`, exact: true }).click();
          await page.getByText(new RegExp(`You claimed 1 of ${item.authoredBefore.totalMarks} marks`)).waitFor();
        } else {
          await page.getByRole('button', { name: row.group.options[0], exact: true }).click();
          await page.getByText(/You claimed 2 of 6 marks/).waitFor();
        }
        await captureScrolls(name, 'answer-partial');
        if (row.parts) {
          for (const part of row.parts) await page.getByRole('button', { name: `Award ${part.marks} marks for ${part.verbatim} · ${row.verbatim}`, exact: true }).click();
        } else {
          for (const option of row.group.options.slice(1, 3)) await page.getByRole('button', { name: option, exact: true }).click();
        }
        await page.getByText(new RegExp(`You claimed ${item.authoredBefore.totalMarks} of ${item.authoredBefore.totalMarks} marks`)).waitFor();
        await captureScrolls(name, 'answer-full');
        await page.getByRole('button', { name: 'Got it', exact: true }).click();
        expected = { cardId: id, grade: 'got', marksClaimed: item.authoredBefore.totalMarks, marksAvailable: item.authoredBefore.totalMarks };
      }
      if (expected) {
        assert.deepEqual(await page.evaluate(() => window.auditGrades), [expected]);
        assert.deepEqual(await page.evaluate(() => window.auditFinishes), [[expected]]);
      }
      results.push({ cardId: id, viewport, theme, actualTheme, geometry, media, completeOwnReaders: true, partialAndFullAwards: !blocked, mediaUnavailableNoAttemptSaved: Boolean(blocked), visualAcceptance: 'Requires actual screenshot inspection' });
      console.log(`REVIEW ${name}: own-source readers, complete original guidance and original scoring checked`);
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
