/* global document, window, getComputedStyle, requestAnimationFrame */
// Review-only branch: the real approved SessionScreen and official source routes.
// No production student data, writes, style overrides or mocked question images.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { assertApprovedSourceReader } from './assert-approved-source-reader.mjs';
import { spawn } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const output = resolve(process.env.AUDIT_BROWSER_OUTPUT);
await mkdir(output, { recursive: true });
const manifest = JSON.parse(await readFile('scripts/markbank/audit-20261130/agricultural-release-review-cases-20261202.json', 'utf8'));
const items = manifest.cards;
const cases = items.flatMap(card => card.id === 'agsci-2021-hl-q8b' ? ['working','final-answer'].map(route=>({card,route})) : card.id === 'agsci-2026-hl-q16av' ? ['No','Yes'].map(variant=>({card,variant})) : [{card}]);
assert.equal(items.length, 8);
for (const [file, hash] of Object.entries(manifest.sources)) assert.equal(createHash('sha256').update(await readFile(file)).digest('hex'), hash, file);
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '8328', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverOutput = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverOutput = (serverOutput + data).slice(-12000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [];
let page;
try {
  let ready = false;
  for (let attempt = 0; attempt < 100; attempt++) {
    try { ready = (await fetch('http://127.0.0.1:8328/.audit-markbank.html')).ok; } catch { /* Server startup. */ }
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
        && canvases.length === count && canvases.every(canvas => {
          if (!canvas.width || !canvas.height) return false;
          const data=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
          const step=Math.max(1,Math.floor(data.length/4/20000));let ink=0;
          for(let pixel=0;pixel<data.length/4;pixel+=step){const p=pixel*4;if(data[p+3]>16 && data[p]+data[p+1]+data[p+2]<650)ink++;}
          return ink>2;
        });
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
      && el.querySelectorAll('canvas').length > 0
      && [...el.querySelectorAll('canvas')].every(c => {
        if(!c.width || !c.height)return false;
        const data=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
        const step=Math.max(1,Math.floor(data.length/4/20000));let ink=0;
        for(let pixel=0;pixel<data.length/4;pixel+=step){const p=pixel*4;if(data[p+3]>16 && data[p]+data[p+1]+data[p+2]<650)ink++;}
        return ink>2;
      })));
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
    for(const theme of ['light','dark']) for(const testCase of cases){
      const {card,variant,route}=testCase;
      const id=card.id,name=`${id}-${viewport.width}-${theme}${variant?'-'+variant.toLowerCase():route?'-'+route:''}`;
      await page.goto(`http://127.0.0.1:8328/.audit-markbank.html?card=${id}${theme==='dark'?'&dark=1':''}`);
      await page.locator('.mb-paper-session').waitFor({state:'visible'});
      await page.evaluate(()=>document.fonts.ready);await settled();
      const geometry=await page.evaluate(()=>({viewport:innerWidth,scroll:document.documentElement.scrollWidth,dark:document.documentElement.classList.contains('dark')}));
      assert.equal(geometry.dark,theme==='dark');assert.ok(geometry.scroll<=geometry.viewport+1,name+': no overflow');
      assert.equal(await page.getByText('ORIGINAL MARKING GUIDANCE',{exact:true}).count(),0,'Own scheme waits for reveal');
      await captureCard(name,'question');
      const question=card.sourceMaterial;
      if(question){
        const opener=question.displayInline?page.getByRole('button',{name:'Enlarge printed pages',exact:true}):page.getByRole('button',{name:/Read OFFICIAL (?:SOURCE|QUESTION PAGE)/i});
        assert.equal(await opener.count(),1,name+': source opener');
        await captureReader(opener,name+'-question',question,viewport.width===390?200:100);
      }
      const figures=page.getByTestId('mark-bank-question-pane').getByRole('button',{name:/^Enlarge:/});
      for(let f=0;f<await figures.count();f++) await captureFigure(figures.nth(f),`${name}-question${f+1}`);
      if(variant){await page.locator('.mb-route-chooser').getByRole('button',{name:variant,exact:true}).click();await captureCard(name,'chosen-route');}
      await page.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();await settled();
      await captureCard(name,'answer-untouched');
      let inline=question?.displayInline?1:0;
      for(const [index,source] of (card.additionalSourceMaterials||[]).entries()){
        const opener=source.displayInline?page.getByRole('button',{name:'Enlarge printed pages',exact:true}).nth(inline++):page.getByRole('button',{name:/^Open ORIGINAL MARKING GUIDANCE/i});
        assert.equal(await opener.count(),1,name+': own marking source');
        await captureReader(opener,`${name}-answer${index+1}`,source,viewport.width===390?200:100);
      }
      const point = index => page.locator('.mb-scheme-reveal button.mb-pt').nth(index);
      async function claimed(marks){await page.getByText(new RegExp(`You claimed ${marks} of ${card.totalMarks} marks`)).first().waitFor();}
      if(card.tariffModel.kind==='orderedSplit'){
        assert.equal(await page.getByText(/first correct answers higher/).count(),0,'A single three-mark total has no descending split');
        await page.getByRole('button',{name:/Select all/}).click();await captureCard(name,'answer-reviewed');
        await page.getByRole('button',{name:'Shaky',exact:true}).click();
        assert.deepEqual(await page.evaluate(()=>window.auditGrades),[{cardId:id,grade:'shaky',marksClaimed:0,marksAvailable:0}]);
      } else {
        if(id==='agsci-2021-hl-q14civ'){
          const group=page.getByRole('group',{name:`Marks for ${card.rows[0].verbatim}`,exact:true});
          assert.equal(await group.locator('[aria-pressed="true"]').count(),0,'Untouched is not explicit zero');
          for(const marks of [0,2,4,6]){await group.getByRole('button',{name:`Award ${marks} marks for ${card.rows[0].verbatim}`,exact:true}).click();await claimed(marks);await captureCard(name,`answer-${marks}`);}
        } else if(id==='agsci-2025-hl-q1a'){
          await page.getByRole('button',{name:'B: Hereford',exact:true}).click();await claimed(5);await captureCard(name,'answer-five');
          await page.getByRole('button',{name:'A: Aberdeen Angus',exact:true}).click();await claimed(6);
        } else if(id==='agsci-2021-hl-q8b'){
          if(route==='working'){
            await point(0).click();await claimed(2);await captureCard(name,'answer-two');
            assert.ok(await point(2).isDisabled(),'The other route is not combined');
            await point(1).click();
          } else {
            await point(2).click();assert.ok(await point(0).isDisabled());assert.ok(await point(1).isDisabled());
          }
          await claimed(4);
        } else if(variant){
          const active=card.answerVariants.find(v=>v.label===variant);
          await page.getByRole('button',{name:active.rows[1].group.options[0],exact:true}).click();await claimed(3);await captureCard(name,'reason-only-three');
          await point(0).click();await claimed(6);
        } else if(id==='agsci-2020-hl-q5ai'){
          for(const [index,option] of card.rows[0].group.options.slice(0,2).entries()){
            await page.getByRole('button',{name:option,exact:true}).click();await claimed(4*(index+1));await captureCard(name,`answer-${4*(index+1)}`);
          }
          assert.ok(await page.getByRole('button',{name:card.rows[0].group.options[2],exact:true}).isDisabled(),'Only two distinct reasons score');
        } else {
          assert.equal(id,'agsci-2021-hl-q14ciii');await point(0).click();await claimed(4);
        }
        await captureCard(name,'answer-full');
        await page.getByRole('button',{name:'Got it',exact:true}).click();
        assert.deepEqual(await page.evaluate(()=>window.auditGrades),[{cardId:id,grade:'got',marksClaimed:card.totalMarks,marksAvailable:card.totalMarks}]);
      }
      results.push({cardId:id,variant,route,viewport,theme,geometry,assessment:await page.evaluate(()=>window.auditGrades),visualAcceptance:'Requires actual screenshot inspection'});
      console.log(`REVIEW ${name}: original question, revealed answer and assessment checked`);
    }
  }
  assert.equal(results.length,40);assert.deepEqual(errors,[]);assert.deepEqual(writes,[]);
} catch (error) {
  errors.push(error.stack);
  if (page) await page.screenshot({ path: resolve(output, 'failure.png'), animations: 'disabled' });
  throw error;
} finally {
  await writeFile(resolve(output, 'review.json'), JSON.stringify({ results, errors, writes, serverOutput }, null, 2) + '\n');
  await browser.close();
  server.kill('SIGTERM');
}
