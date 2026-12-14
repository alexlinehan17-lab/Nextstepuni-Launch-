// usage: node shots.cjs <label> <port>
const { chromium } = require('/Users/alexlinehan/Documents/Nextstepuni-Launch-Film-20261111/film/node_modules/playwright-core');
const label = process.argv[2]; const port = process.argv[3];
const out = '/private/tmp/claude-501/s/308413058962/scratchpad/shots';
const sizes = { laptop: { width: 1440, height: 900, preview: 'desktop' }, phone: { width: 390, height: 844, preview: 'mobile' } };
(async () => {
  const browser = await chromium.launch({ headless: true });
  const report = [];
  for (const [device, size] of Object.entries(sizes)) {
    for (const tool of ['paper-trail', 'topic-atlas', 'diagram-vault']) {
      const ctx = await browser.newContext({ viewport: { width: size.width, height: size.height }, deviceScaleFactor: 1 });
      const page = await ctx.newPage();
      const errors = [];
      page.on('pageerror', e => errors.push(String(e).slice(0, 200)));
      await page.goto(`http://127.0.0.1:${port}/sf-shot.html?tool=${tool}&preview=${size.preview}`, { waitUntil: 'load' });
      const frame = page.frameLocator('iframe');
      await page.waitForTimeout(9000);
      await page.screenshot({ path: `${out}/${label}-${device}-${tool}.png` });
      const f = page.frames().find(fr => fr !== page.mainFrame());
      const text = f ? await f.evaluate(() => document.body.innerText) : '';
      report.push({ device, tool, chars: text.length, agEcon: /Agricultural Economics/i.test(text), techDrawing: /Technical Drawing/i.test(text), errors });
      if (tool === 'paper-trail' && f) {
        // the whole list: switch the scope to every subject when the control is there, then search
        const all = f.getByText(/^All subjects$|^All$|^Every subject$/i).first();
        if (await all.count()) { await all.click().catch(() => {}); await page.waitForTimeout(1500); }
        await page.screenshot({ path: `${out}/${label}-${device}-${tool}-all.png` });
        const text2 = await f.evaluate(() => document.body.innerText);
        report.push({ device, tool: tool + ' (all)', chars: text2.length, agEcon: /Agricultural Economics/i.test(text2), techDrawing: /Technical Drawing/i.test(text2), subjectsNamed: (text2.match(/\n[A-Z][^\n]{2,40}\n/g) || []).length });
        const box = f.locator('input[type="search"], input[type="text"]').first();
        if (await box.count()) {
          for (const q of ['agric', 'technical', 'ag econ']) {
            await box.fill(q); await page.waitForTimeout(900);
            const t = await f.evaluate(() => document.body.innerText);
            report.push({ device, tool: `search "${q}"`, agEcon: /Agricultural Economics/i.test(t), techDrawing: /Technical Drawing/i.test(t), agSci: /Agricultural Science/i.test(t), techGraphics: /Technical Graphics|Technology/i.test(t) });
            if (q === 'agric') await page.screenshot({ path: `${out}/${label}-${device}-${tool}-search.png` });
          }
        }
      }
      await ctx.close();
    }
  }
  await browser.close();
  console.log(JSON.stringify(report, null, 1));
})();
