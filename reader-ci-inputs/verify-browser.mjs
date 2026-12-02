/* global document, window */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const manifest = JSON.parse(await readFile('reader-ci-inputs/manifest.json', 'utf8'));
const batch = manifest.batches[process.env.READER_BATCH];
const cases = batch.reviewSubset ? batch.cases.filter(card => batch.reviewSubset.includes(card.id)) : batch.cases;
assert.ok(cases.length && (!batch.reviewSubset || cases.length === batch.reviewSubset.length));
const output = resolve(process.env.READER_BROWSER_OUTPUT, process.env.READER_BATCH);
await mkdir(output, { recursive: true });
const origin = 'http://127.0.0.1:5273';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5273', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverLog = ''; for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverLog = (serverLog + data).slice(-20000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [];
let page;
const normal = text => text.replace(/\s+/g, ' ').trim();
const shot = async name => page.screenshot({ path: resolve(output, `${name}.png`), animations: 'disabled' });
try {
  let ready = false;
  for (let n = 0; n < 100; n++) { try { ready = (await fetch(origin + '/reader-ci.html')).ok; } catch { /* Startup. */ } if (ready) break; await new Promise(done => setTimeout(done, 500)); }
  assert.ok(ready, serverLog);
  page = await browser.newPage({ viewport: { width: 1280, height: 800 }, reducedMotion: 'reduce' });
  page.setDefaultTimeout(45000);
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/*', route => {
    const request = route.request();
    if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) { writes.push(request.url()); return route.abort(); }
    return route.continue();
  });
  await page.route(`${origin}/__reader-review?*`, route => {
    const q = new URL(route.request().url()).searchParams;
    return route.fulfill({ contentType: 'text/html', body: `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe src="/reader-ci.html?${q.toString().replaceAll('&', '&amp;')}" title="Recovered reader review" data-app-preview="${q.get('device')}"></iframe></body></html>` });
  });
  for (const width of [1280, 390]) for (const theme of ['light', 'dark']) for (const card of cases) {
    const name = `${card.id}-${width}-${theme}`;
    await page.setViewportSize({ width, height: width === 390 ? 844 : 800 });
    const params = new URLSearchParams({ card: card.id, subject: card.subjectId, level: card.level, device: width === 390 ? 'mobile' : 'desktop', dark: theme === 'dark' ? '1' : '0' });
    await page.goto(`${origin}/__reader-review?${params}`);
    const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    const pane = frame.getByTestId('mark-bank-question-pane');
    await pane.waitFor();
    assert.equal(await frame.evaluate(() => window.__readerReviewCard.id), card.id);
    if (card.check?.exactSentence) assert.ok(normal(await pane.innerText()).includes(normal(card.check.exactSentence)), `${name}: exact printed paper instruction`);
    await pane.locator('img').evaluateAll(async images => { await Promise.all(images.map(image => image.decode())); });
    const geometry = await frame.evaluate(() => ({ viewport: window.innerWidth, scroll: document.documentElement.scrollWidth }));
    assert.ok(geometry.scroll <= geometry.viewport + 1, `${name}: horizontal overflow`);
    await shot(`${name}-question`);
    await pane.screenshot({ path: resolve(output, `${name}-full-question.png`), animations: 'disabled' });
    await pane.evaluate(element => {
      for (let node = element; node; node = node.parentElement) {
        if (/auto|scroll/.test(getComputedStyle(node).overflowY)) node.scrollTop = node.scrollHeight;
      }
    });
    await shot(`${name}-question-bottom`);
    const readers = [], reviewedTargets = [];
    async function readSource(trigger, tag) {
      await trigger.click();
      const dialog = frame.locator('[role="dialog"][aria-labelledby="mb-source-reader-title"]');
      await dialog.waitFor();
      const slides = dialog.locator('.mb-source-reader-slide');
      const count = await slides.count();
      assert.ok(count > 0, `${name}/${tag}: has source pages`);
      const expected = await frame.evaluate(tag => {
        const card = window.__readerReviewCard;
        let source;
        if (tag.startsWith('question')) source = [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])].filter(Boolean)[Number(tag.split('-').at(-1)) - 1];
        else if (card.mathematicsScale) {
          const scale = card.mathematicsScale;
          source = { pages: [...new Set([...scale.schemePages, ...scale.generalNotesPages])], regions: scale.schemeRegions && [...scale.schemeRegions, ...scale.generalNotesPages.filter(p => !scale.schemePages.includes(p)).map(p => ({ p, r: [0, 0, 1, 1] }))] };
        } else source = card.rubric?.solution;
        if (!source?.pages?.length) throw new Error('Unmapped source reader: ' + tag);
        return source.pages.map(p => ({ page: p, segments: !source.regions?.length || Array.isArray(source.regions[0]) ? 1 : source.regions.filter(r => r.p === p).length }));
      }, tag);
      assert.equal(count, expected.length, `${name}/${tag}: every authored source page`);
      async function waitForCompletePages() {
        await frame.waitForFunction(expected => {
          const dialog = document.querySelector('[aria-labelledby="mb-source-reader-title"]');
          const slides = [...dialog.querySelectorAll('.mb-source-reader-slide')];
          return slides.length === expected.length && slides.every((slide, i) => {
            const canvases = [...slide.querySelectorAll('canvas[role="img"]')], image = slide.querySelector('.mb-source-reader-paper img');
            return image ? image.complete && image.naturalWidth > 0 : expected[i].segments > 0 && canvases.length === expected[i].segments && canvases.every(canvas => canvas.width > 0 && canvas.height > 0);
          });
        }, expected, { timeout: 90000 });
      }
      await waitForCompletePages();
      assert.equal(await dialog.locator('.mb-source-reader-failed').count(), 0);
      const pages = [];
      for (let i = 0; i < count; i++) {
        await dialog.getByRole('button', { name: `Go to source page ${i + 1}`, exact: true }).click();
        const slide = slides.nth(i);
        await slide.evaluate(async element => {
          const track = element.parentElement;
          await new Promise((resolve, reject) => {
            const start = performance.now();
            const check = () => {
              if (Math.abs(element.getBoundingClientRect().left - track.getBoundingClientRect().left) < 2) resolve();
              else if (performance.now() - start > 10000) reject(new Error('Source page strip did not settle'));
              else requestAnimationFrame(check);
            };
            check();
          });
        });
        await shot(`${name}-${tag}-page-${i + 1}`);
        await slide.screenshot({ path: resolve(output, `${name}-${tag}-page-${i + 1}-full.png`), animations: 'disabled' });
        const canvas = slide.locator('canvas[role="img"]');
        for (let segment = 0; segment < await canvas.count(); segment++) {
          const data = await canvas.nth(segment).evaluate(element => element.toDataURL('image/png').split(',')[1]);
          await writeFile(resolve(output, `${name}-${tag}-page-${i + 1}-segment-${segment + 1}-pixels.png`), Buffer.from(data, 'base64'));
        }
        const pan = slide.locator('.mb-source-reader-page-pan');
        const scroll = await pan.evaluate(element => {
          element.scrollTop = element.scrollHeight;
          return { top: element.scrollTop, height: element.scrollHeight, client: element.clientHeight };
        });
        assert.ok(scroll.height - scroll.client - scroll.top < 2, `${name}/${tag}: reader bottom reached`);
        await shot(`${name}-${tag}-page-${i + 1}-bottom`);
        if (width === 390 && i === 0 && await dialog.getByRole('button', { name: 'Zoom in', exact: true }).count()) {
          await dialog.getByRole('button', { name: 'Zoom in', exact: true }).click();
          await dialog.getByText('125%', { exact: true }).waitFor();
          await waitForCompletePages();
          for (const zoom of [125, 200]) {
            while (await dialog.locator('.mb-source-reader-tools').innerText().then(text => !text.includes(`${zoom}%`))) {
              await dialog.getByRole('button', { name: 'Zoom in', exact: true }).click();
            }
            await waitForCompletePages();
            for (const side of ['left', 'right']) {
              if (zoom === 200) {
                await pan.evaluate((element, side) => { element.scrollTop = 0; element.scrollLeft = side === 'right' ? element.scrollWidth : 0; }, side);
                await shot(`${name}-${tag}-zoom${zoom}-top-${side}`);
              }
              const extent = await pan.evaluate((element, side) => {
                element.scrollTop = element.scrollHeight; element.scrollLeft = side === 'right' ? element.scrollWidth : 0;
                return { top: element.scrollTop, height: element.scrollHeight, client: element.clientHeight, left: element.scrollLeft, width: element.scrollWidth, clientWidth: element.clientWidth };
              }, side);
              assert.ok(extent.height - extent.client - extent.top < 2, `${name}/${tag}: zoomed bottom reached`);
              assert.ok(side === 'left' ? extent.left === 0 : extent.width - extent.clientWidth - extent.left < 2, `${name}/${tag}: zoomed horizontal edge reached`);
              await shot(`${name}-${tag}-zoom${zoom}-bottom-${side}`);
            }
          }
          while (await dialog.getByRole('button', { name: 'Zoom out', exact: true }).isEnabled()) await dialog.getByRole('button', { name: 'Zoom out', exact: true }).click();
          await dialog.getByText('100%', { exact: true }).waitFor();
          await waitForCompletePages();
        }
        await pan.evaluate(element => { element.scrollTop = 0; element.scrollLeft = 0; });
        pages.push(await slide.locator('.mb-source-reader-page-meta').innerText());
      }
      await dialog.locator('.mb-source-reader-close').click();
      readers.push({ tag, count, pages, expected });
    }
    const questionReaders = pane.locator('.mb-source-material-trigger');
    for (let i = 0; !batch.targetedFollowup && i < await questionReaders.count(); i++) await readSource(questionReaders.nth(i), `question-source-${i + 1}`);
    await frame.getByRole('button', { name: 'Reveal the marking scheme', exact: true }).click();
    const scheme = frame.locator('.mb-scheme-reveal'); await scheme.waitFor(); await scheme.scrollIntoViewIfNeeded();
    await scheme.locator('img').evaluateAll(async images => { await Promise.all(images.map(image => image.decode())); });
    if (card.subjectId === 'applied-maths') {
      await frame.waitForFunction(() => {
        const expected = window.__readerReviewCard.rubric.allocations.filter(item => item.region).length;
        const canvases = [...document.querySelectorAll('.mb-applied-step canvas[role="img"]')];
        return canvases.length === expected && canvases.every(canvas => canvas.width > 0 && canvas.height > 0);
      }, undefined, { timeout: 90000 });
      assert.equal(await scheme.locator('.mb-applied-credit button[aria-pressed="true"]').count(), 0, `${name}: untouched allocations remain unselected`);
      assert.ok(!/Your mark:\s*0\s*\//.test(await scheme.innerText()), `${name}: untouched total is not an earned zero`);
      for (const input of await scheme.getByRole('spinbutton').all()) assert.ok(await input.isDisabled(), `${name}: deductions wait for selected credit`);
    }
    if (card.subjectId === 'construction-studies') {
      const groups = scheme.getByRole('group', { name: /^Marks for / });
      assert.ok(await groups.count() > 0, `${name}: published criterion controls present`);
      assert.equal(await groups.locator('button[aria-pressed="true"]').count(), 0, `${name}: untouched criteria remain unselected`);
      assert.equal(await scheme.getByText(/^0m of \d+m$/, { exact: true }).count(), 0, `${name}: untouched group totals do not imply zero`);
    }
    await shot(`${name}-answer`); await scheme.screenshot({ path: resolve(output, `${name}-full-answer.png`), animations: 'disabled' });
    if (card.check?.exactText) assert.ok(normal(await scheme.innerText()).includes(normal(card.check.exactText)), `${name}: restored answer text`);
    if (card.check?.exactNote) assert.ok(normal(await scheme.innerText()).includes(normal(card.check.exactNote)), `${name}: restored guidance`);
    const schemeReaders = scheme.locator('.mb-source-material-trigger');
    for (let i = 0; !batch.targetedFollowup && i < await schemeReaders.count(); i++) await readSource(schemeReaders.nth(i), `scheme-source-${i + 1}`);
    await scheme.evaluate(element => {
      for (let node = element; node; node = node.parentElement) {
        if (/auto|scroll/.test(getComputedStyle(node).overflowY)) node.scrollTop = node.scrollHeight;
      }
    });
    await shot(`${name}-answer-bottom`);
    if (card.subjectId === 'construction-studies') {
      const total = await frame.evaluate(() => window.__readerReviewCard.totalMarks);
      const groups = scheme.getByRole('group', { name: /^Marks for / });
      const awards = [];
      for (let i = 0; i < await groups.count(); i++) {
        const group = groups.nth(i), buttons = group.getByRole('button');
        const options = (await buttons.allTextContents()).map(text => Number(text.trim()));
        awards.push({ label: await group.getAttribute('aria-label'), options });
        const zero = group.getByRole('button', { name: /^Award 0 marks for / });
        await zero.click();
        assert.equal(await zero.getAttribute('aria-pressed'), 'true', `${name}: explicit criterion zero selected`);
      }
      await frame.getByText(`You claimed 0 of ${total} marks`, { exact: false }).waitFor();
      await groups.first().evaluate(element => element.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' }));
      await shot(`${name}-selected-zero`);
      if (['cons-2013-hl-q4-a', 'cons-2013-hl-q4-complete'].includes(card.id)) {
        const mixed = groups.filter({ has: frame.getByRole('button', { name: 'Award 35 marks for 9 × 4 marks (Sketch 3 Annotation 1)', exact: true }) });
        assert.equal(await mixed.count(), 1, `${name}: source-priced mixed criterion`);
        assert.deepEqual((await mixed.getByRole('button').allTextContents()).map(text => Number(text.replace('✓', '').trim())), Array.from({ length: 37 }, (_, i) => i));
        for (const value of [1, 3, 7, 35]) {
          const button = mixed.getByRole('button', { name: `Award ${value} marks for 9 × 4 marks (Sketch 3 Annotation 1)`, exact: true });
          await button.click();
          assert.equal(await button.getAttribute('aria-pressed'), 'true');
          await frame.getByText(`You claimed ${value} of ${total} marks`, { exact: false }).waitFor();
          await button.evaluate(element => element.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' }));
          await shot(`${name}-selected-partial-${value}`);
        }
        reviewedTargets.push({ kind: 'source-priced-mixed-credit', sketch: 3, annotation: 1, items: 9, checkedAwards: [1, 3, 7, 35] });
      }
      await scheme.getByRole('button', { name: 'Select all — I had them all', exact: true }).click();
      await frame.getByText(`You claimed ${total} of ${total} marks`, { exact: false }).waitFor();
      for (let i = 0; i < await groups.count(); i++) {
        const chosen = groups.nth(i).locator('button[aria-pressed="true"]');
        assert.equal(await chosen.count(), 1, `${name}: exactly one chosen award per criterion`);
        assert.equal(Number((await chosen.innerText()).trim()), Math.max(...awards[i].options), `${name}: exact full criterion award`);
      }
      for (const [label, group] of [['first', groups.first()], ['last', groups.last()]]) {
        await group.evaluate(element => element.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' }));
        await shot(`${name}-selected-full-credit-${label}`);
      }
      await shot(`${name}-selected-full-credit`);
      reviewedTargets.push({ kind: 'criterion-scoring', untouchedAndZeroDistinct: true, awards, full: total });
    }
    if (card.subjectId === 'maths') {
      const total = await frame.evaluate(() => window.__readerReviewCard.totalMarks);
      const full = scheme.getByRole('radio', { name: `Full credit, ${total} of ${total} marks`, exact: true });
      assert.equal(await full.count(), 1, `${name}: exact published full award`);
      await full.locator('..').click();
      assert.ok(await full.isChecked(), `${name}: full award selected`);
      await frame.getByText(`Your SEC scale award is ${total} of ${total} marks`, { exact: false }).waitFor();
      await shot(`${name}-selected-full-credit`);
    }
    if (card.subjectId === 'applied-maths') {
      const { allocations, totalMarks } = await frame.evaluate(() => ({ allocations: window.__readerReviewCard.rubric.allocations, totalMarks: window.__readerReviewCard.totalMarks }));
      const award = async (item, value) => {
        const button = scheme.getByRole('button', { name: `Set ${item.label} to ${value} marks`, exact: true });
        await button.click();
        assert.equal(await button.getAttribute('aria-pressed'), 'true', `${name}: explicit ${value} selected`);
      };
      const shownTotal = async expected => {
        await scheme.getByText(`Your mark: ${expected} / ${totalMarks}`, { exact: true }).waitFor();
      };
      for (const item of allocations) {
        const firstAward = scheme.getByRole('button', { name: `Set ${item.label} to ${item.credit[0]} marks`, exact: true });
        await firstAward.waitFor();
        const group = firstAward.locator('..');
        assert.ok((await group.getAttribute('class')).split(/\s+/).includes('mb-applied-credit'), `${name}: published credit group`);
        assert.deepEqual((await group.getByRole('button').allTextContents()).map(Number), item.credit, `${name}: exact published credit options`);
        await award(item, 0);
      }
      await shownTotal(0);
      await shot(`${name}-selected-zero`);
      for (const item of allocations) await award(item, Math.max(...item.credit));
      const full = allocations.reduce((sum, item) => sum + Math.max(...item.credit), 0);
      assert.equal(full, totalMarks, `${name}: published steps total`);
      await shownTotal(full);
      await shot(`${name}-selected-full-credit`);
      const first = allocations[0], maximum = Math.max(...first.credit);
      const partial = first.credit.find(value => value > 0 && value < maximum);
      if (partial !== undefined) {
        await award(first, partial); await shownTotal(full - maximum + partial);
        await award(first, maximum);
      }
      await scheme.getByRole('spinbutton', { name: `${first.label} errors`, exact: true }).fill('1');
      await scheme.getByRole('spinbutton', { name: `${first.label} slips`, exact: true }).fill('1');
      await shownTotal(full - Math.min(maximum, 4));
      await shot(`${name}-selected-deductions`);
      await scheme.getByRole('spinbutton', { name: `${first.label} errors`, exact: true }).fill(String(maximum));
      await shownTotal(full - maximum);
      await scheme.getByRole('spinbutton', { name: `${first.label} errors`, exact: true }).fill('0');
      await scheme.getByRole('spinbutton', { name: `${first.label} slips`, exact: true }).fill('0');
      await shownTotal(full);
      reviewedTargets.push({ kind: 'published-step-scoring', untouchedAndZeroDistinct: true, exactCreditOptions: allocations.map(item => ({ id: item.id, credit: item.credit })), full, deductionsAndFloorChecked: true });
    }
    if (batch.targetedFollowup && card.check?.exactText) {
      const restored = scheme.getByText(card.check.exactText, { exact: false }).last();
      await restored.evaluate(element => element.scrollIntoView({ block: 'center', inline: 'nearest' }));
      const box = await restored.boundingBox();
      assert.ok(box && box.y >= 100 && box.y + box.height <= (width === 390 ? 844 : 800) - 125,
        `${name}: restored note is clear of the header and sticky footer`);
      await shot(`${name}-restored-bullet-visible`);
      reviewedTargets.push({ kind: 'restored-bullet', text: card.check.exactText, box });
    }
    if (['cons-2011-hl-q3-b', 'cons-2011-hl-q3-complete', 'cons-2013-hl-q4-a'].includes(card.id)) {
      const figures = pane.locator('.mb-figzoom-open');
      assert.equal(await figures.count(), 2, `${name}: question and complete scheme guide attached`);
      await figures.last().click();
      const enlarged = frame.locator('.mb-figzoom-dialog'); await enlarged.waitFor();
      await enlarged.locator('img').evaluate(image => image.decode());
      const stage = enlarged.locator('.mb-figzoom-stage');
      await shot(`${name}-complete-guide-fit`);
      for (let step = 0; step < 12 && await enlarged.getByRole('button', { name: 'Zoom in', exact: true }).isEnabled(); step++) {
        await enlarged.getByRole('button', { name: 'Zoom in', exact: true }).click();
      }
      assert.ok(await stage.getAttribute('data-zoomed') === 'true');
      for (const fraction of [0, 0.25, 0.5, 0.75, 1]) {
        await stage.evaluate((element, value) => { element.scrollTop = value * (element.scrollHeight - element.clientHeight); element.scrollLeft = 0; }, fraction);
        await shot(`${name}-complete-guide-zoom-${fraction}-left`);
        await stage.evaluate(element => { element.scrollLeft = element.scrollWidth; });
        await shot(`${name}-complete-guide-zoom-${fraction}-right`);
      }
      await enlarged.getByRole('button', { name: 'Close enlarged figure', exact: true }).click();
      reviewedTargets.push({ kind: 'complete-guide', zoomedAndPannedAcrossFullExtent: true });
    }
    assert.ok(batch.targetedFollowup ? reviewedTargets.length > 0 : readers.length > 0, `${name}: inspected the intended source or restored note`);
    results.push({ id: card.id, head: batch.head, width, theme, geometry, readers, reviewedTargets, revealed: true });
    console.log(`READER ${name}: question, all source pages and scheme captured`);
  }
  assert.equal(results.length, cases.length * 4); assert.deepEqual(writes, []); assert.deepEqual(errors, []);
} catch (error) { errors.push(error.stack); if (page) await shot('failure'); throw error; }
finally { await writeFile(resolve(output, 'results.json'), JSON.stringify({ head: batch.head, expected: cases.length * 4, results, errors, writes }, null, 2)); await writeFile(resolve(output, 'server.log'), serverLog); await browser.close(); server.kill('SIGTERM'); }
