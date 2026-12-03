import { chromium } from '/tmp/markbank-published-browser-20261203/node_modules/playwright/index.mjs';
import { spawn } from 'node:child_process';
import { writeFile, mkdir } from 'node:fs/promises';
import assert from 'node:assert/strict';
import { inspectPaneGeometry, assertPaneGeometry } from '/Users/alexlinehan/Nextstepuni-MarkBank-Embedded-Solution-Design-QA-20261203/conditional-review-inputs/assert-pane-geometry.mjs';
const out='/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/published-allocations-2011-20261203/overflow-diagnostic';
await mkdir(out,{recursive:true});
const server=spawn(process.execPath,['node_modules/vite/bin/vite.js','--host','127.0.0.1','--port','5342','--strictPort'],{stdio:['ignore','pipe','pipe']});
let log='';for(const s of [server.stdout,server.stderr])s.on('data',d=>log+=d);
let browser;
try{
 for(let i=0;i<60;i++){let ok=false;try{ok=(await fetch('http://127.0.0.1:5342/conditional-assessment-review.html')).ok}catch{}if(ok)break;await new Promise(r=>setTimeout(r,500))}
 browser=await chromium.launch({channel:'chrome',headless:true,timeout:20000});
 const page=await browser.newPage({viewport:{width:1280,height:900},reducedMotion:'reduce'});
 await page.goto('http://127.0.0.1:5342/conditional-assessment-review.html?card=clas-2010-hl-t1iia&theme=light&flow=normal');
 await page.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click();
 await page.evaluate(()=>document.fonts.ready);
 await page.screenshot({path:out+'/top.png'});
 const result=await page.evaluate(()=>{
  const selectors=['.mb-session-workspace','[data-testid="mark-bank-question-pane"]','.mb-scheme-pane'];
  return selectors.map(selector=>{
   const el=document.querySelector(selector),r=el.getBoundingClientRect(),s=getComputedStyle(el);
   const beyond=[...el.querySelectorAll('*')].map(e=>{const b=e.getBoundingClientRect(),c=getComputedStyle(e);return {tag:e.tagName,cls:e.className,text:e.textContent.slice(0,90),left:b.left,right:b.right,width:b.width,client:e.clientWidth,scroll:e.scrollWidth,overflowX:c.overflowX,position:c.position,display:c.display,transform:c.transform}}).filter(x=>x.right>r.right+1||x.left<r.left-1);
   const overflowElements=[el,...el.querySelectorAll('*')].filter(e=>e.clientWidth>0&&e.scrollWidth>e.clientWidth+1).map(e=>({tag:e.tagName,cls:e.className,text:e.textContent.slice(0,120),client:e.clientWidth,scroll:e.scrollWidth,before:{content:getComputedStyle(e,'::before').content,width:getComputedStyle(e,'::before').width},after:{content:getComputedStyle(e,'::after').content,width:getComputedStyle(e,'::after').width}}));
   const textBeyond=[];const walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);
   while(walker.nextNode()){const n=walker.currentNode,range=document.createRange();range.selectNodeContents(n);for(const q of range.getClientRects()){if(q.right>r.right+1||q.left<r.left-1)textBeyond.push({text:n.textContent,cls:n.parentElement.className,left:q.left,right:q.right,top:q.top})}}
   return {selector,clientWidth:el.clientWidth,scrollWidth:el.scrollWidth,clientHeight:el.clientHeight,scrollHeight:el.scrollHeight,rect:{left:r.left,right:r.right,width:r.width},overflowX:s.overflowX,overflowY:s.overflowY,beyond,overflowElements,textBeyond};
  });
 });
 await writeFile(out+'/geometry.json',JSON.stringify(result,null,2)+'\n');
 await page.locator('.mb-session-workspace').evaluate(e=>e.scrollTop=e.scrollHeight);
 await page.screenshot({path:out+'/bottom.png'});
 const checks=[];
 for(const selector of ['.mb-session-workspace','[data-testid="mark-bank-question-pane"]','.mb-scheme-pane']){const dim=await page.locator(selector).evaluate(inspectPaneGeometry);assertPaneGeometry(dim,selector,'original');checks.push({selector,dim})}
 await page.locator('.mb-mark-buttons').first().evaluate(el=>{el.style.width='450px';el.style.flexWrap='nowrap'});
 const negative=await page.locator('.mb-scheme-pane').evaluate(inspectPaneGeometry);
 assert.throws(()=>assertPaneGeometry(negative,'.mb-scheme-pane','negative overflow control'));
 await writeFile(out+'/corrected-check-and-negative-control.json',JSON.stringify({checks,negativeRejected:true,negative},null,2)+'\n');
 console.log(JSON.stringify({checks:checks.map(({selector,dim})=>({selector,w:dim.w,sw:dim.sw,transparentHitOverhang:dim.transparentHitOverhang,visibleOverflows:dim.overflow.length})),negativeRejected:true}));
}finally{await writeFile(out+'/server.log',log);await browser?.close();server.kill('SIGTERM');}
