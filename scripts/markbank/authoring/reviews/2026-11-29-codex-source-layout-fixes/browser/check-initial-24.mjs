import fs from 'node:fs/promises';
import path from 'node:path';
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const out = process.env.SOURCE_LAYOUT_OUTPUT;
if (!out) throw new Error('Output directory required');
const cards = JSON.parse(await fs.readFile(path.join(out, 'cards.json'), 'utf8'));
const browser = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true });
const results = [], errors = [], blocked = [];
const normalize = s => s.replace(/\s+/g, ' ').trim();
try {
  for (const [width, height] of [[390,844],[1440,900]]) for (const theme of ['light','dark']) {
    const context = await browser.newContext({viewport:{width,height}, colorScheme:theme, reducedMotion:'reduce'});
    await context.route('**/*', async route => {
      const request = route.request(), url = new URL(request.url());
      if (/examinations\.ie$/.test(url.hostname) || request.resourceType()==='media' || /\.(mp3|mp4|wav|m4a)(?:\?|$)/i.test(url.href)) {
        blocked.push(url.href); await route.abort(); return;
      }
      await route.continue();
    });
    const page = await context.newPage();
    page.on('pageerror', error => errors.push(error.message));
    for (const card of cards) {
      const result={id:card.id,width,height,theme};
      try {
        await page.goto(`http://127.0.0.1:5743/tmp/russian-release/source-layout-20261129/review.html?card=${encodeURIComponent(card.id)}&theme=${theme}`,{timeout:180000});
        const reveal=page.getByRole('button',{name:'Reveal the marking scheme',exact:true});
        await reveal.waitFor({timeout:180000});
        await page.evaluate(()=>document.fonts.ready);
        await page.evaluate(()=>{ for(const a of document.getAnimations()) if(Number.isFinite(a.effect?.getComputedTiming().endTime)) a.finish(); });
        const question=page.getByTestId('mark-bank-question-text');
        await question.scrollIntoViewIfNeeded();
        await page.waitForFunction(()=>{
          let e=document.querySelector('[data-testid="mark-bank-question-text"]');
          if(!e)return false;
          for(;e;e=e.parentElement){const s=getComputedStyle(e);if(Number(s.opacity)<.99||s.visibility!=='visible')return false;}
          return true;
        });
        const actual=await question.innerText();
        if(normalize(actual)!==normalize(card.questionText))throw new Error('Rendered question differs from prepared source text');
        if(/[\uE000-\uF8FF]/u.test(actual))throw new Error('Private-use symbol remains');
        if(card.id==='ru-2010-hl-gw' && [...actual].filter(c=>c==='➢').length!==11)throw new Error('Expected eleven Unicode arrowheads');
        result.questionExact=true;
        result.horizontalOverflow=await page.evaluate(()=>{const e=document.querySelector('.mb-paper-session');return e?e.scrollWidth>e.clientWidth+1:document.documentElement.scrollWidth>innerWidth+1;});
        if(result.horizontalOverflow)throw new Error('Horizontal overflow');
        result.screenshot=`${card.id}-${width}-${theme}-question.png`;
        await question.screenshot({path:path.join(out,result.screenshot),animations:'disabled'});
        await reveal.click();
        await page.getByRole('button',{name:'Got it',exact:true}).waitFor();
        result.revealOpens=true;
        result.ok=true;
      } catch(error) {result.ok=false;result.error=String(error);}
      results.push(result);
    }
    await context.close();
  }
} finally {
  await browser.close();
  await fs.writeFile(path.join(out,'results.json'),JSON.stringify({at:new Date().toISOString(),scope:'Question text and reveal availability in the real current local SessionScreen; no scoring, filing, source-hosting or live-deployment claim.',results,errors,blocked,ok:results.length===cards.length*4&&results.every(r=>r.ok)&&errors.length===0},null,2)+'\n');
}
console.log(JSON.stringify({scenarios:results.length,passed:results.filter(r=>r.ok).length,pageErrors:errors.length}));
if(results.some(r=>!r.ok)||errors.length)process.exit(1);
