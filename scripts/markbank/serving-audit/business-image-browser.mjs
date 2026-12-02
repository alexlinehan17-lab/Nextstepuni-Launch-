/* global document, window */
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const {chromium}=await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const width=Number(process.env.REVIEW_WIDTH),theme=process.env.REVIEW_THEME;
assert.ok([390,1440].includes(width));assert.ok(['light','dark'].includes(theme));
const dest=resolve(process.env.SERVING_BROWSER_OUTPUT);await mkdir(dest,{recursive:true});
const pins=JSON.parse(await readFile('components/MarkBank/cards/business/image-answers.json','utf8'));
const authored=JSON.parse(await readFile('components/MarkBank/cards/business/rubric-authored.json','utf8'));
const cards=authored.cards.filter(c=>pins.cards[c.id]);assert.equal(cards.length,6);
const server=spawn(process.execPath,['node_modules/vite/bin/vite.js','--host','127.0.0.1','--port','5271','--strictPort'],{stdio:['ignore','pipe','pipe']});
let serverOutput='';for(const stream of [server.stdout,server.stderr])stream.on('data',d=>serverOutput=(serverOutput+d).slice(-6000));
const browser=await chromium.launch({headless:true}),results=[],errors=[],writes=[];let page,activeCard;
try {
 for(let n=0;n<100;n++){try{if((await fetch('http://127.0.0.1:5271')).ok)break;}catch{}await new Promise(r=>setTimeout(r,500));}
 page=await browser.newPage({viewport:{width,height:1000},reducedMotion:'reduce'});page.setDefaultTimeout(45000);
 page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(r.url()))writes.push(r.url());});
 await page.route('http://127.0.0.1:5271/__business-image-review?*',route=>{
  const c=cards.find(c=>c.id===new URL(route.request().url()).searchParams.get('id'));assert.ok(c);
  const q=new URLSearchParams({view:'innovation-zone',tool:'mark-bank',mbsubject:'business',mblevel:c.level,cards:c.id});
  return route.fulfill({contentType:'text/html',body:`<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe src="/?${q.toString().replaceAll('&','&amp;')}" data-demo-account="true" data-app-preview="desktop"></iframe></body></html>`});
 });
 for(const c of cards){
  activeCard=c.id;const pin=pins.cards[c.id];await page.goto('http://127.0.0.1:5271/__business-image-review?id='+encodeURIComponent(c.id));
  const frame=await(await page.locator('iframe').elementHandle()).contentFrame();await frame.getByTestId('mark-bank-question-pane').waitFor();await frame.evaluate(dark=>document.documentElement.classList.toggle('dark',dark),theme==='dark');
  const readSource=async(trigger,pages,regions,tag)=>{
   await trigger.click();const dialog=frame.locator('.mb-source-reader-dialog');await dialog.waitFor();
   if(width<860){for(let n=0;n<4;n++)await dialog.getByRole('button',{name:'Zoom in',exact:true}).click();await dialog.getByText('200%',{exact:true}).waitFor();}
   for(let index=0;index<pages.length;index++){
    if(pages.length>1)await dialog.getByRole('button',{name:`Go to source page ${index+1}`,exact:true}).click();
    await dialog.locator('.mb-source-reader-track').evaluate(async(el,index)=>{for(let n=0;n<200;n++){if(Math.abs(el.scrollLeft-index*el.clientWidth)<=1)return;await new Promise(r=>setTimeout(r,25));}throw new Error('Reader strip did not settle');},index);
    const slide=dialog.locator('.mb-source-reader-slide').nth(index),expected=regions.filter(r=>r.p===pages[index]).length;assert.ok(expected);
    await slide.evaluate(async(el,count)=>{for(let n=0;n<160;n++){const cs=[...el.querySelectorAll('canvas')];if(cs.length===count&&cs.every(c=>c.width>0&&c.height>0))return;await new Promise(r=>setTimeout(r,50));}throw new Error('Every own source region must render');},expected);
    const pan=slide.locator('.mb-source-reader-page-pan');
    for(const edge of ['left','right']){
     const geo=await pan.evaluate((el,edge)=>{el.scrollLeft=edge==='left'?0:el.scrollWidth;el.scrollTop=0;return{x:el.scrollLeft,w:el.clientWidth,total:el.scrollWidth};},edge);
     assert.ok(edge==='left'?geo.x<=1:geo.x+geo.w>=geo.total-2);await frame.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await page.screenshot({path:resolve(dest,`${c.id}-${tag}-${index+1}-${edge}.png`),animations:'disabled'});
    }
    await pan.evaluate(el=>{el.scrollTop=el.scrollHeight;});await page.screenshot({path:resolve(dest,`${c.id}-${tag}-${index+1}-bottom.png`),animations:'disabled'});
    const canvases=slide.locator('canvas');for(let n=0;n<expected;n++)await canvases.nth(n).screenshot({path:resolve(dest,`${c.id}-${tag}-${index+1}-region-${n+1}.png`),animations:'disabled'});
   }
   await dialog.locator('button.mb-source-reader-close').click();
  };
  assert.equal(await frame.locator('.mb-scheme-reveal').count(),0);
  await readSource(frame.locator('button.mb-source-material-trigger').first(),pin.paper.pages,pin.paper.regions,'question');
  await frame.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();const reveal=frame.locator('.mb-scheme-reveal');await reveal.waitFor();
  const schemePages=[pin.page,...c.rubric.schemePages.filter(p=>p!==pin.page)],schemeRegions=[{p:pin.page,r:pin.region},...pin.supportRegions];
  await readSource(reveal.locator('button.mb-source-material-trigger').first(),schemePages,schemeRegions,'answer');
  await reveal.screenshot({path:resolve(dest,c.id+'-complete-reveal.png'),animations:'disabled'});
  const text=(await reveal.innerText()).replace(/\s+/g,' ');for(const note of [...c.rubric.taskRequirements,...c.rubric.guidance,c.rubric.markingGuideNote])assert.ok(text.includes(note.replace(/\s+/g,' ')),c.id+' guidance retained');
  results.push({id:c.id,width,theme,questionPages:pin.paper.pages,questionRegions:pin.paper.regions.length,answerFirst:pin.page,schemePages,schemeRegions:schemeRegions.length,zoom:width<860?200:100,scope:'Original question and complete answers/allocation; scoring unchanged and not graded'});console.log('BUSINESS_SOURCE',c.id,width,theme);
 }
 assert.deepEqual(errors,[]);assert.deepEqual(writes,[]);
}catch(e){errors.push(e.stack);if(page)await page.screenshot({path:resolve(dest,'failure.png'),animations:'disabled'});throw e;}
finally{await writeFile(resolve(dest,'business-browser.json'),JSON.stringify({activeCard,results,errors,writes,serverOutput},null,2)+'\n');await browser.close();server.kill('SIGTERM');}
