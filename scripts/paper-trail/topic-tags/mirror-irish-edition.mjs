/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A Junior Cycle paper is printed in an English and an Irish edition with the
 * same questions under the same numbers. The cards are filed from the English
 * one, so the Irish edition's topic tags are made the same, question for
 * question; otherwise one printed question sits under two topics in Topic Atlas.
 * The questions an Irish edition prints are read from its answer map
 * (scripts/paper-trail/answers), not from its tags, which may have been made
 * before a section was carded (listening). An Irish edition that has an answer
 * map and no tags is given them; a paper printed in one edition only is left as
 * it is.
 *
 *   node scripts/paper-trail/topic-tags/mirror-irish-edition.mjs jc-french jc-german
 *   node scripts/paper-trail/topic-tags/build-tags.mjs
 */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const TAGS = join(HERE, 'tags');
const ANSWERS = join(HERE, '..', 'answers');
const sitting = paper => `${paper.year}|${paper.level}|${paper.paperKey}`;

/** The question numbers a paper's answer map lists, or null when it has no map. */
export function questionsInAnswerMap(paper) {
  const file = join(ANSWERS, String(paper.year), `${paper.fileid}.json`);
  return existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')).q.map(question => question.n) : null;
}

/** The subject's papers with each Irish edition filed as its English one, and how many were changed or added. */
export function mirrorIrishEditions(id, papers, printedIn = questionsInAnswerMap) {
  const out = structuredClone(papers);
  let changed = 0;
  let added = 0;
  const refuse = (paper, known) => {
    const missing = paper.q.map(question => question.n).filter(n => !known.has(n));
    if (missing.length) throw new Error(`${id} ${sitting(paper)}: the Irish edition has no question ${missing.join(', ')}`);
  };
  for (const twin of papers.filter(paper => paper.lang === 'ev')) {
    const irish = out.filter(paper => paper.lang === 'iv' && sitting(paper) === sitting(twin));
    for (const paper of irish) {
      if (JSON.stringify(paper.q) === JSON.stringify(twin.q)) continue;
      refuse(twin, new Set([...paper.q.map(question => question.n), ...(printedIn(paper) ?? [])]));
      paper.q = structuredClone(twin.q);
      changed += 1;
    }
    if (irish.length || !/EV\.pdf$/.test(twin.fileid)) continue;
    const paper = { ...structuredClone(twin), lang: 'iv', fileid: twin.fileid.replace(/EV\.pdf$/, 'IV.pdf') };
    const printed = printedIn(paper);
    if (!printed) continue;
    refuse(twin, new Set(printed));
    const earlier = out.findIndex(other => other.lang === 'iv' && other.year < paper.year);
    out.splice(earlier < 0 ? out.length : earlier, 0, paper);
    added += 1;
  }
  return { papers: out, changed, added };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  for (const id of process.argv.slice(2)) {
    if (!/^jc-[a-z0-9-]+$/.test(id)) throw new Error(`${id} is not a Junior Cycle subject`);
    const file = join(TAGS, `${id}.json`);
    const { papers, changed, added } = mirrorIrishEditions(id, JSON.parse(readFileSync(file, 'utf8')));
    if (changed || added) writeFileSync(file, `${JSON.stringify(papers, null, 1)}\n`);
    console.log(`${id}: ${changed} Irish edition(s) filed as their English ones, ${added} added`);
  }
}
