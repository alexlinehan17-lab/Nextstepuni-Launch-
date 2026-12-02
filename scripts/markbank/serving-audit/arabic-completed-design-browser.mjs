/* global document, window */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const destination=resolve(process.env.SERVING_BROWSER_OUTPUT);await mkdir(destination,{recursive:true});
const width=Number(process.env.REVIEW_WIDTH),theme=process.env.REVIEW_THEME;
assert.ok([390,1440].includes(width));assert.ok(['light','dark'].includes(theme));
const proof=JSON.parse(await readFile('scripts/markbank/serving-audit/arabic-completed-20261202/preservation.json','utf8'));
const authored=JSON.parse(await readFile('scripts/markbank/authored/arabic.json','utf8'));
const ids=new Set(proof.additions.map(c=>c.id));
const releaseChanges=JSON.parse(await readFile('scripts/markbank/serving-audit/release-union/boundaries-20261201/arabic-preservation-proposal.json','utf8')).changes.map(c=>c.id);
const cases=authored.filter(c=>ids.has(c.id)||(releaseChanges.includes(c.id)&&c.rubric?.system==='french'&&c.rubric.criteria.length));
assert.equal(cases.length,72);
assert.equal(cases.filter(c=>ids.has(c.id)).length,12);
let activeCard=null;

const server=spawn(process.execPath,['node_modules/vite/bin/vite.js','--host','127.0.0.1','--port','5271','--strictPort'],{stdio:['ignore','pipe','pipe']});
let serverOutput='';for(const stream of [server.stdout,server.stderr])stream.on('data',d=>serverOutput=(serverOutput+d).slice(-6000));
const browser=await chromium.launch({headless:true}),results=[],errors=[],writes=[],pdfEvidence=[];let page;
const origin='http://127.0.0.1:5271';
try {
 for(let n=0;n<100;n++){try{if((await fetch(origin)).ok)break;}catch{}await new Promise(r=>setTimeout(r,500));}
 page=await browser.newPage({viewport:{width,height:1000},reducedMotion:'reduce'});page.setDefaultTimeout(45000);
 page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(r.url()))writes.push(r.url());});
 const pdfCache=new Map();
 await page.route(/firebasestorage\.googleapis\.com.*\.pdf(?:\?|$)/i,async route=>{
  const url=route.request().url();if(!pdfCache.has(url)){const response=await route.fetch();assert.equal(response.status(),200,`Hosted PDF ${url}`);const body=await response.body();assert.ok(body.subarray(0,5).toString()==='%PDF-');pdfCache.set(url,{body,headers:response.headers()});pdfEvidence.push({url,bytes:body.length,status:response.status()});}await route.fulfill({status:200,...pdfCache.get(url)});
 });
 await page.route(`${origin}/__serving-card?*`,route=>{
  const id=new URL(route.request().url()).searchParams.get('id');const card=cases.find(c=>c.id===id);assert.ok(card);
  const params=new URLSearchParams({view:'innovation-zone',tool:'mark-bank',mbsubject:card.subjectId,mblevel:card.level,cards:id});
  return route.fulfill({contentType:'text/html',body:`<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe src="/?${params.toString().replaceAll('&','&amp;')}" title="Mark Bank source review" data-demo-account="true" data-app-preview="desktop"></iframe></body></html>`});
 });
 for(const card of cases){
  activeCard=card.id;
  await page.goto(`${origin}/__serving-card?id=${encodeURIComponent(card.id)}`);
  const frame=await(await page.locator('iframe').elementHandle()).contentFrame();await frame.getByTestId('mark-bank-question-pane').waitFor();
  const pane=frame.getByTestId('mark-bank-question-pane');
  const citation=pane.locator('.mb-p-cite .ui-readout').first();
  if(await citation.count())assert.equal((await citation.textContent()).trim(),card.questionRef,`${card.id}: printed citation`);
  else assert.ok((await pane.textContent()).includes(card.questionRef.replace(/^\d{4}\s+(HL|OL|FL)\s+/,'')),`${card.id}: printed citation`);
  await frame.evaluate(dark=>document.documentElement.classList.toggle('dark',dark),theme==='dark');
  const geometry=await frame.evaluate(()=>({width:window.innerWidth,scroll:document.documentElement.scrollWidth}));assert.ok(geometry.scroll<=geometry.width+1,`${card.id}: overflow`);
  await frame.getByTestId('mark-bank-question-pane').locator('img').evaluateAll(async images=>{for(const image of images){if(!image.complete)await new Promise((resolve,reject)=>{image.addEventListener('load',resolve,{once:true});image.addEventListener('error',reject,{once:true});});if(!image.naturalWidth)throw new Error('Required question image did not load');}});
  await page.screenshot({path:resolve(destination,`${card.id}-question.png`),animations:'disabled'});
  const bindings=[card.sourceMaterial,...(card.additionalSourceMaterials??[])].filter(Boolean);const readers=frame.locator('button.mb-source-material-trigger');
  assert.ok(await readers.count()>=bindings.length,`${card.id}: all source readers available`);
  const checked=[];
  for(let n=0;n<bindings.length;n++){
   const binding=bindings[n];await readers.nth(n).click();const dialog=frame.locator('.mb-source-reader-dialog');await dialog.waitFor();
   // Every attached page must render: no source binding can disappear behind the first page.
   for(let index=0;index<binding.pages.length;index++){
    if(binding.pages.length>1)await dialog.getByRole('button',{name:`Go to source page ${index+1}`,exact:true}).click();
    const slide=dialog.locator('.mb-source-reader-slide').nth(index);await slide.locator('canvas').first().waitFor({state:'attached'});
    const expected=binding.regions?.filter(r=>r.p===binding.pages[index]).length||1;
    await slide.evaluate(async(el,count)=>{for(let n=0;n<150;n++){const canvases=[...el.querySelectorAll('canvas')];if(canvases.length===count&&canvases.every(c=>c.width>0&&c.height>0))return;await new Promise(r=>setTimeout(r,50));}throw new Error('Not every original PDF region rendered');},expected);
    assert.equal(await dialog.locator('.mb-source-reader-failed').count(),0,`${card.id}/${n}: source load`);
    await page.screenshot({path:resolve(destination,`${card.id}-source-${n}-page-${index}.png`),animations:'disabled'});
    const pan=slide.locator('.mb-source-reader-page-pan');
    const scroll=await pan.evaluate(el=>{el.scrollTop=el.scrollHeight;return{top:el.scrollTop,height:el.clientHeight,total:el.scrollHeight};});
    assert.ok(scroll.top+scroll.height>=scroll.total-2,`${card.id}/${n}/${index}: source bottom reachable`);
    await page.screenshot({path:resolve(destination,`${card.id}-source-${n}-page-${index}-bottom.png`),animations:'disabled'});
   }
   await page.screenshot({path:resolve(destination,`${card.id}-source-${n}.png`),animations:'disabled'});
   checked.push({pages:binding.pages,regions:binding.regions?.length??0});await dialog.locator('button.mb-source-reader-close').click();await dialog.waitFor({state:'hidden'});
  }
  await frame.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();await frame.locator('.mb-scheme-reveal').waitFor();
  await page.screenshot({path:resolve(destination,`${card.id}-answer.png`),animations:'disabled'});
  const criteria=frame.locator('.mb-french-criterion');
  assert.equal(await criteria.count(),3,`${card.id}: three published criteria`);
  const untouchedZeroButtons=await criteria.locator('button[aria-pressed="true"]').count();
  const untouchedPlacement=(await frame.locator('.mb-french-total').innerText()).trim();
  assert.equal(untouchedZeroButtons,0,`${card.id}: untouched criteria must not select zero`);
  for(const slider of await criteria.locator('input[type="range"]').all())assert.equal(await slider.getAttribute('aria-valuetext'),'No mark selected',`${card.id}: untouched slider`);
  const scheme=frame.locator('.mb-scheme-reveal');
  await scheme.screenshot({path:resolve(destination,`${card.id}-full-guidance.png`),animations:'disabled'});
  async function place(kind){
   let total=0;
   for(let index=0;index<3;index++){
    const criterion=card.rubric.criteria[index], group=criteria.nth(index);
    const mark=kind==='full'?criterion.maxMarks:kind==='partial'?1:0;total+=mark;
    const slider=group.locator('input[type="range"]');
    if(kind==='zero'){
     await group.getByRole('button',{name:`Set ${criterion.label} to 0 marks`,exact:true}).click();
     assert.equal(await group.getByRole('button',{name:`Set ${criterion.label} to 0 marks`,exact:true}).getAttribute('aria-pressed'),'true');
    }else if(await slider.count()){
     await slider.press(kind==='full'?'End':'Home');
     if(kind==='partial')await slider.press('ArrowRight');
     assert.equal(await slider.inputValue(),String(mark));
    }else await group.getByRole('button',{name:`Set ${criterion.label} to ${mark} marks`,exact:true}).click();
   }
   assert.equal((await frame.locator('.mb-french-total strong').innerText()).trim(),`${total} / ${card.totalMarks}`,`${card.id}/${kind}`);
   await frame.locator('.mb-french-total').scrollIntoViewIfNeeded();
   await page.screenshot({path:resolve(destination,`${card.id}-${kind}-placement.png`),animations:'disabled'});
   return total;
  }
  const placements={initialExplicitZero:await place('zero'),full:await place('full'),partial:await place('partial'),zero:await place('zero')};
  results.push({id:card.id,width,theme,opened:true,revealed:true,sources:checked,placements,untouchedZeroButtons,untouchedPlacement,untouchedStateAcceptance:'PASS: no selected marks before input; explicit initial zero, full, partial and subsequent zero placements verified.'});console.log(`SOURCE ${card.id}: ${checked.length} bindings rendered ${width}/${theme}`);
 }
 assert.deepEqual(errors,[]);assert.deepEqual(writes,[]);
}catch(error){errors.push(error.stack);if(page)await page.screenshot({path:resolve(destination,'failure.png'),animations:'disabled'});throw error;
}finally{
 await writeFile(resolve(destination,'boundary-browser.json'),JSON.stringify({activeCard,totalCases:cases.length,results,errors,writes,pdfEvidence,serverOutput},null,2)+'\n');await browser.close();server.kill('SIGTERM');
}
