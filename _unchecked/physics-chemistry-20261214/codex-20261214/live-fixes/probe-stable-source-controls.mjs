#!/usr/bin/env node
/**
 * One card screen, step by step, in headless Chrome (the capture harness's probe, copied 29 Nov 2026 from
 * ~/NextStepUni-MarkBank-Audit-Decisions-20261129/work/probe3.mjs, with the figure serving made exact).
 *
 *   node probe.mjs '<app address>' --origin http://127.0.0.1:5771 --root <worktree> --mode desktop --w 1280 --h 800 \
 *        --do 'wait=Reveal' --do settle --do 'full=/path/q.png' --do 'openshot=/path/o.png' --do 'click=Reveal the marking scheme' ...
 *
 * Two things the plain probe does not do:
 *  1. /exam-figures/... (a card's printed-question picture) is answered from the build's own commit: the file in
 *     <root>/public if it is checked out, else `git show HEAD:public/exam-figures/...` from <root> (the worktrees
 *     here are sparse and leave that 2 GB folder out), else the live site's copy. So a picture is always the one
 *     that build would serve, and nothing is written anywhere.
 *  2. openshot=<file>: if the card has an attached-page button, press it, wait for the page, photograph what is
 *     on screen, close with Escape. With no such button it does nothing (Escape on a bare card opens
 *     "Leave session?").
 * Steps otherwise as the harness probe: dump | text[=n] | metrics | click=<text> | exact=<text> | sel=<css> |
 * aria=<label> | wait=<text> | sleep=<ms> | scroll=<y> | key=<Key> | type=<text> | eval=<js> | settle |
 * show=<text> | shot=<file> | full=<file> | whole=<file> (full, with every inner pane grown to its end).
 */
import { launchChrome, Session } from 'file:///Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/tools/card-photos/harness/lib.mjs';
import { existsSync, readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';

const LIVE = 'https://nextstepuni.com';
const TYPES = { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', svg: 'image/svg+xml', gif: 'image/gif' };

const args = process.argv.slice(2);
const src = args[0];
const opt = { theme: 'light', mode: 'mobile', w: '390', h: '844', demo: '1', seed: '{}', origin: 'http://127.0.0.1:5771', root: '', clock: '0' };
const steps = [];
for (let i = 1; i < args.length; i += 1) {
  if (args[i] === '--do') steps.push(args[++i]);
  else if (args[i].startsWith('--')) opt[args[i].slice(2)] = args[++i];
}

function figure(path) {
  if (opt.root) {
    const file = opt.root + '/public' + path;
    if (existsSync(file)) return { body: readFileSync(file), from: 'file' };
    try {
      return { body: execFileSync('git', ['-C', opt.root, 'show', `HEAD:public${path}`], { maxBuffer: 64 * 1024 * 1024, stdio: ['ignore', 'pipe', 'ignore'] }), from: 'git' };
    } catch { /* not in this commit */ }
  }
  return null;
}

// The whole card, every pane to its end. On a laptop the card is two panes that each scroll inside a sheet sized
// from the screen height, which the harness's whole-length shot does not follow (it grows the frame only for one
// wide scroller). So first grow the frame by the tallest pane's hidden part, until no pane hides anything, then
// take the harness's whole-length shot, then put the frame back.
const INNER = `(() => { const main = __cap.scroller().el; let m = 0; for (const el of document.querySelectorAll('body *')) { const extra = el.scrollHeight - el.clientHeight; if (extra < 8 || el === main) continue; const cs = getComputedStyle(el); if (!/(auto|scroll)/.test(cs.overflowY)) continue; const r = el.getBoundingClientRect(); if (r.height < 120 || r.width < 200 || !__cap.visible(el)) continue; m = Math.max(m, extra); } return Math.round(m); })()`;
async function shootWhole(file) {
  const original = s.height;
  const resize = h => s.hostEval(`(() => { const f = document.getElementById('f'); f.height = '${h}'; f.style.height = '${h}px'; return true; })()`);
  const grown = [];
  for (let pass = 0; pass < 4; pass += 1) {
    const extra = await s.eval(INNER);
    if (extra <= 8) break;
    s.height += extra; grown.push(extra);
    await resize(s.height); await s.setMetrics(s.viewScale); await s.sleep(700);
  }
  const out = await s.shootFull(file);
  if (grown.length) { s.height = original; await resize(original); await s.setMetrics(s.viewScale); await s.sleep(500); }
  return { ...out, panesGrownBy: grown };
}

const chrome = await launchChrome();
const s = new Session(chrome.cdp, { width: Number(opt.w), height: Number(opt.h), mode: opt.mode, theme: opt.theme, demo: opt.demo !== '0', seed: JSON.parse(opt.seed), origin: opt.origin, clock: opt.clock === '1', log: console.log });
const served = { file: 0, git: 0, live: 0, missing: 0 };
let code = 0;
try {
  await s.open();
  chrome.cdp.on(async msg => {
    if (msg.sessionId !== s.sessionId || msg.method !== 'Fetch.requestPaused') return;
    const { requestId, request } = msg.params;
    try {
      const path = decodeURIComponent(new URL(request.url).pathname);
      const ext = (path.split('.').pop() || '').toLowerCase();
      let hit = figure(path);
      if (!hit) {
        const r = await fetch(LIVE + path.split('/').map(encodeURIComponent).join('/'));
        if (r.ok) hit = { body: Buffer.from(await r.arrayBuffer()), from: 'live' };
      }
      if (hit) {
        served[hit.from] += 1;
        await s.send('Fetch.fulfillRequest', { requestId, responseCode: 200, responseHeaders: [{ name: 'Content-Type', value: TYPES[ext] || 'application/octet-stream' }, { name: 'Cache-Control', value: 'no-store' }], body: hit.body.toString('base64') });
      } else { served.missing += 1; await s.send('Fetch.continueRequest', { requestId }); }
    } catch { served.missing += 1; try { await s.send('Fetch.continueRequest', { requestId }); } catch { /* gone */ } }
  });
  await s.send('Fetch.enable', { patterns: [{ urlPattern: '*/exam-figures/*', requestStage: 'Request' }] });
  await s.goto(src);
  await s.settle({ extra: 1500 });
  // The initial render and open PDF readers retain the normal network settle.
  // Later local control states wait for fonts, visible images and stable layout
  // rather than unrelated network activity. Uses the same screenshot methods.
  const normalSettle = s.settle.bind(s);
  s.settle = async (options = {}) => {
    if (await s.exists('.mb-source-reader-dialog')) return normalSettle(options);
    await s.eval('document.fonts.ready.then(() => true)');
    await s.wait('[...document.images].filter(i => __cap.visible(i)).every(i => i.complete && i.naturalWidth > 0)',
      { timeout: 10000, poll: 100, label: 'visible source images completely loaded' });
    await s.eval('__cap.finishMotion()');
    await s.eval(`(async () => {
      const sample = () => [...document.querySelectorAll('body, .mb-session-workspace, .mb-criterion, .mb-mark-btn, img')]
        .filter(e => e.tagName === 'BODY' || __cap.visible(e))
        .map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height].map(v => Math.round(v * 10)); });
      let previous = '', stable = 0;
      for (let i = 0; i < 50; i++) {
        await new Promise(resolve => requestAnimationFrame(() => setTimeout(resolve, 50)));
        const current = JSON.stringify(sample());
        stable = current === previous ? stable + 1 : 0;
        if (stable >= 3) return true;
        previous = current;
      }
      throw Error('Control layout did not stabilise');
    })()`);
    await s.sleep(Math.min(options.extra ?? 200, 500));
  };
  for (const step of steps) {
    const cut = step.indexOf('=');
    const name = cut < 0 ? step : step.slice(0, cut);
    const value = cut < 0 ? '' : step.slice(cut + 1);
    if (name === 'dump') console.log((await s.dump(Number(value) || 150)).join('\n'));
    else if (name === 'text') console.log('TEXT ' + await s.text(Number(value) || 2500));
    else if (name === 'metrics') console.log(JSON.stringify(await s.metrics()));
    else if (name === 'click') await s.click({ text: value });
    else if (name === 'exact') await s.click({ text: value, exact: true });
    else if (name === 'tryclick') console.log('TRYCLICK ' + JSON.stringify(Boolean(await s.click({ text: value }, { optional: true }))));
    else if (name === 'sel') await s.click(value);
    else if (name === 'aria') await s.click({ aria: value });
    else if (name === 'wait') await s.waitText(value);
    else if (name === 'sleep') await s.sleep(Number(value));
    else if (name === 'scroll') console.log('scrollTop', await s.scrollTo(Number(value)));
    else if (name === 'key') await s.key(value);
    else if (name === 'type') await s.type(value);
    else if (name === 'eval') console.log('EVAL ' + JSON.stringify(await s.eval(value)));
    else if (name === 'settle') await s.settle();
    else if (name === 'show') await s.show({ text: value }, 'center');
    else if (name === 'shot') { await s.settle({ extra: 400 }); console.log(JSON.stringify(await s.shootViewport(value))); }
    else if (name === 'full') { await s.settle({ extra: 400 }); console.log(JSON.stringify(await s.shootFull(value))); }
    else if (name === 'whole') { await s.settle({ extra: 400 }); console.log(JSON.stringify(await shootWhole(value))); }
    else if (name === 'openshot') {
      const t = await s.eval("(()=>{const b=[...document.querySelectorAll('.mb-source-material-trigger, .mb-printed-source-enlarge')];const t=b.map(x=>x.innerText.replace(/\\s+/g,' ').trim());if(b[0]){b[0].scrollIntoView({block:'center'});b[0].click();}return {triggers:t.length,titles:t};})()");
      console.log('OPEN ' + JSON.stringify(t));
      if (t && t.triggers > 0) {
        await s.sleep(4500); await s.settle(); await s.settle({ extra: 400 });
        console.log(JSON.stringify(await s.shootViewport(value)));
        // Where the reader landed: which page of how many, and how far down it is scrolled.
        console.log('READER ' + JSON.stringify(await s.eval("(()=>{const d=document.querySelector('.mb-source-reader-dialog');if(!d)return null;const cur=d.querySelector('.mb-source-reader-dots [aria-current=page]');const track=d.querySelector('.mb-source-reader-track');const i=track&&track.clientWidth?Math.round(track.scrollLeft/track.clientWidth):0;const slide=d.querySelectorAll('.mb-source-reader-slide')[i];const pan=slide&&slide.querySelector('.mb-source-reader-page-pan');const cv=pan&&pan.querySelector('canvas');const meta=slide&&slide.querySelector('.mb-source-reader-page-meta');const tools=d.querySelector('.mb-source-reader-tools');return {dot:cur&&cur.getAttribute('aria-label'),slide:i,meta:meta?meta.innerText.replace(/\\s+/g,' '):null,scrollTop:pan?Math.round(pan.scrollTop):null,panHeight:pan?pan.clientHeight:null,pageHeight:cv?Math.round(cv.getBoundingClientRect().height):null,pageTopInPan:(cv&&pan)?Math.round(cv.getBoundingClientRect().top-pan.getBoundingClientRect().top+pan.scrollTop):null,zoomTools:tools?getComputedStyle(tools).display:'absent'};})()")));
        await s.key('Escape'); await s.sleep(800);
      }
    }
    else throw new Error(`Unknown step: ${step}`);
  }
  console.log('metrics', JSON.stringify(await s.metrics()));
  console.log('figures', JSON.stringify(served));
  if (s.errors.length) console.log('page errors:', [...new Set(s.errors)].slice(0, 8));
  if (s.blocked.length) console.log('blocked requests:', [...new Set(s.blocked)].slice(0, 8));
} catch (error) {
  console.log('PROBE FAILED ' + String(error && error.message || error).slice(0, 400));
  code = 1;
} finally {
  await s.close();
  await chrome.close();
}
process.exit(code);
