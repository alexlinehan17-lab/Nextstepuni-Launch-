/* global document, window */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

// The app's existing localhost-only sample account. No real student, auth
// bypass on production, or production writes. Exercise the actual app UI.
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH).href);
const destination = resolve(process.env.SERVING_BROWSER_OUTPUT);
const inventory = JSON.parse(await readFile(resolve(destination, 'source.json'), 'utf8'));
// The historical inventory calls every part without playable audio written.
// Check it in full before deriving the two current practice counters.
async function currentWrittenCount(deck) {
  const model = JSON.parse(await readFile(resolve('data/atlasModel', deck.subjectId + '.json'), 'utf8'));
  const former = new Set(model.groups.filter(group => group.id === 'former').flatMap(group => group.topics));
  const archived = new Set();
  if (former.size) {
    for (const [, , , , , parts] of model.questions) {
      for (const [id, topics] of parts) {
        if (topics.length && topics.every(index => former.has(index))) archived.add(id);
      }
    }
  }
  const written = deck.cards.filter(card => !card.audio);
  assert.equal(written.length, deck.writtenCount, deck.subjectId + '/' + deck.level + ' full written inventory');
  const unavailable = new Set(deck.unpublishedRecordingIds);
  assert.equal(written.filter(card => unavailable.has(card.id)).length, deck.unpublishedRecordingIds.length,
    deck.subjectId + '/' + deck.level + ' each unavailable recording belongs to one non-audio part');
  return written.filter(card => !archived.has(card.id) && !unavailable.has(card.id)).length;
}

const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5271', '--strictPort'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverOutput = '';
for (const stream of [server.stdout, server.stderr]) stream.on('data', data => { serverOutput = (serverOutput + data).slice(-12000); });
const browser = await chromium.launch({ headless: true });
const results = [], errors = [], writes = [];
const origin = 'http://127.0.0.1:5271';
let page;
try {
  let ready = false;
  for (let attempt = 0; attempt < 100; attempt++) {
    try { ready = (await fetch(origin)).ok; } catch { /* Wait for the dev server. */ }
    if (ready) break;
    await new Promise(done => setTimeout(done, 500));
  }
  assert.ok(ready, serverOutput);
  // One browser page at a time, replaced when it stops answering and every 30 decks. A long run of fresh loads can
  // leave a page unresponsive (2 Dec 2026: the 74th deck stalled on a commit where it opened normally elsewhere).
  let frame, tour, library, practise;
  let viewport = { width: 1440, height: 1000 };
  // The local demo student needs the cycle and subject choices for this deck.
  // Change this browser's fixture response only. No account data is written.
  let cycle = 'senior';
  const cycleOf = deck => deck.subjectId.startsWith('jc-') ? 'junior' : deck.subjectId.startsWith('lca-') ? 'lca' : 'senior';
  async function inStudentCycle(route) {
    const headers = { ...route.request().headers() };
    delete headers['if-none-match']; // a 304 has no text to change
    const response = await route.fetch({ headers });
    const text = await response.text();
    // LCA is a senior cycle year group in the student profile.
    let changed = text.replace(/yearGroup: ['"]6th['"]/g, `yearGroup: '${cycle === 'junior' ? '3rd' : 'LCA2'}'`);
    if (changed === text) errors.push('the demo student year could not be changed');
    if (cycle === 'junior') {
      changed = changed.replace(/curriculumLevel: ['"]senior['"]/g, "curriculumLevel: 'junior'");
    } else {
      const courses = inventory.decks.filter(d => cycleOf(d) === 'lca').map(d =>
        ({ subjectName: d.title, level: d.level }));
      changed = changed.replace(/subjects: \[[^\]]*\]/, 'subjects: ' + JSON.stringify(courses));
    }
    await route.fulfill({ response, body: changed });
  }
  async function openPage() {
    if (page) await page.close().catch(() => {});
    page = await browser.newPage({ viewport, reducedMotion: 'reduce' });
    page.setDefaultTimeout(60000);
    if (cycle !== 'senior') await page.route(/\/data\/devStudent\.ts/, inStudentCycle);
    page.on('pageerror', error => errors.push(error.message));
    page.on('request', request => {
      if (/firestore\.googleapis\.com.*(?:Commit|Write|batchWrite)/i.test(request.url())) writes.push(request.url());
    });
  await page.route(`${origin}/__serving-review`, route => route.fulfill({ contentType: 'text/html', body: '<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;width:100%;height:100%}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><iframe src="/?view=innovation-zone&amp;tool=mark-bank" title="Mark Bank serving review" data-demo-account="true" data-app-preview="desktop"></iframe></body></html>' }));
    await page.goto(`${origin}/__serving-review`);
    frame = await (await page.locator('iframe').elementHandle()).contentFrame();
    await frame.locator('.mb-library').waitFor();
    tour = frame.getByRole('dialog', { name: 'Quick tour', exact: true });
    if (await tour.isVisible()) await tour.getByRole('button', { name: 'Skip', exact: true }).click();
    library = frame.locator('main.mb-library');
    practise = frame.getByRole('button', { name: /^Practise [\d,]+ questions?$/ });
  }
  await openPage();
  const labels = { higher:'Higher', ordinary:'Ordinary', foundation:'Foundation', common:'Common' };

  // The design system's Mark Bank (design/screens): one subject button whose menu offers only the student's own
  // subjects (Alex, 26 Nov 2026: "it should only show you your subjects, not every subject"), then All topics,
  // a strand's topics with the first populated one open beside them on a laptop, and "Practise N questions".
  // So each deck is reached the way the app itself returns to one: the deck last opened (store.ts, mb:choice),
  // which Mark Bank reads when it mounts. demo-student is the localhost sample account (data/devStudent.ts).
  const EMPTY_TOPIC = 'No questions are available for this topic in the current corpus.';
  async function load(deck, theme) {
    await frame.evaluate(([choice, dark]) => {
      localStorage.setItem('mb:choice:demo-student', choice);
      if (dark !== null) for (const key of ['nextstep-settings', 'nextstep-settings:demo-student']) {
        let settings = {}; try { settings = JSON.parse(localStorage.getItem(key) || '{}') || {}; } catch { /* start clean */ }
        settings.darkMode = dark; localStorage.setItem(key, JSON.stringify(settings));
      }
    }, [JSON.stringify({ subjectId: deck.subjectId, level: deck.level }), theme ? theme === 'dark' : null]);
    // A fresh load of the tool, awaited: reading the page before the old one has gone would read the last deck.
    await frame.goto(`${origin}/?view=innovation-zone&tool=mark-bank`);
    await frame.locator('main.mb-library[aria-busy="false"][data-page="home"]').waitFor({ timeout: 45000 });
  }
  async function choose(deck, theme) {
    try { await load(deck, theme); }
    catch (error) {
      console.log(`BROWSER ${deck.subjectId}/${deck.level}: the page did not answer, opening a fresh one (${String(error.message).split('\n')[0]})`);
      await openPage();
      await load(deck, theme); // a deck that truly cannot load fails here
    }
    if (await tour.isVisible()) await tour.getByRole('button', { name: 'Skip', exact: true }).click();
    if (theme) await frame.evaluate(dark => document.documentElement.classList.toggle('dark', dark), theme === 'dark');
    const subject = frame.locator('.mb-subject').first();
    const named = ((await subject.getAttribute('aria-label')) || (await subject.innerText())).replace(/\s+/g, ' ');
    const count = (await currentWrittenCount(deck)).toLocaleString('en-US');
    assert.ok(named.includes(`${deck.title}, ${labels[deck.level]} level`), `${deck.subjectId}/${deck.level} opens its own deck (the subject button reads "${named}")`);
    assert.ok(new RegExp(`· ${count} questions?$`).test(named), `${deck.subjectId}/${deck.level} reports the current written count (the subject button reads "${named}")`);
    assert.ok((await frame.locator('[aria-labelledby="mb-all-topics"] .mb-sec-head .t-readout').first().innerText()).includes(`/ ${count} tried`), `${deck.subjectId}/${deck.level} reports the current written count beside All topics`);
    // A populated topic opens: the first strand with questions, whose first populated topic shows beside the
    // list on a laptop; on a phone the topic is one press further in.
    await frame.locator('ul[aria-label="All topics"] button').filter({ hasNotText: /(^|\D)0 questions/ }).first().click();
    await frame.locator('main.mb-library[data-page="strand"]').waitFor();
    if (!(await practise.isVisible())) {
      await library.locator('button[aria-label$=" tried"]').first().click();
      await frame.locator('main.mb-library[data-page="topic"]').waitFor();
    }
    await practise.waitFor();
    assert.equal(await frame.getByText(EMPTY_TOPIC).count(), 0, `${deck.subjectId}/${deck.level} opens a populated topic`);
  }
  async function startAndLeave(deck, capture) {
    await practise.click();
    await frame.getByTestId('mark-bank-question-pane').waitFor();
    if (capture) await page.screenshot({path:resolve(destination,capture),animations:'disabled'});
    const close = frame.getByRole('button', { name:'Close practice', exact:true });
    if (await close.isVisible()) await close.click();
    else await frame.getByRole('button', { name:'Leave review',exact:true }).first().click();
    await frame.locator('#mark-bank-exit-title').waitFor();
    await frame.getByRole('button', { name:'Leave review',exact:true }).last().click();
    await frame.locator('main.mb-library[aria-busy="false"]').waitFor();
    results.push({subjectId:deck.subjectId,level:deck.level,opened:true,started:true});
  }
  for (const [index, deck] of inventory.decks.entries()) {
    const turned = cycle !== cycleOf(deck);
    cycle = cycleOf(deck);
    if (turned || (index && index % 30 === 0)) await openPage();
    await choose(deck);
    await startAndLeave(deck);
    console.log(`BROWSER ${deck.subjectId}/${deck.level}: populated menu and practice opened`);
  }
  if (cycle !== 'senior') { cycle = 'senior'; await openPage(); }
  // Preserve the approved current library and practice frame at both widths
  // and themes. No stylesheet or source-question modifications are made here.
  for (const width of [1440,390]) for (const theme of ['light','dark']) {
    viewport = { width, height: 1000 };
    await page.setViewportSize(viewport);
    for (const deck of inventory.decks.filter(d=>d.subjectId==='japanese')) {
      await choose(deck, theme);
      const name=`${deck.subjectId}-${deck.level}-${width}-${theme}`;
      const geometry=await frame.evaluate(()=>({viewport:window.innerWidth,scroll:document.documentElement.scrollWidth}));
      assert.ok(geometry.scroll<=geometry.viewport+1,`${name}: page overflow`);
      await page.screenshot({path:resolve(destination,`${name}-library.png`),animations:'disabled'});
      await startAndLeave(deck,`${name}-practice.png`);
    }
  }
  assert.deepEqual(writes,[],'sample review must not write production student data');
  assert.deepEqual(errors,[],'uncaught browser errors');
} catch (error) {
  errors.push(error.stack);
  // Never let the picture of a failure hide the failure: a page that has stopped answering cannot be photographed.
  if (page) await page.screenshot({path:resolve(destination,'failure.png'),animations:'disabled',timeout:15000}).catch(() => {});
  throw error;
} finally {
  await writeFile(resolve(destination,'browser.json'),JSON.stringify({results,errors,writes,serverOutput},null,2)+'\n');
  await browser.close();
  server.kill('SIGTERM');
}
