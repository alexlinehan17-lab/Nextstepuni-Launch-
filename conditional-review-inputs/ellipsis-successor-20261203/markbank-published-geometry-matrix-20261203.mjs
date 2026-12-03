import assert from 'node:assert/strict';
import { chromium } from '/tmp/markbank-published-browser-20261203/node_modules/playwright/index.mjs';
import { spawn } from 'node:child_process';
import { writeFile, readFile, mkdir } from 'node:fs/promises';
import { inspectPaneGeometry, assertPaneGeometry } from '/Users/alexlinehan/Nextstepuni-MarkBank-Embedded-Solution-Design-QA-20261203/conditional-review-inputs/assert-pane-geometry.mjs';
const qa='/Users/alexlinehan/Nextstepuni-MarkBank-Embedded-Solution-Design-QA-20261203';
const out='/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/published-allocations-2011-20261203/geometry-matrix';
await mkdir(out,{recursive:true});
const cards=JSON.parse(await readFile(qa+'/conditional-review-inputs/cards.json'));
const server=spawn(process.execPath,['node_modules/vite/bin/vite.js','--host','127.0.0.1','--port','5343','--strictPort'],{stdio:['ignore','pipe','pipe']});
let log='',browser,page,frame;const results=[];
for(const s of [server.stdout,server.stderr])s.on('data',d=>log+=d);
try{
 for(let i=0;i<60;i++){let ok=false;try{ok=(await fetch('http://127.0.0.1:5343/conditional-assessment-review.html')).ok}catch{}if(ok)break;await new Promise(r=>setTimeout(r,500))}
 browser=await chromium.launch({channel:'chrome',headless:true,timeout:20000});
 page=await browser.newPage({reducedMotion:'reduce'});
 await page.route('http://127.0.0.1:5343/__frame?*',route=>{const q=new URL(route.request().url()).searchParams;return route.fulfill({contentType:'text/html',body:`<!doctype html><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style><iframe data-app-preview="${q.get('device')}" src="/conditional-assessment-review.html?${q}"></iframe>`})});
 for(const width of [390,1280])for(const theme of ['light','dark'])for(const card of cards)for(const flow of ['normal','study']){
  await page.setViewportSize({width,height:width===390?844:900});
  await page.goto('http://127.0.0.1:5343/__frame?'+new URLSearchParams({card:card.id,theme,flow,device:width===390?'mobile':'desktop'}));
  frame=await(await page.locator('iframe').elementHandle()).contentFrame();
  await frame.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();await frame.evaluate(()=>document.fonts.ready);
  const states=[];
  for(const state of ['untouched','full']){
   if(state==='full'){const groups=frame.getByRole('group',{name:/^Marks for .* published allocation/});for(let i=0;i<card.rows[0].parts.length;i++)await groups.nth(i).getByRole('button').last().click()}
   const panes=[];for(const selector of ['.mb-session-workspace','[data-testid="mark-bank-question-pane"]','.mb-scheme-pane']){const dim=await frame.locator(selector).evaluate(inspectPaneGeometry);assertPaneGeometry(dim,selector,`${card.id}/${width}/${theme}/${flow}/${state}`);panes.push({selector,dim})}
   states.push({state,panes});
  }
  results.push({card:card.id,width,theme,flow,states});
  if(card.year===2010&&theme==='light'&&flow==='normal'){await frame.locator('.mb-session-workspace').evaluate(e=>e.scrollTop=e.scrollHeight);await page.screenshot({path:out+`/actual-${width}-bottom.png`})}
 }
 const name=frame.locator('.mb-criterion-name').first();await name.evaluate(e=>{e.style.whiteSpace='nowrap'});
 const negative=await frame.locator('.mb-scheme-pane').evaluate(inspectPaneGeometry);
 assert.throws(()=>assertPaneGeometry(negative,'.mb-scheme-pane','negative original-guidance clipping'));
 await writeFile(out+'/results.json',JSON.stringify({status:'PASS_GEOMETRY_ONLY_NOT_WHOLE_VISUAL_ACCEPTANCE',cases:results.length,states:80,results,negativeGuidanceOverflowRejected:true,negative},null,2)+'\n');
 console.log('PASS 40 cases / 80 untouched and selected states; deliberate original-guidance overflow rejected');
}catch(error){if(page)await page.screenshot({path:out+'/failure.png'}).catch(()=>{});await writeFile(out+'/failure.txt',error.stack);throw error}
finally{await writeFile(out+'/server.log',log);await browser?.close();server.kill('SIGTERM')}
