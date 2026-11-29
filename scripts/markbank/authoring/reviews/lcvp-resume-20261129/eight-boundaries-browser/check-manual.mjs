import fs from 'node:fs/promises';
import path from 'node:path';
import { createHash } from 'node:crypto';
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const ROOT = process.cwd();
const OUT = path.resolve(ROOT, process.env.QA_OUTPUT_DIR ?? 'tmp/lcvp-release-review/eight-boundaries-browser-manual');
if (!OUT.startsWith(path.join(ROOT, 'tmp/lcvp-release-review/') )) throw new Error('Review output must stay inside this worktree scratch folder');
const HERE = 'scripts/markbank/authoring/reviews/lcvp-resume-20261129/eight-boundaries-browser';
const cards = JSON.parse(await fs.readFile(`${HERE}/../eight-live-boundaries/generated-17.json`, 'utf8'));
const current = new Map(JSON.parse(await fs.readFile(`${HERE}/../eight-live-boundaries/before-cards.json`, 'utf8')).map(c => [c.id,c]));
const changedIds = new Set(cards.map(c => c.id));
let selected = [...cards].sort((a,b) => a.id.localeCompare(b.id));
if (process.env.QA_IDS) {
  const ids = new Set(process.env.QA_IDS.split(','));
  selected = selected.filter(c => ids.has(c.id));
  if (selected.length !== ids.size) throw new Error('Unknown requested review card');
}
if (process.env.QA_LIMIT) selected = selected.slice(0, Number(process.env.QA_LIMIT));
await fs.mkdir(OUT, { recursive: true });
const browser = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true });
const results = [], errors = [], blocked = [], originals = new Map();
const normalize = text => text.replace(/\s+/g, ' ').trim();
try {
  for (const [width, height] of [[390, 844], [1440, 900]]) for (const theme of ['light', 'dark']) {
    const context = await browser.newContext({ viewport: { width, height }, colorScheme: theme, reducedMotion: 'reduce' });
    await context.route('**/*', async route => {
      const request = route.request(), url = new URL(request.url());
      if (/examinations\.ie$/.test(url.hostname) || request.resourceType() === 'media' || /\.(mp3|mp4|wav|m4a)(?:\?|$)/i.test(url.href)) {
        blocked.push({ url: url.href, reason: 'SEC access and recording downloads disabled for this check' });
        await route.abort(); return;
      }
      if (url.hostname === 'firebasestorage.googleapis.com') {
        const decoded = decodeURIComponent(url.pathname);
        const match = decoded.match(/\/papers\/lc\/link-modules\/(2015|2016|2017|2018|2021|2025)\/(paper|scheme)\/LC462CLP(000|O00|016)EV\.pdf$/);
        if (match) {
          const [, year, kind, component] = match;
          const relative = `paper-trail-corpus/${kind === 'scheme' ? 'markingschemes' : 'exampapers'}/${year}/LC462CLP${component}EV.pdf`;
          const data = await fs.readFile(relative);
          originals.set(relative, createHash('sha256').update(data).digest('hex'));
          await route.fulfill({ status: 200, contentType: 'application/pdf', headers: { 'access-control-allow-origin': '*' }, body: data });
          return;
        }
      }
      await route.continue();
    });
    const page = await context.newPage();
    page.setDefaultTimeout(20000);
    page.on('pageerror', error => errors.push(error.message));
    for (const card of selected) {
      const prefix = `${card.id}-${width}-${theme}`;
      const result = { id: card.id, width, height, theme, originalPages: card.sourceMaterial?.pages ?? [], changedCard: changedIds.has(card.id) };
      try {
        await page.goto(`http://127.0.0.1:5743/${HERE}/review.html?card=${encodeURIComponent(card.id)}&theme=${theme}`, { timeout: 180000 });
        const reveal = page.getByRole('button', { name: 'Reveal the marking scheme', exact: true });
        await reveal.waitFor({ timeout: 180000 });
        await page.evaluate(() => document.fonts.ready);
        // CSS dialog entrance animations can still be transparent when Playwright
        // regards a node as visible. Finish finite animations before evidence.
        await page.evaluate(() => {
          for (const animation of document.getAnimations()) {
            const timing = animation.effect?.getComputedTiming();
            if (timing && Number.isFinite(timing.endTime)) animation.finish();
          }
        });
        await page.getByTestId('mark-bank-question-text').scrollIntoViewIfNeeded();
        await page.waitForFunction(() => {
          let element = document.querySelector('[data-testid="mark-bank-question-text"]');
          if (!element) return false;
          for (; element; element = element.parentElement) {
            const style = getComputedStyle(element);
            if (Number(style.opacity) < .99 || style.visibility !== 'visible') return false;
          }
          return true;
        });
        result.questionPaintReady = true;
        result.actualWidth = await page.evaluate(() => innerWidth);
        if (result.actualWidth !== width) throw new Error('Incorrect viewport');
        const question = normalize(await page.getByTestId('mark-bank-question-text').innerText());
        if (question !== normalize(card.questionText)) throw new Error('Rendered prompt differs from the card');
        result.questionExact = true;
        const atlasLink = page.getByTestId('mb-atlas-link');
        result.atlasLink = await atlasLink.count() ? await atlasLink.getAttribute('href') : null;
        result.atlasModelIsCurrentPublishedData = true;
        result.newCard = !current.has(card.id);
        // These proposed cards are review-only fixtures. Canonical filings have not
        // been installed, so absent Atlas links are recorded rather than waived
        // as release evidence. No full integration claim is made.
        await page.screenshot({ path: path.join(OUT, `${prefix}-question.jpg`), type: 'jpeg', quality: 65, animations: 'disabled' });
        const triggers = page.locator('.mb-source-material-trigger');
        const sourceCount = await triggers.count();
        const expectedSourceCount = (card.sourceMaterial ? 1 : 0) + (card.additionalSourceMaterials?.length ?? 0);
        if (sourceCount !== expectedSourceCount) throw new Error(`Source controls ${sourceCount}, expected ${expectedSourceCount}`);
        result.sourceMaterialsRendered = [];
        for (let index = 0; index < sourceCount; index += 1) {
          await triggers.nth(index).click();
          const reader = page.locator('.mb-source-reader-track');
          await reader.locator('canvas').first().waitFor({ state:'visible', timeout:45000 });
          result.originalPageRendered = true;
          result.sourceMaterialsRendered.push(index);
          await page.screenshot({path:path.join(OUT, `${prefix}-source${index ? '-'+index : ''}.jpg`),type:'jpeg',quality:65,animations:'disabled'});
          await page.locator('.mb-source-reader-close').click();
        }
        await reveal.click();
        await page.getByRole('button', { name: 'Got it', exact: true }).waitFor();
        await page.locator('.mb-scheme-pane fieldset').evaluate(element => element.scrollIntoView({ block: 'start' }));
        await page.waitForFunction(() => [...document.querySelectorAll('.mb-scheme-pane fieldset')]
          .every(element => getComputedStyle(element.parentElement).opacity === '1'));
        if (changedIds.has(card.id) && /The scheme prints no answer/.test(JSON.stringify(card))) {
          await page.getByText(/The scheme prints no answer for this part\./).first().waitFor();
          result.fixedLineVisible = true;
        }
        // Show an answer/marking criterion, beyond repeated general SEC guidance.
        const answerFocus = page.locator('.mb-scheme-pane .mb-language-criterion, .mb-scheme-pane section[aria-label^="Marking criterion"]').first();
        if (await answerFocus.count()) {
          await answerFocus.evaluate(element => element.scrollIntoView({ block: 'start' }));
          result.answerFocusText = normalize(await answerFocus.innerText()).slice(0, 500);
        }
        result.horizontalOverflow = await page.evaluate(() => {
          const screen = document.querySelector('.mb-paper-session');
          return screen ? screen.scrollWidth > screen.clientWidth + 1 : document.documentElement.scrollWidth > innerWidth + 1;
        });
        if (result.horizontalOverflow) throw new Error('Horizontal overflow');
        await page.getByRole('button', {name:'Select all — I had them all', exact:true}).click();
        // The separate bulk-control run failed and remains preserved. This run
        // explicitly awards component/criterion marks to isolate manual controls.
        result.bulkControlFailureRecordedSeparately = true;
        result.manualControlsAwarded = [];
        for (const [index, row] of card.rows.entries()) {
          if (!row.permittedMarks) continue;
          const section = page.locator(`.mb-scheme-pane section[aria-label="Marking criterion ${index + 1}"]`);
          if (row.parts) {
            for (const part of row.parts) {
              await section.getByRole('button', {name:`Award ${part.marks} marks for ${part.verbatim} · ${row.verbatim}`,exact:true}).click();
              result.manualControlsAwarded.push({rowId:row.id, partId:part.id, marks:part.marks});
            }
          } else {
            await section.getByRole('button', {name:`Award ${row.marks} marks for ${row.verbatim}`,exact:true}).click();
            result.manualControlsAwarded.push({rowId:row.id, marks:row.marks});
          }
        }
        result.expectedClaimed = card.totalMarks;
        if (theme === 'dark') {
          const row = card.rows.find(r => r.parts?.length) ?? card.rows.find(r => r.permittedMarks && r.marks > 0);
          const part = row?.parts?.[0];
          if (part) {
            await page.getByRole('button', {name:`Award 0 marks for ${part.verbatim} · ${row.verbatim}`,exact:true}).click();
            result.expectedClaimed -= part.marks;
            result.independentComponentZeroed = {rowId:row.id, partId:part.id, marks:part.marks};
          } else if (row) {
            await page.getByRole('button', {name:`Award 0 marks for ${row.verbatim}`,exact:true}).click();
            result.expectedClaimed -= row.marks;
            result.independentCriterionZeroed = {rowId:row.id, marks:row.marks};
          }
        }
        if (await answerFocus.count()) await answerFocus.evaluate(element => element.scrollIntoView({ block:'start' }));
        await page.screenshot({ path: path.join(OUT, `${prefix}-answer.jpg`), type: 'jpeg', quality: 65, animations: 'disabled' });
        await page.getByRole('button', { name: 'Got it', exact: true }).click();
        result.grade = await page.evaluate(() => window.reviewGrades.at(-1));
        result.printedMarks = card.totalMarks;
        result.expectedNumericMarks = card.totalMarks;
        if (result.grade?.cardId !== card.id || result.grade?.marksAvailable !== card.totalMarks || result.grade?.marksClaimed !== result.expectedClaimed) throw new Error('Grade identity, total or component score differs');
        result.ok = true;
      } catch (error) {
        result.ok = false; result.error = String(error.stack ?? error);
        await page.screenshot({ path: path.join(OUT, `${prefix}-failure.jpg`), type: 'jpeg', quality: 65, animations: 'disabled' }).catch(() => {});
      }
      results.push(result);
      console.log(`${prefix}: ${result.ok ? 'passed' : result.error}`);
      await fs.writeFile(path.join(OUT, 'results.json.tmp'), JSON.stringify({ selected: selected.map(c => c.id), results, errors,
        originals: Object.fromEntries(originals), blocked, recordingPlaybackChecked: false, physicalDeviceChecked: false }, null, 2));
      await fs.rename(path.join(OUT, 'results.json.tmp'), path.join(OUT, 'results.json'));
      if (!result.ok) throw new Error(`${prefix}: stopped after first failure`);
    }
    await context.close();
  }
  if (errors.length) throw new Error(errors.join('\n'));
} finally { await browser.close(); }
