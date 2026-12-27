/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Topic Vault deep links — open the vault straight at a subject + topic from a
 * shared URL, and build such a URL to share.
 *
 * SAFE BY CONSTRUCTION: this only reads the boot-time URL snapshot
 * (utils/bootParams, captured before NavigationContext rewrites the URL), or a
 * link opened in place (utils/inPlaceLink, read the same way), and builds strings. It never touches window.history / popstate, so the worst case
 * is a link that simply doesn't restore (a missing feature) — never broken app
 * navigation. The subject-only case is left to Paper Trail's existing paper-list
 * deep link; this adds the `topic` dimension.
 */

import { getLinkParam, linkGeneration } from '../../utils/inPlaceLink';
import { atlasArchives, hasPreviousTopic, modelTopicsForQuestion, sectionsInTopic } from './atlasModel';
import { logicalQuestionIdentity, questionsForTopics, topicsForSubject, type TopicSibling } from './topics';

export interface VaultLocation {
  subjectId: string;
  subtopicId: string;
}

/** Validate a (subject, topic) pair against the committed tags. */
function validLocation(subjectId: string | null, topic: string | null): VaultLocation | null {
  if (!subjectId || !topic) return null;
  return hasPreviousTopic(subjectId, topic) || topicsForSubject(subjectId).some(t => t.subtopicId === topic)
    ? { subjectId, subtopicId: topic }
    : null;
}

/** Is there a valid topic deep link to open the vault at? Non-consuming, so the
 *  host view can decide to mount the vault before the feed consumes the target. */
export function hasInitialVaultTopic(): boolean {
  return validLocation(getLinkParam('subject'), getLinkParam('topic')) !== null;
}

/** The link generation already read (utils/inPlaceLink): each link is read once. */
let consumedGeneration = -1;

/** The subject + topic to open from a shared link — ONCE per link. Returns
 *  null after the first read so normal in-app navigation to the vault isn't
 *  hijacked back to the deep-linked topic. */
export function consumeInitialVaultLocation(): VaultLocation | null {
  if (consumedGeneration === linkGeneration()) return null;
  consumedGeneration = linkGeneration();
  return validLocation(getLinkParam('subject'), getLinkParam('topic'));
}

/** Reset the once-guard — test-only. */
export function __resetVaultDeepLinkForTest(): void {
  consumedGeneration = -1;
}

/** A shareable absolute URL that reopens the vault at this topic. Mirrors the
 *  app's own nav params (view=innovation-zone, tool=paper-trail) so the tool
 *  mounts, then the topic/subject deep-link params it carries are read at boot. */
export function buildVaultLink(subjectId: string, subtopicId: string, origin?: string, pathname?: string): string {
  const p = new URLSearchParams();
  p.set('view', 'innovation-zone');
  p.set('tool', 'paper-trail');
  p.set('subject', subjectId);
  p.set('topic', subtopicId);
  const base = `${origin ?? window.location.origin}${pathname ?? window.location.pathname}`;
  return `${base}?${p.toString()}`;
}

/** The question a card's Atlas link names: year, level, booklet and question beside the topic.
 *  Read with the topic link, so the feed opens on that question's year and level. */
export interface VaultFocus { year?: number; level?: string; n?: string; fileid?: string }

/**
 * A heading can keep its identity while a misfiled question moves elsewhere.
 * Keep the requested list whenever it still contains the question, including
 * archived selections. Only follow a move for an unambiguous printed question.
 */
export function topicForVaultFocus(subject: string, topic: string, focus: VaultFocus | null): string {
  if (!focus?.year || !focus.level || !focus.n) return topic;
  let fileid = focus.fileid;
  if (!fileid) {
    const matches = questionsForTopics(subject, null).filter(q =>
      q.year === focus.year && q.level === focus.level && q.n === focus.n);
    if (matches.length !== 1) return topic;
    fileid = matches[0].fileid;
  }
  for (const archive of atlasArchives(subject)) {
    const address = [archive, focus.year, focus.level, fileid, focus.n] as const;
    if (sectionsInTopic(topic, ...address).length) return topic;
    const ids = modelTopicsForQuestion(...address);
    if (ids?.length) return ids[0];
  }
  return topic;
}

export function initialVaultFocus(): VaultFocus | null {
  const year = Number(getLinkParam('year'));
  const level = getLinkParam('level');
  const n = getLinkParam('q');
  const fileid = getLinkParam('fileid');
  if (!year && !level) return null;
  return {
    ...(Number.isInteger(year) && year >= 1990 && year <= 2100 ? { year } : {}),
    ...(level && ['higher', 'ordinary', 'foundation', 'common'].includes(level) ? { level } : {}),
    ...(n ? { n } : {}),
    ...(fileid ? { fileid } : {}),
  };
}

/** One edition per printed question, newest first: the preferred language where it exists, the other
 *  edition otherwise (the topic page's own order). */
export function oneEditionNewestFirst(editions: TopicSibling[], langPref: 'ev' | 'iv', focus?: VaultFocus | null) {
  const byQ = new Map<string, TopicSibling>();
  for (const q of editions) {
    const key = logicalQuestionIdentity(q);
    const cur = byQ.get(key);
    // A bilingual source booklet (e.g. Classical Studies Paper X) can
    // share both question number and language with the main paper.
    // Honour the linked file for that question while the language matches.
    const linked = focus?.fileid === q.fileid && focus.year === q.year
      && focus.level === q.level && focus.n === q.n;
    if (!cur || (q.lang === langPref && (cur.lang !== langPref || linked))) byQ.set(key, q);
  }
  return [...byQ.values()].sort((a, b) => b.year - a.year || a.level.localeCompare(b.level) || a.n.localeCompare(b.n, undefined, { numeric: true }));
}

/** Put the linked question first without hiding the rest of the topic. Older
 * links without a booklet still work when their question number is unique. */
export function prioritiseVaultFocus<T extends { year: number; level: string; n: string; fileid: string }>(questions: T[], focus: VaultFocus | null): T[] {
  if (!focus?.n) return questions;
  const matches = questions.filter(q => q.n === focus.n
    && (focus.year === undefined || q.year === focus.year)
    && (!focus.level || q.level === focus.level)
    && (!focus.fileid || q.fileid === focus.fileid));
  // A legacy ambiguous link must not pretend one sitting is the exact target.
  if (matches.length !== 1) return questions;
  const target = matches[0];
  return [target, ...questions.filter(q => q !== target)];
}
