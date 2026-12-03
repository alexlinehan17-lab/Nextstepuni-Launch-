/* global document, window, location, localStorage, getComputedStyle, process, fetch, setTimeout, URL, URLSearchParams, console */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

// Supplemental viewport evidence only. Existing own-source/figure/Atlas evidence
// stays attached to its exact run; this does not stand in for those checks.
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const batch = process.env.CLASSICAL_BATCH;
const cases = JSON.parse(await readFile('classical-review-inputs/cases.json', 'utf8'))[batch];
assert.ok(cases?.length);
const output = resolve(process.env.CLASSICAL_BROWSER_OUTPUT, `${batch}-guidance`);
await mkdir(output, { recursive: true });
const origin = 'http://127.0.0.1:5274';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5274', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverLog = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverLog = (serverLog + data).slice(-20000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [];
let page;
const normal = text => text.replace(/\s+/g, ' ').trim();
try {
  let ready = false;
  for (let n = 0; n < 100; n++) {
    try { ready = (await fetch(origin)).ok; } catch { /* Startup. */ }
    if (ready) break;
    await new Promise(done => setTimeout(done, 500));
  }
  assert.ok(ready, serverLog);
  page = await browser.newPage({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce' });
  page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => { if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url()); });
  await page.route(`${origin}/__classical-guidance?*`, route => {
    const q = new URL(route.request().url()).searchParams;
    const params = new URLSearchParams({ view: 'innovation-zone', tool: 'mark-bank', mbsubject: 'classical-studies', mblevel: q.get('level'), cards: q.get('card') });
    return route.fulfill({ contentType: 'text/html', body: `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe title="Classical guidance scroll review" data-demo-account="true" data-app-preview="${q.get('device')}"></iframe><script>const settings=JSON.stringify({darkMode:${q.get('theme') === 'dark'}});localStorage.setItem('nextstep-settings',settings);localStorage.setItem('nextstep-settings:demo-student',settings);document.querySelector('iframe').src=${JSON.stringify('/?' + params.toString())};</script></body></html>` });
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
    await page.goto(`${origin}/__classical-guidance?${new URLSearchParams({ card: card.id, level: card.level, device: width === 390 ? 'mobile' : 'desktop', theme })}`);
    const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    const pane = frame.getByTestId('mark-bank-question-pane');
    await pane.waitFor();
    await frame.waitForFunction(expected => document.documentElement.classList.contains('dark') === expected, theme === 'dark');
    if (width === 390) await frame.evaluate(() => { document.documentElement.style.setProperty('--safe-top', '59px'); document.documentElement.style.setProperty('--safe-bottom', '34px'); });
    const tour = frame.getByRole('dialog', { name: 'Quick tour', exact: true });
    if (await tour.isVisible()) await tour.getByRole('button', { name: 'Skip', exact: true }).click();
    assert.ok(normal(await pane.innerText()).includes(normal(card.questionText)), `${name}: exact own question`);
    await frame.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
    const scheme = frame.locator('.mb-scheme-reveal'); await scheme.waitFor();
    const chunks = [];
    for (const [rowIndex, row] of card.rows.entries()) {
      const entries = [['wording', row.verbatim], ['context', row.contextNote]];
      if (row.kind === 'anyN' && row.group) {
        entries.push(...row.group.options.map((text, index) => [`option-${index + 1}`, text]));
        if (row.openList && !row.exactTermRequired && !row.group.optionMarks && !row.group.optionOf) {
          entries.push(...Array.from({ length: row.group.claimMax }, (_, index) =>
            [`response-slot-${index + 1}`, `${row.group.responseSlotsOnly ? 'Valid point' : 'Other valid answer'} ${index + 1}`]));
        }
      }
      for (const [kind, expected] of entries) {
        if (!expected) continue;
        assert.ok(normal(await scheme.innerText()).includes(normal(expected)), `${name}: complete ${row.id} ${kind}`);
        for (let start = 0, chunk = 1; start < expected.length; chunk++) {
          let end = Math.min(start + 180, expected.length);
          if (end < expected.length) { const split = expected.lastIndexOf(' ', end); if (split > start + 80) end = split; }
          const placement = await scheme.evaluate((element, { expected, start, end, rowIndex, kind, isReference }) => {
            // Repeated unpriced general guidance belongs to each own row.
            const scope = isReference ? element : element.querySelectorAll('.mb-pt, .mb-anyn, .mb-criterion')[rowIndex];
            if (!scope) return null;
            const note = [...scope.querySelectorAll('p, strong, span')].find(el => el.textContent === expected && el.childNodes.length === 1 && el.firstChild.nodeType === 3);
            if (!note) return { missingTextNode: true, rowIndex, kind };
            const range = document.createRange(); range.setStart(note.firstChild, start); range.setEnd(note.firstChild, end);
            let scroller = note.parentElement;
            while (scroller && !(scroller.scrollHeight > scroller.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(scroller).overflowY))) scroller = scroller.parentElement;
            scroller ??= document.scrollingElement;
            let clipTop = 0;
            for (let ancestor = note.parentElement; ancestor; ancestor = ancestor.parentElement) if (/auto|scroll|hidden|clip/.test(getComputedStyle(ancestor).overflowY)) clipTop = Math.max(clipTop, ancestor.getBoundingClientRect().top);
            const target = Math.max(scroller.getBoundingClientRect().top + 20, clipTop + 24, 160);
            scroller.scrollTo({ top: scroller.scrollTop + range.getBoundingClientRect().top - target, behavior: 'instant' });
            const boxes = [...range.getClientRects()].filter(box => box.width > 0 && box.height > 0);
            const hitPoints = boxes.flatMap(box => [0.15, 0.5, 0.85].map(x => {
              const hit = document.elementFromPoint(box.left + box.width * x, box.top + box.height / 2);
              return Boolean(hit && note.contains(hit));
            }));
            const box = range.getBoundingClientRect();
            return { top: box.top, bottom: box.bottom, height: window.innerHeight, hitPoints, unobscured: hitPoints.length > 0 && hitPoints.every(Boolean) };
          }, { expected, start, end, rowIndex, kind, isReference: card.answerPresentation === 'reference' });
          assert.ok(placement && placement.top >= 0 && placement.bottom <= placement.height && placement.unobscured, `${name}: ${row.id} ${kind} chunk${chunk} reachable ${JSON.stringify(placement)}`);
          await page.screenshot({ path: resolve(output, `${name}-row-${rowIndex + 1}-${kind}-${chunk}.png`), animations: 'disabled' });
          chunks.push({ row: row.id, kind, start, end, ...placement }); start = end;
        }
      }
    }
    assert.equal(await frame.evaluate(() => document.documentElement.classList.contains('dark')), theme === 'dark');
    results.push({ id: card.id, width, theme, chunks, noGradeSubmitted: true });
    console.log(`GUIDANCE ${name}: every own row and context chunk unobscured`);
  }
  assert.equal(results.length, cases.length * 4); assert.deepEqual(errors, []); assert.deepEqual(writes, []);
} catch (error) {
  errors.push(error.stack);
  if (page) await page.screenshot({ path: resolve(output, 'failure.png'), animations: 'disabled' });
  process.exitCode = 1;
} finally {
  await writeFile(resolve(output, 'results.json'), JSON.stringify({ batch, expected: cases.length * 4, results, errors, writes }, null, 2));
  await writeFile(resolve(output, 'vite.log'), serverLog);
  await browser.close(); server.kill('SIGTERM');
}
