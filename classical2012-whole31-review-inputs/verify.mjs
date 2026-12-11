/* global document, window, requestAnimationFrame, process, fetch, setTimeout, URL, URLSearchParams, getComputedStyle, console */
import assert from 'node:assert/strict';
import { spawn, execFileSync } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { assertApprovedSourceReader, includesRegularWeight } from './assert-approved-source-reader.mjs';
import { inspectPaneGeometry, assertPaneGeometry } from './assert-pane-geometry.mjs';
const integration = JSON.parse(await readFile('classical2012-whole31-review-inputs/integration.json'));
const cards = JSON.parse(await readFile('classical2012-whole31-review-inputs/cards.json'));
const hash = data => createHash('sha256').update(data).digest('hex');
assert.equal(cards.length, 31);
assert.equal(new Set(cards.map(card => card.id)).size, 31);
assert.ok(cards.every(card => card.year === 2012 && ['higher', 'ordinary'].includes(card.level)));
assert.equal(hash(await readFile('classical2012-whole31-review-inputs/cards.json')), integration.cardsSha256);
const batchIndex = Number(process.env.REVIEW_BATCH);
assert.ok(Number.isInteger(batchIndex) && batchIndex >= 0 && batchIndex < integration.capturePlan.batches);
const reviewWidth = Number(process.env.REVIEW_WIDTH), reviewTheme = process.env.REVIEW_THEME;
assert.ok([390, 1280].includes(reviewWidth) && ['light', 'dark'].includes(reviewTheme));
const changedCards = integration.scaleChangedCardIds.map(id => cards.find(card => card.id === id));
assert.ok(changedCards.every(Boolean));
assert.equal(new Set(changedCards.map(card => card.id)).size, integration.scaleChangedCardIds.length);
const selectedCards = changedCards.slice(batchIndex * 4, (batchIndex + 1) * 4);
assert.equal(selectedCards.length, Math.min(4, changedCards.length - batchIndex * 4));
for (const card of selectedCards) {
  const regions = card.sourceMaterial.regions;
  assert.equal(regions.length, 2);
  assert.equal(regions[0].h.length, 3);
  assert.ok(regions[0].r[1] < regions[1].r[1], 'Original same-line fragments precede the own question');
  assert.equal(new Set(regions.map(region => region.p)).size, 1);
  assert.ok(regions.every(region => Math.abs(region.r[0] - regions[0].r[0]) < 1e-12
    && Math.abs(region.r[2] - regions[0].r[2]) < 1e-12));
  assert.ok(regions.some(region => region.h?.length));
}
const batch = { index: batchIndex, count: integration.capturePlan.batches, cardIds: selectedCards.map(card => card.id), width: reviewWidth, theme: reviewTheme, expectedCases: selectedCards.length * 2 };
execFileSync('git', ['merge-base', '--is-ancestor', integration.footerMerge, integration.main]);
execFileSync('git', ['merge-base', '--is-ancestor', integration.main, integration.canonicalHead]);
execFileSync('git', ['merge-base', '--is-ancestor', integration.canonicalHead, 'HEAD']);
// No product overlay: every tracked file other than this isolated harness is the exact canonical release.
const changed = execFileSync('git', ['diff', '--name-only', integration.canonicalHead, '--'], { encoding: 'utf8' }).trim().split('\n').filter(Boolean);
assert.ok(changed.every(file => integration.allowedHarnessPaths.includes(file)), JSON.stringify(changed));
for (const [file, expected] of Object.entries(integration.canonicalBindings)) assert.equal(hash(await readFile(file)), expected, file);
const hostedDocuments = [];
for (const item of integration.hostedDocuments) {
  const url = 'https://firebasestorage.googleapis.com/v0/b/nextstepuni-app.firebasestorage.app/o/' + encodeURIComponent(item.path) + '?alt=media';
  const response = await fetch(url);
  assert.equal(response.status, 200, item.path);
  assert.equal(Number(response.headers.get('content-length')), item.bytes, item.path);
  const data = Buffer.from(await response.arrayBuffer());
  assert.equal(data.length, item.bytes, item.path);
  assert.equal(hash(data), item.sha256, item.path);
  hostedDocuments.push({ ...item, verifiedFromPublicStorage: true });
}
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.CONDITIONAL_BROWSER_OUTPUT);
await mkdir(output, { recursive: true });
const origin = 'http://127.0.0.1:5341';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5341', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverLog = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverLog = (serverLog + data).slice(-20000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [], images = [];
let captureBytes = 0;
let page;
const capture = async name => {
  await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
  const file = `${name}.png`; await page.screenshot({ path: resolve(output, file), animations: 'disabled' });
  const bytes = await readFile(resolve(output, file));
  captureBytes += bytes.length;
  assert.ok(captureBytes <= 256 * 1024 ** 2, 'Keep each capture artifact below 256 MiB; reduce batch size if needed');
  images.push({ file, sha256: hash(bytes), bytes: bytes.length });
};
const sweep = async (frame, name) => {
  const coverage = [];
  for (const selector of ['.mb-session-workspace', '[data-testid="mark-bank-question-pane"]', '.mb-scheme-pane']) {
    const scroll = frame.locator(selector);
    if (await scroll.count() !== 1) continue;
    const dim = await scroll.evaluate(inspectPaneGeometry);
    if (dim.h <= 0) continue;
    assertPaneGeometry(dim, selector, name);
    const steps = Math.max(1, Math.ceil(dim.total / (dim.h * .8)));
    assert.ok(steps < 65, name + ': bounded card');
    const positions = [];
    for (let i = 0; i < steps; i++) {
      await scroll.evaluate((el, y) => { el.scrollTop = y; }, i * dim.h * .8);
      await frame.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
      positions.push(await scroll.evaluate(el => ({ top: el.scrollTop, total: el.scrollHeight, height: el.clientHeight })));
      const pane = selector.includes('workspace') ? 'workspace' : selector.includes('question') ? 'question' : 'answer';
      await capture(`${name}-${pane}-${i}`);
    }
    assert.ok(positions.every(pos => pos.total === dim.total), name + ': stable scroll extent');
    const last = positions.at(-1);
    assert.ok(last.top + last.height >= last.total - 1, name + ': complete vertical coverage');
    coverage.push({ selector, dimensions: dim, positions });
    await scroll.evaluate(el => { el.scrollTop = 0; });
  }
  return coverage;
};
const readSource = async (frame, card, material, name) => {
  const trigger = material.displayInline ? frame.getByRole('button', { name: 'Enlarge printed pages', exact: true }) : frame.getByRole('button', { name: new RegExp(`^(?:Read|Open) ${material.label}`) });
  await trigger.click();
  const dialog = frame.locator('.mb-source-reader-dialog'); await dialog.waitFor();
  await assertApprovedSourceReader(frame, name);
  for (let i = 0; i < material.pages.length; i++) {
    if (i) await dialog.getByRole('button', { name: 'Next source page', exact: true }).click();
    const slide = dialog.getByRole('region', { name: `Source page ${i + 1} of ${material.pages.length}`, exact: true });
    await frame.waitForFunction(({ index, count }) => {
      const track = document.querySelector('.mb-source-reader-track');
      const active = document.querySelector('.mb-source-reader-dots');
      return track && Math.abs(track.scrollLeft - index * track.clientWidth) <= 1
        && active?.getAttribute('aria-label') === `Page ${index + 1} of ${count}`;
    }, { index: i, count: material.pages.length });
    const expectedCanvases = material.regions?.length && !Array.isArray(material.regions[0])
      ? material.regions.filter(region => region.p === material.pages[i]).length : 1;
    const waitForRenderedPage = async () => {
      await slide.locator('canvas').first().waitFor({ state: 'visible' });
      await frame.waitForFunction(({ index, count }) => {
        const canvases = [...document.querySelectorAll('.mb-source-reader-slide')[index].querySelectorAll('canvas')];
        return canvases.length === count && canvases.every(canvas => {
          if (canvas.width < 2 || canvas.height < 2) return false;
          const bytes = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
          let ink = false, paper = false;
          for (let at = 0; at < bytes.length; at += 100) {
            if (bytes[at + 3] < 200) continue;
            if (bytes[at] < 180) ink = true;
            if (bytes[at] > 230) paper = true;
            if (ink && paper) return true;
          }
          return false;
        });
      }, { index: i, count: expectedCanvases });
    };
    const inspectPage = async (zoomLabel) => {
      await waitForRenderedPage();
      if (material.label === 'PRINTED QUESTION') {
        const sizes = await slide.locator('canvas').evaluateAll(nodes => nodes.map(node => ({
          pixels: node.width, css: node.getBoundingClientRect().width,
        })));
        assert.equal(sizes.length, material.regions.length);
        assert.ok(sizes.every(size => Math.abs(size.pixels - sizes[0].pixels) <= 1
          && Math.abs(size.css - sizes[0].css) <= 1), `Preserve original relative print scale: ${JSON.stringify(sizes)}`);
      }
      const pan = slide.locator('.mb-source-reader-page-pan');
      const geometry = await pan.evaluate(el => ({ h: el.clientHeight, sh: el.scrollHeight, w: el.clientWidth, sw: el.scrollWidth }));
      assert.ok(geometry.h > 100 && geometry.w > 100);
      for (let step = 0; step < Math.max(1, Math.ceil(geometry.sh / (geometry.h * .8))); step++) {
        for (const edge of geometry.sw > geometry.w + 2 ? ['left', 'right'] : ['left']) {
          await pan.evaluate((el, { y, edge }) => { el.scrollTop = y; el.scrollLeft = edge === 'left' ? 0 : el.scrollWidth; }, { y: step * geometry.h * .8, edge });
          const position = await pan.evaluate(el => ({ x: el.scrollLeft, y: el.scrollTop, maxX: el.scrollWidth - el.clientWidth }));
          assert.ok(Math.abs(position.x - (edge === 'left' ? 0 : position.maxX)) <= 1, JSON.stringify(position));
          await capture(`${name}-settled-source-${i}-${zoomLabel}-${step}-${edge}`);
        }
      }
      const bottom = await pan.evaluate(el => ({ y: el.scrollTop, maxY: el.scrollHeight - el.clientHeight }));
      assert.ok(Math.abs(bottom.y - bottom.maxY) <= 1, `Source sweep must reach bottom: ${JSON.stringify(bottom)}`);
    };
    await inspectPage('fit');
    if (page.viewportSize().width === 390) {
      // This reader keys CropView by zoom: each click replaces the crop nodes.
      // Wait for that replacement and every own region to render before measuring.
      // CSS borders and native-scale caps mean pixel dimensions need not double exactly.
      const zoomStep = async direction => {
        const previous = await slide.locator('canvas').first().elementHandle();
        await dialog.getByRole('button', { name: `Zoom ${direction}`, exact: true }).click();
        await frame.waitForFunction(canvas => !canvas.isConnected, previous);
        await previous.dispose();
        await waitForRenderedPage();
      };
      for (let click = 0; click < 4; click++) await zoomStep('in');
      assert.equal(await dialog.locator('.mb-source-reader-tools > span').innerText(), '200%');
      await inspectPage('200');
      for (let click = 0; click < 4; click++) await zoomStep('out');
      assert.equal(await dialog.locator('.mb-source-reader-tools > span').innerText(), '100%');
    }
  }
  assert.equal(await dialog.locator('.mb-source-reader-failed').count(), 0);
  await dialog.getByRole('button', { name: /^Close / }).click();
  assert.equal(await frame.evaluate(() => window.__conditionalReview.grades.length), 0);
};
try {
  let ready = false;
  for (let n = 0; n < 100; n++) { try { ready = (await fetch(origin + '/classical2012-whole31-review.html')).ok; } catch {} if (ready) break; await new Promise(done => setTimeout(done, 500)); }
  assert.ok(ready, serverLog);
  page = await browser.newPage({ reducedMotion: 'reduce' }); page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => { if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url()); });
  await page.route(`${origin}/__conditional-frame?*`, route => {
    const q = new URL(route.request().url()).searchParams;
    const href = '/classical2012-whole31-review.html?' + new URLSearchParams({ theme: q.get('theme'), flow: q.get('flow'), card: q.get('card') });
    return route.fulfill({ contentType: 'text/html', body: `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe title="Isolated approved published allocation review" data-app-preview="${q.get('device')}" src="${href}"></iframe></body></html>` });
  });
  for (const width of [reviewWidth]) for (const theme of [reviewTheme]) for (const card of selectedCards) for (const flow of ['normal', 'study']) {
    const name = `${card.id}-${width}-${theme}-${flow}`;
    await page.setViewportSize({ width, height: width === 390 ? 844 : 900 });
    await page.goto(`${origin}/__conditional-frame?${new URLSearchParams({ theme, flow, card: card.id, device: width === 390 ? 'mobile' : 'desktop' })}`, { timeout: results.length === 0 ? 120000 : 45000 });
    const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    await frame.getByTestId('mark-bank-question-pane').waitFor();
    await frame.evaluate(() => document.fonts.ready);
    const loadedFonts = await frame.evaluate(() => [...document.fonts]
      .filter(face => face.status === 'loaded')
      .map(face => ({ family: face.family.replace(/["']/g, ''), weight: face.weight, style: face.style })));
    await writeFile(resolve(output, 'font-check.json'), JSON.stringify({ name, loadedFonts }, null, 2));
    assert.ok(loadedFonts.some(face => face.family === 'ABC Diatype' && face.style === 'normal' && includesRegularWeight(face.weight)), `${name}: approved Regular font actually loaded: ${JSON.stringify(loadedFonts)}`);
    assert.deepEqual(await frame.evaluate(() => JSON.parse(JSON.stringify(window.__conditionalReview.card))), card);
    assert.equal(await frame.evaluate(() => document.documentElement.classList.contains('dark')), theme === 'dark');
    const text = await frame.getByTestId('mark-bank-question-text').innerText();
    assert.equal(text.replace(/\s+/g, ' ').trim(), card.questionText.replace(/\s+/g, ' ').trim());
    if (card.stem) assert.ok((await frame.getByTestId('mark-bank-question-pane').innerText()).replace(/\s+/g, ' ').includes(card.stem.replace(/\s+/g, ' ')));
    const inlineSources = card.additionalSourceMaterials.filter(source => source.displayInline);
    if (inlineSources.length) {
      const expected = inlineSources.reduce((sum, source) => sum + (source.regions?.length || source.pages.length), 0);
      await frame.waitForFunction(count => {
        const canvases = [...document.querySelectorAll('.mb-printed-source canvas')];
        return canvases.length === count && canvases.every(canvas => {
          if (canvas.width < 2 || canvas.height < 2) return false;
          const bytes = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
          let ink = false, paper = false;
          for (let at = 0; at < bytes.length; at += 100) {
            if (bytes[at + 3] < 200) continue;
            if (bytes[at] < 180) ink = true;
            if (bytes[at] > 230) paper = true;
          }
          return ink && paper;
        });
      }, expected);
      assert.equal(await frame.locator('.mb-printed-source').count(), inlineSources.length);
    }
    const hidden = await sweep(frame, `${name}-question`);
    if (flow === 'normal') await readSource(frame, card, card.sourceMaterial, `${name}-paper`);
    assert.equal(await frame.getByRole('group', { name: /^Marks for .* published allocation ·/ }).count(), 0);
    await frame.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
    const row = card.rows[0], reference = card.answerPresentation === 'reference';
    const numeric = !reference && Boolean(row.permittedMarks);
    const maxima = !numeric ? [] : row.parts ? row.parts.map(part => part.marks) : [card.totalMarks];
    const groups = frame.getByRole('group', { name: /^Marks for / });
    assert.equal(await groups.count(), maxima.length);
    if (reference) {
      const paragraphs = frame.getByLabel('Published answer guidance').locator(':scope > p');
      assert.equal(await paragraphs.count(), card.rows.length);
      const normalized = value => value.replace(/\s+/g, ' ').trim();
      for (const [index, item] of card.rows.entries()) {
        const expected = [item.contextNote || '', item.verbatim + (item.accepts?.length ? ` or ${item.accepts.join(' or ')}` : '')].join(' ');
        assert.equal(normalized(await paragraphs.nth(index).innerText()), normalized(expected), `Complete guidance row ${item.id}`);
      }
    } else {
      assert.equal(await frame.getByText(row.verbatim, { exact: true }).count(), 1);
    }
    if (row.publishedAllocations) {
    const instruction = frame.getByText(card.year === 2010 ? /^Assess the complete account against/ : /^Assess your complete response against/);
    assert.equal(await instruction.count(), 1);
    assert.ok((await instruction.innerText()).includes(maxima.join(' + ')));
    if (card.year === 2011) assert.equal(await frame.getByText(/Cover all required events/).count(), 0);
    }
    for (let i = 0; i < maxima.length; i++) {
      assert.equal(await groups.nth(i).locator('button[aria-pressed="true"]').count(), 0);
      assert.equal(await groups.nth(i).getByRole('button').count(), maxima[i] + 1);
    }
    const guidance = flow === 'normal' ? frame.locator('#mark-bank-grade-guidance') : frame.locator('.sq-question-actions > span');
    const award = async (index, mark) => groups.nth(index).getByRole('button', { name: new RegExp(`^Award ${mark} marks for `) }).click();
    const footerStates = [];
    const assertFooter = async (state, claimed) => {
      if (flow !== 'normal' || !row.publishedAllocations) return;
      const remaining = card.totalMarks - claimed;
      const expected = remaining === 0
        ? `All ${card.totalMarks} marks. Nothing left behind.`
        : `Not claimed yet · ${remaining} ${remaining === 1 ? 'mark' : 'marks'}`;
      const footer = frame.getByTestId('mark-bank-unclaimed-summary');
      await frame.waitForFunction(expected => {
        const el = document.querySelector('[data-testid="mark-bank-unclaimed-summary"]');
        return el?.textContent?.replace(/\s+/g, ' ').trim() === expected;
      }, expected);
      assert.equal((await footer.innerText()).replace(/\s+/g, ' ').trim(), expected, `${name}: ${state} neutral footer`);
      footerStates.push({ state, claimed, remaining, text: expected });
    };
    const captureControls = async state => {
      for (let i = 0; i < maxima.length; i++) { await groups.nth(i).scrollIntoViewIfNeeded(); await capture(`${name}-${state}-control-${i}`); }
      await guidance.scrollIntoViewIfNeeded(); await capture(`${name}-${state}-guidance`);
    };
    const shown = (await frame.locator('body').innerText()).replace(/\s+/g,' ');
    for(const row of card.rows) for(const text of [row.verbatim,row.contextNote].filter(Boolean)) assert.ok(shown.includes(text.replace(/\s+/g,' ')), card.id+': full guidance');
    await assertFooter('untouched', 0);
    const untouched = await sweep(frame, `${name}-scheme-untouched`);
    if (flow === 'normal') for (const [index, material] of card.additionalSourceMaterials.entries()) await readSource(frame, card, material, `${name}-reader-${index}`);
    if (numeric) {
    // One unplaced allocation keeps the whole response unassessed.
    for (let i = 0; i < maxima.length - 1; i++) await award(i, maxima[i]);
    // With one untouched criterion there has been no scheme interaction yet.
    // The existing normal-flow copy reports that explicitly; it still saves0/0.
    assert.match(await guidance.innerText(), maxima.length === 1 && flow === 'normal'
      ? /^No marks selected yet\./ : /assessment is not finished|Assessment not finished/);
    await assertFooter('last-allocation-pending', maxima.slice(0, -1).reduce((sum, mark) => sum + mark, 0));
    await captureControls('last-allocation-pending');
    // Deliberate zeros differ from untouched controls.
    for (let i = 0; i < maxima.length; i++) await award(i, 0);
    assert.match(await guidance.innerText(), new RegExp(flow === 'normal' ? `You claimed 0 of ${card.totalMarks} marks` : `0 / ${card.totalMarks} self-assessed marks`));
    await assertFooter('explicit-zero', 0);
    await captureControls('explicit-zero');
    const partialMarks = maxima.map(mark => Math.floor(mark / 2));
    for (let i = 0; i < maxima.length; i++) await award(i, partialMarks[i]);
    const partial = partialMarks.reduce((sum, mark) => sum + mark, 0);
    assert.match(await guidance.innerText(), new RegExp(flow === 'normal' ? `You claimed ${partial} of ${card.totalMarks} marks` : `${partial} / ${card.totalMarks} self-assessed marks`));
    await assertFooter('partial', partial);
    await captureControls('partial');
    for (let i = 0; i < maxima.length; i++) await award(i, maxima[i]);
    assert.match(await guidance.innerText(), new RegExp(flow === 'normal' ? `You claimed ${card.totalMarks} of ${card.totalMarks} marks` : `${card.totalMarks} / ${card.totalMarks} self-assessed marks`));
    await assertFooter('full', card.totalMarks);
    await captureControls('full');
    } else if (!reference) {
      const claim = frame.locator('.mb-claim-row');
      assert.equal(await claim.count(), 1);
      assert.equal(await claim.getAttribute('aria-pressed'), 'false');
      await claim.scrollIntoViewIfNeeded(); await capture(`${name}-fixed-untouched`);
      await claim.click(); assert.equal(await claim.getAttribute('aria-pressed'), 'true');
      await capture(`${name}-fixed-claimed`);
      await claim.click(); assert.equal(await claim.getAttribute('aria-pressed'), 'false');
      await capture(`${name}-fixed-toggled-off`);
      await claim.click(); assert.equal(await claim.getAttribute('aria-pressed'), 'true');
      await captureControls('fixed-full');
    } else {
      const answer = frame.getByLabel('Published answer guidance');
      assert.equal(await answer.locator('button,input').count(), 0);
      assert.equal(await frame.getByRole('button', {name:'Select full marks',exact:true}).count(), 0);
      assert.ok(!(await frame.locator('body').innerText()).match(/unscored/i));
      await captureControls('reference-guidance');
    }
    const geometry = await guidance.evaluate(el => { const r = el.getBoundingClientRect(); const hit = document.elementFromPoint(r.left + Math.min(r.width / 2, 70), r.top + r.height / 2); return { top: r.top, bottom: r.bottom, viewport: window.innerHeight, unobscured: Boolean(hit && el.contains(hit)), overflow: document.documentElement.scrollWidth > window.innerWidth + 1, font: getComputedStyle(el).fontFamily }; });
    assert.ok(geometry.top >= 0 && geometry.bottom <= geometry.viewport && geometry.unobscured && !geometry.overflow, JSON.stringify(geometry)); assert.match(geometry.font, /Diatype/);
    assert.equal(await frame.evaluate(() => window.__conditionalReview.grades.length), 0);
    await frame.getByRole('button', { name: flow === 'normal' ? 'Got it' : 'See review summary', exact: true }).click();
    const expected = { cardId: card.id, grade: reference && flow === 'study' ? 'shaky' : 'got', marksClaimed: reference ? 0 : card.totalMarks, marksAvailable: reference ? 0 : card.totalMarks };
    const observed = await frame.evaluate(() => ({ grades: window.__conditionalReview.grades, finishes: window.__conditionalReview.finishes }));
    assert.deepEqual(observed, { grades: [expected], finishes: [[expected]] });
    results.push({ name, card: card.id, width, theme, flow, reference, numeric, maxima, hidden, untouched, geometry, loadedFonts, footerStates, expected });
    await writeFile(resolve(output, 'progress.json'), JSON.stringify({ integration, hostedDocuments, batch, results, errors, writes, images, captureBytes }, null, 2));
  }
  assert.equal(results.length, batch.expectedCases); assert.deepEqual(errors, []); assert.deepEqual(writes, []);
} catch (error) { errors.push(error.stack || String(error)); if (page) await page.screenshot({ path: resolve(output, 'failure.png') }).catch(() => {}); throw error;
} finally { await writeFile(resolve(output, 'results.json'), JSON.stringify({ integration, hostedDocuments, batch, results, errors, writes, images, captureBytes, serverLog }, null, 2)); await browser.close(); server.kill('SIGTERM'); }
console.log(JSON.stringify({ batch, cases: results.length, images: images.length, captureBytes, errors, writes }));
