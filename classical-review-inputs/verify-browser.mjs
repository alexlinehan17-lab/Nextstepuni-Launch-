/* global document, window, location, localStorage */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

// Review-only branch containing the approved design. Never merge this branch.
// Use the app's existing local demo account and exact Topic Atlas entry route.
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const batch = process.env.CLASSICAL_BATCH;
const cases = JSON.parse(await readFile('classical-review-inputs/cases.json', 'utf8'))[batch];
assert.ok(cases?.length);
const output = resolve(process.env.CLASSICAL_BROWSER_OUTPUT, batch);
await mkdir(output, { recursive: true });
const origin = 'http://127.0.0.1:5273';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5273', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverLog = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverLog = (serverLog + data).slice(-20000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [];
let page;
const normal = text => text.replace(/\s+/g, ' ').trim();
try {
  let ready = false;
  for (let n = 0; n < 100; n++) {
    try { ready = (await fetch(origin)).ok; } catch { /* Server startup. */ }
    if (ready) break;
    await new Promise(done => setTimeout(done, 500));
  }
  assert.ok(ready, serverLog);
  page = await browser.newPage({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce' });
  page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => {
    if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url());
  });
  await page.route(`${origin}/__classical-review?*`, route => {
    const q = new URL(route.request().url()).searchParams;
    const params = new URLSearchParams({ view: 'innovation-zone', tool: 'mark-bank', mbsubject: 'classical-studies', mblevel: q.get('level'), cards: q.get('card') });
    return route.fulfill({ contentType: 'text/html', body: `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe src="/?${params.toString().replaceAll('&', '&amp;')}" title="Classical source card review" data-demo-account="true" data-app-preview="${q.get('device')}"></iframe></body></html>` });
  });
  await page.addInitScript(() => {
    if (!/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) return;
    localStorage.setItem('nextstepuni:demo-progress:v1', JSON.stringify({ subjectProfile: {
      yearGroup: '6th', curriculumLevel: 'senior', examStartDate: '2027-06-09', restDays: ['Sunday'], defaultBlockDuration: 45,
      createdAt: '2026-01-01T00:00:00Z', updatedAt: '2026-12-01T00:00:00Z',
      subjects: [{ subjectName: 'Classical Studies', level: 'higher', currentGrade: 'H3', targetGrade: 'H1' }],
    } }));
  });
  for (const width of [1280, 390]) for (const theme of ['light', 'dark']) for (const card of cases) {
    const name = `${card.id}-${width}-${theme}`;
    await page.setViewportSize({ width, height: width === 390 ? 844 : 900 });
    const params = new URLSearchParams({ card: card.id, level: card.level, device: width === 390 ? 'mobile' : 'desktop' });
    await page.goto(`${origin}/__classical-review?${params}`);
    const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    const pane = frame.getByTestId('mark-bank-question-pane');
    await pane.waitFor();
    await frame.evaluate(({ dark, phone }) => {
      document.documentElement.classList.toggle('dark', dark);
      if (phone) {
        document.documentElement.style.setProperty('--safe-top', '59px');
        document.documentElement.style.setProperty('--safe-bottom', '34px');
      }
    }, { dark: theme === 'dark', phone: width === 390 });
    const tour = frame.getByRole('dialog', { name: 'Quick tour', exact: true });
    if (await tour.isVisible()) await tour.getByRole('button', { name: 'Skip', exact: true }).click();
    assert.ok(normal(await pane.innerText()).includes(normal(card.questionText)), `${name}: exact question present`);
    const geometry = await frame.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
    assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
    await page.screenshot({ path: resolve(output, `${name}-question.png`), animations: 'disabled' });
    await pane.screenshot({ path: resolve(output, `${name}-full-question.png`), animations: 'disabled' });

    let figureEnlarged = 0;
    const figureCount = Number(Boolean(card.questionFigureKey)) + Number(Boolean(card.figureKey));
    if (card.id === 'clas-2026-hl-q3b') {
      const prompt = await pane.getByTestId('mark-bank-question-text').boundingBox();
      const table = await pane.locator('img[src*="matching-table"]').boundingBox();
      assert.ok(prompt && table && table.y >= prompt.y + prompt.height, 'Table is below its complete instruction');
      assert.equal(await pane.locator('img[src*="image-c"]').count(), 1, 'Required Image C is inline');
    }
    for (let figureIndex = 0; figureIndex < figureCount; figureIndex++) {
      await pane.getByRole('button', { name: 'Enlarge: Figure', exact: true }).nth(figureIndex).click();
      const enlarged = frame.locator('.mb-figzoom-dialog');
      await enlarged.waitFor();
      await page.screenshot({ path: resolve(output, `${name}-figure-${figureIndex + 1}-enlarged.png`), animations: 'disabled' });
      const zoom = enlarged.getByRole('button', { name: 'Zoom in', exact: true });
      for (let n = 0; n < 2; n++) if (await zoom.isEnabled()) await zoom.click();
      await page.screenshot({ path: resolve(output, `${name}-figure-${figureIndex + 1}-zoomed.png`), animations: 'disabled' });
      await enlarged.getByRole('button', { name: 'Close enlarged figure', exact: true }).click();
      figureEnlarged++;
    }

    const trigger = frame.locator('.mb-source-material-trigger').first();
    await trigger.click();
    const dialog = frame.locator('[role="dialog"][aria-labelledby="mb-source-reader-title"]');
    await dialog.locator('canvas[role="img"], .mb-source-reader-paper img').first().waitFor({ timeout: 90000 });
    assert.equal(await dialog.locator('.mb-source-reader-failed').count(), 0, `${name}: source rendered`);
    const renderedPages = await dialog.locator('canvas[role="img"], .mb-source-reader-paper img').evaluateAll(elements => elements.map(element => ({
      label: element.getAttribute('aria-label') || element.getAttribute('alt'),
      width: element.width, height: element.height,
    })));
    assert.ok(renderedPages.every(item => item.width > 0 && item.height > 0), `${name}: non-empty source`);
    await page.screenshot({ path: resolve(output, `${name}-reader.png`), animations: 'disabled' });
    await dialog.locator('.mb-source-reader-close').click();

    await frame.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
    const scheme = frame.locator('.mb-scheme-reveal');
    await scheme.waitFor();
    await scheme.scrollIntoViewIfNeeded();
    await page.screenshot({ path: resolve(output, `${name}-answer.png`), animations: 'disabled' });
    await scheme.screenshot({ path: resolve(output, `${name}-full-answer.png`), animations: 'disabled' });
    const claims = [];
    if (batch === 'higher') {
      let total = 0;
      for (const row of card.rows) {
        const escaped = row.verbatim.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        const button = scheme.getByRole('button', { name: new RegExp(`^${escaped}(?:\\s|$)`) });
        assert.equal(await button.getAttribute('aria-pressed'), 'false');
        await button.click();
        total += row.marks;
        assert.equal(await button.getAttribute('aria-pressed'), 'true');
        const guidance = await frame.locator('#mark-bank-grade-guidance').innerText();
        assert.ok(guidance.includes(`You claimed ${total} of ${card.totalMarks} marks`), guidance);
        claims.push(total);
      }
      await scheme.screenshot({ path: resolve(output, `${name}-selected-answer.png`), animations: 'disabled' });
      for (const row of card.rows) {
        const escaped = row.verbatim.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        await scheme.getByRole('button', { name: new RegExp(`^${escaped}(?:\\s|$)`) }).click();
      }
      assert.equal(await scheme.locator('button[aria-pressed="true"]').count(), 0);
    }
    results.push({ id: card.id, width, theme, exactQuestion: true, geometry, renderedPages, source: card.sourceMaterial, figureEnlarged, revealed: true, claims });
    console.log(`CLASSICAL ${name}: exact question, real source reader and marking scheme opened`);
  }
  assert.equal(results.length, cases.length * 4);
  assert.deepEqual(writes, [], 'No production student writes');
  assert.deepEqual(errors, [], 'No uncaught browser errors');
} catch (error) {
  errors.push(error.stack);
  if (page) await page.screenshot({ path: resolve(output, 'failure.png'), animations: 'disabled' });
  throw error;
} finally {
  await writeFile(resolve(output, 'results.json'), JSON.stringify({ batch, expected: cases.length * 4, results, errors, writes }, null, 2));
  await writeFile(resolve(output, 'server.log'), serverLog);
  await browser.close();
  server.kill('SIGTERM');
}
