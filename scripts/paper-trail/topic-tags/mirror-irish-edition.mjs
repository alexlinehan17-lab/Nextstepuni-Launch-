/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A Junior Cycle paper is printed in an English and an Irish edition with the
 * same questions under the same numbers. The cards are filed from the English
 * one, so the Irish edition's topic tags are made the same, question for
 * question; otherwise one printed question sits under two topics in Topic Atlas.
 * A paper printed in one edition only is left as it is.
 *
 *   node scripts/paper-trail/topic-tags/mirror-irish-edition.mjs jc-french jc-german
 *   node scripts/paper-trail/topic-tags/build-tags.mjs
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const TAGS = join(dirname(fileURLToPath(import.meta.url)), 'tags');
const sitting = paper => `${paper.year}|${paper.level}|${paper.paperKey}`;

for (const id of process.argv.slice(2)) {
  if (!/^jc-[a-z0-9-]+$/.test(id)) throw new Error(`${id} is not a Junior Cycle subject`);
  const file = join(TAGS, `${id}.json`);
  const papers = JSON.parse(readFileSync(file, 'utf8'));
  const english = new Map(papers.filter(paper => paper.lang === 'ev').map(paper => [sitting(paper), paper]));
  let changed = 0;
  for (const paper of papers) {
    const twin = paper.lang === 'iv' ? english.get(sitting(paper)) : undefined;
    if (!twin || JSON.stringify(paper.q) === JSON.stringify(twin.q)) continue;
    const printed = new Set(paper.q.map(question => question.n));
    const missing = twin.q.filter(question => !printed.has(question.n)).map(question => question.n);
    if (missing.length) throw new Error(`${id} ${sitting(paper)}: the Irish edition has no question ${missing.join(', ')}`);
    paper.q = structuredClone(twin.q);
    changed += 1;
  }
  if (changed) writeFileSync(file, `${JSON.stringify(papers, null, 1)}\n`);
  console.log(`${id}: ${changed} Irish edition(s) filed as their English ones`);
}
