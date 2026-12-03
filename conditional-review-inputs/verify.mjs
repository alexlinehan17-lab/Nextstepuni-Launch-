/* global document, window, requestAnimationFrame */
import assert from 'node:assert/strict';
import { spawn, execFileSync } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const integration = JSON.parse(await readFile('conditional-review-inputs/integration.json'));
const replay = JSON.parse(await readFile('conditional-review-inputs/replay.json'));
const cards = JSON.parse(await readFile('conditional-review-inputs/cards.json'));
assert.deepEqual(cards.map(card => card.id), ['clas-2024-hl-q14', 'clas-2024-hl-q16', 'clas-2025-hl-q12', 'clas-2026-hl-q15']);
const ownQualityLimit = card => card.year === 2025 ? 12 : 10;
for (const card of cards.filter(card => card.conditionalMarks)) {
  assert.deepEqual(card.conditionalMarks.rows.map(row => row.maximumWithoutAll), [ownQualityLimit(card)]);
  assert.deepEqual(card.conditionalMarks.unitGroups[0].rowIds, ['p1', 'p2', 'p3', 'p4']);
  assert.equal(card.conditionalMarks.unitGroups[0].maximumPositiveWithoutAll, 3);
}
const hash = data => createHash('sha256').update(data).digest('hex');
for (const [file, expected] of Object.entries({ ...integration.frame, ...integration.application })) assert.equal(hash(await readFile(file)), expected, file);
assert.equal(hash(await readFile('conditional-review-inputs/cards.json')), integration.cardsSha256);
for (const file of new Set(replay.hunks.map(hunk => hunk.file))) {
  let original = execFileSync('git', ['show', `${integration.qaBaseline}:${file}`], { encoding: 'utf8' });
  for (const hunk of replay.hunks.filter(hunk => hunk.file === file)) {
    assert.equal(original.split(hunk.old).length, 2, file); original = original.replace(hunk.old, hunk.new);
  }
  assert.equal(await readFile(file, 'utf8'), original, file);
}
const changed = execFileSync('git', ['diff', '--name-only', integration.qaBaseline, '--', 'components', 'types', 'design', 'index.css'], { encoding: 'utf8' }).trim().split('\n').filter(Boolean);
assert.ok(changed.every(file => integration.application[file]), JSON.stringify(changed));
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.CONDITIONAL_BROWSER_OUTPUT);
await mkdir(output, { recursive: true });
const origin = 'http://127.0.0.1:5341';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5341', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverLog = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverLog = (serverLog + data).slice(-20000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [], images = [];
let page;
const capture = async name => {
  await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
  const file = `${name}.png`; await page.screenshot({ path: resolve(output, file), animations: 'disabled' });
  images.push({ file, sha256: hash(await readFile(resolve(output, file))) });
};
const sweep = async (frame, name) => {
  const pane = frame.locator('.mb-session-workspace');
  const bounds = await pane.evaluate(el => ({ height: el.clientHeight, total: el.scrollHeight, width: el.clientWidth, scrollWidth: el.scrollWidth }));
  assert.ok(bounds.height > 100 && bounds.scrollWidth <= bounds.width + 2, JSON.stringify(bounds));
  const steps = Math.max(1, Math.ceil(bounds.total / (bounds.height * .8)));
  assert.ok(steps < 65, JSON.stringify(bounds));
  for (let i = 0; i < steps; i++) { await pane.evaluate((el, y) => { el.scrollTop = y; }, i * bounds.height * .8); await capture(`${name}-${i}`); }
  return bounds;
};
const readSource = async (frame, card, material, name) => {
  const trigger = frame.getByRole('button', { name: new RegExp(`^Read ${material.label}`) });
  await trigger.click();
  const dialog = frame.locator('.mb-source-reader-dialog'); await dialog.waitFor();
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
  for (let n = 0; n < 100; n++) { try { ready = (await fetch(origin + '/conditional-assessment-review.html')).ok; } catch {} if (ready) break; await new Promise(done => setTimeout(done, 500)); }
  assert.ok(ready, serverLog);
  page = await browser.newPage({ reducedMotion: 'reduce' }); page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => { if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url()); });
  await page.route(`${origin}/__conditional-frame?*`, route => {
    const q = new URL(route.request().url()).searchParams;
    const href = '/conditional-assessment-review.html?' + new URLSearchParams({ theme: q.get('theme'), flow: q.get('flow'), card: q.get('card') });
    return route.fulfill({ contentType: 'text/html', body: `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe title="Isolated approved conditional assessment review" data-app-preview="${q.get('device')}" src="${href}"></iframe></body></html>` });
  });
  for (const width of [390, 1280]) for (const theme of ['light', 'dark']) for (const card of cards) for (const flow of ['normal', 'study']) {
    const name = `${card.id}-${width}-${theme}-${flow}`;
    await page.setViewportSize({ width, height: width === 390 ? 844 : 900 });
    await page.goto(`${origin}/__conditional-frame?${new URLSearchParams({ theme, flow, card: card.id, device: width === 390 ? 'mobile' : 'desktop' })}`);
    const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    await frame.getByTestId('mark-bank-question-pane').waitFor();
    assert.equal(await frame.evaluate(() => document.documentElement.classList.contains('dark')), theme === 'dark');
    const text = await frame.getByTestId('mark-bank-question-text').innerText();
    assert.equal(text.replace(/\s+/g, ' ').trim(), card.questionText.replace(/\s+/g, ' ').trim());
    if (flow === 'normal') { await sweep(frame, `${name}-question`); await readSource(frame, card, card.sourceMaterial, `${name}-paper`); }
    await frame.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
    const groups = frame.getByRole('group', { name: /^Marks for / }); assert.equal(await groups.count(), 5);
    const full = frame.getByRole('button', { name: 'Select full marks', exact: true });
    const guidance = flow === 'normal' ? frame.locator('#mark-bank-grade-guidance') : frame.locator('.sq-question-actions > span');
    const award = async (index, mark) => groups.nth(index).getByRole('button', { name: new RegExp(`^Award ${mark} marks for `) }).click();
    const captureControls = async state => { for (let i = 0; i < 5; i++) { await groups.nth(i).scrollIntoViewIfNeeded(); await capture(`${name}-${state}-control-${i}`); } };
    if (flow === 'normal') { await sweep(frame, `${name}-scheme-untouched`); for (const material of card.additionalSourceMaterials) await readSource(frame, card, material, `${name}-scheme-reader`); }
    if (card.conditionalMarks) {
      const qualityLimit = ownQualityLimit(card);
      const conditions = frame.getByRole('region', { name: 'Conditions for the published marks' });
      const checks = conditions.getByRole('checkbox'); assert.equal(await checks.count(), 2);
      for (let i = 0; i < 2; i++) assert.equal(await checks.nth(i).getAttribute('aria-label'), card.conditionalMarks.requirements[i].label);
      assert.equal(await full.isDisabled(), true);
      assert.equal(await groups.nth(4).getByRole('button', { name: new RegExp(`^Award ${qualityLimit} marks`) }).count(), 1);
      assert.equal(await groups.nth(4).getByRole('button', { name: new RegExp(`^Award ${qualityLimit + 1} marks`) }).count(), 0);
      // Three positive units exhaust the published count even at only 9 marks.
      await award(0, 3); await award(1, 3); await award(2, 3);
      assert.equal(await groups.nth(3).getByRole('button').count(), 1);
      const blocked = frame.getByText('Only 3 units may receive marks until all question requirements are addressed. Set another credited unit to 0 before awarding marks here.', { exact: true });
      await blocked.scrollIntoViewIfNeeded(); await capture(`${name}-three-low-units-block-fourth`);
      await award(3, 0); await award(4, qualityLimit);
      assert.match(await guidance.innerText(), new RegExp(flow === 'normal' ? `You claimed ${9 + qualityLimit} of 80 marks` : `${9 + qualityLimit} / 80 self-assessed marks`));
      // Credit a different unit explicitly; neither a fourth low award nor a silent best-three choice.
      await award(0, 0); await award(3, 15); await award(1, 15); await award(2, 15);
      assert.equal(await groups.nth(0).getByRole('button').count(), 1);
      await captureControls(`reassigned-three-units-${45 + qualityLimit}`);
      assert.match(await guidance.innerText(), new RegExp(flow === 'normal' ? `You claimed ${45 + qualityLimit} of 80 marks` : `${45 + qualityLimit} / 80 self-assessed marks`));
      await checks.nth(0).click(); assert.equal(await full.isDisabled(), true);
      for (let i = 0; i < 5; i++) assert.equal(await groups.nth(i).locator('button[aria-pressed="true"]').count(), 0);
      await conditions.scrollIntoViewIfNeeded(); await capture(`${name}-one-confirmation`);
      await checks.nth(1).click(); assert.equal(await full.isDisabled(), false);
      await full.click(); await captureControls('both-full-80');
      assert.match(await guidance.innerText(), flow === 'normal' ? /You claimed 80 of 80 marks/ : /80 \/ 80 self-assessed marks/);
      await checks.nth(0).click();
      for (let i = 0; i < 5; i++) assert.equal(await groups.nth(i).locator('button[aria-pressed="true"]').count(), 0);
      assert.match(await guidance.innerText(), /assessment is not finished|Assessment not finished/);
      await guidance.scrollIntoViewIfNeeded(); await capture(`${name}-changed-pending`);
      for (let i = 0; i < 5; i++) await award(i, 0);
      await captureControls('explicit-zero');
    } else {
      assert.equal(await frame.getByRole('region', { name: 'Conditions for the published marks' }).count(), 0); assert.equal(await full.isDisabled(), false);
      await full.click(); await captureControls('unconditional-full-80');
      assert.match(await guidance.innerText(), flow === 'normal' ? /You claimed 80 of 80 marks/ : /80 \/ 80 self-assessed marks/);
    }
    await guidance.scrollIntoViewIfNeeded();
    const geometry = await guidance.evaluate(el => { const r = el.getBoundingClientRect(); const hit = document.elementFromPoint(r.left + Math.min(r.width / 2, 70), r.top + r.height / 2); return { top: r.top, bottom: r.bottom, viewport: window.innerHeight, unobscured: Boolean(hit && el.contains(hit)), overflow: document.documentElement.scrollWidth > window.innerWidth + 1, font: getComputedStyle(el).fontFamily }; });
    assert.ok(geometry.top >= 0 && geometry.bottom <= geometry.viewport && geometry.unobscured && !geometry.overflow, JSON.stringify(geometry)); assert.match(geometry.font, /Diatype/);
    await capture(`${name}-final-guidance`);
    await frame.getByRole('button', { name: flow === 'normal' ? 'Got it' : 'See review summary', exact: true }).click();
    const expected = { cardId: card.id, grade: flow === 'normal' || !card.conditionalMarks ? 'got' : 'missed', marksClaimed: card.conditionalMarks ? 0 : 80, marksAvailable: card.totalMarks };
    const observed = await frame.evaluate(() => ({ grades: window.__conditionalReview.grades, finishes: window.__conditionalReview.finishes }));
    assert.deepEqual(observed, { grades: [expected], finishes: [[expected]] });
    results.push({ name, card: card.id, width, theme, flow, ownQualityLimit: ownQualityLimit(card), geometry, expected });
    await writeFile(resolve(output, 'progress.json'), JSON.stringify({ integration, results, errors, writes, images }, null, 2));
  }
  assert.equal(results.length, 32); assert.deepEqual(errors, []); assert.deepEqual(writes, []);
} catch (error) { errors.push(error.stack || String(error)); if (page) await page.screenshot({ path: resolve(output, 'failure.png') }).catch(() => {}); throw error;
} finally { await writeFile(resolve(output, 'results.json'), JSON.stringify({ integration, results, errors, writes, images, serverLog }, null, 2)); await browser.close(); server.kill('SIGTERM'); }
console.log(JSON.stringify({ cases: results.length, images: images.length, errors, writes }));
