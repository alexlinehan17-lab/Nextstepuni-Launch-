/* global document, window, getComputedStyle, requestAnimationFrame */
// Review-only branch: the real approved SessionScreen and official source routes.
// No production student data, writes, style overrides or mocked question images.
import assert from 'node:assert/strict';
import './verify-business-design-fixtures.mjs';
import { createHash } from 'node:crypto';
import { assertApprovedSourceReader } from './assert-approved-source-reader.mjs';
import { spawn } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.AUDIT_BROWSER_OUTPUT);
await mkdir(output, { recursive: true });
const manifest = JSON.parse(await readFile('scripts/markbank/audit-20261130/business-allocation-25-review-cases-20261203.json', 'utf8'));
const items = manifest.cards;
assert.equal(items.length, 25);
for (const [file, hash] of Object.entries(manifest.sources)) assert.equal(createHash('sha256').update(await readFile(file)).digest('hex'), hash, file);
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
    const frame = await assertApprovedSourceReader(page, name);
    if (source.title) assert.equal(await dialog.locator('h2').innerText(), source.title);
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
    return { frame, pages: source.pages, regions: source.regions, zoom };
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
  async function settled() {
    await page.waitForFunction(() => [...document.querySelectorAll('.mb-paper-session img')].every(img => img.complete && img.naturalWidth > 0)
      && [...document.querySelectorAll('.mb-printed-source')].every(el => !/Loading printed page/.test(el.textContent)
      && [...el.querySelectorAll('canvas')].every(c => c.width > 0 && c.height > 0)));
    assert.equal(await page.getByText(/could not load|could not be rendered|did not load/i).count(), 0);
  }
  async function captureCard(name, phase) {
    for (const selector of ['.mb-session-workspace', '[data-testid="mark-bank-question-pane"]', '.mb-scheme-pane']) {
      const scroll = page.locator(selector);
      if (await scroll.count() !== 1) continue;
      const dim = await scroll.evaluate(el => ({ h:el.clientHeight,total:el.scrollHeight }));
      if (dim.h <= 0) continue;
      const steps=Math.max(1,Math.ceil(dim.total/(dim.h*0.8)));
      assert.ok(steps<30, name+': bounded card');
      for(let i=0;i<steps;i++){
        await scroll.evaluate((el,y)=>{el.scrollTop=y;},i*dim.h*0.8);
        await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done))));
        await page.screenshot({path:resolve(output,`${name}-${phase}-${selector.includes('workspace')?'workspace':selector.includes('question')?'question':'answer'}-${i}.png`),animations:'disabled'});
      }
      await scroll.evaluate(el=>{el.scrollTop=0;});
    }
  }
  for(const viewport of [{width:390,height:844},{width:1280,height:800}]){
    await page.setViewportSize(viewport);
    for(const theme of ['light','dark']) for(const card of items){
      const id=card.id,name=`${id}-${viewport.width}-${theme}`;
      await page.goto(`http://127.0.0.1:8327/.audit-markbank.html?card=${id}${theme==='dark'?'&dark=1':''}`);
      await page.locator('.mb-paper-session').waitFor({state:'visible'});
      await page.evaluate(()=>document.fonts.ready);await settled();
      const geometry=await page.evaluate(()=>({viewport:innerWidth,scroll:document.documentElement.scrollWidth,dark:document.documentElement.classList.contains('dark')}));
      assert.equal(geometry.dark,theme==='dark');assert.ok(geometry.scroll<=geometry.viewport+1,name+': no overflow');
      assert.equal(await page.getByRole('button',{name:/^Read OFFICIAL MARKING SCHEME/i}).count(),0,'Own scheme waits for reveal');
      assert.deepEqual(await page.evaluate(()=>window.auditCard),card,name+': exact question data');
      await captureCard(name,'question');
      const question=card.sourceMaterial;
      if(question){
        const opener=question.displayInline?page.getByRole('button',{name:'Enlarge printed pages',exact:true}):page.getByRole('button',{name:new RegExp('^Read '+question.label)});
        assert.equal(await opener.count(),1,name+': source opener');
        await captureReader(opener,name+'-question',question,viewport.width===390?200:100);
      }
      const figures=page.getByTestId('mark-bank-question-pane').getByRole('button',{name:/^Enlarge:/});
      for(let f=0;f<await figures.count();f++) await captureFigure(figures.nth(f),`${name}-question${f+1}`);
      await page.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();await settled();
      await captureCard(name,'answer-untouched');
      assert.deepEqual(await page.evaluate(()=>window.auditCard),card,name+': actual loaded full card');
      const scheme={pages:card.rubric.schemePages,regions:card.rubric.schemeRegions,title:`${card.questionRef} · answers and allocation`};
      const answerReader=await captureReader(page.getByRole('button',{name:/^Read OFFICIAL MARKING SCHEME/i}),name+'-scheme',scheme,viewport.width===390?200:100);
      const expected=page.getByRole('region',{name:`Scheme responses, page ${card.rubric.expected.page}`,exact:true});
      const total=page.locator('.mb-scheme-total').last().locator('strong');
      assert.equal((await total.innerText()).trim(),`0 / ${card.totalMarks}`);
      if(manifest.referenceIds.includes(id)){
        assert.equal(await expected.getByRole('button').count(),0,'No claimable fragments');
        assert.equal(await expected.getByRole('listitem').count(),card.rubric.expected.items.length);
        await expected.getByRole('listitem').first().click();
        assert.equal((await total.innerText()).trim(),`0 / ${card.totalMarks}`,'Reading source cannot award marks');
      }else{
        const options=id==='bus-2025-hl-s3-q6ciii'?page.locator('.mb-claim-row'):expected.getByRole('button');
        assert.ok(await options.count()>0,name+': complete response options present');
        await options.first().click();
        assert.equal((await total.innerText()).trim(),`${card.totalMarks} / ${card.totalMarks}`,'Complete own-response award');
        await captureCard(name,'complete-response-selected');
        await options.first().click();
        assert.equal((await total.innerText()).trim(),`0 / ${card.totalMarks}`,'Clearing response removes its award');
      }
      let partialTotal=0;
      for(const response of card.rubric.responses)for(const allocation of response.allocations){
        const partial=allocation.permittedMarks.find(mark=>mark>0&&mark<allocation.maxMarks)??0;
        await page.getByRole('button',{name:`Set ${response.label} ${allocation.label} to ${partial} marks`,exact:true}).click();
        partialTotal+=partial;
      }
      assert.equal((await total.innerText()).trim(),`${partialTotal} / ${card.totalMarks}`,'Published partial/zero award');
      await captureCard(name,'published-partial');
      for(const response of card.rubric.responses)for(const allocation of response.allocations){
        const button=page.getByRole('button',{name:`Set ${response.label} ${allocation.label} to ${allocation.maxMarks} marks`,exact:true});
        await button.click();assert.equal(await button.getAttribute('aria-pressed'),'true');
      }
      assert.equal((await total.innerText()).trim(),`${card.totalMarks} / ${card.totalMarks}`,'Exact full published allocation');
      await captureCard(name,'published-full');
      await page.getByRole('button',{name:'Got it',exact:true}).click();
      assert.deepEqual(await page.evaluate(()=>window.auditGrades),[{cardId:id,grade:'got',marksClaimed:card.totalMarks,marksAvailable:card.totalMarks}]);
      results.push({cardId:id,viewport,theme,geometry,answerReader,assessment:await page.evaluate(()=>window.auditGrades),visualAcceptance:'Requires actual screenshot inspection'});
      console.log(`REVIEW ${name}: original question, revealed answer and assessment checked`);
    }
  }
  assert.equal(results.length,100);assert.deepEqual(errors,[]);assert.deepEqual(writes,[]);
} catch (error) {
  errors.push(error.stack);
  if (page) await page.screenshot({ path: resolve(output, 'failure.png'), animations: 'disabled' });
  throw error;
} finally {
  await writeFile(resolve(output, 'review.json'), JSON.stringify({ results, errors, writes, serverOutput }, null, 2) + '\n');
  await browser.close();
  server.kill('SIGTERM');
}
