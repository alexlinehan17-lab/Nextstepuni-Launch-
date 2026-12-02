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
const all=[...JSON.parse(await readFile('scripts/markbank/authored/lcvp.json','utf8')),...JSON.parse(await readFile('scripts/markbank/authored/russian-reviewed.json','utf8')),...JSON.parse(await readFile('scripts/markbank/authored/arabic.json','utf8'))];
const requested=['lcvp-2010-cl-c6b','lcvp-2024-cl-b3iii-2'];
const reviewIds=requested;
const cards=reviewIds.map(id=>{const c=all.find(c=>c.id===id);assert.ok(c,id);return c;});
const server=spawn(process.execPath,['node_modules/vite/bin/vite.js','--host','127.0.0.1','--port','5271','--strictPort'],{stdio:['ignore','pipe','pipe']});
let serverOutput='';for(const s of [server.stdout,server.stderr])s.on('data',d=>serverOutput=(serverOutput+d).slice(-6000));
const browser=await chromium.launch({headless:true}),results=[],errors=[],writes=[];let page,activeCard;
try{
 for(let n=0;n<100;n++){try{if((await fetch('http://127.0.0.1:5271')).ok)break;}catch{}await new Promise(r=>setTimeout(r,500));}
 page=await browser.newPage({viewport:{width,height:1000},reducedMotion:'reduce'});page.setDefaultTimeout(45000);
 page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(r.url()))writes.push(r.url());});
 // Deliberate failure of the real Russian card's source tests the shared guard;
 // it is not evidence that the official recording is permanently unavailable.
 await page.route(/LC099ZLP017EV\.mp3/,route=>route.abort('failed'));
 await page.route('http://127.0.0.1:5271/__serving-assessment?*',route=>{
  const c=cards.find(c=>c.id===new URL(route.request().url()).searchParams.get('id'));assert.ok(c);
  const q=new URLSearchParams({view:'innovation-zone',tool:'mark-bank',mbsubject:c.subjectId,mblevel:c.level,cards:c.id});
  return route.fulfill({contentType:'text/html',body:`<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe src="/?${q.toString().replaceAll('&','&amp;')}" data-demo-account="true" data-app-preview="desktop"></iframe></body></html>`});
 });
 for(const c of cards){
  activeCard=c.id;await page.goto('http://127.0.0.1:5271/__serving-assessment?id='+encodeURIComponent(c.id));
  const frame=await(await page.locator('iframe').elementHandle()).contentFrame();await frame.getByTestId('mark-bank-question-pane').waitFor();await frame.evaluate(dark=>document.documentElement.classList.toggle('dark',dark),theme==='dark');
  const result={id:c.id,width,theme};
  if(c.subjectId==='arabic'){
   await frame.locator('button.mb-source-material-trigger').first().click();const dialog=frame.locator('.mb-source-reader-dialog');await dialog.waitFor();
   // The existing reader exposes zoom below 860px; desktop uses the full-width
   // original. Check actual controls without injecting CSS or state.
   const sourceScale=width<860?'200':'100';
   if(width<860){
    for(let n=0;n<4;n++)await dialog.getByRole('button',{name:'Zoom in',exact:true}).click();
    await dialog.getByText('200%',{exact:true}).waitFor();
   }else{
    assert.equal(await dialog.getByRole('button',{name:'Zoom in',exact:true}).count(),0);
    assert.equal(await dialog.locator('.mb-source-reader-paper').first().evaluate(el=>el.style.width),'100%');
   }
   for(let index=0;index<c.sourceMaterial.pages.length;index++){
    if(c.sourceMaterial.pages.length>1)await dialog.getByRole('button',{name:`Go to source page ${index+1}`,exact:true}).click();
    await dialog.locator('.mb-source-reader-track').evaluate(async(el,index)=>{for(let n=0;n<200;n++){if(Math.abs(el.scrollLeft-index*el.clientWidth)<=1)return;await new Promise(r=>setTimeout(r,25));}throw new Error('Reader page did not settle');},index);
    const slide=dialog.locator('.mb-source-reader-slide').nth(index),expected=c.sourceMaterial.regions?.filter(r=>r.p===c.sourceMaterial.pages[index]).length||1;
    await slide.evaluate(async(el,count)=>{for(let n=0;n<150;n++){const cs=[...el.querySelectorAll('canvas')];if(cs.length===count&&cs.every(c=>c.width>0&&c.height>0))return;await new Promise(r=>setTimeout(r,50));}throw new Error('All source regions must render');},expected);
    const pan=slide.locator('.mb-source-reader-page-pan');
    for(const edge of ['left','right']){
     const geo=await pan.evaluate((el,edge)=>{el.scrollLeft=edge==='left'?0:el.scrollWidth;el.scrollTop=0;return{x:el.scrollLeft,w:el.clientWidth,total:el.scrollWidth};},edge);
     assert.ok(edge==='left'?geo.x<=1:geo.x+geo.w>=geo.total-2);await page.screenshot({path:resolve(dest,`${c.id}-page-${index}-${sourceScale}-${edge}.png`),animations:'disabled'});
    }
    await pan.evaluate(el=>{el.scrollTop=el.scrollHeight;});await page.screenshot({path:resolve(dest,`${c.id}-page-${index}-${sourceScale}-bottom.png`),animations:'disabled'});
   }
   result.sourceZoom=`${sourceScale}%, every page/region, left/right/bottom`;await dialog.locator('button.mb-source-reader-close').click();
  }else if(c.subjectId==='lcvp'||c.subjectId==='link-modules'){
   await frame.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();
   const reveal=frame.locator('.mb-scheme-reveal');await reveal.waitFor();
   const visible=(await reveal.innerText()).replace(/\s+/g,' ');
   const grouped=c.rows.filter(r=>r.kind==='criterion'&&r.parts?.length);assert.ok(grouped.length);for(const row of grouped)assert.ok(await reveal.getByText(`${row.marks}m available`,{exact:true}).count()>0);assert.equal(await reveal.getByText(/^0m of \d+m$/).count(),0);
   for(const row of c.rows){if(row.contextNote)assert.ok(visible.includes(row.contextNote.replace(/\s+/g,' ')),c.id+' complete guidance: '+row.id);}
   for(const internal of ['Retain every original model','through2then1response slots','scope the fixed notice','Automatic historical-award support is a separate follow-up','the second says they','third-reader validation','awaits adjudication','Preserve all seven','Preserve the numeric'])assert.ok(!visible.includes(internal));
   await reveal.evaluate(el=>{for(let p=el;p;p=p.parentElement){if(p.scrollHeight>p.clientHeight+1&&/auto|scroll/.test(getComputedStyle(p).overflowY))p.scrollTop=0;}});
   await frame.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await page.waitForTimeout(200);
   await page.screenshot({path:resolve(dest,c.id+'-guidance-viewport-top.png'),animations:'disabled'});
   const notes=c.rows.filter(r=>r.contextNote);if(notes.length)await frame.getByText(notes.at(-1).contextNote,{exact:true}).last().scrollIntoViewIfNeeded();
   await frame.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await page.waitForTimeout(200);
   await page.screenshot({path:resolve(dest,c.id+'-guidance-viewport-bottom.png'),animations:'disabled'});
   await reveal.screenshot({path:resolve(dest,c.id+'-complete-guidance.png'),animations:'disabled'});
   result.guidance={completeNotes:notes.length,unscored:c.tariffModel.kind==='questionTotal',marks:c.totalMarks};
   const zero=frame.getByRole('button',{name:/^Award 0 marks for /}).first();await zero.scrollIntoViewIfNeeded();
   assert.ok(await zero.isVisible());assert.ok(await zero.isEnabled());assert.equal(await zero.getAttribute('aria-pressed'),'false');
   await zero.click();assert.equal(await zero.getAttribute('aria-pressed'),'true');
   assert.ok(await reveal.getByText(/^0m of \d+m$/).count()>0);result.groupHeader='Available until a valid explicit award; explicit zero displayed only after selection';
   const geometry=await zero.evaluate(el=>({width:el.getBoundingClientRect().width,height:el.getBoundingClientRect().height,opacity:getComputedStyle(el).opacity,visibility:getComputedStyle(el).visibility}));
   assert.ok(geometry.width>=30&&geometry.height>=30);assert.equal(geometry.opacity,'1');assert.equal(geometry.visibility,'visible');
   await frame.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await page.waitForTimeout(200);
   await page.screenshot({path:resolve(dest,c.id+'-explicit-zero-viewport.png'),animations:'disabled'});result.numericControl={state:'explicit zero, unselected beforehand',geometry};

  }else if(c.id==='ru-2010-hl-l1-1-i'){
   await frame.getByText('The required recording is unavailable.',{exact:false}).waitFor();
   assert.equal(await frame.locator('button.mb-source-material-trigger').count(),1);
   await frame.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();await frame.locator('.mb-scheme-reveal').waitFor();
   assert.equal(await frame.getByRole('button',{name:'Got it',exact:true}).count(),0);assert.ok(await frame.getByRole('button',{name:'Skip question',exact:true}).isEnabled());
   await page.screenshot({path:resolve(dest,c.id+'-injected-source-failure.png'),animations:'disabled'});result.injectedFailure='Guidance and safe question reader remain; grade absent; Skip available; no attempt saved.';
  }else if(c.videoMaterial){
   const video=frame.locator('video');await video.waitFor();await frame.waitForFunction(()=>{const v=document.querySelector('video');return v&&v.readyState>=3&&v.duration>280;},{},{timeout:90000});
   result.video=await video.evaluate(v=>({src:v.currentSrc,duration:v.duration,width:v.videoWidth,height:v.videoHeight}));assert.ok(result.video.src.startsWith('https://firebasestorage.googleapis.com/'));
   await frame.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();await frame.getByRole('button',{name:'Got it',exact:true}).waitFor();
   await video.evaluate(v=>v.dispatchEvent(new Event('error')));await frame.getByText('The required recording is unavailable.',{exact:false}).waitFor();assert.equal(await frame.getByRole('button',{name:'Got it',exact:true}).count(),0);
   await page.screenshot({path:resolve(dest,c.id+'-injected-video-failure.png'),animations:'disabled'});
   await frame.getByRole('button',{name:'Retry video',exact:true}).click();await frame.getByRole('button',{name:'Got it',exact:true}).waitFor({timeout:90000});await page.screenshot({path:resolve(dest,c.id+'-recovered-video.png'),animations:'disabled'});result.videoRecovery='Actual hosted original loads; injected error hides grade; retry restores grade. No grading click or write.';
  }else{
   await frame.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();await frame.locator('.mb-scheme-reveal').waitFor();
   const row=c.rows.find(r=>r.kind==='anyN'&&r.openList);assert.ok(row);const picks=[];
   for(let n=1;n<=row.group.claimMax;n++){const name=n===2?row.group.options[0]:`Other valid answer ${n===1?1:n-1}`;await frame.getByRole('button',{name,exact:true}).click();picks.push(name);}
   assert.ok(await frame.getByRole('button',{name:`Other valid answer ${row.group.claimMax}`,exact:true}).isDisabled());assert.ok(await frame.getByRole('button',{name:row.group.options[1],exact:true}).isDisabled());
   await frame.getByText(`You claimed ${c.totalMarks} of ${c.totalMarks} marks`,{exact:false}).waitFor();await page.screenshot({path:resolve(dest,c.id+'-mixed-published-and-other.png'),animations:'disabled'});result.openAnswers={picks,cap:row.group.claimMax,marks:c.totalMarks};
  }
  results.push(result);console.log('ASSESSMENT',c.id,width,theme);
 }
 assert.deepEqual(errors,[]);assert.deepEqual(writes,[]);
}catch(e){errors.push(e.stack);if(page)await page.screenshot({path:resolve(dest,'failure.png'),animations:'disabled'});throw e;}
finally{await writeFile(resolve(dest,'assessment-browser.json'),JSON.stringify({activeCard,results,errors,writes,serverOutput},null,2)+'\n');await browser.close();server.kill('SIGTERM');}
