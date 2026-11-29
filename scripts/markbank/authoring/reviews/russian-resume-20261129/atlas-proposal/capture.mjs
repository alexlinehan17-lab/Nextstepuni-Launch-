import fs from 'node:fs/promises';
import path from 'node:path';
const {chromium}=await import(process.env.PLAYWRIGHT_CORE);
const here='scripts/markbank/authoring/reviews/russian-resume-20261129/atlas-proposal';
const out=path.join(here,'screenshots');await fs.mkdir(out,{recursive:true});
const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});const results=[];
try{for(const width of [390,1440])for(const theme of ['light','dark']){
 const ctx=await browser.newContext({viewport:{width,height:900},colorScheme:theme,reducedMotion:'reduce'});
 await ctx.route('**/*',async route=>{
  const u=new URL(route.request().url());
  if(/examinations\.ie$/.test(u.hostname)||route.request().resourceType()==='media'||/\.(mp3|mp4|wav|m4a)(?:\?|$)/i.test(u.href))return route.abort();
  if(u.hostname==='firebasestorage.googleapis.com'){
   const m=decodeURIComponent(u.pathname).match(/\/papers\/lc\/russian\/(\d+)\/(paper|scheme)\/LC099([AG])LP(000|A00)[BE]V\.pdf$/);
   if(m){const[,y,kind,l,c]=m;const s=l==='A'?'hl':'ol'; const f=kind==='scheme'?`examiner-reports/russian/schemes/${y}-${s}.pdf`:`examiner-reports/russian/papers/${y}-${s}-${c}-paper.pdf`;return route.fulfill({status:200,contentType:'application/pdf',headers:{'access-control-allow-origin':'*'},body:await fs.readFile(f)});}
  }return route.continue();
 });
 const page=await ctx.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 for(const mode of ['card','atlas']){
  await page.goto(`http://127.0.0.1:5739/${here}/review.html?mode=${mode}&theme=${theme}`,{timeout:180000});
  await page.waitForFunction(()=>window.proof,{timeout:180000});
  if(mode==='card')await page.getByRole('button',{name:'Reveal the marking scheme',exact:true}).waitFor();
  else await page.locator('canvas').first().waitFor({state:'visible',timeout:60000});
  await page.evaluate(()=>document.fonts.ready);
  await page.screenshot({path:path.join(out,`${mode}-${width}-${theme}.jpg`),type:'jpeg',quality:75,fullPage:false});
  results.push({mode,width,theme,...await page.evaluate(()=>window.proof),errors:[...errors]});
  console.log(mode,width,theme,JSON.stringify(results.at(-1)));
 }
 await ctx.close();
}}finally{await browser.close();await fs.writeFile(path.join(out,'results.json'),JSON.stringify(results,null,2)+'\n');}
