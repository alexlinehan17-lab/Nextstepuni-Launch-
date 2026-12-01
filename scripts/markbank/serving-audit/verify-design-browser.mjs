/* global document, window */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

// The app's existing localhost-only sample account. No real student, auth
// bypass on production, or production writes. Exercise the actual app UI.
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const destination = resolve(process.env.SERVING_BROWSER_OUTPUT);
const inventory = JSON.parse(await readFile(resolve(destination, 'source.json'), 'utf8'));
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5271', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverOutput = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverOutput = (serverOutput + data).slice(-12000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [], cardReviews = [], media = [], sourceReviews = [];
const origin = 'http://127.0.0.1:5271';
let page;
try {
  let ready = false;
  for (let attempt = 0; attempt < 100; attempt++) {
    try { ready = (await fetch(origin)).ok; } catch { /* Wait for the dev server. */ }
    if (ready) break;
    await new Promise(done => setTimeout(done, 500));
  }
  assert.ok(ready, serverOutput);
  page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, reducedMotion: 'reduce' });
  page.setDefaultTimeout(60000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => {
    if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url());
  });
  await page.route(`${origin}/__serving-review`, route => route.fulfill({ contentType: 'text/html', body: '<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe src="/?view=innovation-zone&amp;tool=mark-bank" title="Mark Bank serving review" data-demo-account="true" data-app-preview="desktop"></iframe></body></html>' }));
  await page.addInitScript(subjects => {
    if (!/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) return;
    localStorage.setItem('nextstepuni:demo-progress:v1', JSON.stringify({subjectProfile:{
      yearGroup:'6th', curriculumLevel:'senior', examStartDate:'2027-06-09', restDays:['Sunday'],
      defaultBlockDuration:45, createdAt:'2026-01-01T00:00:00Z', updatedAt:'2026-12-01T00:00:00Z',
      subjects:subjects.map(subjectName=>({subjectName,level:'higher',currentGrade:'H3',targetGrade:'H1'}))
    }}));
  }, [...new Set(inventory.decks.map(d=>d.title))]);
  await page.goto(`${origin}/__serving-review`);
  const frame = await (await page.locator('iframe').elementHandle()).contentFrame();
  await frame.locator('.mb-library').waitFor();
  const tour = frame.getByRole('dialog', { name: 'Quick tour', exact: true });
  if (await tour.isVisible()) await tour.getByRole('button', { name: 'Skip', exact: true }).click();
  const labels = { higher:'Higher', ordinary:'Ordinary', foundation:'Foundation', common:'Common' };

  const practice = () => frame.locator('.mb-now').getByRole('button', {name:/^Practise \d+ questions?/});
  async function choose(deck) {
    if ((await frame.locator('.mb-subject .t-name-sm').innerText()).trim() !== deck.title) {
      await frame.locator('.mb-subject').click();
      await frame.getByRole(page.viewportSize().width >= 1024 ? 'menuitemradio' : 'radio', {name:deck.title,exact:true}).click();
    }
    if (!(await frame.locator('.mb-subject .t-meta').innerText()).startsWith(labels[deck.level] + ' level')) {
      await frame.locator('.mb-subject').click();
      await frame.getByRole(page.viewportSize().width >= 1024 ? 'menuitemradio' : 'radio', {name:labels[deck.level],exact:true}).click();
    }
    await practice().waitFor();
    await frame.locator('.mb-library[aria-busy="false"]').waitFor();
    assert.ok((await frame.locator('.mb-subject .t-meta').innerText()).includes(deck.writtenCount.toLocaleString('en-US')), `${deck.subjectId}/${deck.level}: actual written count`);
  }
  async function startAndLeave(deck, capture) {
    await practice().click();
    await frame.getByTestId('mark-bank-question-pane').waitFor();
    if (capture) await page.screenshot({path:resolve(destination,capture),animations:'disabled'});
    const close = frame.getByRole('button', { name:'Close practice', exact:true });
    if (await close.isVisible()) await close.click();
    else await frame.getByRole('button', { name:'Leave review',exact:true }).first().click();
    await frame.locator('#mark-bank-exit-title').waitFor();
    await frame.getByRole('button', { name:'Leave review',exact:true }).last().click();
    await practice().waitFor();
    results.push({subjectId:deck.subjectId,level:deck.level,opened:true,started:true});
  }
  for (const deck of inventory.decks) {
    await choose(deck);
    await startAndLeave(deck);
    console.log(`BROWSER ${deck.subjectId}/${deck.level}: populated menu and practice opened`);
  }
  // Verify the approved design branch library and practice frame at both widths
  // and themes. No stylesheet or source-question modifications are made here.
  for (const width of [1440,390]) for (const theme of ['light','dark']) {
    await page.setViewportSize({width,height:1000});
    await frame.evaluate(dark=>document.documentElement.classList.toggle('dark',dark),theme==='dark');
    for (const deck of inventory.decks.filter(d=>d.subjectId==='japanese')) {
      await choose(deck);
      const name=`${deck.subjectId}-${deck.level}-${width}-${theme}`;
      const geometry=await frame.evaluate(()=>({viewport:window.innerWidth,scroll:document.documentElement.scrollWidth}));
      assert.ok(geometry.scroll<=geometry.viewport+1,`${name}: page overflow`);
      await page.screenshot({path:resolve(destination,`${name}-library.png`),animations:'disabled'});
      await startAndLeave(deck,`${name}-practice.png`);
    }
  }
  // Exact Topic Atlas practice links use the real app's existing entry path.
  await page.route(`${origin}/__serving-card?*`, route => {
    const id = new URL(route.request().url()).searchParams.get('id');
    const params = new URLSearchParams({ view:'innovation-zone', tool:'mark-bank', mbsubject:id.startsWith('ara-')?'arabic':'lcvp', mblevel:id.startsWith('ara-')?(id.includes('-hl-')?'higher':'ordinary'):'common', cards:id });
    return route.fulfill({ contentType:'text/html', body:`<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe src="/?${params.toString().replaceAll('&','&amp;')}" title="Mark Bank exact source review" data-demo-account="true" data-app-preview="desktop"></iframe></body></html>` });
  });
  async function openCard(id, width, theme) {
    await page.setViewportSize({width,height:1000});
    await page.goto(`${origin}/__serving-card?id=${encodeURIComponent(id)}`);
    const cardFrame = await (await page.locator('iframe').elementHandle()).contentFrame();
    await cardFrame.getByTestId('mark-bank-question-pane').waitFor();
    await cardFrame.evaluate(dark=>document.documentElement.classList.toggle('dark',dark),theme==='dark');
    const geometry=await cardFrame.evaluate(()=>({viewport:window.innerWidth,scroll:document.documentElement.scrollWidth}));
    assert.ok(geometry.scroll<=geometry.viewport+1,`${id}/${width}/${theme}: page overflow`);
    return cardFrame;
  }
  for (const id of ['lcvp-2020-cl-c4d','lcvp-2023-cl-c1c']) for (const width of [1440,390]) for (const theme of ['light','dark']) {
    const cardFrame = await openCard(id,width,theme);
    const name=`${id}-${width}-${theme}`;
    await page.screenshot({path:resolve(destination,`${name}-question.png`),animations:'disabled'});
    await cardFrame.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();
    const scheme=cardFrame.locator('.mb-scheme-reveal');
    await scheme.waitFor();
    if (id==='lcvp-2020-cl-c4d') assert.match(await scheme.innerText(),/1m/);
    else assert.match(await scheme.innerText(),/No repetitions of expansions/);
    await scheme.scrollIntoViewIfNeeded();
    await page.screenshot({path:resolve(destination,`${name}-answer.png`),animations:'disabled'});
    await scheme.screenshot({path:resolve(destination,`${name}-full-scheme.png`),animations:'disabled'});
    cardReviews.push({id,width,theme,opened:true,revealed:true});
  }
  const videoFrame=await openCard('lcvp-2026-cl-a1',1440,'light');
  const video=videoFrame.locator('video');
  await video.waitFor();
  assert.match(await video.getAttribute('src'),/firebasestorage\.googleapis\.com/);
  const playback=await video.evaluate(async element=>{
    element.muted=true;
    await element.play();
    return {src:element.currentSrc,duration:element.duration};
  });
  await videoFrame.waitForFunction(()=>document.querySelector('video')?.currentTime>1.5,undefined,{timeout:120000});
  await video.evaluate(element=>{element.currentTime=120;});
  await videoFrame.waitForFunction(()=>document.querySelector('video')?.currentTime>120.5,undefined,{timeout:120000});
  const state=await video.evaluate(element=>({duration:element.duration,currentTime:element.currentTime,videoWidth:element.videoWidth,videoHeight:element.videoHeight,error:element.error?.message??null}));
  assert.ok(state.duration>280&&state.duration<283,'complete source movie duration');
  assert.ok(state.videoWidth>0&&state.videoHeight>0,'decoded video frames');
  assert.equal(state.error,null);
  await video.evaluate(element=>element.pause());
  await page.screenshot({path:resolve(destination,'lcvp-2026-hosted-video.png'),animations:'disabled'});
  media.push({id:'lcvp-2026-cl-a1',...playback,...state,played:true,seeked:true});
  const arabicProof=JSON.parse(await readFile('scripts/markbank/serving-audit/release-union/boundaries-20261201/arabic-preservation-proposal.json','utf8'));
  const arabicBoundaries=JSON.parse(await readFile('scripts/markbank/serving-audit/release-union/boundaries-20261201/arabic-source-boundaries.json','utf8')).cards;
  for (const change of (process.env.SKIP_ARABIC_REVIEW ? [] : arabicProof.changes)) for (const width of [1440,390]) for (const theme of ['light','dark']) {
    const id=change.id, cardFrame=await openCard(id,width,theme), name=`${id}-${width}-${theme}`;
    await page.screenshot({path:resolve(destination,`${name}-question.png`),animations:'disabled'});
    const trigger=cardFrame.locator('button.mb-source-material-trigger').first();
    await trigger.click();
    const dialog=cardFrame.locator('.mb-source-reader-dialog');
    await dialog.waitFor();
    const boundary=arabicBoundaries[id], ownPage=boundary.ownHead.page;
    const ownIndex=boundary.pages.indexOf(ownPage);
    assert.ok(ownIndex>=0,`${id}: question page remains attached`);
    if (boundary.pages.length>1) await dialog.getByRole('button',{name:`Go to source page ${ownIndex+1}`,exact:true}).click();
    const slide=dialog.locator('.mb-source-reader-slide').nth(ownIndex);
    await slide.locator('canvas').first().waitFor({state:'attached'});
    await cardFrame.waitForFunction(()=>[...document.querySelectorAll('.mb-source-reader-slide canvas')].some(c=>c.width>0&&c.height>0));
    assert.equal(await dialog.locator('.mb-source-reader-failed').count(),0,`${id}: original PDF loads`);
    await page.screenshot({path:resolve(destination,`${name}-own-source.png`),animations:'disabled'});
    sourceReviews.push({id,width,theme,ownPage,regions:boundary.regions.length,originalLoaded:true});
    console.log(`SOURCE ${id} ${width} ${theme}: question and exact PDF regions rendered`);
  }
  assert.deepEqual(writes,[],'sample review must not write production student data');
  assert.deepEqual(errors,[],'uncaught browser errors');
} catch (error) {
  errors.push(error.stack);
  if (page) await page.screenshot({path:resolve(destination,'failure.png'),animations:'disabled'});
  throw error;
} finally {
  await writeFile(resolve(destination,'browser.json'),JSON.stringify({results,cardReviews,media,sourceReviews,errors,writes,serverOutput},null,2)+'\n');
  await browser.close();
  server.kill('SIGTERM');
}
