/** @license SPDX-License-Identifier: Apache-2.0
 *
 * The archive anchors do not distinguish every restart at Q1 or every part
 * of a common question. Keep the existing numbers as link identities. The
 * reviewed printed address is also the fallback for a missing or wrong crop.
 */
import printed from '../../data/paperTrail/lcaTasks.json';
import type { PaperTopicTags } from '../../types/paperTrailTopics';

type Address = { subjectId: string; year?: number; fileid: string; n: string };
type PrintedTask = [
  n: string, page: number, section: string, number: string,
  addedPrimary: string | null, openPage: boolean, parts?: Record<string, string>,
];
type Booklet = [subjectId: string, year: number, fileid: string, tasks: PrintedTask[]];
type Task = { page: number; section: string; number: string; openPage: boolean; parts?: Record<string, string> };

const key = (subjectId: string, year: number, fileid: string) => `${subjectId}|${year}|${fileid}`;
const booklets = new Map((printed as Booklet[]).map(([id, year, fileid, tasks]) => [
  key(id, year, fileid), new Map(tasks.map(([n, page, section, number, addedPrimary, openPage, parts]) => [
    n, { page, section, number, addedPrimary, openPage, parts },
  ])),
]));

export function lcaTask(q: Address): Task | undefined {
  if (!q.year || !q.subjectId.startsWith('lca-')) return undefined;
  return booklets.get(key(q.subjectId, q.year, q.fileid))?.get(q.n);
}

export function lcaQuestionLabel(q: Address, topicId?: string | null, short = false): string | undefined {
  const task = lcaTask(q);
  if (!task) return undefined;
  const { section, number, page, parts } = task;
  const letters = topicId && parts?.[topicId];
  const prefix = q.subjectId === 'lca-gaeilge-chumarsaideach' || q.fileid.endsWith('IV.pdf') ? 'Ceist' : 'Question';
  const label = /^\d+$/.test(number) ? (short ? 'Q' : `${prefix} `) + number : number;
  const sub = letters ? ' ' + [...letters].map(x => `(${x})`).join(', ') : '';
  return [section, label + sub, !short && task.openPage ? `p. ${page}` : ''].filter(Boolean).join(short ? ' ' : ' · ');
}

export function withLcaTasks(papers: PaperTopicTags[]): PaperTopicTags[] {
  return papers.map(p => {
    if (!p.subjectId.startsWith('lca-')) return p;
    const tasks = booklets.get(key(p.subjectId, p.year, p.fileid));
    if (!tasks) return p;
    const existing = new Map(p.q.map(q => [q.n, q]));
    const merged = new Map<string, PaperTopicTags['q'][number]>();
    for (const [n, task] of tasks) {
      const row = existing.get(n);
      if (row) merged.set(n, row);
      else if (task.addedPrimary) merged.set(n, { n, primary: task.addedPrimary });
    }
    // A partial address list only corrects page numbers. Keep the paper order.
    return merged.size > p.q.length && p.q.every(q => merged.has(q.n))
      ? { ...p, q: [...merged.values()] }
      : p;
  });
}
