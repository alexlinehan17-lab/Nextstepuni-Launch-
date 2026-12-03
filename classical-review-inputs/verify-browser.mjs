/* global document, window, location, localStorage, getComputedStyle, process, fetch, setTimeout, requestAnimationFrame, URL, URLSearchParams, console */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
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
    return route.fulfill({ contentType: 'text/html', body: `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe title="Classical source card review" data-demo-account="true" data-app-preview="${q.get('device')}"></iframe><script>const settings=JSON.stringify({darkMode:${q.get('theme') === 'dark'}});localStorage.setItem('nextstep-settings',settings);localStorage.setItem('nextstep-settings:demo-student',settings);document.querySelector('iframe').src=${JSON.stringify('/?' + params.toString())};</script></body></html>` });
  });
  await page.addInitScript(() => {
    if (!/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) return;
    window.__classicalClicks = [];
    document.addEventListener('click', event => {
      const button = event.target?.closest?.('button');
      if (button) window.__classicalClicks.push({ label: button.getAttribute('aria-label') || button.textContent, x: event.clientX, y: event.clientY });
    }, true);
    localStorage.setItem('nextstepuni:demo-progress:v1', JSON.stringify({ subjectProfile: {
      yearGroup: '6th', curriculumLevel: 'senior', examStartDate: '2027-06-09', restDays: ['Sunday'], defaultBlockDuration: 45,
      createdAt: '2026-01-01T00:00:00Z', updatedAt: '2026-12-01T00:00:00Z',
      subjects: [{ subjectName: 'Classical Studies', level: 'higher', currentGrade: 'H3', targetGrade: 'H1' }],
    } }));
  });
  for (const width of [1280, 390]) for (const theme of ['light', 'dark']) for (const card of cases) {
    const name = `${card.id}-${width}-${theme}`;
    await page.setViewportSize({ width, height: width === 390 ? 844 : 900 });
    const params = new URLSearchParams({ card: card.id, level: card.level, device: width === 390 ? 'mobile' : 'desktop', theme });
    await page.goto(`${origin}/__classical-review?${params}`);
    const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    const pane = frame.getByTestId('mark-bank-question-pane');
    await pane.waitFor();
    const readTheme = async () => {
      await frame.waitForFunction(expected => document.documentElement.classList.contains('dark') === expected, theme === 'dark');
      const state = await frame.evaluate(() => ({
        dark: document.documentElement.classList.contains('dark'),
        savedDark: JSON.parse(localStorage.getItem('nextstep-settings:demo-student')).darkMode,
        bodyColor: getComputedStyle(document.body).color,
        bodyBackground: getComputedStyle(document.body).backgroundColor,
      }));
      assert.equal(state.dark, theme === 'dark', `${name}: actual root theme`);
      assert.equal(state.savedDark, theme === 'dark', `${name}: persisted demo theme`);
      return state;
    };
    const themeStart = await readTheme();
    await frame.evaluate(({ phone }) => {
      if (phone) {
        document.documentElement.style.setProperty('--safe-top', '59px');
        document.documentElement.style.setProperty('--safe-bottom', '34px');
      }
    }, { phone: width === 390 });
    const tour = frame.getByRole('dialog', { name: 'Quick tour', exact: true });
    if (await tour.isVisible()) await tour.getByRole('button', { name: 'Skip', exact: true }).click();
    let printedSourceSha256 = null;
    if (card.questionFigureIncludesPrompt === true) {
      const printed = pane.locator(`img[src*="${card.reviewPrintedSrc ?? card.questionFigureKey}"]`);
      await printed.waitFor();
      assert.ok(await printed.evaluate(img => img.complete && img.naturalWidth > 0), `${name}: exact printed grid loaded`);
      if (card.reviewPrintedAlt) assert.equal(await printed.getAttribute('alt'), card.reviewPrintedAlt);
      else assert.ok((await printed.getAttribute('alt')).includes('six blank answer boxes'));
      if (card.reviewPrintedSha256) {
        const response = await fetch(new URL(await printed.getAttribute('src'), origin));
        assert.ok(response.ok, `${name}: exact inspected printed source is available`);
        printedSourceSha256 = createHash('sha256').update(new Uint8Array(await response.arrayBuffer())).digest('hex');
        assert.equal(printedSourceSha256, card.reviewPrintedSha256, `${name}: inspected print includes the full required stem`);
      }
    } else assert.ok(normal(await pane.innerText()).includes(normal(card.questionText)), `${name}: exact question present`);
    if (card.stem?.includes('\n\n')) {
      const stemState = await pane.evaluate((el, stem) => {
        const paragraph = [...el.querySelectorAll('p')].find(p => p.textContent === stem);
        return paragraph ? { text: paragraph.textContent, whitespace: getComputedStyle(paragraph).whiteSpace } : null;
      }, card.stem);
      assert.equal(stemState?.text, card.stem, `${name}: complete source-authored paragraphs`);
      assert.equal(stemState?.whitespace, 'pre-line', `${name}: paragraph breaks remain visible`);
    }
    if (card.reviewStemChunks && card.stem) {
      const chunks = [];
      for (let start = 0; start < card.stem.length;) {
        let end = Math.min(start + 300, card.stem.length);
        if (end < card.stem.length) {
          const space = card.stem.lastIndexOf(' ', end);
          if (space > start + 150) end = space;
        }
        chunks.push({ start, end });
        start = end;
      }
      for (const [index, chunk] of chunks.entries()) {
        const placement = await pane.evaluate((element, { expected, start, end }) => {
          const note = [...element.querySelectorAll('p')].find(el => el.textContent === expected);
          if (!note || note.childNodes.length !== 1 || note.firstChild.nodeType !== 3) return null;
          const range = document.createRange();
          range.setStart(note.firstChild, start); range.setEnd(note.firstChild, end);
          let scroller = note.parentElement;
          while (scroller && !(scroller.scrollHeight > scroller.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(scroller).overflowY))) scroller = scroller.parentElement;
          scroller ??= document.scrollingElement;
          scroller.scrollTo({ top: scroller.scrollTop + range.getBoundingClientRect().top - 180, behavior: 'instant' });
          const boxes = [...range.getClientRects()].filter(box => box.width > 0);
          const first = boxes[0], last = boxes.at(-1);
          const visible = box => { const hit = document.elementFromPoint(box.left + Math.min(box.width / 2, 60), box.top + box.height / 2); return Boolean(hit && note.contains(hit)); };
          return { first: first?.top, last: last?.bottom, height: window.innerHeight, unobscured: Boolean(first && last && visible(first) && visible(last)), text: expected.slice(start, end) };
        }, { expected: card.stem, ...chunk });
        assert.ok(placement && placement.first >= 0 && placement.last <= placement.height && placement.unobscured, `${name}: source chunk ${index + 1} reachable and unobscured`);
        await page.screenshot({ path: resolve(output, `${name}-stem-chunk-${index + 1}.png`), animations: 'disabled' });
      }
    }
    const geometry = await frame.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
    assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: page overflow`);
    await page.screenshot({ path: resolve(output, `${name}-question.png`), animations: 'disabled' });
    await pane.screenshot({ path: resolve(output, `${name}-full-question.png`), animations: 'disabled' });

    const questionText = pane.getByTestId('mark-bank-question-text');
    let questionTail = null;
    if (await questionText.isVisible()) {
      await questionText.scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-question-ask-visible.png`), animations: 'disabled' });
      if (card.reviewQuestionTail) {
        questionTail = await questionText.evaluate(element => {
          const walker = document.createTreeWalker(element, 4);
          let last = null;
          while (walker.nextNode()) if (walker.currentNode.textContent.trim()) last = walker.currentNode;
          if (!last) return null;
          const range = document.createRange();
          range.setStart(last, Math.max(0, last.textContent.trimEnd().length - 35));
          range.setEnd(last, last.textContent.trimEnd().length);
          let scroller = element.parentElement;
          while (scroller && !(scroller.scrollHeight > scroller.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(scroller).overflowY))) scroller = scroller.parentElement;
          scroller ??= document.scrollingElement;
          scroller.scrollTo({ top: scroller.scrollTop + range.getBoundingClientRect().top - 180, behavior: 'instant' });
          const box = [...range.getClientRects()].at(-1);
          const hit = document.elementFromPoint(box.left + Math.min(box.width / 2, 60), box.top + box.height / 2);
          return { text: last.textContent, top: box.top, bottom: box.bottom, height: window.innerHeight, unobscured: Boolean(hit && element.contains(hit)) };
        });
        assert.ok(questionTail && questionTail.top >= 0 && questionTail.bottom <= questionTail.height && questionTail.unobscured, `${name}: final question text reachable and unobscured`);
        await page.screenshot({ path: resolve(output, `${name}-question-tail-visible.png`), animations: 'disabled' });
      }
    }
    if (batch === 'ordinary2023Labels') {
      for (const row of card.rows) assert.ok(!normal(await pane.innerText()).includes(normal(row.verbatim)), `${name}: published answers absent before reveal`);
      assert.deepEqual(card.labelKey.map(key => key.letter), ['1', '2', '3', '4']);
      assert.ok(card.labelKey.every(key => key.askedInThisQuestion));
    }
    const inlineImages = pane.locator('img[src*="exam-figures"]');
    if (await inlineImages.count()) {
      await inlineImages.last().scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-last-figure-visible.png`), animations: 'disabled' });
    }

    let figureEnlarged = 0;
    const panning = [];
    const figureCount = Number(Boolean(card.questionFigureKey || card.questionFigure)) + Number(Boolean(card.figureKey || card.figure));
    assert.equal(await pane.getByRole('button', { name: /^Enlarge:/ }).count(), figureCount, `${name}: every supplied figure is exercised`);
    if (card.id === 'clas-2026-hl-q3b') {
      const prompt = await pane.getByTestId('mark-bank-question-text').boundingBox();
      const table = await pane.locator('img[src*="matching-table"]').boundingBox();
      assert.ok(prompt && table && table.y >= prompt.y + prompt.height, 'Table is below its complete instruction');
      assert.equal(await pane.locator('img[src*="image-c"]').count(), 1, 'Required Image C is inline');
    }
    for (let figureIndex = 0; figureIndex < figureCount; figureIndex++) {
      const label = card.questionFigureIncludesPrompt === true && figureIndex === 0 ? 'Enlarge: Printed question' : 'Enlarge: Figure';
      await pane.getByRole('button', { name: label, exact: true }).nth(card.questionFigureIncludesPrompt === true ? 0 : figureIndex).click();
      const enlarged = frame.locator('.mb-figzoom-dialog');
      await enlarged.waitFor();
      await enlarged.locator('img').evaluate(async img => {
        await img.decode();
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      });
      assert.ok(await enlarged.locator('img').evaluate(img => img.complete && img.naturalWidth > 0 && img.getBoundingClientRect().width > 0), `${name}: enlarged source image decoded before capture`);
      await page.screenshot({ path: resolve(output, `${name}-figure-${figureIndex + 1}-enlarged.png`), animations: 'disabled' });
      const zoom = enlarged.getByRole('button', { name: 'Zoom in', exact: true });
      for (let n = 0; n < 2; n++) if (await zoom.isEnabled()) await zoom.click();
      await page.screenshot({ path: resolve(output, `${name}-figure-${figureIndex + 1}-zoomed.png`), animations: 'disabled' });
      if (width === 390 && (card.reviewFigurePan || (card.id === 'clas-2026-hl-q3b' && figureIndex === 1) || ['clas-2026-ol-q4b', 'clas-2026-ol-q3a'].includes(card.id))) {
        const stage = enlarged.locator('.mb-figzoom-stage');
        for (let n = 0; n < 10; n++) await page.keyboard.press('Shift+ArrowLeft');
        const left = await stage.evaluate(el => el.scrollLeft);
        assert.ok(left <= 1, `${name}: left edge reachable`);
        await page.screenshot({ path: resolve(output, `${name}-figure-${figureIndex + 1}-zoomed-left.png`), animations: 'disabled' });
        for (let n = 0; n < 10; n++) await page.keyboard.press('Shift+ArrowRight');
        const end = await stage.evaluate(el => ({ left: el.scrollLeft, maximum: el.scrollWidth - el.clientWidth }));
        assert.ok(Math.abs(end.left - end.maximum) <= 1, `${name}: right edge reachable`);
        await page.screenshot({ path: resolve(output, `${name}-figure-${figureIndex + 1}-zoomed-right.png`), animations: 'disabled' });
        panning.push({ figureIndex, left, end });
      }
      await enlarged.getByRole('button', { name: 'Close enlarged figure', exact: true }).click();
      figureEnlarged++;
    }

    const readSource = async (source, prefix, trigger) => {
    await trigger.click();
    const dialog = frame.locator('[role="dialog"][aria-labelledby="mb-source-reader-title"]');
    const sourceCount = source.pages.length;
    const pageRegions = source.pages.map((p, index) => !source.regions?.length ? [{ p }]
      : Array.isArray(source.regions[0]) ? [{ p, r: source.regions[index] }]
      : source.regions.filter(region => region.p === p));
    const expectedRenders = pageRegions.map(regions => regions.length);
    assert.ok(expectedRenders.every(count => count > 0), `${name}: every source page has its own regions`);
    const waitForSources = () => frame.waitForFunction(counts => {
      const dialog = document.querySelector('[role="dialog"][aria-labelledby="mb-source-reader-title"]');
      const slides = [...(dialog?.querySelectorAll('.mb-source-reader-slide') ?? [])];
      return slides.length === counts.length && slides.every((slide, index) => {
        const renders = [...slide.querySelectorAll('canvas[role="img"], .mb-source-reader-paper img')];
        return renders.length === counts[index] && renders.every(el => el.width > 0 && el.height > 0 && (el.tagName !== 'IMG' || el.complete));
      });
    }, expectedRenders, { timeout: 90000 });
    await waitForSources();
    assert.equal(await dialog.locator('.mb-source-reader-failed').count(), 0, `${name}: source rendered`);
    const renderedPages = await dialog.locator('canvas[role="img"], .mb-source-reader-paper img').evaluateAll(elements => elements.map(element => ({
      label: element.getAttribute('aria-label') || element.getAttribute('alt'),
      width: element.width, height: element.height,
    })));
    assert.ok(renderedPages.every(item => item.width > 0 && item.height > 0), `${name}: non-empty source`);
    await page.screenshot({ path: resolve(output, `${name}-${prefix}.png`), animations: 'disabled' });
    const readerPan = dialog.locator('.mb-source-reader-page-pan').first();
    const readerBottom = await readerPan.evaluate(el => { el.scrollTop = el.scrollHeight; return { top: el.scrollTop, maximum: el.scrollHeight - el.clientHeight }; });
    assert.ok(Math.abs(readerBottom.top - readerBottom.maximum) <= 1, `${name}: complete source bottom reachable`);
    await page.screenshot({ path: resolve(output, `${name}-${prefix}-bottom.png`), animations: 'disabled' });
    const readerPages = [], renderedRegions = [];
    const goToSource = async index => {
      if (sourceCount > 1) {
        await dialog.getByRole('button', { name: `Go to source page ${index + 1}`, exact: true }).click();
        await frame.waitForFunction(i => {
          const track = document.querySelector('.mb-source-reader-track');
          return track && Math.abs(track.scrollLeft - i * track.clientWidth) <= 1;
        }, index);
      }
      return dialog.locator('.mb-source-reader-page-pan').nth(index);
    };
    for (let index = 0; index < sourceCount; index++) {
      const pan = await goToSource(index);
      const fragments = pan.locator('canvas[role="img"], .mb-source-reader-paper img');
      assert.equal(await fragments.count(), expectedRenders[index], `${name}: all page ${index + 1} fragments`);
      for (let fragment = 0; fragment < expectedRenders[index]; fragment++) {
        const item = fragments.nth(fragment);
        await item.scrollIntoViewIfNeeded();
        const dimensions = await item.evaluate(el => ({ width: el.getBoundingClientRect().width, height: el.getBoundingClientRect().height, bitmapWidth: el.width, bitmapHeight: el.height }));
        const region = pageRegions[index][fragment];
        if (batch === 'ordinaryGuidance2010' && source.kind !== 'source-illustration' && region.r && region.r[2] - region.r[0] < .12) {
          assert.ok(dimensions.height <= (region.r[3] - region.r[1]) * 842 * 3, `${name}: narrow source text remains at a readable scale, never fitted into a giant glyph`);
        }
        await page.screenshot({ path: resolve(output, `${name}-${prefix}-page-${index + 1}-region-${fragment + 1}.png`), animations: 'disabled' });
        renderedRegions.push({ page: source.pages[index], fragment, region, dimensions });
      }
      if (sourceCount > 1) {
        await pan.evaluate(el => { el.scrollTop = 0; el.scrollLeft = 0; });
        await page.screenshot({ path: resolve(output, `${name}-${prefix}-page-${index + 1}.png`), animations: 'disabled' });
        const bottom = await pan.evaluate(el => { el.scrollTop = el.scrollHeight; return { top: el.scrollTop, maximum: el.scrollHeight - el.clientHeight }; });
        assert.ok(Math.abs(bottom.top - bottom.maximum) <= 1, `${name}: page ${index + 1} bottom reachable`);
        await page.screenshot({ path: resolve(output, `${name}-${prefix}-page-${index + 1}-bottom.png`), animations: 'disabled' });
        readerPages.push({ page: source.pages[index], bottom });
      }
    }
    if (width === 390 && card.reviewReaderZoom) {
      const zoom = dialog.getByRole('button', { name: 'Zoom in', exact: true });
      while (await zoom.isEnabled()) await zoom.click();
      await waitForSources();
      for (let index = 0; index < sourceCount; index++) {
        const pan = await goToSource(index);
        const start = await pan.evaluate(el => { el.scrollTop = 0; el.scrollLeft = 0; return { x: el.scrollLeft, y: el.scrollTop }; });
        assert.deepEqual(start, { x: 0, y: 0 });
        await page.screenshot({ path: resolve(output, `${name}-${prefix}-page-${index + 1}-200-left-top.png`), animations: 'disabled' });
        const end = await pan.evaluate(el => { el.scrollTop = el.scrollHeight; el.scrollLeft = el.scrollWidth; return { x: el.scrollLeft, y: el.scrollTop, maxX: el.scrollWidth - el.clientWidth, maxY: el.scrollHeight - el.clientHeight }; });
        assert.ok(Math.abs(end.x - end.maxX) <= 1 && Math.abs(end.y - end.maxY) <= 1, `${name}: page ${index + 1} 200% far edges reachable`);
        await page.screenshot({ path: resolve(output, `${name}-${prefix}-page-${index + 1}-200-right-bottom.png`), animations: 'disabled' });
        readerPages.push({ page: source.pages[index], zoom: 2, start, end });
      }
    }
    await dialog.locator('.mb-source-reader-close').click();

      return { source, renderedPages, readerBottom, readerPages, expectedRenders, renderedRegions };
    };
    const sourceButton = source => frame.locator('.mb-source-material-trigger').filter({ hasText: source.label });
    const isScheme = source => source.documentKind === 'scheme' || ['marking-scheme', 'source-scheme'].includes(source.kind);
    const additional = card.reviewAllReaders ? (card.additionalSourceMaterials ?? []) : [];
    for (const source of additional.filter(isScheme)) {
      assert.equal(await sourceButton(source).count(), 0, `${name}: marking guidance absent before reveal`);
    }
    const { renderedPages, readerBottom, readerPages, expectedRenders, renderedRegions } = await readSource(card.sourceMaterial, 'reader', frame.locator('.mb-source-material-trigger').first());
    const additionalReaders = [];
    for (const [index, source] of additional.filter(source => !isScheme(source)).entries()) {
      assert.equal(await sourceButton(source).count(), 1, `${name}: unique own illustration reader`);
      additionalReaders.push(await readSource(source, `illustration-reader-${index + 1}`, sourceButton(source)));
    }

    await frame.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
    const scheme = frame.locator('.mb-scheme-reveal');
    await scheme.waitFor();
    for (const [index, source] of additional.filter(isScheme).entries()) {
      assert.equal(await sourceButton(source).count(), 1, `${name}: unique own scheme reader after reveal`);
      additionalReaders.push(await readSource(source, `scheme-reader-${index + 1}`, sourceButton(source)));
    }
    if (card.reviewRequiredVisibleLabel) {
      const label = scheme.getByText(card.reviewRequiredVisibleLabel, { exact: true });
      assert.equal(await label.count(), 1, `${name}: complete shared-noun phrase retained`);
      await label.scrollIntoViewIfNeeded();
      assert.ok(await label.isVisible(), `${name}: complete shared-noun phrase visible`);
      await page.screenshot({ path: resolve(output, `${name}-shared-noun-label.png`), animations: 'disabled' });
    }
    if (batch === 'ordinary2024Guidance') assert.ok(!(await scheme.innerText()).includes('Zero marks awarded.'), `${name}: no examiner legend presented as a current score`);
    if (batch === 'ordinary2024Guidance') {
      assert.equal(await frame.getByRole('button', { name: 'Select full marks', exact: true }).count(), 1, `${name}: numeric bulk action names marks`);
      assert.equal(await frame.getByRole('button', { name: 'Select all — I had them all', exact: true }).count(), 0);
      const explanation = await frame.locator('#mark-bank-grade-guidance').innerText();
      assert.ok(explanation.includes('No marks selected yet.'), `${name}: numeric untouched footer`);
      const words = await frame.locator('body').innerText();
      assert.ok(!words.includes('Tap every point that appeared'), `${name}: no point-only instructions on numeric card`);
    }
    if (batch === 'corrections' && card.tariffModel.kind === 'fixed' && card.rows.some(row => row.permittedMarks)) {
      const numericOnly = card.rows.every(row => row.permittedMarks);
      const explanation = await frame.locator('#mark-bank-grade-guidance').innerText();
      assert.ok(explanation.includes(numericOnly ? 'No marks selected yet.' : 'Nothing selected yet.'), `${name}: directions match numeric or mixed assessment`);
      assert.equal(await frame.getByRole('button', { name: numericOnly ? 'Select full marks' : 'Select all — I had them all', exact: true }).count(), 1);
      if (numericOnly) assert.ok(!(await frame.locator('body').innerText()).includes('Tap every point that appeared'), `${name}: numeric guidance does not request point ticks`);
    }
    if (card.rows.some(row => row.parts)) {
      assert.equal(await scheme.getByText(/^0m of \d+m$/).count(), 0, `${name}: grouped header is untouched`);
      for (const row of card.rows.filter(row => row.parts)) assert.ok(await scheme.getByText(`${row.marks}m available`, { exact: true }).count(), `${name}: part marks are available until assessed`);
    }
    if (card.reviewFullGuidance) {
      const shown = normal(await scheme.innerText());
      for (const row of card.rows) if (row.contextNote) assert.ok(shown.includes(normal(row.contextNote)), `${name}: complete ${row.id} guidance`);
    }
    await scheme.scrollIntoViewIfNeeded();
    await page.screenshot({ path: resolve(output, `${name}-answer.png`), animations: 'disabled' });
    await scheme.screenshot({ path: resolve(output, `${name}-full-answer.png`), animations: 'disabled' });
    // Long quality tables need actual viewport evidence for every band; a
    // tall element screenshot can leave its iframe's offscreen content blank.
    const guidanceChecks = card.reviewGuidance ?? (card.reviewBands ? [{ rowId: card.rows[0].id, headings: card.reviewBands }] : []);
    for (const check of guidanceChecks) {
      const guide = card.rows.find(row => row.id === check.rowId)?.contextNote;
      assert.ok(guide && normal(await scheme.innerText()).includes(normal(guide)), `${name}: complete published ${check.rowId} guidance`);
      for (const [index, band] of check.headings.entries()) {
        const placement = await scheme.evaluate((element, { heading, expected }) => {
          const note = [...element.querySelectorAll('p, span')].find(el => el.textContent === expected);
          if (!note || note.childNodes.length !== 1 || note.firstChild.nodeType !== 3) return null;
          const range = document.createRange();
          const start = note.firstChild.textContent.indexOf(heading);
          range.setStart(note.firstChild, start);
          range.setEnd(note.firstChild, start + heading.length);
          let scroller = note.parentElement;
          while (scroller && !(scroller.scrollHeight > scroller.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(scroller).overflowY))) scroller = scroller.parentElement;
          scroller ??= document.scrollingElement;
          const top = range.getBoundingClientRect().top;
          let clipTop = 0;
          for (let ancestor = note.parentElement; ancestor; ancestor = ancestor.parentElement) {
            if (/auto|scroll|hidden|clip/.test(getComputedStyle(ancestor).overflowY)) clipTop = Math.max(clipTop, ancestor.getBoundingClientRect().top);
          }
          const target = Math.max(scroller.getBoundingClientRect().top + 20, clipTop + 24, 160);
          scroller.scrollTo({ top: scroller.scrollTop + top - target, behavior: 'instant' });
          const box = range.getBoundingClientRect();
          const hit = document.elementFromPoint(box.left + Math.min(box.width / 2, 80), box.top + box.height / 2);
          return { top: box.top, bottom: box.bottom, height: window.innerHeight, unobscured: Boolean(hit && note.contains(hit)) };
        }, { heading: band, expected: guide });
        assert.ok(placement && placement.top >= 0 && placement.bottom <= placement.height && placement.unobscured, `${name}: band ${band} reachable and unobscured`);
        const prefix = card.reviewBands ? '' : `${check.rowId}-`;
        await page.screenshot({ path: resolve(output, `${name}-${prefix}quality-band-${index + 1}.png`), animations: 'disabled' });
      }
    }
    const numericGroups = scheme.getByRole('group');
    if (await numericGroups.count()) {
      await numericGroups.last().scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-answer-bottom.png`), animations: 'disabled' });
    }
    const assessmentChecks = [];
    if (batch === 'higherAthens2010' && card.answerPresentation !== 'reference') {
      const chunks = [];
      for (const [rowIndex, row] of card.rows.entries()) {
        assert.ok(normal(await scheme.innerText()).includes(normal(row.verbatim)), `${name}: entire own guidance`);
        for (let start = 0, chunk = 1; start < row.verbatim.length; chunk++) {
          let end = Math.min(start + 180, row.verbatim.length);
          if (end < row.verbatim.length) { const split = row.verbatim.lastIndexOf(' ', end); if (split > start + 80) end = split; }
          const placement = await scheme.evaluate((element, { expected, start, end }) => {
            const note = [...element.querySelectorAll('p, strong, span')].find(el => el.textContent === expected && el.childNodes.length === 1 && el.firstChild.nodeType === 3);
            if (!note) return null;
            const range = document.createRange(); range.setStart(note.firstChild, start); range.setEnd(note.firstChild, end);
            let scroller = note.parentElement;
            while (scroller && !(scroller.scrollHeight > scroller.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(scroller).overflowY))) scroller = scroller.parentElement;
            scroller ??= document.scrollingElement;
            const top = range.getBoundingClientRect().top;
            let clipTop = 0;
            for (let ancestor = note.parentElement; ancestor; ancestor = ancestor.parentElement) if (/auto|scroll|hidden|clip/.test(getComputedStyle(ancestor).overflowY)) clipTop = Math.max(clipTop, ancestor.getBoundingClientRect().top);
            const target = Math.max(scroller.getBoundingClientRect().top + 20, clipTop + 24, 160);
            scroller.scrollTo({ top: scroller.scrollTop + top - target, behavior: 'instant' });
            const box = range.getBoundingClientRect();
            const hit = document.elementFromPoint(box.left + Math.min(box.width / 2, 80), box.top + box.height / 2);
            return { top: box.top, bottom: box.bottom, height: window.innerHeight, whitespace: getComputedStyle(note).whiteSpace, unobscured: Boolean(hit && note.contains(hit)) };
          }, { expected: row.verbatim, start, end });
          assert.ok(placement && placement.top >= 0 && placement.bottom <= placement.height && placement.unobscured, `${name}: own guidance ${row.id} chunk${chunk} reachable and unobscured`);
          if (row.verbatim.includes('\n')) assert.equal(placement.whitespace, 'pre-line', `${name}: original paragraph/list shape`);
          await page.screenshot({ path: resolve(output, `${name}-own-guidance-row-${rowIndex + 1}-chunk-${chunk}.png`), animations: 'disabled' });
          chunks.push({ row: row.id, start, end, ...placement }); start = end;
        }
      }
      assessmentChecks.push({ completeOwnGuidanceChunks: chunks });
    }
    const criteria = card.rows.flatMap(row => row.parts
      ? row.parts.map((part, index) => ({ ...part, publishedAllocation: row.publishedAllocations === true, groupLabel: `Marks for ${row.publishedAllocations ? ['First', 'Second', 'Third'][index] + ' published allocation' : part.verbatim} · ${row.verbatim}` }))
      : row.permittedMarks ? [{ ...row, groupLabel: `Marks for ${row.verbatim}` }] : []);
    if (criteria.length) {
      const untouched = await frame.locator('#mark-bank-grade-guidance').innerText();
      assert.ok(untouched.includes('No marks selected yet.'), `${name}: untouched numeric work is unscored`);
      assert.ok(!untouched.includes('You claimed '));
      assert.equal(await frame.locator('button[data-suggested="true"]').count(), 0);
      let total = 0;
      const occurrences = new Map();
      for (const [criterionIndex, criterion] of criteria.entries()) {
        const matches = scheme.getByRole('group', { name: criterion.groupLabel, exact: true });
        const expectedMatches = criteria.filter(other => other.groupLabel === criterion.groupLabel).length;
        assert.equal(await matches.count(), expectedMatches, `${name}: independently priced repeated components`);
        const occurrence = occurrences.get(criterion.groupLabel) ?? 0;
        occurrences.set(criterion.groupLabel, occurrence + 1);
        const group = matches.nth(occurrence);
        assert.equal(await group.locator('button[aria-pressed="true"]').count(), 0, `${name}: untouched is not zero`);
        assert.equal(await group.getByRole('button').count(), criterion.permittedMarks.length);
        const selected = [];
        for (const mark of criterion.permittedMarks) {
          const button = group.getByRole('button', { name: new RegExp(`^Award ${mark} marks for `) });
          await button.click();
          assert.equal(await button.getAttribute('aria-pressed'), 'true');
          assert.equal(await group.locator('button[aria-pressed="true"]').count(), 1);
          const guidance = await frame.locator('#mark-bank-grade-guidance').innerText();
          if (criterionIndex < criteria.length - 1) {
            assert.ok(guidance.includes(criterion.publishedAllocation ? 'Your complete-account assessment is not finished.' : 'Your assessment is not finished.'), guidance);
            assert.ok(!guidance.includes('You claimed '), `${name}: incomplete assessment has no numeric result`);
            assert.equal(await frame.locator('button[data-suggested="true"]').count(), 0);
            if (criterionIndex === 0 && (mark === 0 || mark === criterion.marks)) {
              await page.screenshot({ path: resolve(output, `${name}-incomplete-first-allocation-${mark}.png`), animations: 'disabled' });
            }
          } else assert.ok(guidance.includes(`You claimed ${total + mark} of ${card.totalMarks} marks`), guidance);
          selected.push(mark);
        }
        total += criterion.marks;
        assessmentChecks.push({ label: criterion.groupLabel, allowedAndSelected: selected });
      }
      if (batch === 'ordinary2023Guidance') {
        const states = [];
        for (const [label, values] of [
          ['explicit-zero', criteria.map(() => 0)],
          ['complete-partial', criteria.map((c, i) => i === 0 ? c.permittedMarks.find(mark => mark > 0) : 0)],
          ['complete-full', criteria.map(c => c.marks)],
        ]) {
          const seen = new Map();
          for (const [index, criterion] of criteria.entries()) {
            const occurrence = seen.get(criterion.groupLabel) ?? 0; seen.set(criterion.groupLabel, occurrence + 1);
            const group = scheme.getByRole('group', { name: criterion.groupLabel, exact: true }).nth(occurrence);
            const button = group.getByRole('button', { name: new RegExp(`^Award ${values[index]} marks for `) });
            if (await button.getAttribute('aria-pressed') !== 'true') await button.click();
            assert.equal(await group.locator('button[aria-pressed="true"]').count(), 1);
          }
          const sum = values.reduce((a, b) => a + b, 0);
          const guidance = await frame.locator('#mark-bank-grade-guidance').innerText();
          assert.ok(guidance.includes(`You claimed ${sum} of ${card.totalMarks} marks`), `${name}: ${label} retains published denominator`);
          assert.ok(!guidance.includes('assessment is not finished.'));
          for (let index = 0; index < criteria.length; index++) {
            await numericGroups.nth(index).scrollIntoViewIfNeeded();
            await page.screenshot({ path: resolve(output, `${name}-${label}-group-${index + 1}.png`), animations: 'disabled' });
          }
          states.push({ label, values, marksClaimed: sum, marksAvailable: card.totalMarks, noGradeSubmitted: true });
        }
        assessmentChecks.push({ explicitNumericStates: states, untouchedAndPartialUnscored: true });
      }
      if (criteria.every(criterion => criterion.publishedAllocation)) {
        assert.ok(normal(await scheme.innerText()).includes('The scheme prints 12 + 12 + 11; it does not assign those marks to individual events.'));
        const states = [];
        for (const [label, values, score] of [['completed-zero', [0, 0, 0], 0], ['completed-partial', [6, 8, 7], 21], ['completed-full', [12, 12, 11], 35]]) {
          for (const [index, value] of values.entries()) {
            const group = scheme.getByRole('group', { name: criteria[index].groupLabel, exact: true });
            await group.getByRole('button', { name: new RegExp(`^Award ${value} marks for `) }).click();
          }
          const guidance = await frame.locator('#mark-bank-grade-guidance').innerText();
          assert.ok(guidance.includes(`You claimed ${score} of 35 marks`), guidance);
          assert.ok(!guidance.includes('assessment is not finished'));
          for (let index = 0; index < criteria.length; index++) {
            const group = scheme.getByRole('group', { name: criteria[index].groupLabel, exact: true });
            await group.scrollIntoViewIfNeeded();
            await page.screenshot({ path: resolve(output, `${name}-${label}-allocation-${index + 1}.png`), animations: 'disabled' });
          }
          states.push({ label, values, marksClaimed: score, marksAvailable: 35, noGradeSubmitted: true });
        }
        assessmentChecks.push({ publishedAllocations: states, noEventPrices: true, incompleteNotScored: true });
      }
      const pointRows = card.rows.filter(row => row.kind === 'point' && !row.permittedMarks && !row.parts);
      const pointCapacity = pointRows.reduce((sum, row) => sum + row.marks, 0);
      assert.equal(total + pointCapacity, card.totalMarks, `${name}: all independently priced components retain total`);
      if (pointCapacity) {
        assert.equal(card.tariffModel.kind, 'fixed');
        await frame.getByRole('button', { name: 'Select all — I had them all', exact: true }).click();
        assert.ok((await frame.locator('#mark-bank-grade-guidance').innerText()).includes(`You claimed ${card.totalMarks} of ${card.totalMarks} marks`), `${name}: numeric and point full credit combined`);
      }

      if (batch === 'ordinary2024Guidance') assert.ok(!(await scheme.innerText()).includes('Zero marks awarded.'), `${name}: full credit has no static zero annotation`);
      // Capture the real viewport before a tall element screenshot can scroll its iframe.
      await numericGroups.last().scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-selected-answer-viewport.png`), animations: 'disabled' });
      for (let i = 0; i < await numericGroups.count(); i++) {
        await numericGroups.nth(i).scrollIntoViewIfNeeded();
        await page.screenshot({ path: resolve(output, `${name}-selected-group-${i + 1}.png`), animations: 'disabled' });
      }
      await scheme.screenshot({ path: resolve(output, `${name}-selected-answer.png`), animations: 'disabled' });
    }
    if (!criteria.length && card.tariffModel.kind === 'fixed' && card.rows.every(row => row.kind === 'point')) {
      await frame.getByRole('button', { name: 'Select all — I had them all', exact: true }).click();
      assert.ok((await frame.locator('#mark-bank-grade-guidance').innerText()).includes(`You claimed ${card.totalMarks} of ${card.totalMarks} marks`), `${name}: point full credit`);
      await scheme.scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-selected-answer-viewport.png`), animations: 'disabled' });
    }
    if (card.answerPresentation === 'reference') {
      const guidance = scheme.getByLabel('Published answer guidance', { exact: true });
      assert.equal(await guidance.count(), 1, `${name}: published reference guidance`);
      assert.equal(await guidance.getByRole('button').count(), 0, `${name}: no priced reference controls`);
      assert.equal(await guidance.getByRole('checkbox').count(), 0, `${name}: no invented required-part ticks`);
      assert.equal(await frame.getByRole('button', { name: 'Select all — I had them all', exact: true }).count(), 0);
      const shown = normal(await guidance.innerText());
      const chunks = [];
      for (const [rowIndex, row] of card.rows.entries()) {
        assert.ok(shown.includes(normal(row.verbatim)), `${name}: every original guidance word`);
        assert.equal(row.marks, null);
        if (row.verbatim.includes('\n\n')) {
          const paragraph = await guidance.locator('p').evaluateAll((nodes, expected) => {
            const node = nodes.find(p => p.textContent === expected);
            return node ? { text: node.textContent, whitespace: getComputedStyle(node).whiteSpace } : null;
          }, row.verbatim);
          assert.equal(paragraph?.text, row.verbatim, `${name}: original paragraphs complete`);
          assert.equal(paragraph?.whitespace, 'pre-line', `${name}: original paragraph spacing visible`);
        }
        for (let start = 0, chunk = 1; start < row.verbatim.length; chunk++) {
          let end = Math.min(start + 180, row.verbatim.length);
          if (end < row.verbatim.length) { const split = row.verbatim.lastIndexOf(' ', end); if (split > start + 80) end = split; }
          const placement = await guidance.evaluate((element, { expected, start, end }) => {
            const note = [...element.querySelectorAll('p')].find(el => el.textContent === expected);
            if (!note || note.childNodes.length !== 1 || note.firstChild.nodeType !== 3) return null;
            const range = document.createRange(); range.setStart(note.firstChild, start); range.setEnd(note.firstChild, end);
            let scroller = note.parentElement;
            while (scroller && !(scroller.scrollHeight > scroller.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(scroller).overflowY))) scroller = scroller.parentElement;
            scroller ??= document.scrollingElement;
            const top = range.getBoundingClientRect().top;
            let clipTop = 0;
            for (let ancestor = note.parentElement; ancestor; ancestor = ancestor.parentElement) if (/auto|scroll|hidden|clip/.test(getComputedStyle(ancestor).overflowY)) clipTop = Math.max(clipTop, ancestor.getBoundingClientRect().top);
            const target = Math.max(scroller.getBoundingClientRect().top + 20, clipTop + 24, 160);
            scroller.scrollTo({ top: scroller.scrollTop + top - target, behavior: 'instant' });
            const box = range.getBoundingClientRect();
            const hit = document.elementFromPoint(box.left + Math.min(box.width / 2, 80), box.top + box.height / 2);
            return { top: box.top, bottom: box.bottom, height: window.innerHeight, unobscured: Boolean(hit && note.contains(hit)) };
          }, { expected: row.verbatim, start, end });
          assert.ok(placement && placement.top >= 0 && placement.bottom <= placement.height && placement.unobscured, `${name}: ${row.id} chunk${chunk} reachable and unobscured`);
          await page.screenshot({ path: resolve(output, `${name}-reference-row-${rowIndex + 1}-chunk-${chunk}.png`), animations: 'disabled' });
          chunks.push({ row: row.id, start, end, ...placement }); start = end;
        }
      }
      const printedTotal = scheme.getByText(new RegExp(`This question carries ${card.totalMarks} marks on the paper`));
      await printedTotal.scrollIntoViewIfNeeded();
      assert.ok((await frame.locator('#mark-bank-grade-guidance').innerText()).includes('Marks are not calculated for this task.'));
      assert.equal(await frame.locator('button[data-suggested="true"]').count(), 0);
      assert.ok(!(await scheme.innerText()).includes('Tick each part you completed'));
      assert.ok(!(await scheme.innerText()).includes('Source-only draft'));
      await page.screenshot({ path: resolve(output, `${name}-reference-footer.png`), animations: 'disabled' });
      assessmentChecks.push({ reference: true, printedTotal: card.totalMarks, claimControls: 0, completeGuidanceChunks: chunks, noGradeSubmitted: true });
    } else if (card.tariffModel.kind === 'questionTotal') {
      assert.ok((await scheme.innerText()).includes(`Assess your complete answer against the ${card.totalMarks}-mark total.`));
      await scheme.getByText(`Assess your complete answer against the ${card.totalMarks}-mark total.`, { exact: false }).scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-whole-response-bottom.png`), animations: 'disabled' });
    }
    if (card.id === 'clas-2010-ol-t10iiic') {
      const instruction = 'NB Answers may contain valid points other than those listed.';
      assert.equal(card.rows.length, 1);
      assert.equal(card.rows[0].contextNote, instruction);
      assert.equal(await scheme.getByRole('button', { name: /NB Answers may contain/ }).count(), 0, `${name}: general instruction is not an answer claim`);
      assert.equal(await scheme.getByRole('checkbox', { name: /NB Answers may contain/ }).count(), 0);
      assert.equal(await scheme.getByText('0 marks', { exact: true }).count(), 0);
      const note = scheme.getByText(instruction, { exact: true });
      await note.scrollIntoViewIfNeeded();
      assert.ok(await note.isVisible(), `${name}: complete unpriced general instruction`);
      await page.screenshot({ path: resolve(output, `${name}-instruction-visible.png`), animations: 'disabled' });
    }
    const openRows = card.rows.filter(row => row.kind === 'anyN' && row.openList && row.group);
    for (const [index, row] of openRows.entries()) {
      const menu = scheme.locator('.mb-anyn').nth(index);
      const slotLabel = row.group.responseSlotsOnly ? 'Valid point' : 'Other valid answer';
      const other = n => menu.getByRole('button', { name: new RegExp(`^${slotLabel} ${n}(?:\\s|$)`) });
      const all = menu.getByRole('button');
      assert.equal(await all.count(), row.group.options.length + row.group.claimMax);
      let score = 0;
      const stages = [];
      for (let n = 1; n <= row.group.claimMax; n++) {
        await other(n).click();
        score += row.group.perOptionSteps?.[n - 1] ?? row.group.perOption;
        assert.equal(await other(n).getAttribute('aria-pressed'), 'true');
        const guidance = await frame.locator('#mark-bank-grade-guidance').innerText();
        assert.ok(guidance.includes(`You claimed ${score} of ${card.totalMarks} marks`), guidance);
        stages.push(score);
      }
      assert.equal(score, card.totalMarks);
      if (row.group.options.length) assert.ok(await all.first().isDisabled(), `${name}: examples share the same cap`);
      else {
        assert.ok(row.group.unlistedAnswersOnly === true || row.group.responseSlotsOnly === true);
        assert.ok(!(row.group.unlistedAnswersOnly && row.group.responseSlotsOnly));
        assert.equal(await all.count(), row.group.claimMax);
        for (let n = 1; n <= row.group.claimMax; n++) assert.equal(await other(n).getAttribute('aria-pressed'), 'true');
        assert.ok(normal(await menu.innerText()).includes(normal(row.verbatim)), `${name}: complete no-example requirement visible`);
      }
      // Capture the real viewport: a tall iframe-element screenshot temporarily
      // resizes the page and can remount its responsive route during capture.
      await all.last().scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-other-answers-selected.png`), animations: 'disabled' });
      assert.ok(await pane.isVisible(), `${name}: practice remains mounted after selected viewport capture`);
      await other(1).click();
      const remainingScore = row.group.perOptionSteps
        ? row.group.perOptionSteps.slice(0, row.group.claimMax - 1).reduce((sum, mark) => sum + mark, 0)
        : (row.group.claimMax - 1) * row.group.perOption;
      assert.ok((await frame.locator('#mark-bank-grade-guidance').innerText()).includes(`You claimed ${remainingScore} of ${card.totalMarks} marks`));
      assert.ok(await all.first().isEnabled());
      await all.first().click();
      assert.ok((await frame.locator('#mark-bank-grade-guidance').innerText()).includes(`You claimed ${card.totalMarks} of ${card.totalMarks} marks`));
      await all.first().scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-mixed-answers-selected.png`), animations: 'disabled' });
      assert.ok(await pane.isVisible(), `${name}: practice remains mounted after mixed viewport capture`);
      assessmentChecks.push({ openAnswers: row.id, otherAnswerScores: stages, removalScore: remainingScore, sharedCapAndReplacement: true, unlistedAnswersOnly: row.group.unlistedAnswersOnly === true, responseSlotsOnly: row.group.responseSlotsOnly === true });
    }

    const claims = [];
    if (batch === 'higher' || batch === 'ordinary2023Labels' || card.id === 'clas-2026-ol-q4b') {
      if (batch === 'ordinary2023Labels') {
        // The shared fixed-point check above first exercises the bulk action.
        // Reset each real label before testing incremental independent awards.
        for (const row of card.rows) {
          const button = scheme.getByText(row.verbatim, { exact: true }).locator('xpath=ancestor::button[1]');
          assert.equal(await button.getAttribute('aria-pressed'), 'true');
          await button.click();
          assert.equal(await button.getAttribute('aria-pressed'), 'false');
        }
        await page.screenshot({ path: resolve(output, `${name}-labels-zero.png`), animations: 'disabled' });
      }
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
        if (batch === 'ordinary2023Labels') {
          await button.scrollIntoViewIfNeeded();
          await page.screenshot({ path: resolve(output, `${name}-labels-${total}-of-${card.totalMarks}.png`), animations: 'disabled' });
        }
        claims.push(total);
      }
      await scheme.screenshot({ path: resolve(output, `${name}-selected-answer.png`), animations: 'disabled' });
      for (const row of card.rows) {
        const escaped = row.verbatim.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        await scheme.getByRole('button', { name: new RegExp(`^${escaped}(?:\\s|$)`) }).click();
      }
      assert.equal(await scheme.locator('button[aria-pressed="true"]').count(), 0);
      if (batch === 'ordinary2023Labels') {
        const guidance = await frame.locator('#mark-bank-grade-guidance').innerText();
        assert.ok(!guidance.includes('You claimed 20'), `${name}: clearing labels removes full award`);
        assert.deepEqual(claims, [5, 10, 15, 20]);
        await page.screenshot({ path: resolve(output, `${name}-labels-cleared.png`), animations: 'disabled' });
        assessmentChecks.push({ diagramLabels: ['1', '2', '3', '4'], claimSequence: claims, clearAll: true, marksAvailable: 20, noAnswerLeakBeforeReveal: true });
      }

    }
    let atlasNavigation = null;
    if (card.reviewAtlasHeading) {
      const outward = frame.getByTestId('mb-atlas-link');
      await outward.scrollIntoViewIfNeeded();
      const outwardHref = await outward.getAttribute('href');
      const query = new URL(outwardHref, origin).searchParams;
      assert.equal(query.get('topic'), card.reviewAtlasHeading);
      assert.equal(query.get('year'), String(card.year));
      assert.equal(query.get('level'), card.level);
      assert.equal(query.get('q'), card.reviewAtlasQuestion ?? '10');
      await page.screenshot({ path: resolve(output, `${name}-atlas-outward-link.png`), animations: 'disabled' });
      await outward.click();
      const practice = frame.locator(`a.ta-parts-practise[href*="${card.id}"]`);
      await practice.waitFor();
      assert.equal(await practice.count(), 1, `${name}: exactly one Practice action contains the current card`);
      const parts = card.reviewAtlasOwnQuestion
        ? practice.locator('xpath=ancestor::div[contains(concat(" ",normalize-space(@class)," ")," ta-card ")][1]')
        : frame.getByTestId('atlas-parts-on-topic').filter({ has: practice });
      assert.equal(await parts.count(), 1, `${name}: exactly one own parent question under the explicit heading`);
      if (card.reviewAtlasOwnQuestion) {
        assert.equal(await parts.getByTestId('atlas-parts-on-topic').count(), 0, 'same-heading optional asks retain the printed question, without a summed parts replacement');
        assert.equal(await parts.getByRole('button', { name: 'Show the whole printed question', exact: true }).count(), 0);
        await parts.locator('canvas').first().waitFor();
        await parts.getByRole('button', { name: 'Full paper', exact: true }).waitFor();
        assert.ok(normal(await parts.locator('.ta-card-head').innerText()).includes(`${card.reviewAtlasPrintedLabel}, as printed`), `${name}: loaded original paper label`);
        await frame.waitForFunction(id => {
          const link = [...document.querySelectorAll('a.ta-parts-practise')].find(a => a.href.includes(id));
          const canvases = [...(link?.closest('.ta-card')?.querySelectorAll('canvas') ?? [])];
          return canvases.length > 0 && canvases.every(canvas => canvas.width > 0 && canvas.height > 0);
        }, card.id);
      }
      const expected = card.reviewPracticeCards ?? cases.filter(candidate => candidate.reviewAtlasHeading === card.reviewAtlasHeading
        && (candidate.reviewAtlasQuestion ?? '10') === (card.reviewAtlasQuestion ?? '10'));
      const returnHref = await practice.getAttribute('href');
      const ids = new URL(returnHref, origin).searchParams.get('cards').split(',');
      assert.deepEqual([...ids].sort(), expected.map(candidate => candidate.id).sort(), `${name}: practice includes all and only this heading's parts`);
      const filedAskGeometry = [];
      if (!card.reviewAtlasOwnQuestion) {
        for (const candidate of expected) {
          assert.ok(normal(await parts.innerText()).includes(normal(candidate.questionText)), `${name}: complete filed ask ${candidate.id}`);
          const ask = parts.locator('.ta-parts-text').filter({ hasText: candidate.questionText });
          assert.equal(await ask.count(), 1, `${name}: exactly one filed ask`);
          await ask.scrollIntoViewIfNeeded();
          const geometry = await ask.evaluate(el => {
            const box = el.getBoundingClientRect();
            const row = el.closest('.ta-parts-row');
            const reference = row.querySelector('.ta-parts-ref').getBoundingClientRect();
            return { width: box.width, left: box.left, right: box.right, height: box.height,
              viewport: window.innerWidth, rowClient: row.clientWidth, rowScroll: row.scrollWidth,
              referenceWidth: reference.width, text: el.textContent };
          });
          filedAskGeometry.push({ id: candidate.id, ...geometry });
          await page.screenshot({ path: resolve(output, `${name}-atlas-own-ask-visible.png`), animations: 'disabled' });
          await writeFile(resolve(output, `${name}-atlas-own-ask-geometry.json`), JSON.stringify(filedAskGeometry, null, 2));
          assert.ok(geometry.width > 0 && geometry.left >= 0 && geometry.right <= geometry.viewport + 1,
            `${name}: filed ask has real visible width within viewport: ${JSON.stringify(geometry)}`);
          assert.ok(geometry.rowScroll <= geometry.rowClient + 1,
            `${name}: own filed reference, question and marks fit the row: ${JSON.stringify(geometry)}`);
        }
      }
      await practice.scrollIntoViewIfNeeded();
      await page.screenshot({ path: resolve(output, `${name}-atlas-parts-practice.png`), animations: 'disabled' });
      await parts.screenshot({ path: resolve(output, `${name}-atlas-full-parts.png`), animations: 'disabled' });
      await practice.click();
      const practiceDialog = frame.getByRole('dialog', { name: 'Practice: Classical Studies', exact: true });
      await practiceDialog.waitFor();
      const practicePane = practiceDialog.getByTestId('mark-bank-question-pane');
      await practicePane.waitFor();
      const first = expected.find(candidate => candidate.id === ids[0]);
      assert.ok(normal(await practicePane.innerText()).includes(normal(first.questionText)), `${name}: actual in-place Practice opens the scoped deck`);
      const returnedLink = practiceDialog.getByTestId('mb-atlas-link');
      assert.equal(new URL(await returnedLink.getAttribute('href'), origin).searchParams.get('topic'), card.reviewAtlasHeading);
      await page.screenshot({ path: resolve(output, `${name}-atlas-returned-practice.png`), animations: 'disabled' });
      atlasNavigation = { outwardHref, returnHref, heading: card.reviewAtlasHeading, presentation: card.reviewAtlasOwnQuestion ? 'printed-own-question' : 'filed-parts', practiceIds: ids, actualPracticeClick: true, firstReturnedCard: first.id, filedAskGeometry };
    }
    const themeEnd = await readTheme();
    results.push({ id: card.id, width, theme, themeStart, themeEnd, exactQuestion: true, printedSourceSha256, questionTail, geometry, renderedPages, expectedRenders, renderedRegions, source: card.sourceMaterial, additionalReaders, schemeReadersHiddenBeforeReveal: additional.filter(isScheme).length, figureEnlarged, panning, readerBottom, readerPages, revealed: true, claims, assessmentChecks, atlasNavigation });
    console.log(`CLASSICAL ${name}: exact question, real source reader and marking scheme opened`);
  }
  assert.equal(results.length, cases.length * 4);
  assert.deepEqual(writes, [], 'No production student writes');
  assert.deepEqual(errors, [], 'No uncaught browser errors');
} catch (error) {
  errors.push(error.stack);
  if (page) {
    await writeFile(resolve(output, 'failure-clicks.json'), JSON.stringify(await Promise.all(page.frames().map(async frame => ({ url: frame.url(), clicks: await frame.evaluate(() => window.__classicalClicks ?? []).catch(() => []) }))), null, 2));
    await page.screenshot({ path: resolve(output, 'failure.png'), animations: 'disabled' });
  }
  throw error;
} finally {
  await writeFile(resolve(output, 'results.json'), JSON.stringify({ batch, expected: cases.length * 4, results, errors, writes }, null, 2));
  await writeFile(resolve(output, 'server.log'), serverLog);
  await browser.close();
  server.kill('SIGTERM');
}
