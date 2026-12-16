/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail answer-map integrity — guards the committed per-paper answer
 * sidecars (scripts/paper-trail/answers/ and public/paper-answers/), permits reviewed hosted paper-only
 * fallbacks (public/paper-anchors/), and checks their contract with the
 * generated paperTrailData.ts. Runs in CI WITHOUT the gitignored corpus: it reads
 * only committed sidecars + the committed index. The deep, corpus-dependent checks
 * (does a region actually contain that question?) live in the Python
 * test_anchor_map.py, run locally where the corpus exists.
 */

import { readFileSync, existsSync, readdirSync } from 'fs';
import path from 'path';
import { describe, it, expect } from 'vitest';
import { PAPER_TRAIL_INDEX } from '../paperTrailData';
import type { PaperAnswerMap } from '../types/paperTrail';
import { preferredAnswersUrl } from '../components/PaperTrail/vaultResolve';
import { paperRegionFor, printedQuestionAnchors } from '../components/PaperTrail/paperRegion';

const ANSWERS_DIR = path.resolve(__dirname, '../scripts/paper-trail/answers');
const ANCHORS_DIR = path.resolve(__dirname, '../public/paper-anchors');
const HOSTED_ANSWERS_DIR = path.resolve(__dirname, '../public/paper-answers');

function allSidecars(): { source: string; year: string; file: string; map: PaperAnswerMap }[] {
  const out: { source: string; year: string; file: string; map: PaperAnswerMap }[] = [];
  for (const [source, directory] of [['storage', ANSWERS_DIR], ['hosted', HOSTED_ANSWERS_DIR]]) {
    if (!existsSync(directory)) continue;
    for (const year of readdirSync(directory)) {
      const ydir = path.join(directory, year);
      for (const file of readdirSync(ydir)) {
        if (!file.endsWith('.json')) continue;
        out.push({ source, year, file, map: JSON.parse(readFileSync(path.join(ydir, file), 'utf-8')) });
      }
    }
  }
  return out;
}

const sidecars = allSidecars();

describe('Paper Trail answer sidecars — shape', () => {
  it('there is at least one committed sidecar (pilot present)', () => {
    expect(sidecars.length).toBeGreaterThan(0);
  });

  for (const { source, year, file, map } of sidecars) {
    it(`${source}/${year}/${file} conforms to PaperAnswerMap and stays in-band`, () => {
      expect(map.v, 'schema version').toBe(1);
      expect(typeof map.paperFileid).toBe('string');
      expect(typeof map.schemeFileid).toBe('string');
      expect(map.copyright).toContain('State Examinations Commission');
      // filename is the paper fileid + .json
      expect(`${map.paperFileid}.json`).toBe(file);
      // band is a 1-based half-open [lo, hi)
      const [lo, hi] = map.band;
      expect(Number.isInteger(lo)).toBe(true);
      expect(Number.isInteger(hi)).toBe(true);
      expect(hi).toBeGreaterThan(lo);
      expect(map.q.length).toBeGreaterThan(0);

      // Printed questions are the anchors: numeric, strictly ascending and in
      // print order. Reviewed practice tasks (Accounting 1(a), 8(a)(ii)-…) are
      // appended to the same map with their own audited paper region; they
      // have a separate contract below and never take part in anchor ordering.
      const printed = printedQuestionAnchors(map.q);
      const tasks = map.q.filter(q => !printed.includes(q));
      // A map may add only reviewed sub-tasks to a paper whose whole questions
      // were never anchored (Agricultural Science 2018 HL): then every entry is
      // a parentN sub-task with its own audited region.
      // A reviewed task route (Russian): its own key, its own audited region, no printed parent number.
      const isRoute = (q: typeof map.q[number]) => q.taskRoute === true;
      const subTasksOnly = map.q.every(q => Boolean(q.parentN) || isRoute(q));
      if (!subTasksOnly) expect(printed.length).toBeGreaterThan(0);
      const nums = printed.map(q => Number(q.n));
      // question numbers strictly increasing (monotonic, no dupes)
      for (let i = 1; i < nums.length; i++) expect(nums[i]).toBeGreaterThan(nums[i - 1]);

      // PRINT-ORDER gate. paperRegion.ts derives a question's crop by sorting
      // the anchors into print order (page, then y) and running each one to the
      // next — so a marker matched somewhere it does not belong silently steals
      // a crop. The decoy-numbering families are the ones that do it: a matching
      // exercise ("1. Jobs bei der EU … a. die für …"), a numbered passage
      // paragraph, or an instructions page naming a later question ("Question 13
      // in Section B"). Reading DOWN the paper, question numbers must ascend.
      //
      // Scoped to page granularity on purpose: a bilingual two-column page
      // prints the same question twice side by side, so y alone orders those
      // legitimately-equal anchors arbitrarily. Crossing a PAGE backwards has no
      // such excuse. anchor-map.py never applied this gate; paper_anchors.py
      // always has.
      const explicitPrintOrder = printed.some(q => q.printOrder !== undefined);
      if (explicitPrintOrder) {
        expect(printed.every(q => Number.isInteger(q.printOrder) && q.printOrder! > 0), `${file} partial printOrder`).toBe(true);
        expect(new Set(printed.map(q => q.printOrder)).size, `${file} duplicate printOrder`).toBe(printed.length);
      }
      const byPage = new Map<number, number[]>();
      for (const q of printed) {
        const list = byPage.get(q.pP);
        const printRank = q.printOrder ?? Number(q.n);
        if (list) list.push(printRank);
        else byPage.set(q.pP, [printRank]);
      }
      let priorPagesMax = 0;
      for (const page of [...byPage.keys()].sort((a, b) => a - b)) {
        const here = byPage.get(page)!;
        for (const n of here) {
          expect(
            n > priorPagesMax,
            `${file} print rank ${n} anchors on page ${page}, behind rank ${priorPagesMax} on an earlier page — anchor matched decoy numbering`,
          ).toBe(true);
        }
        priorPagesMax = Math.max(priorPagesMax, ...here);
      }

      for (const q of map.q) {
        expect(q.mode === 'crop' || q.mode === 'pagejump', `${q.n} mode`).toBe(true);
        expect(q.pP).toBeGreaterThanOrEqual(1);
        expect(q.pY[0]).toBeGreaterThanOrEqual(0);
        expect(q.pY[1]).toBeLessThanOrEqual(1);
        expect(q.region.length).toBeGreaterThan(0);
        const pages = q.region.map(s => s.p);
        for (const seg of q.region) {
          // EVERY region page inside the paper's own band (the P1/P2 guard)
          expect(seg.p >= lo && seg.p < hi, `${file} Q${q.n} page ${seg.p} in [${lo},${hi})`).toBe(true);
          if (seg.r) {
            for (const v of seg.r) expect(v >= 0 && v <= 1, `${file} Q${q.n} rect ∈[0,1]`).toBe(true);
          }
        }
        // A printed question's crop region pages are sorted. A reviewed
        // practice task lists its scheme pages in display order instead (its
        // answer pages, then the scheme's shared marking-conventions page).
        // Page-jump carries exactly one target.
        if (q.mode === 'crop') {
          if (printed.includes(q)) expect(pages).toEqual([...pages].sort((a, b) => a - b));
          else expect(new Set(q.region.map(seg => JSON.stringify(seg))).size, `${file} ${q.n} duplicate segment`).toBe(q.region.length);
        } else if (isRoute(q)) {
          // A reviewed task route whose answer spans several scheme pages jumps to
          // the first and lists them all ("Open the marking scheme to read it in full").
          const jumpPages = q.region.map(seg => seg.p);
          expect(jumpPages, `${file} ${q.n} jump pages in order`).toEqual([...jumpPages].sort((a, b) => a - b));
        } else {
          expect(q.region.length).toBe(1);
        }
      }

      // Practice-task contract. Each task is an independently reviewed part of
      // a retained printed question: a unique key rooted in that question's
      // number, a label, the prompt and its published tariff, and an explicit
      // audited paper region (never inferred from neighbouring anchors).
      if (tasks.length) {
        expect(new Set(map.q.map(q => q.n)).size, `${file} duplicate keys`).toBe(map.q.length);
        const parents = new Set(printed.map(q => q.n));
        for (const task of tasks) {
          const id = `${file} ${task.n}`;
          if (isRoute(task)) {
            // Russian reviewed task route: practised as its own Mark Bank task, with
            // an explicit audited paper region the reader returns as-is and a place
            // in the paper's print order. Its prompt and tariff live on the card.
            expect(typeof task.label === 'string' && task.label.trim().length > 0, `${id} label`).toBe(true);
            expect(task.parentN === undefined && task.practiceTask === undefined && !/^\d+$/.test(task.n), `${id} own key`).toBe(true);
            expect(task.paperRegion?.length, `${id} explicit paper region`).toBeGreaterThan(0);
            expect(Number.isInteger(task.printOrder) && task.printOrder! > 0, `${id} printOrder`).toBe(true);
            expect(paperRegionFor(map.q, task.n, map.maxCropPages), `${id} usable paper region`).toEqual(task.paperRegion);
            continue;
          }
          if (task.parentN) {
            // Agricultural Science reviewed sub-task: rooted in a retained
            // printed question by parentN, with an explicit audited region the
            // reader returns as-is. Its prompt and tariff live on the Mark Bank
            // card, not in the map.
            expect(subTasksOnly ? /^\d+$/.test(task.parentN) : parents.has(task.parentN), `${id} parent retained`).toBe(true);
            expect(typeof task.label === 'string' && task.label.trim().length > 0, `${id} label`).toBe(true);
            expect(task.paperRegion?.length, `${id} explicit paper region`).toBeGreaterThan(0);
            expect(paperRegionFor(map.q, task.n, map.maxCropPages), `${id} usable paper region`).toEqual(task.paperRegion);
            continue;
          }
          // Rooted in a retained printed question, optionally through its
          // printed alternative (2021+ Q1A / Q1B → parent 1).
          expect(parents.has(task.n.match(/^(\d+)[A-Z]?\(/)?.[1] ?? ''), `${id} parent retained`).toBe(true);
          expect(typeof task.label === 'string' && task.label.trim().length > 0, `${id} label`).toBe(true);
          expect(task.practiceTask!.prompt.trim().length, `${id} prompt`).toBeGreaterThan(0);
          expect(task.practiceTask!.marks, `${id} marks`).toBeGreaterThan(0);
          expect(task.paperRegion?.length, `${id} explicit paper region`).toBeGreaterThan(0);
          expect(task.paperRegion![0].p, `${id} anchor page is the region's first page`).toBe(task.pP);
          // The reader accepts the audited region as-is (validity + page span).
          expect(paperRegionFor(map.q, task.n, map.maxCropPages), `${id} usable paper region`).toEqual(task.paperRegion);
        }
        // A task's page reference must never shorten or extend a printed
        // question's crop: derived regions match the tasks-free map exactly.
        for (const question of printed) {
          expect(paperRegionFor(map.q, question.n, map.maxCropPages), `${file} Q${question.n} crop unaffected by tasks`)
            .toEqual(paperRegionFor(printed, question.n, map.maxCropPages));
        }
      }
    });
  }
});

describe('Paper Trail answer flag ↔ sidecar consistency', () => {
  it('every paper flagged answers:1 has a committed answer or paper-anchor sidecar', () => {
    const missing: string[] = [];
    for (const [subjectId, entries] of Object.entries(PAPER_TRAIL_INDEX)) {
      for (const entry of entries) {
        for (const item of entry.papers) {
          if (item.answers === 1) {
            const answer = path.join(ANSWERS_DIR, String(entry.year), `${item.doc.f}.json`);
            const anchor = path.join(ANCHORS_DIR, String(entry.year), `${item.doc.f}.json`);
            const preferred = preferredAnswersUrl(subjectId, entry.year, item.doc.f, 'storage');
            if (preferred.startsWith('/paper-answers/')) {
              // A committed override must exist at the URL the reader actually uses.
              const hosted = path.join(HOSTED_ANSWERS_DIR, String(entry.year), `${item.doc.f}.json`);
              if (!existsSync(hosted)) missing.push(`hosted:${entry.year}/${item.doc.f}`);
            } else if (!existsSync(answer) && !existsSync(anchor)) {
              missing.push(`${entry.year}/${item.doc.f}`);
            }
          }
        }
      }
    }
    expect(missing, `flagged papers without a sidecar: ${missing.join(', ')}`).toEqual([]);
  });

  it('the answers flag, where present, is exactly 1', () => {
    for (const entries of Object.values(PAPER_TRAIL_INDEX)) {
      for (const entry of entries) {
        for (const item of entry.papers) {
          if ('answers' in item && item.answers !== undefined) {
            expect(item.answers).toBe(1);
          }
        }
      }
    }
  });
});

/**
 * Junior Cycle (Alex, 15 Dec 2026: "We need to make sure that it's completely
 * accurate, and it doesn't show the whole marking scheme"). Every chip on every
 * Junior Cycle answer map opens a crop of that question's own answers, never a
 * page of the scheme, and a paper's chips name its printed questions 1..N, each
 * once, with no gap. The printed number is the chip's own `n`, or the "Q<k>" its
 * label shows where an older map numbers chips and labels them by section
 * ("Section B · Q9"). A paper that truly cannot meet this is named below with its
 * reason; the check is never loosened for it silently.
 */
const JC_CHIP_EXCEPTIONS: Record<string, string> = {};

/**
 * Scheme pages that answer no question: a blank page, the "Appendix 1 /
 * Aguisín 1" page of reasonable accommodations that covers every question, the
 * "Marcanna Breise as ucht freagairt trí Ghaeilge" page of bonus marks for
 * answering in Irish, the scheme for the classroom Assessment Task, Wood
 * Technology's "Coursework Marking scheme" page for the design folio, or the
 * Classics appendix of translation errors that serves the Latin and the Greek
 * translation alike. Many were inside a chip until the eye check of 15 Dec 2026
 * (answers lane, batch 3) took them out; every bonus and appendix page of every map is listed, shown or not.
 * No chip may show one, and the scheme between two chips counts them as covered.
 * Found from the scheme's text (the corpus is not in CI), so the list only grows.
 */
const JC_NO_ANSWER_PAGES: Record<string, Record<number, string>> = {
  '2018/JC002ALP000EV.pdf.json': { 22: 'Appendix 1' },
  '2018/JC002GLP000EV.pdf.json': { 25: 'Appendix 1' },
  '2019/JC057CLP000EV.pdf.json': { 17: 'Assessment Task scheme', 18: 'blank' },
  '2019/JC057CLP000IV.pdf.json': { 17: 'Tasc Measúnachta scheme' },
  '2022/JC001ALP000IV.pdf.json': { 19: 'Aguisín 1' },
  '2022/JC001GLP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2022/JC002ALP000EV.pdf.json': { 19: 'Appendix 1' },
  '2022/JC002GLP000EV.pdf.json': { 23: 'Appendix 1' },
  '2022/JC003ALP000IV.pdf.json': { 21: 'Marcanna Breise' },
  '2022/JC003GLP000IV.pdf.json': { 17: 'Marcanna Breise' },
  '2022/JC005CLP000EV.pdf.json': { 14: 'Marcanna Breise' },
  '2022/JC005CLP000IV.pdf.json': { 14: 'Marcanna Breise' },
  '2022/JC012CLP000EV.pdf.json': { 17: 'Marcanna Breise' },
  '2022/JC012CLP000IV.pdf.json': { 17: 'Marcanna Breise' },
  '2022/JC042CLP000IV.pdf.json': { 24: 'Marcanna Breise' },
  '2022/JC057CLP000EV.pdf.json': { 14: 'BLANK PAGE', 15: 'BLANK PAGE', 16: 'blank' },
  '2022/JC057CLP000IV.pdf.json': { 14: 'LEATHANACH BÁN' },
  '2022/JC083ALP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2022/JC083GLP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2022/JC106CLP000EV.pdf.json': { 26: 'Appendix A' },
  '2022/JC126CLP000EV.pdf.json': { 11: 'Coursework scheme' },
  '2022/JC126CLP000IV.pdf.json': { 11: 'Coursework scheme' },
  '2022/JC223CLP000EV.pdf.json': { 27: 'Marcanna Breise' },
  '2022/JC223CLP000IV.pdf.json': { 27: 'Marcanna Breise' },
  '2023/JC001ALP000IV.pdf.json': { 20: 'Aguisín 1' },
  '2023/JC001GLP000IV.pdf.json': { 19: 'Aguisín 1' },
  '2023/JC002ALP000EV.pdf.json': { 20: 'Appendix 1' },
  '2023/JC002GLP000EV.pdf.json': { 22: 'Appendix 1' },
  '2023/JC004CLP000EV.pdf.json': { 19: 'Marcanna Breise' },
  '2023/JC004CLP000IV.pdf.json': { 20: 'Marcanna Breise' },
  '2023/JC005CLP000EV.pdf.json': { 14: 'Marcanna Breise' },
  '2023/JC005CLP000IV.pdf.json': { 14: 'Marcanna Breise' },
  '2023/JC010CLP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2023/JC012CLP000EV.pdf.json': { 16: 'Marcanna Breise' },
  '2023/JC012CLP000IV.pdf.json': { 16: 'Marcanna Breise' },
  '2023/JC013CLP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2023/JC042CLP000IV.pdf.json': { 24: 'Marcanna Breise' },
  '2023/JC052CLP000IV.pdf.json': { 15: 'Marcanna Breise' },
  '2023/JC083ALP000IV.pdf.json': { 20: 'Aguisín 1' },
  '2023/JC083GLP000IV.pdf.json': { 19: 'Aguisín 1' },
  '2023/JC106CLP000EV.pdf.json': { 19: 'Appendix', 20: 'blank' },
  '2023/JC106CLP000IV.pdf.json': { 20: 'Aguisín A' },
  '2023/JC126CLP000EV.pdf.json': { 13: 'Coursework scheme' },
  '2023/JC126CLP000IV.pdf.json': { 13: 'Coursework scheme' },
  '2023/JC223CLP000EV.pdf.json': { 32: 'Marcanna Breise' },
  '2023/JC223CLP000IV.pdf.json': { 32: 'Marcanna Breise' },
  '2024/JC001ALP000IV.pdf.json': { 20: 'Aguisín 1' },
  '2024/JC001GLP000IV.pdf.json': { 19: 'Aguisín 1' },
  '2024/JC002ALP000EV.pdf.json': { 19: 'Appendix 1' },
  '2024/JC002GLP000EV.pdf.json': { 19: 'Appendix 1' },
  '2024/JC003GLP000EV.pdf.json': { 12: 'blank', 17: 'blank' },
  '2024/JC004CLP000EV.pdf.json': { 17: 'Marcanna Breise' },
  '2024/JC004CLP000IV.pdf.json': { 17: 'Marcanna Breise' },
  '2024/JC005CLP000EV.pdf.json': { 15: 'Marcanna Breise' },
  '2024/JC005CLP000IV.pdf.json': { 15: 'Marcanna Breise' },
  '2024/JC010CLP000IV.pdf.json': { 17: 'Aguisín 1' },
  '2024/JC011CLP000IV.pdf.json': { 20: 'Marcanna Breise' },
  '2024/JC012CLP000EV.pdf.json': { 13: 'Marcanna Breise' },
  '2024/JC012CLP000IV.pdf.json': { 13: 'Marcanna Breise' },
  '2024/JC013CLP000IV.pdf.json': { 17: 'Aguisín 1' },
  '2024/JC083ALP000IV.pdf.json': { 20: 'Aguisín 1' },
  '2024/JC083GLP000IV.pdf.json': { 19: 'Aguisín 1' },
  '2024/JC106CLP000EV.pdf.json': { 18: 'Appendix' },
  '2024/JC106CLP000IV.pdf.json': { 18: 'Aguisín' },
  '2024/JC126CLP000EV.pdf.json': { 13: 'Coursework scheme' },
  '2024/JC126CLP000IV.pdf.json': { 13: 'Coursework scheme' },
  '2024/JC223CLP000EV.pdf.json': { 26: 'Marcanna Breise' },
  '2024/JC223CLP000IV.pdf.json': { 27: 'Marcanna Breise' },
  '2025/JC001ALP000IV.pdf.json': { 19: 'Aguisín 1' },
  '2025/JC001GLP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2025/JC002ALP000EV.pdf.json': { 19: 'Appendix 1' },
  '2025/JC002GLP000EV.pdf.json': { 20: 'Appendix 1' },
  '2025/JC004CLP000EV.pdf.json': { 19: 'Marcanna Breise' },
  '2025/JC004CLP000IV.pdf.json': { 19: 'Marcanna Breise' },
  '2025/JC010CLP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2025/JC013CLP000IV.pdf.json': { 19: 'Aguisín 1' },
  '2025/JC052CLP000IV.pdf.json': { 13: 'Marcanna Breise' },
  '2025/JC083ALP000IV.pdf.json': { 19: 'Aguisín 1' },
  '2025/JC083GLP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2025/JC106CLP000EV.pdf.json': { 16: 'Appendix' },
  '2025/JC106CLP000IV.pdf.json': { 16: 'Aguisín' },
  '2025/JC126CLP000EV.pdf.json': { 14: 'Coursework scheme' },
  '2025/JC126CLP000IV.pdf.json': { 14: 'Coursework scheme' },
  '2025/JC223CLP000EV.pdf.json': { 38: 'Marcanna Breise' },
  '2025/JC223CLP000IV.pdf.json': { 38: 'Marcanna Breise' },
  '2026/JC001ALP000IV.pdf.json': { 20: 'Aguisín 1' },
  '2026/JC001GLP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2026/JC002ALP000EV.pdf.json': { 22: 'Appendix 1' },
  '2026/JC002GLP000EV.pdf.json': { 22: 'Appendix 1' },
  '2026/JC004CLP000EV.pdf.json': { 17: 'Marcanna Breise' },
  '2026/JC004CLP000IV.pdf.json': { 17: 'Marcanna Breise' },
  '2026/JC005CLP000IV.pdf.json': { 14: 'Marcanna Breise' },
  '2026/JC010CLP000IV.pdf.json': { 17: 'Aguisín 1' },
  '2026/JC011CLP000IV.pdf.json': { 20: 'Marcanna Breise' },
  '2026/JC012CLP000EV.pdf.json': { 17: 'Marcanna Breise' },
  '2026/JC012CLP000IV.pdf.json': { 17: 'Marcanna Breise' },
  '2026/JC013CLP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2026/JC042CLP000IV.pdf.json': { 25: 'Marcanna Breise' },
  '2026/JC052CLP000IV.pdf.json': { 14: 'Marcanna Breise' },
  '2026/JC083ALP000IV.pdf.json': { 20: 'Aguisín 1' },
  '2026/JC083GLP000IV.pdf.json': { 18: 'Aguisín 1' },
  '2026/JC106CLP000EV.pdf.json': { 16: 'Appendix' },
  '2026/JC106CLP000IV.pdf.json': { 16: 'Aguisín' },
  '2026/JC126CLP000EV.pdf.json': { 13: 'Coursework scheme' },
  '2026/JC126CLP000IV.pdf.json': { 13: 'Coursework scheme' },
  '2026/JC223CLP000EV.pdf.json': { 35: 'Marcanna Breise' },
  '2026/JC223CLP000IV.pdf.json': { 35: 'Marcanna Breise' },
};

function printedNumber(q: PaperAnswerMap['q'][number]): number {
  const labelled = /\bQ\s*(\d+)$/.exec(q.label ?? '');
  return Number(labelled ? labelled[1] : q.n);
}

describe('Paper Trail Junior Cycle answer chips — crops of questions 1..N', () => {
  const jcMaps = sidecars.filter(({ file }) => file.startsWith('JC'));

  it('the Junior Cycle answer maps are present', () => {
    expect(jcMaps.length).toBeGreaterThan(200);
  });

  for (const { source, year, file, map } of jcMaps) {
    const key = `${year}/${file}`;
    it(`${source}/${key}: every chip is a crop and the chips cover questions 1..N`, () => {
      if (JC_CHIP_EXCEPTIONS[key]) return;
      const notCrops = map.q.filter(q => q.mode !== 'crop' || !q.region?.length
        || q.region.some(seg => !seg.r || seg.r.length !== 4 || !(seg.r[3] > seg.r[1])));
      expect(notCrops.map(q => q.n), `${key} chips that are not a crop of the scheme`).toEqual([]);
      const numbers = map.q.map(printedNumber);
      expect(numbers.every(n => Number.isInteger(n) && n > 0), `${key} printed numbers ${numbers}`).toBe(true);
      const sorted = [...numbers].sort((a, b) => a - b);
      expect(sorted, `${key} chips must name questions 1..N once each`)
        .toEqual(sorted.map((_, i) => i + 1));
    });

    // A crop that goes back over a page it has already shown, or on past the place
    // the next question starts, puts another question's answers in front of the
    // student. Both were live on French, Italian and Religious Education maps.
    it(`${source}/${key}: no chip repeats a page, runs into the next question or leaves scheme uncovered`, () => {
      if (JC_CHIP_EXCEPTIONS[key]) return;
      const faults: string[] = [];
      const noAnswer = JC_NO_ANSWER_PAGES[key] ?? {};
      const inOrder = [...map.q].sort((a, b) => printedNumber(a) - printedNumber(b));
      inOrder.forEach((q, i) => {
        const pages = q.region.map(seg => seg.p);
        if (pages.some((p, k) => k > 0 && p <= pages[k - 1])) faults.push(`${q.n} shows pages ${pages}`);
        for (const p of pages) if (noAnswer[p]) faults.push(`${q.n} shows page ${p} (${noAnswer[p]})`);
        const next = inOrder[i + 1]?.region[0];
        if (!next?.r) return;
        if (q.region.some(seg => seg.p > next.p || (seg.p === next.p && (seg.r?.[3] ?? 1) > next.r![1] + 0.04))) {
          faults.push(`${q.n} runs into ${inOrder[i + 1].n}`);
        }
        // A quarter page of scheme between two chips is an answer nobody can open.
        const last = q.region[pages.length - 1];
        const skipped = Object.keys(noAnswer).map(Number).filter(p => p > last.p && p < next.p).length;
        if (next.p - last.p - skipped + next.r[1] - (last.r?.[3] ?? 1) > 0.25) {
          faults.push(`scheme between ${q.n} and ${inOrder[i + 1].n} is on no chip`);
        }
      });
      expect(faults, `${key} chips that show another question or miss part of their own`).toEqual([]);
    });
  }

  it('every Junior Cycle paper with Answers on has its map checked here', () => {
    const checked = new Set(jcMaps.map(({ year, file }) => `${year}/${file}`));
    const missing: string[] = [];
    for (const [subjectId, entries] of Object.entries(PAPER_TRAIL_INDEX)) {
      if (!subjectId.startsWith('jc-')) continue;
      for (const entry of entries) {
        for (const item of entry.papers) {
          if (item.answers === 1 && !checked.has(`${entry.year}/${item.doc.f}.json`)) missing.push(`${entry.year}/${item.doc.f}`);
        }
      }
    }
    expect(missing).toEqual([]);
  });
});
