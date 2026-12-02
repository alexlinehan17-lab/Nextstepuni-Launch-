/* global document, window, location, localStorage */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { spawn } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const card = JSON.parse(await readFile('lithuanian-source-review/card.json', 'utf8'));
const output = resolve(process.env.LITHUANIAN_REVIEW_OUTPUT);
await mkdir(output, { recursive: true });
const origin = 'http://127.0.0.1:5274';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5274', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverLog = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverLog = (serverLog + data).slice(-20000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [], sources = [], sourceChecks = [];
let page;
try {
  let ready = false;
  for (let n = 0; n < 100; n++) {
    try { ready = (await fetch(origin)).ok; } catch { /* startup */ }
    if (ready) break;
    await new Promise(done => setTimeout(done, 500));
  }
  assert.ok(ready, serverLog);
  page = await browser.newPage({ reducedMotion: 'reduce' });
  page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('response', response => {
    if (/LC550ALP000EV/.test(response.url()) && response.status() === 200 && /application\/pdf/.test(response.headers()['content-type'] ?? '')) {
      sourceChecks.push(response.body().then(bytes => sources.push({ url: response.url(), sha256: createHash('sha256').update(bytes).digest('hex') })));
    }
  });
  page.on('request', request => { if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url()); });
  await page.route(`${origin}/__lithuanian-review?*`, route => {
    const device = new URL(route.request().url()).searchParams.get('device');
    const params = new URLSearchParams({ view: 'innovation-zone', tool: 'mark-bank', mbsubject: 'lithuanian', mblevel: 'higher', cards: card.id });
    return route.fulfill({ contentType: 'text/html', body: `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe src="/?${params.toString().replaceAll('&', '&amp;')}" title="Lithuanian source review" data-demo-account="true" data-app-preview="${device}"></iframe></body></html>` });
  });
  await page.addInitScript(() => {
    if (!/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) return;
    localStorage.setItem('nextstepuni:demo-progress:v1', JSON.stringify({ subjectProfile: {
      yearGroup: '6th', curriculumLevel: 'senior', examStartDate: '2027-06-09', restDays: ['Sunday'], defaultBlockDuration: 45,
      createdAt: '2026-01-01T00:00:00Z', updatedAt: '2026-12-02T00:00:00Z',
      subjects: [{ subjectName: 'Lithuanian', level: 'higher', currentGrade: 'H3', targetGrade: 'H1' }],
    } }));
  });
  const normal = s => s.replace(/\s+/g, ' ').trim();
  for (const width of [1280, 390]) for (const theme of ['light', 'dark']) {
    const name = `${card.id}-${width}-${theme}`;
    await page.setViewportSize({ width, height: width === 390 ? 844 : 900 });
    await page.goto(`${origin}/__lithuanian-review?device=${width === 390 ? 'mobile' : 'desktop'}`);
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
    assert.ok(normal(await pane.innerText()).includes(normal(card.questionText)));
    assert.ok(normal(await pane.innerText()).includes(normal(card.stem)));
    await page.screenshot({ path: resolve(output, `${name}-question.png`), animations: 'disabled' });
    await frame.locator('.mb-source-material-trigger').first().click();
    const dialog = frame.locator('[role="dialog"][aria-labelledby="mb-source-reader-title"]');
    await frame.waitForFunction(() => {
      const canvases = [...document.querySelectorAll('[role="dialog"][aria-labelledby="mb-source-reader-title"] canvas[role="img"]')];
      return canvases.length === 4 && canvases.every(el => el.width > 0 && el.height > 0);
    }, null, { timeout: 90000 });
    assert.equal(await dialog.locator('.mb-source-reader-failed').count(), 0);
    const rendered = await dialog.locator('canvas[role="img"]').evaluateAll(elements => elements.map(el => ({ label: el.getAttribute('aria-label'), width: el.width, height: el.height })));
    const pages = [];
    for (let i = 0; i < 3; i++) {
      await dialog.getByRole('button', { name: `Go to source page ${i + 1}`, exact: true }).click();
      await frame.waitForFunction(index => { const t = document.querySelector('.mb-source-reader-track'); return t && Math.abs(t.scrollLeft - index * t.clientWidth) <= 1; }, i);
      const pan = dialog.locator('.mb-source-reader-page-pan').nth(i);
      await pan.evaluate(el => { el.scrollTop = 0; el.scrollLeft = 0; });
      await page.screenshot({ path: resolve(output, `${name}-source-${card.sourceMaterial.pages[i]}-top.png`), animations: 'disabled' });
      const bottom = await pan.evaluate(el => { el.scrollTop = el.scrollHeight; return { actual: el.scrollTop, max: el.scrollHeight - el.clientHeight }; });
      assert.ok(Math.abs(bottom.actual - bottom.max) <= 1);
      await page.screenshot({ path: resolve(output, `${name}-source-${card.sourceMaterial.pages[i]}-bottom.png`), animations: 'disabled' });
      pages.push({ page: card.sourceMaterial.pages[i], bottom });
    }
    if (width === 390) {
      const zoom = dialog.getByRole('button', { name: 'Zoom in', exact: true });
      while (await zoom.isEnabled()) await zoom.click();
      assert.ok((await dialog.locator('.mb-source-reader-tools').innerText()).includes('200%'));
      await frame.waitForFunction(() => {
        const images = [...document.querySelectorAll('[role="dialog"][aria-labelledby="mb-source-reader-title"] canvas[role="img"]')];
        return images.length === 4 && images.every(el => el.width > 0 && el.height > 0);
      });
      for (let i = 0; i < 3; i++) {
        await dialog.getByRole('button', { name: `Go to source page ${i + 1}`, exact: true }).click();
        await frame.waitForFunction(index => { const t = document.querySelector('.mb-source-reader-track'); return t && Math.abs(t.scrollLeft - index * t.clientWidth) <= 1; }, i);
        const pan = dialog.locator('.mb-source-reader-page-pan').nth(i);
        const geometry = await pan.evaluate(el => ({ viewport: el.clientWidth, paper: el.querySelector('.mb-source-reader-paper').getBoundingClientRect().width,
          canvases: [...el.querySelectorAll('canvas')].map(canvas => ({ pixels: canvas.width, css: canvas.getBoundingClientRect().width })) }));
        assert.ok(geometry.paper >= geometry.viewport * 1.9, `${name}: 200% page is twice the viewport width`);
        assert.ok(geometry.canvases.every(canvas => canvas.css > geometry.viewport), `${name}: every question/source crop is visibly enlarged`);
        pages.push({ page: card.sourceMaterial.pages[i], zoom: 2, geometry });
        for (const edge of ['left-top', 'right-bottom']) {
          const position = await pan.evaluate((el, edge) => {
            el.scrollTop = edge === 'left-top' ? 0 : el.scrollHeight;
            el.scrollLeft = edge === 'left-top' ? 0 : el.scrollWidth;
            return { x: el.scrollLeft, y: el.scrollTop, maxX: el.scrollWidth - el.clientWidth, maxY: el.scrollHeight - el.clientHeight };
          }, edge);
          assert.ok(Math.abs(position.x - (edge === 'left-top' ? 0 : position.maxX)) <= 1);
          assert.ok(Math.abs(position.y - (edge === 'left-top' ? 0 : position.maxY)) <= 1);
          await page.screenshot({ path: resolve(output, `${name}-source-${card.sourceMaterial.pages[i]}-200-${edge}.png`), animations: 'disabled' });
          pages.push({ page: card.sourceMaterial.pages[i], zoom: 2, edge, position });
        }
      }
    }
    await dialog.locator('.mb-source-reader-close').click();
    await frame.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
    const scheme = frame.locator('.mb-scheme-reveal');
    await scheme.waitFor();
    for (let i = 0; i < card.rubric.criteria.length; i++) {
      const criterion = card.rubric.criteria[i];
      const section = scheme.locator('.mb-french-criterion').nth(i);
      assert.ok(normal(await section.innerText()).includes(criterion.label));
      assert.ok(normal(await section.innerText()).includes('/ 15'));
      for (const band of criterion.bands) for (const text of band.guidance) assert.ok(normal(await section.innerText()).includes(normal(text)));
      await section.locator('h4').scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-scheme-${criterion.id}-heading.png`), animations: 'disabled' });
      const bands = section.locator('.mb-french-band');
      for (let n = 0; n < await bands.count(); n++) {
        await bands.nth(n).scrollIntoViewIfNeeded();
        await page.screenshot({ path: resolve(output, `${name}-scheme-${criterion.id}-band-${n + 1}.png`), animations: 'disabled' });
      }
      await section.locator('.mb-french-score').scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-scheme-${criterion.id}-controls.png`), animations: 'disabled' });
    }
    results.push({ name, rendered, pages, unchangedCriterionMaximums: [15, 15] });
    console.log(`PASS ${name}`);
  }
  // Public bytes used by the same reader: no mock PDF or invented content.
  const receipt = JSON.parse(await readFile('lithuanian-source-review/source-review.json', 'utf8'));
  await Promise.all(sourceChecks);
  assert.ok(sources.length > 0, 'Actual original PDF response captured');
  for (const source of sources) assert.equal(source.sha256, receipt.paperSha256);
  assert.deepEqual(errors, []); assert.deepEqual(writes, []);
} finally {
  await writeFile(resolve(output, 'results.json'), JSON.stringify({ results, errors, writes, sources, serverLog }, null, 2));
  await page?.screenshot({ path: resolve(output, 'final-state.png') }).catch(() => {});
  await browser.close(); server.kill('SIGTERM');
}
