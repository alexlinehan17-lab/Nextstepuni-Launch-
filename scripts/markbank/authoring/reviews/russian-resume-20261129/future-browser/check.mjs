import fs from 'node:fs/promises';
import path from 'node:path';
import { createHash } from 'node:crypto';
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const ROOT = process.cwd();
const OUT = path.join(ROOT, 'tmp/russian-release/future-browser');
const HERE = 'scripts/markbank/authoring/reviews/russian-resume-20261129/future-browser';
const cards = JSON.parse(await fs.readFile(`${HERE}/../replay-inputs/approved-runtime-targets.json`, 'utf8'));
const current = new Map(JSON.parse(await fs.readFile('components/MarkBank/cards/russian/reviewed.json','utf8')).map(c => [c.id,c]));
const withoutQa = c => JSON.stringify(Object.fromEntries(Object.entries(c).filter(([key]) => key !== 'qa')));
const sittings = [[2016,'higher'],[2015,'ordinary'],[2015,'higher'],[2014,'ordinary'],[2014,'higher'],[2013,'ordinary'],[2013,'higher'],[2012,'ordinary'],[2012,'higher'],[2011,'ordinary'],[2011,'higher'],[2010,'ordinary'],[2010,'higher']];
const changedIds = new Set();
for (const [year, level] of sittings) {
  const short = level === 'higher' ? 'hl' : 'ol';
  const reading = JSON.parse(await fs.readFile(`${HERE}/../${year}-${short}-reading.json`, 'utf8'));
  for (const id of reading.changesToReplay) changedIds.add(id);
}
const sample = new Map();
for (const [year, level] of sittings) {
  const sitting = cards.filter(c => c.year === year && c.level === level).sort((a, b) => a.id.localeCompare(b.id));
  sitting.forEach((c, i) => {
    if (i % 5 === 0 || changedIds.has(c.id) || c.questionFigure || c.kind === 'diagram') sample.set(c.id, c);
  });
}
let selected = [...sample.values()];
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
        const match = decoded.match(/\/papers\/lc\/russian\/(\d+)\/(paper|scheme)\/LC099([AG])LP(000|A00)[BE]V\.pdf$/);
        if (match) {
          const [, year, kind, letter, component] = match;
          const short = letter === 'A' ? 'hl' : 'ol';
          const relative = kind === 'scheme' ? `examiner-reports/russian/schemes/${year}-${short}.pdf`
            : `examiner-reports/russian/papers/${year}-${short}-${component}-paper.pdf`;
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
        await page.goto(`http://127.0.0.1:5739/${HERE}/review.html?card=${encodeURIComponent(card.id)}&theme=${theme}`, { timeout: 180000 });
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
        // This previews approved future card bodies before their sitting replay.
        // Their model filings are intentionally not installed in the live deck yet.
        if (!result.atlasLink && current.has(card.id) && card.id !== 'ru-2011-hl-c2') throw new Error('Unexpected missing Atlas link on existing card');
        await page.screenshot({ path: path.join(OUT, `${prefix}-question.jpg`), type: 'jpeg', quality: 65, animations: 'disabled' });
        const trigger = page.locator('.mb-source-material-trigger').first();
        if (await trigger.count()) {
          await trigger.click();
          const reader = page.locator('.mb-source-reader-track');
          await reader.locator('canvas').first().waitFor({ state: 'visible', timeout: 45000 });
          result.originalPageRendered = true;
          await page.screenshot({ path: path.join(OUT, `${prefix}-source.jpg`), type: 'jpeg', quality: 65, animations: 'disabled' });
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
        await page.screenshot({ path: path.join(OUT, `${prefix}-answer.jpg`), type: 'jpeg', quality: 65, animations: 'disabled' });
        await page.getByRole('button', { name: 'Got it', exact: true }).click();
        result.grade = await page.evaluate(() => window.reviewGrades.at(-1));
        // CARD-STANDARD sections 2/5: the approved questionTotal cards retain
        // the printed whole-task marks without inventing a per-detail split.
        // Their existing UI uses confidence review and a zero numeric grade.
        const wholeTask = card.tariffModel?.kind === 'questionTotal';
        result.printedMarks = card.totalMarks;
        result.proposedBodyChanged = !current.has(card.id) || withoutQa(current.get(card.id)) !== withoutQa(card);
        result.expectedNumericMarks = wholeTask ? 0 : card.totalMarks;
        if (wholeTask && card.rows.some(row => row.marks !== null)) {
          throw new Error('Unexpected whole-task scoring shape');
        }
        if (result.grade?.cardId !== card.id || result.grade?.marksAvailable !== result.expectedNumericMarks) throw new Error('Grade identity or marks changed');
        result.ok = true;
      } catch (error) {
        result.ok = false; result.error = String(error.stack ?? error);
        await page.screenshot({ path: path.join(OUT, `${prefix}-failure.jpg`), type: 'jpeg', quality: 65, animations: 'disabled' }).catch(() => {});
      }
      results.push(result);
      console.log(`${prefix}: ${result.ok ? 'passed' : result.error}`);
      await fs.writeFile(path.join(OUT, 'results.json'), JSON.stringify({ selected: selected.map(c => c.id), results, errors,
        originals: Object.fromEntries(originals), blocked, recordingPlaybackChecked: false, physicalDeviceChecked: false }, null, 2));
      if (!result.ok) throw new Error(`${prefix}: stopped after first failure`);
    }
    await context.close();
  }
  if (errors.length) throw new Error(errors.join('\n'));
} finally { await browser.close(); }
