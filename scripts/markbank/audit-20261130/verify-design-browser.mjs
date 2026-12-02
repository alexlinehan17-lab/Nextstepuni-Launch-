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
let mediaReady = false;
const wav = Buffer.alloc(44 + 16000);
wav.write('RIFF', 0); wav.writeUInt32LE(wav.length - 8, 4); wav.write('WAVEfmt ', 8);
wav.writeUInt32LE(16, 16); wav.writeUInt16LE(1, 20); wav.writeUInt16LE(1, 22);
wav.writeUInt32LE(8000, 24); wav.writeUInt32LE(16000, 28); wav.writeUInt16LE(2, 32); wav.writeUInt16LE(16, 34);
wav.write('data', 36); wav.writeUInt32LE(16000, 40);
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
  await page.route('**/__audit_media__/*', route => mediaReady ? route.fulfill({ contentType: 'audio/wav', body: wav }) : route.abort('failed'));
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
      const pan = dialog.locator('.mb-source-reader-page-pan').nth(index);
      const bounds = await pan.evaluate(el => ({ height: el.clientHeight, total: el.scrollHeight, width: el.scrollWidth - el.clientWidth }));
      const steps = Math.max(1, Math.ceil(bounds.total / Math.max(1, bounds.height * 0.8)));
      assert.ok(steps < 35, `${name}: unexpectedly unbounded reader`);
      for (let step = 0; step < steps; step++) for (const edge of bounds.width > 1 ? ['left', 'right'] : ['left']) {
        await pan.evaluate((el, pos) => { el.scrollTop = pos.y; el.scrollLeft = pos.x; },
          { y: step * bounds.height * 0.8, x: edge === 'right' ? bounds.width : 0 });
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
      const name = `${item.cardId}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${item.cardId}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.getByTestId('mark-bank-question-pane').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      const questionImages = item.bindingAfter.displayInline ? sourcePanels(item.bindingAfter) : 0;
      await settledSources(questionImages);
      const geometry = await page.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      assert.equal(await page.getByRole('region', { name: 'Health-plan recommendations and conditions — original print' }).count(), 0, 'Answer hidden before reveal');
      await captureScrolls(name, 'question');
      await captureReader(page.getByRole('button', { name: questionImages ? 'Enlarge printed pages' : /Read OFFICIAL SOURCE/i }), `${name}-question`, item.bindingAfter);
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      await settledSources(questionImages + (item.cardId === 'agsci-2021-hl-q14civ' ? 1 : 0));
      if (item.cardId === 'agsci-2021-hl-q14civ') {
        const group = page.getByRole('group', { name: 'Marks for Provide health plan with three recommendations' });
        assert.equal(await group.locator('[aria-pressed="true"]').count(), 0, 'Untouched does not select zero');
        await group.getByRole('button', { name: 'Award 0 marks for Provide health plan with three recommendations', exact: true }).click();
        assert.equal(await group.getByRole('button', { name: 'Award 0 marks for Provide health plan with three recommendations', exact: true }).getAttribute('aria-pressed'), 'true');
        for (const marks of [0, 2, 4, 6]) assert.equal(await group.getByRole('button', { name: `Award ${marks} marks for Provide health plan with three recommendations`, exact: true }).count(), 1);
        await group.getByRole('button', { name: 'Award 4 marks for Provide health plan with three recommendations', exact: true }).click();
        await page.getByText(/You claimed 4 of 6 marks/).waitFor();
      }
      if (item.cardId === 'agsci-2025-hl-q1a') {
        await page.getByRole('button', { name: 'B: Hereford', exact: true }).click();
        await page.getByText(/You claimed 5 of 6 marks/).waitFor();
        await page.getByRole('button', { name: 'A: Aberdeen Angus', exact: true }).click();
        await page.getByText(/You claimed 6 of 6 marks/).waitFor();
        await captureReader(page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/i }), `${name}-answer`, item.correctionAfter.set.additionalSourceMaterials[0]);
      }
      if (/agsci-2021-hl-q14c(?:i|ii)$/.test(item.cardId)) assert.equal(await page.getByText(/The examiner marks the first correct answers higher/).count(), 0);
      await captureScrolls(name, 'answer');
      results.push({ cardId: item.cardId, viewport, theme, geometry, sourceRegions: item.bindingAfter.regions, revealed: true });
      console.log(`REVIEW ${name}: question, answer and scoring checked`);
    }
  }
  async function captureFigure(button, name) {
    await button.click();
    const dialog = page.locator('.mb-figzoom-dialog');
    await dialog.waitFor({ state: 'visible' });
    // Loaded pixels alone are insufficient: FigureViewer deliberately hides the
    // image until the first fit calculation completes. Await that actual state.
    const fittedImage = dialog.locator('.mb-figzoom-canvas img');
    await fittedImage.waitFor({ state: 'visible' });
    await fittedImage.evaluate(async img => { await img.decode(); });
    await page.waitForFunction(() => {
      const img = document.querySelector('.mb-figzoom-canvas img');
      const stage = document.querySelector('.mb-figzoom-stage');
      if (!img || !stage || !img.style.width || !img.style.height) return false;
      const box = img.getBoundingClientRect(), frame = stage.getBoundingClientRect();
      return img.complete && img.naturalWidth > 0 && getComputedStyle(img).visibility === 'visible'
        && box.width > 0 && box.height > 0 && box.left >= frame.left - 1
        && box.right <= frame.right + 1 && box.top >= frame.top - 1 && box.bottom <= frame.bottom + 1;
    });
    await page.screenshot({ path: resolve(output, `${name}-figure-fit.png`), animations: 'disabled' });
    for (let i = 0; i < 3; i++) {
      const plus = dialog.getByRole('button', { name: 'Zoom in', exact: true });
      if (await plus.isDisabled()) break;
      await plus.click();
    }
    const zoomLabel = await dialog.locator('.mb-figzoom-level').textContent();
    assert.ok(parseInt(zoomLabel, 10) >= 200, `${name}: meaningful enlargement`);
    const stage = dialog.locator('.mb-figzoom-stage');
    const bounds = await stage.evaluate(el => ({ w: el.clientWidth, h: el.clientHeight, width: el.scrollWidth, height: el.scrollHeight }));
    const rows = Math.max(1, Math.ceil(bounds.height / (bounds.h * 0.8)));
    const columns = Math.max(1, Math.ceil(bounds.width / (bounds.w * 0.8)));
    assert.ok(rows * columns < 35, `${name}: bounded figure`);
    for (let y = 0; y < rows; y++) for (let x = 0; x < columns; x++) {
      await stage.evaluate((el, pos) => { el.scrollTop = pos.y; el.scrollLeft = pos.x; }, { x: x * bounds.w * 0.8, y: y * bounds.h * 0.8 });
      await page.screenshot({ path: resolve(output, `${name}-figure-zoom-${y}-${x}.png`), animations: 'disabled' });
    }
    await dialog.getByRole('button', { name: 'Close enlarged figure' }).click();
  }
  const strongBase = JSON.parse(await readFile('scripts/markbank/audit-20261130/chemistry-strong-base.json', 'utf8'));
  const primary = JSON.parse(await readFile('scripts/markbank/audit-20261130/chemistry-primary-standard.json', 'utf8'));
  const kc = JSON.parse(await readFile('scripts/markbank/audit-20261130/chemistry-kc.json', 'utf8'));
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const id of ['chem-2024-ol-q9-a-i', 'chem-2012-hl-q1-a', 'chem-2015-ol-q11-b-kc']) {
      const name = `${id}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForFunction(() => [...document.querySelectorAll('.mb-paper-session img')].every(img => img.complete && img.naturalWidth > 0));
      const geometry = await page.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      assert.equal(await page.getByRole('button', { name: 'Enlarge: Marking scheme', exact: true }).count(), 0, 'Scheme image hidden before reveal');
      assert.equal(await page.getByText('ORIGINAL MARKING GUIDANCE', { exact: true }).count(), 0, 'Own scheme source hidden before reveal');
      await captureScrolls(name, 'question');
      if (id === strongBase.cardId) {
        await captureReader(page.getByRole('button', { name: /Read OFFICIAL SOURCE/i }), `${name}-question`, { pages: [10], regions: [strongBase.regions[0].region] });
      } else {
        const source = id === primary.cardId ? primary : kc;
        await settledSources(source.binding.regions.length);
        const reading = page.locator('.mb-printed-source-transcript');
        assert.equal(await reading.getAttribute('open'), '');
        assert.equal(await reading.locator('u').textContent(), source.binding.transcriptUnderlines[source.binding.pages[0]][0]);
        assert.equal(await reading.locator('p').textContent(), source.binding.transcripts[source.binding.pages[0]]);
        await captureScrolls(name, 'question-readable');
        await captureReader(page.getByRole('button', { name: 'Enlarge printed pages', exact: true }), `${name}-question`, source.binding, viewport.width === 390 ? 200 : 100);
      }
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      if (id === strongBase.cardId) {
        await settledSources(1);
        await captureScrolls(name, 'answer-untouched');
        await page.getByRole('button', { name: /good tendency to/ }).click();
        assert.equal(await page.getByRole('button', { name: /to produce OH⁻/ }).isDisabled(), true);
        await page.getByText(/You claimed 3 of 6 marks/).waitFor();
        await captureScrolls(name, 'answer-partial');
        await page.getByRole('button', { name: 'Select all in Route B', exact: true }).click();
        await page.getByText(/You claimed 6 of 6 marks/).waitFor();
        await captureReader(page.getByRole('button', { name: 'Enlarge printed pages', exact: true }), `${name}-answer`, strongBase.correction.set.additionalSourceMaterials[0]);
      } else if (id === 'chem-2015-ol-q11-b-kc') {
        const schemeImage = page.locator('img[src*="chemistry-2015-OL-scheme-q11b-kc"]');
        await schemeImage.waitFor({ state: 'visible' });
        assert.equal(await page.getByTestId('mark-bank-question-pane').locator('img[src*="scheme-q11b-kc"]').count(), 0, 'Solution belongs with the revealed answer');
        assert.ok((await schemeImage.getAttribute('src')).includes('scheme-q11b-kc-fraction.png'));
        await captureScrolls(name, 'answer-untouched');
        await captureFigure(page.getByRole('button', { name: 'Enlarge: Marking scheme', exact: true }), `${name}-answer`);
        await captureReader(page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/i }), `${name}-guidance`, kc.correction.set.additionalSourceMaterials[0], viewport.width === 390 ? 200 : 100);
        await page.getByRole('button', { name: /Write the equilibrium constant/ }).click();
        await page.getByText(/You claimed 6 of 6 marks/).waitFor();
      } else {
        await captureScrolls(name, 'answer-untouched');
        const [definition, property] = primary.assessmentFollowup.separatePoints;
        await page.getByRole('button', { name: property, exact: true }).click();
        await page.getByText(/You claimed 3 of 5 marks/).waitFor();
        await captureScrolls(name, 'answer-property-three');
        await page.getByRole('button', { name: property, exact: true }).click();
        await page.getByRole('button', { name: definition, exact: true }).click();
        await page.getByText(/You claimed 3 of 5 marks/).waitFor();
        await captureScrolls(name, 'answer-definition-three');
        await page.getByRole('button', { name: property, exact: true }).click();
        await page.getByText(/You claimed 5 of 5 marks/).waitFor();
        await captureReader(page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/i }), `${name}-guidance`, primary.correction.set.additionalSourceMaterials[0], viewport.width === 390 ? 200 : 100);
      }
      await captureScrolls(name, 'answer');
      assert.equal(await page.evaluate(() => window.auditGrades.length), 0);
      results.push({ cardId: id, viewport, theme, geometry, sourceScope: 'Own original question and required context; scheme hidden until reveal', visualAcceptance: 'Requires actual screenshot inspection' });
      console.log(`REVIEW ${name}: exact question, answer placement and route state checked`);
    }
  }

  const arabic = JSON.parse(await readFile('scripts/markbank/audit-20261130/arabic-original-issues.json', 'utf8'));
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const item of arabic.cards) {
      const id = item.cardId, name = `${id}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForFunction(() => [...document.querySelectorAll('.mb-paper-session img')].every(img => img.complete && img.naturalWidth > 0));
      const geometry = await page.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      assert.equal(await page.getByText('ORIGINAL MARKING GUIDANCE', { exact: true }).count(), 0, 'Own scheme hidden before reveal');
      const question = page.getByTestId('mark-bank-question-text');
      assert.equal(await question.getAttribute('dir'), 'auto');
      if (id === 'ara-2021-ol-q10-d') assert.ok((await question.textContent()).includes('(فنجانَ - فنجانِ - فنجانُ)'));
      await captureScrolls(name, 'question');
      await captureReader(page.getByRole('button', { name: /Read OFFICIAL SOURCE/i }), `${name}-question`, item.binding, viewport.width === 390 ? 200 : 100);
      if (id === 'ara-2023-ol-q12-b') await captureFigure(page.getByRole('button', { name: 'Enlarge: Figure', exact: true }), `${name}-question`);
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      await captureScrolls(name, 'answer-untouched');
      const answer = item.correction.set.rows?.[0].verbatim ?? item.authoredBefore.rows[0].verbatim;
      const award = page.locator('button.mb-claim-row').filter({ hasText: answer });
      assert.equal(await award.count(), 1, 'One complete original answer row');
      await award.waitFor();
      await captureReader(page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/i }), `${name}-guidance`, item.correction.set.additionalSourceMaterials[0], viewport.width === 390 ? 200 : 100);
      await award.click();
      await page.getByText(/You claimed 3 of 3 marks/).waitFor();
      await captureScrolls(name, 'answer-full');
      await page.getByRole('button', { name: 'Got it', exact: true }).click();
      assert.deepEqual(await page.evaluate(() => window.auditGrades), [{ cardId: id, grade: 'got', marksClaimed: 3, marksAvailable: 3 }]);
      results.push({ cardId: id, viewport, theme, geometry, sourceScope: 'Common instruction and own Arabic sentence only; own original scheme row after reveal', visualAcceptance: 'Requires actual screenshot inspection' });
      console.log(`REVIEW ${name}: exact vowels, own source boundaries and three-mark award checked`);
    }
  }

  const physics = JSON.parse(await readFile('scripts/markbank/audit-20261130/physics-original-issues.json', 'utf8'));
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const item of physics.cards) {
      const id = item.cardId, name = `${id}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForFunction(() => [...document.querySelectorAll('.mb-paper-session img')].every(img => img.complete && img.naturalWidth > 0));
      const geometry = await page.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      assert.equal(await page.getByText('ORIGINAL MARKING GUIDANCE', { exact: true }).count(), 0);
      if (id === 'phys-2017-ol-q11-h') {
        const rendered = await page.evaluate(() => {
          const passage = [...document.querySelectorAll('p')].find(p => p.textContent.startsWith('The Electricity Connection to your Home'));
          return { text: passage?.textContent, whiteSpace: passage && getComputedStyle(passage).whiteSpace };
        });
        assert.equal(rendered.text, item.correction.set.stem);
        assert.equal(rendered.whiteSpace, 'pre-line');
      }
      if (item.binding.displayInline) {
        await settledSources(item.binding.regions.length);
        const reading = page.locator('.mb-printed-source-transcript');
        assert.equal(await reading.getAttribute('open'), '');
        assert.equal(await reading.locator('p').textContent(), item.binding.transcripts[item.binding.pages[0]]);
      }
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
      const opener = item.binding.displayInline
        ? page.getByRole('button', { name: 'Enlarge printed pages', exact: true })
        : page.getByRole('button', { name: /Read OFFICIAL SOURCE/i });
      await captureReader(opener, `${name}-question`, item.binding, viewport.width === 390 ? 200 : 100);
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      if (id === 'phys-2026-ol-q1-vi') assert.equal(await page.locator('img[src*="physics-2026-ol-q1-scheme-tables"]').count(), 0);
      await captureScrolls(name, 'answer-untouched');
      await captureReader(page.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/i }), `${name}-guidance`, item.correction.set.additionalSourceMaterials[0], viewport.width === 390 ? 200 : 100);
      if (id === 'phys-2017-ol-q11-h' || id === 'phys-2023-ol-q2-i') {
        const mark = id === 'phys-2017-ol-q11-h' ? 4 : 11;
        await page.getByRole('button', { name: new RegExp(`Award ${mark} marks for`) }).click();
        await page.getByText(new RegExp(`You claimed ${mark} of ${item.authoredBefore.totalMarks} marks`)).waitFor();
        await captureScrolls(name, 'answer-partial');
      }
      assert.equal(await page.evaluate(() => window.auditGrades.length), 0);
      results.push({ cardId: id, viewport, theme, geometry, sourceScope: 'Own original task and necessary shared context; original own marking guidance', visualAcceptance: 'Requires actual screenshot inspection' });
      console.log(`REVIEW ${name}: original context, own boundaries and published award states checked`);
    }
  }

  const soap = JSON.parse(await readFile('scripts/markbank/audit-20261130/chemistry-soap.json', 'utf8'));
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) {
      const id = soap.cardId, name = `${id}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      assert.equal(await page.getByText('ORIGINAL MARKING GUIDANCE', { exact: true }).count(), 0);
      await captureScrolls(name, 'question');
      await captureReader(page.getByRole('button', { name: /Read OFFICIAL SOURCE/i }), `${name}-question`, soap.binding);
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      await settledSources(1);
      assert.equal(await page.getByRole('region', { name: 'Published answer guidance' }).getByRole('button').count(), 0);
      assert.equal(await page.getByRole('button', { name: /Select all|Select full marks/ }).count(), 0);
      await page.getByText(/Marks are not calculated for this task/).waitFor();
      await captureScrolls(name, 'answer');
      await captureReader(page.getByRole('button', { name: 'Enlarge printed pages', exact: true }), `${name}-answer`, soap.correction.set.additionalSourceMaterials[0]);
      await captureReader(page.getByRole('button', { name: /Open MARKING SYMBOLS/i }), `${name}-rules`, soap.correction.set.additionalSourceMaterials[1]);
      await page.getByRole('button', { name: 'Shaky', exact: true }).click();
      assert.deepEqual(await page.evaluate(() => window.auditGrades), [{ cardId: id, grade: 'shaky', marksClaimed: 0, marksAvailable: 0 }]);
      results.push({ cardId: id, viewport, theme, sourceConflictDisclosed: true, noInventedScore: true, visualAcceptance: 'Requires actual screenshot inspection' });
    }
  }

  const biology = JSON.parse(await readFile('scripts/markbank/audit-20261130/biology-original-issues.json', 'utf8'));
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const item of biology.cards) {
      const name = `${item.cardId}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${item.cardId}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts.ready);
      const questionImages = item.bindingAfter.displayInline ? sourcePanels(item.bindingAfter) : 0;
      await settledSources(questionImages);
      assert.equal(await page.getByText('ORIGINAL MARKING GUIDANCE', { exact: true }).count(), 0, 'Own scheme hidden before reveal');
      const geometry = await page.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
      assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
      if (questionImages) assert.equal(await page.getByTestId('mark-bank-question-text').count(), 0, 'Complete printed ask replaces duplicate text');
      await captureScrolls(name, 'question');
      await captureReader(page.getByRole('button', { name: questionImages ? 'Enlarge printed pages' : /Read OFFICIAL QUESTION PAGE/i }), `${name}-question`, item.bindingAfter);
      if (item.cardId.startsWith('bio-2020-ol-q5-')) {
        const transcript = page.locator('.mb-printed-source-transcript');
        await transcript.locator('summary').waitFor();
        await transcript.locator('summary').click();
        const text = await transcript.locator('p').textContent();
        const own = item.cardId.at(-1);
        assert.ok(text.includes(`(${own})`), `${name}: own cell label remains in its text view`);
        assert.ok(text.includes('Root hair\nAmoeba\nCheek cell\nXylem vessel\nSperm cell\nRed blood cell\nNeuron'), `${name}: complete word-bank names remain in column order`);
        for (const other of 'abcdefg') if (other !== own) assert.ok(!text.includes(`(${other})`), `${name}: neighbour ${other} leaked into text view`);
        await captureScrolls(name, 'bounded-text');
        await transcript.locator('summary').click();
      }
      if (viewport.width === 390 && item.cardId === 'bio-2020-ol-q5-d') {
        await captureReader(page.getByRole('button', { name: 'Enlarge printed pages' }), `${name}-question`, item.bindingAfter, 200);
      }
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      const answerSources = item.correctionAfter.set.additionalSourceMaterials ?? [];
      await settledSources(questionImages + answerSources.reduce((n,source)=>n+sourcePanels(source),0));
      if (item.cardId === 'bio-2012-ol-q1') {
        const guide=page.getByRole('region',{name:'Published answer guidance'});
        assert.equal(await guide.getByRole('button').count(),0,'Alternatives are not separate claimable points');
        await guide.getByText(/surplus wrong answer cancels/).waitFor();
      } else await page.getByText(/This question cannot be scored here/).waitFor();
      if(answerSources.length) await captureReader(page.getByRole('button',{name:'Enlarge printed pages'}).last(),`${name}-answer`,answerSources[0]);
      await captureScrolls(name,'answer');
      await page.getByRole('button',{name:'Shaky',exact:true}).click();
      assert.deepEqual(await page.evaluate(()=>window.auditGrades),[{cardId:item.cardId,grade:'shaky',marksClaimed:0,marksAvailable:0}]);
      results.push({cardId:item.cardId,viewport,theme,geometry,sourceRegions:item.bindingAfter.regions,unscoredPreserved:true});
    }
    for (const theme of ['light','dark']) {
      const id='ara-2024-hl-q7-c',name=`${id}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme==='dark'?'&dark=1':''}`);
      await page.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();
      const grid=page.locator('.mb-french-rubric');
      assert.equal(await grid.locator('[aria-pressed="true"]').count(),0);
      await grid.getByLabel('No marks selected', {exact:true}).waitFor();
      assert.equal(await grid.locator('.mb-french-total').textContent(),'Your placement— / 35');
      const slider=page.getByRole('slider',{name:'Communication and Content mark'});
      assert.equal(await slider.getAttribute('aria-valuetext'),'No mark selected');
      await captureScrolls(name,'untouched');
      await page.getByRole('button',{name:'Set Communication and Content to 0 marks',exact:true}).click();
      await page.getByRole('button',{name:'Set Accuracy of Language to 0 marks',exact:true}).click();
      assert.equal(await grid.locator('[aria-pressed="true"]').count(),2);
      assert.equal(await grid.locator('.mb-french-total').textContent(),'Your placement0 / 35');
      await captureScrolls(name,'explicit-zero');
      await slider.focus();await slider.press('End');
      await page.getByRole('button',{name:'Set Knowledge and Application of Language to 6 marks',exact:true}).click();
      await page.getByRole('button',{name:'Set Accuracy of Language to 5 marks',exact:true}).click();
      await captureScrolls(name,'full-award');
      await page.getByRole('button',{name:'Got it',exact:true}).click();
      assert.deepEqual(await page.evaluate(()=>window.auditGrades),[{cardId:id,grade:'got',marksClaimed:35,marksAvailable:35}]);
      results.push({cardId:id,viewport,theme,untouchedZeroAndFullAward:true,sourceOwner:'serving review #468 at9b8f63cbc'});
      const fixture='fixture-counted-grid',fname=`${fixture}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${fixture}${theme==='dark'?'&dark=1':''}`);
      await page.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();
      await page.getByText('Not selected',{exact:true}).waitFor();
      assert.equal(await page.locator('.mb-french-rubric [aria-pressed="true"]').count(),0);
      await captureScrolls(fname,'untouched');
      await page.getByRole('button',{name:'Set Bass notes to 0 marks',exact:true}).click();
      await page.getByText('0 of 8',{exact:true}).waitFor();
      await captureScrolls(fname,'explicit-zero');
      await page.getByRole('button',{name:'One more item right',exact:true}).click();
      await page.getByText('1 of 8',{exact:true}).waitFor();
      await captureScrolls(fname,'counted');
      await page.getByRole('button',{name:'Shaky',exact:true}).click();
      assert.deepEqual(await page.evaluate(()=>window.auditGrades),[{cardId:fixture,grade:'shaky',marksClaimed:2,marksAvailable:16}]);
      results.push({fixture:true,kind:'counted-grid',viewport,theme,explicitZeroAndRate:true});
    }
  }
  for (const viewport of [{width:390,height:844},{width:1280,height:800}]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light','dark']) for (const fixture of ['fixture-numeric-parts','fixture-mixed-marks']) {
      const mixed=fixture==='fixture-mixed-marks', name=`${fixture}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${fixture}${theme==='dark'?'&dark=1':''}`);
      await page.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();
      await page.getByText(mixed?'Mark your answer.':'Choose your marks.',{exact:true}).waitFor();
      await page.getByText('8m available',{exact:true}).waitFor();
      assert.equal(await page.getByText(/Tap every point/).count(),0);
      await captureScrolls(name,'untouched');
      await page.getByRole('button',{name:'Award 0 marks for First component · Response quality',exact:true}).click();
      await page.getByText('0m of 8m',{exact:true}).waitFor();
      await captureScrolls(name,'explicit-zero');
      await page.getByRole('button',{name:mixed?'Select all — I had them all':'Select full marks',exact:true}).click();
      await page.getByText('8m of 8m',{exact:true}).waitFor();
      await captureScrolls(name,'full-award');
      await page.getByRole('button',{name:'Got it',exact:true}).click();
      assert.deepEqual(await page.evaluate(()=>window.auditGrades),[{cardId:fixture,grade:'got',marksClaimed:mixed?10:8,marksAvailable:mixed?10:8}]);
      results.push({fixture:true,kind:fixture,viewport,theme,explicitNumericCopy:true,examSourceAcceptance:false});
    }
  }
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) for (const kind of ['audio', 'video']) {
      mediaReady = false;
      const name = `fixture-media-${kind}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=fixture-media-${kind}${theme === 'dark' ? '&dark=1' : ''}`);
      await page.getByText('The required recording is unavailable.', { exact: false }).waitFor();
      await captureScrolls(name, 'unavailable');
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      await page.getByRole('button', { name: /Synthetic answer/ }).click();
      assert.equal(await page.getByRole('button', { name: 'Got it', exact: true }).count(), 0);
      assert.equal(await page.evaluate(() => window.auditGrades.length), 0);
      await captureScrolls(name, 'guidance-no-attempt');
      mediaReady = true;
      await page.getByRole('button', { name: kind === 'audio' ? 'Retry recording' : 'Retry video', exact: true }).click();
      await page.waitForFunction(k => document.querySelector(k)?.readyState >= 2, kind);
      await page.getByRole('button', { name: 'Got it', exact: true }).waitFor();
      await captureScrolls(name, 'recovered');
      await page.getByRole('button', { name: 'Got it', exact: true }).click();
      assert.deepEqual(await page.evaluate(() => window.auditGrades), [{ cardId: `fixture-media-${kind}`, grade: 'got', marksClaimed: 2, marksAvailable: 2 }]);
      results.push({ fixture: true, kind, viewport, theme, nativeMediaRecovery: true, examSourceAcceptance: false });
    }
  }
  for (const viewport of [{ width: 390, height: 844 }, { width: 1280, height: 800 }]) {
    await page.setViewportSize(viewport);
    for (const theme of ['light', 'dark']) {
      const name = `fixture-open-answers-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=fixture-open-answers${theme === 'dark' ? '&dark=1' : ''}`);
      await page.locator('.mb-paper-session').waitFor({ state: 'visible' });
      assert.equal(await page.getByText('Read the two extracts.', { exact: false }).textContent(), 'Read the two extracts.\n\nText A\n\nFirst paragraph.\n\nText B\n\nSecond paragraph.');
      await captureScrolls(name, 'question');
      await page.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
      await page.getByRole('button', { name: 'Other valid answer 1', exact: true }).click();
      await page.getByText(/You claimed 4 of 10 marks/).waitFor();
      await page.getByRole('button', { name: 'Example A', exact: true }).click();
      await page.getByText(/You claimed 7 of 10 marks/).waitFor();
      await page.getByRole('button', { name: 'Other valid answer 2', exact: true }).click();
      await page.getByText(/You claimed 10 of 10 marks/).waitFor();
      assert.equal(await page.getByRole('button', { name: 'Other valid answer 3', exact: true }).isDisabled(), true);
      await captureScrolls(name, 'mixed');
      await page.getByRole('button', { name: 'Example A', exact: true }).click();
      await page.getByRole('button', { name: 'Other valid answer 3', exact: true }).click();
      await captureScrolls(name, 'unlisted');
      await page.getByRole('button', { name: 'Got it', exact: true }).click();
      assert.deepEqual(await page.evaluate(() => window.auditGrades), [{ cardId: 'fixture-open-answers', grade: 'got', marksClaimed: 10, marksAvailable: 10 }]);
      results.push({ fixture: true, kind: 'open-answers', viewport, theme, exactBoundedAward: true, examSourceAcceptance: false });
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
