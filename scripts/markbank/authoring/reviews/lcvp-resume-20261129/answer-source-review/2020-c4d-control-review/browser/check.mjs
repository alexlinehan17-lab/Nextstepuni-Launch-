import fs from 'node:fs/promises';
import path from 'node:path';
const {chromium}=await import(process.env.PLAYWRIGHT_CORE);
const out=process.env.SOURCE_LAYOUT_OUTPUT;
const cards=JSON.parse(await fs.readFile(path.join(out,'cards.json'),'utf8'));
const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
const results=[],errors=[],blocked=[];
const norm=s=>s.replace(/\s+/g,' ').trim();
try{
 for(const [width,height] of [[390,844],[1440,900]])for(const theme of ['light','dark'])for(const variant of ['before','after']){
  const context=await browser.newContext({viewport:{width,height},colorScheme:theme,reducedMotion:'reduce'});
  await context.route('**/*',async route=>{const request=route.request(),url=new URL(request.url());if(/examinations\.ie$/.test(url.hostname)||request.resourceType()==='media'||/\.(mp3|mp4|wav|m4a)(?:\?|$)/i.test(url.href)){blocked.push(url.href);await route.abort();return;}await route.continue();});
  const page=await context.newPage();page.on('pageerror',e=>errors.push(e.message));
  const result={variant,width,height,theme};
  try{
   await page.goto(`http://127.0.0.1:5743/tmp/russian-release/lcvp-2020-numeric-controls-20261129/review.html?variant=${variant}&theme=${theme}`,{timeout:180000});
   await page.getByRole('button',{name:'Reveal the marking scheme',exact:true}).click({timeout:180000});
   await page.getByRole('button',{name:'Got it',exact:true}).waitFor();
   await page.evaluate(()=>document.fonts.ready);
   await page.evaluate(()=>{for(const a of document.getAnimations())if(Number.isFinite(a.effect?.getComputedTiming().endTime))a.finish();});
   result.rows=[];
   for(let i=0;i<3;i++){
    const row=page.getByRole('region',{name:`Marking criterion ${i+1}`,exact:true});
    const groups=row.getByRole('group');
    if(await groups.count()!==2)throw new Error('Expected two numeric components');
    const choices=[];
    for(let j=0;j<2;j++)choices.push(await groups.nth(j).getByRole('button').allTextContents());
    if(JSON.stringify(choices)!==JSON.stringify([['0','1'],['0','2']]))throw new Error('Changed score choices');
    if(norm(await row.locator(':scope > p').first().innerText())!==norm(cards[variant].rows[i].contextNote))throw new Error('Rendered guidance differs from exact prepared text');
    await groups.nth(0).getByRole('button',{name:/^Award 1 marks /}).click();
    await groups.nth(1).getByRole('button',{name:/^Award 2 marks /}).click();
    await row.getByText('3m of 3m',{exact:true}).waitFor();
    result.rows.push({criterion:i+1,choices,fullThreeMarks:true});
   }
   const first=page.getByRole('region',{name:'Marking criterion 1',exact:true});
   if(variant==='after'&&await page.getByText('Explanation',{exact:true}).count())throw new Error('Unprinted semantic label remains');
   result.horizontalOverflow=await page.evaluate(()=>{const e=document.querySelector('.mb-paper-session');return e?e.scrollWidth>e.clientWidth+1:document.documentElement.scrollWidth>innerWidth+1;});
   if(result.horizontalOverflow)throw new Error('Horizontal overflow');
   const controls=first.locator(':scope > div').last();await controls.scrollIntoViewIfNeeded();
   result.screenshot=`${variant}-${width}-${theme}-numeric-controls.png`;
   await controls.screenshot({path:path.join(out,result.screenshot),animations:'disabled'});
   if(width===1440&&theme==='light'){
    await first.scrollIntoViewIfNeeded();result.fullScreenshot=`${variant}-desktop-answer.png`;
    await page.screenshot({path:path.join(out,result.fullScreenshot),animations:'disabled'});
   }
   result.ok=true;
  }catch(e){result.ok=false;result.error=String(e);}
  results.push(result);await context.close();
 }
}finally{
 await browser.close();await fs.writeFile(path.join(out,'results.json'),JSON.stringify({at:new Date().toISOString(),results,errors,blocked,ok:results.length===8&&results.every(r=>r.ok)&&errors.length===0,scope:'Before/after source wording, numeric choices and manual full marks in the unchanged local component; no Atlas or production claim.'},null,2)+'\n');
}
console.log(JSON.stringify({scenarios:results.length,passed:results.filter(r=>r.ok).length,pageErrors:errors.length}));
if(results.some(r=>!r.ok)||errors.length)process.exit(1);
