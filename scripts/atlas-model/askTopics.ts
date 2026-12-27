/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The single model's topic record (plan section 5; Alex, 18 Nov 2026: "if it is under x in Mark Bank, it's under x
 * in Topic Atlas"). Every subject has ONE heading list, and every ask (card) is filed under the heading for what that
 * part asks. The decisions live in scripts/atlas-model/filings/<subject>.json (how each was decided:
 * CARD-STANDARD.md section 9); this module turns a filing into data/atlasModel/<subject>.json, which the Mark Bank
 * and the Topic Atlas both read (components/PaperTrail/atlasModel.ts). It is also what the automatic check re-runs,
 * so the committed record can never drift from the deck, the filing or the Atlas.
 */
import { JUNIOR_SUBJECTS, SUBJECTS, loadCards, levelsFor } from '../../components/MarkBank/deck';
import { JUNIOR_DECKS } from '../../components/MarkBank/cards/juniorDecks';
import { topicsForPaper } from '../../components/PaperTrail/topics';
import { physicalEducationTask } from '../../components/PaperTrail/physicalEducationTasks';
import { examTopicDefinition } from '../../data/examTopics/registry';
import { CURRICULUM } from '../../curriculum';
import type { PaperLang, PaperLevel } from '../../types/paperTrail';
import { isWrittenPracticeCard, type SecCard } from '../../types/markBank';
import { englishBooklet } from '../../components/PaperTrail/atlasModel';
import { addressContext, atlasAddress } from './cardAtlasAddress';
import { publishedStudyTopics } from './studyTopics';
import { atlasSubjectFor } from './checks';

/** How a filing was decided: x = the card's topic crosswalks to one heading; xa = to several, narrowed to one by the
 *  Atlas question; j = a one-to-one join of the subject's two topic lists; r2 = two independent readers agreed;
 *  r1 = one reader, whose heading agrees with both the card's topic and the Atlas listing (not sampled for a second);
 *  r3 = a third reader settled a difference; rs = settled by evidence and confirmed by a sampled second reading;
 *  read = read against the published outcomes, including the full stem and marking points when needed. */
export type FilingHow = 'x' | 'xa' | 'j' | 'r1' | 'r2' | 'r3' | 'rs' | 'read';

// An older booklet or a practical brief can have a printed question but no authored
// Mark Bank card. Keep its actual sections, topics and old link targets separate from cards.
type AtlasOnlyRow<T> = [string, number, string, string, string, Array<[string, T[]]>, string[]];

export interface SubjectFiling {
  atlasOnly?: AtlasOnlyRow<string>[];
  v: 1;
  subject: string;
  examYear?: number;
  /** Old links identify exactly their former parts, including when a heading split. */
  previous?: Record<string, string[]>;
  /** Printed sections, independent of the skills used to study the course. */
  sections?: Record<string, string[]>;
  listeningOnly?: string[];
  /** Reviewed edition-specific rows. Numbering and granularity can differ between translations. */
  translations?: Array<[string, number, string, string, string, string[]]>;
  /** Where the heading list comes from, in words. */
  headingSource: string;
  groups: Array<{ id: string; level: string; label: string; topics: string[] }>;
  /** card id -> [heading ids, how decided] */
  asks: Record<string, [string[], FilingHow]>;
}

export interface AskTopicFile {
  atlasOnly?: AtlasOnlyRow<number>[];
  v: 2;
  subjectId: string;
  previous?: Record<string, string[]>;
  /** Printed sections, independent of the skills used to study the course. */
  sections?: Record<string, string[]>;
  listeningOnly?: string[];
  /** Reviewed edition-specific rows. Numbering and granularity can differ between translations. */
  translations?: Array<[string, number, string, string, string, string[]]>;
  headingSource: string;
  groups: Array<{ id: string; level: string; label: string; topics: number[] }>;
  topics: Array<{ id: string; level: string; code: string; title: string }>;
  /** [Atlas subject, year, level, booklet, printed question number, [[card id, [topic index…]]…]] */
  questions: Array<[string, number, string, string, string, Array<[string, number[]]>]>;
  /** Asks whose printed question the Atlas does not list yet: [card id, [topic index…]]. */
  unplaced: Array<[string, number[]]>;
  /** Question aliases: older or duplicate Atlas rows that list a printed question again, each with the cards filed on
   *  the question(s) it stands for: [Atlas subject, year, level, booklet, printed number, [card id…]]. Card ids only:
   *  each card's headings stay in `questions`, stored once (M3). Absent for a subject with none. */
  aliases?: Array<[string, number, string, string, string, string[]]>;
}

const FILINGS = import.meta.glob('./filings/*.json', { eager: true, import: 'default' }) as Record<string, SubjectFiling>;
export const FILED_SUBJECTS: string[] = Object.values(FILINGS).map(f => f.subject).sort();
/** Subjects the app reads (data/atlasModel/headings.json lists exactly these). Subjects join a few per pull request;
 *  physics, home-economics, maths, japanese, russian and lcvp join after the Codex release lands. */
export const MODEL_SUBJECTS: readonly string[] = ['biology', 'chemistry', 'agricultural-science',
  'business', 'accounting', 'economics', 'politics-and-society', 'religious-education', 'history',
  'maths', 'physics', 'lcvp', 'russian', 'home-economics', 'japanese',
  'geography', 'construction-studies', 'engineering', 'dcg', 'technology', 'computer-science', 'applied-maths',
  'physical-education', 'art', 'classical-studies', 'music',
  'english', 'irish', 'french', 'german', 'spanish', 'italian', 'latin', 'ancient-greek', 'arabic', 'hebrew-studies', 'bulgarian',
  'croatian', 'czech', 'danish', 'dutch', 'estonian', 'finnish', 'hungarian', 'latvian', 'lithuanian', 'maltese',
  'mandarin-chinese', 'modern-greek', 'polish', 'portuguese', 'romanian', 'slovakian', 'slovenian', 'swedish', 'ukrainian',
  'physics-and-chemistry',
  // A Junior Cycle subject joins once its lane has committed both its deck (registered in cards/juniorDecks.ts by
  // build-deck.mjs) and its filing (filings/<jc id>.json): from then on build-ask-topics writes its record and the
  // headings manifest lists it, and both Atlas checks gate it like any other subject (jc/groundwork/REQUESTS.md 7).
  ...FILED_SUBJECTS.filter(id => id.startsWith('lca-')),
  ...JUNIOR_SUBJECTS.map(subject => subject.id).filter(id => id in JUNIOR_DECKS && FILED_SUBJECTS.includes(id))];
export const filingFor = (subject: string): SubjectFiling | null => Object.values(FILINGS).find(f => f.subject === subject) ?? null;

const curriculumLabel = new Map(CURRICULUM.flatMap(c => c.strands.flatMap(s => s.subtopics.map(t => [t.id, t.name] as const))));
const labelOf = (id: string) => examTopicDefinition(id)?.label ?? curriculumLabel.get(id) ?? null;
const splitLabel = (label: string) => {
  const m = /^((?:\d+(?:\.\d+)*\.?)|(?:U\d+)|(?:[A-J][.:])|(?:EUR\d\.)|(?:\d\.\s?IRL))\s+(.*)$/.exec(label.trim());
  return m ? { code: m[1].replace(/[.:]$/, ''), title: m[2] } : { code: '', title: label.trim() };
};

export interface AskDerivation { file: AskTopicFile; problems: string[] }

export async function deriveAskTopics(subjectId: string): Promise<AskDerivation> {
  const filing = filingFor(subjectId);
  if (!filing) throw new Error(`${subjectId} has no filing (scripts/atlas-model/filings/${subjectId}.json)`);
  const problems: string[] = [];
  const source = filing.examYear ? publishedStudyTopics(subjectId, filing.examYear) : undefined;
  if (source && (JSON.stringify(source.groups) !== JSON.stringify(filing.groups) || source.headingSource !== filing.headingSource)) {
    problems.push(`${subjectId}: filing does not match the cited specification and order`);
  }
  const topicIds = [...new Set(filing.groups.flatMap(g => g.topics))];
  const index = new Map(topicIds.map((id, i) => [id, i]));
  const topics = source?.topics ?? topicIds.map(id => {
    const label = labelOf(id);
    if (!label) problems.push(`heading ${id} is neither an Atlas exam topic nor a curriculum topic`);
    const level = examTopicDefinition(id)?.level ?? 'all';
    return { id, level, ...splitLabel(label ?? id) };
  });
  const levelOk = (id: string, level: string) => { const l = topics[index.get(id)!].level; return l === 'all' || l === level || l === 'common' || level === 'common'; };
  const cards: SecCard[] = [];
  for (const level of levelsFor(subjectId)) cards.push(...await loadCards(subjectId, level));
  const ids = new Set(cards.map(c => c.id));
  for (const [old, parts] of Object.entries(filing.previous ?? {})) {
    if (index.has(old) || parts.some(id => !ids.has(id))) problems.push(`${subjectId}: invalid previous topic ${old}`);
  }
  for (const id of Object.keys(filing.asks)) if (!ids.has(id)) problems.push(`${id}: filed but not a card`);
  if (filing.sections) {
    const parts = Object.values(filing.sections).flat();
    if (new Set(parts).size !== ids.size || parts.length !== ids.size || parts.some(id => !ids.has(id))
      || Object.entries(filing.sections).some(([label, entries]) => !label.trim() || !entries.length)) {
      problems.push(`${subjectId}: each part must have exactly one printed section`);
    }
  }
  const listeningOnly = new Set(filing.listeningOnly ?? []);
  for (const id of listeningOnly) {
    if (!index.has(id)) problems.push(`${subjectId}: unknown listening heading ${id}`);
  }
  if (source) {
    const modes = new Map<string, Set<boolean>>();
    for (const card of cards) for (const id of filing.asks[card.id]?.[0] ?? []) {
      const row = modes.get(id) ?? new Set<boolean>();
      row.add(!isWrittenPracticeCard(card));
      modes.set(id, row);
    }
    // An Applied paper may have a theme assessed only in its listening
    // section. Include the printed parts even before a practice deck exists.
    if (subjectId.startsWith('lca-') && listeningOnly.size) {
      for (const [, , , , , sections] of filing.atlasOnly ?? []) for (const [, headings] of sections) {
        const listening = headings.some(id => listeningOnly.has(id));
        for (const id of headings) {
          const row = modes.get(id) ?? new Set<boolean>();
          row.add(listening);
          modes.set(id, row);
        }
      }
    }
    for (const [id, row] of modes) {
      if (!row.has(false)) listeningOnly.add(id);
      if (row.has(false) && listeningOnly.has(id)) problems.push(`${id}: a written part cannot be hidden in Listening Studio`);
    }
  }
  const home = atlasSubjectFor(subjectId) ?? subjectId;
  const ctx = addressContext(cards);
  const byQuestion = new Map<string, AskTopicFile['questions'][number]>();
  const unplaced: AskTopicFile['unplaced'] = [];
  // Alias rows a placed card names (cardAtlasAddress.ts `aliases`), kept until every card's own question is known.
  const aliasClaims: Array<{ cardId: string; atlas: string; year: number; level: string; fileid: string; listed: Set<string>; rows: string[] }> = [];
  for (const card of [...cards].sort((a, b) => a.id.localeCompare(b.id))) {
    const filed = filing.asks[card.id];
    if (!filed || !filed[0].length) { problems.push(`${card.id}: not filed`); continue; }
    const bad = filed[0].filter(id => !index.has(id) || !levelOk(id, card.level));
    if (bad.length) { problems.push(`${card.id}: ${bad.join(', ')} not a ${card.level} heading of the list`); continue; }
    const at = filed[0].map(id => index.get(id)!).sort((a, b) => a - b);
    const a = atlasAddress(card, home, ctx);
    let placed = false;
    if (!('fail' in a) && a.peTask) {
      // Physical Education: the Atlas question is the reviewed task row (as the checks place it).
      const atlas = a.atlas ?? home;
      const task = physicalEducationTask({ subjectId: atlas, level: card.level as PaperLevel, year: card.year, lang: 'ev', fileid: a.fileid, n: String(a.cands[0]) });
      if (task) {
        const key = `${atlas}|${card.year}|${card.level}|${task.fileid}|${task.n}`;
        const entry = byQuestion.get(key) ?? [atlas, card.year, card.level, task.fileid, task.n, []];
        entry[5].push([card.id, at]);
        byQuestion.set(key, entry);
        placed = true;
      }
    } else if (!('fail' in a)) {
      const atlas = a.atlas ?? home;
      for (const lang of ['ev', 'iv'] as PaperLang[]) {
        const paper = topicsForPaper(atlas, card.year, card.level as PaperLevel, lang, a.fileid);
        if (!paper) continue;
        let n: string | undefined;
        for (const cand of a.cands) {
          if (typeof cand === 'string') n = paper.q.find(x => x.n === cand)?.n;
          else if (paper.q.some(x => x.n === cand.ifHas)) n = paper.q.find(x => x.n === cand.n)?.n;
          if (n) break;
        }
        if (!n) break;
        const key = `${atlas}|${card.year}|${card.level}|${paper.fileid}|${n}`;
        const entry = byQuestion.get(key) ?? [atlas, card.year, card.level, paper.fileid, n, []];
        entry[5].push([card.id, at]);
        byQuestion.set(key, entry);
        if (a.aliases?.length) {
          aliasClaims.push({ cardId: card.id, atlas, year: card.year, level: card.level, fileid: paper.fileid, listed: new Set(paper.q.map(x => x.n)), rows: a.aliases });
        }
        placed = true;
        break;
      }
    }
    if (!placed) unplaced.push([card.id, at]);
  }
  const byPrinted = (a: { 0: string; 1: number; 2: string; 3: string; 4: string }, b: typeof a) => a[0].localeCompare(b[0])
    || b[1] - a[1] || a[2].localeCompare(b[2]) || a[3].localeCompare(b[3]) || a[4].localeCompare(b[4], undefined, { numeric: true });
  const questions = [...byQuestion.values()].sort(byPrinted);
  // A question alias is a row of the card's own booklet (so the same subject, year, level and booklet) that the Atlas
  // lists and that has no card of its own: a row with its own cards is a question, and its cards win. The app reads
  // an Irish-language edition's question as its English one's (atlasModel.ts), so that is checked as well.
  const ownQuestion = new Set([...byQuestion.values()].map(q => `${q[0]}|${q[1]}|${q[2]}|${englishBooklet(q[3])}|${q[4]}`));
  const aliasRows = new Map<string, NonNullable<AskTopicFile['aliases']>[number]>();
  for (const claim of aliasClaims) {
    for (const n of claim.rows) {
      if (!claim.listed.has(n)) continue; // the booklet lists no such row (an Irish parent chain names every level)
      if (ownQuestion.has(`${claim.atlas}|${claim.year}|${claim.level}|${englishBooklet(claim.fileid)}|${n}`)) continue;
      const key = `${claim.atlas}|${claim.year}|${claim.level}|${claim.fileid}|${n}`;
      const entry = aliasRows.get(key) ?? [claim.atlas, claim.year, claim.level, claim.fileid, n, []];
      if (!entry[5].includes(claim.cardId)) entry[5].push(claim.cardId);
      aliasRows.set(key, entry);
    }
  }
  const aliases = [...aliasRows.values()].sort(byPrinted);
  const translations = [...(filing.translations ?? [])].sort(byPrinted);
  if (translations.length) {
    const source = new Map(questions.flatMap(([atlas, year, level, file, , parts]) =>
      parts.map(([id]) => [id, [atlas, year, level, file].join('|')] as const)));
    const seen = new Set(questions.map(q => q.slice(0, 5).join('|')));
    for (const [atlas, year, level, file, n, ids] of translations) {
      const row = [atlas, year, level, file, n].join('|');
      const original = [atlas, year, level, englishBooklet(file)].join('|');
      if (seen.has(row) || aliasRows.has(row) || file === englishBooklet(file) || !ids.length
        || new Set(ids).size !== ids.length || ids.some(id => source.get(id) !== original)) {
        problems.push(`${subjectId}: invalid translated question ${row}`);
      }
      seen.add(row);
    }
  }
  const atlasOnly: AtlasOnlyRow<number>[] = [];
  const occupied = new Set([...aliasRows.keys(), ...translations.map(q => q.slice(0, 5).join('|'))]);
  for (const [atlas, year, level, file, n, sections, previous] of filing.atlasOnly ?? []) {
    const row = [atlas, year, level, file, n].join('|');
    const printed = [atlas, year, level, englishBooklet(file), n].join('|');
    if (occupied.has(row) || ownQuestion.has(printed) || !sections.length ||
        sections.some(([name, ids]) => (filing.sections && !name.trim()) || !ids.length ||
          ids.some(id => !index.has(id) || !levelOk(id, level)) || new Set(ids).size !== ids.length) ||
        previous.some(id => !Object.prototype.hasOwnProperty.call(filing.previous ?? {}, id))) {
      problems.push(`${subjectId}: invalid or already carded Atlas question ${row}`);
    }
    occupied.add(row);
    atlasOnly.push([atlas, year, level, file, n, sections.map(([name, ids]) => [name, ids.map(id => index.get(id)!)]), previous]);
  }
  return {
    problems,
    file: {
      v: 2, subjectId, headingSource: filing.headingSource,
      groups: filing.groups.map(g => ({ id: g.id, level: g.level, label: g.label, topics: g.topics.map(id => index.get(id)!) })),
      topics, questions, unplaced,
      ...(filing.sections ? { sections: filing.sections } : {}),
      ...(listeningOnly.size ? { listeningOnly: [...listeningOnly] } : {}),
      ...(filing.previous ? { previous: filing.previous } : {}),
      // Only a subject with aliases carries the field, so every other subject's record stays byte-identical.
      ...(aliases.length ? { aliases } : {}),
      ...(atlasOnly.length ? { atlasOnly: atlasOnly.sort(byPrinted) } : {}),
      ...(translations.length ? { translations } : {}),
    },
  };
}

/** Every Mark Bank subject with cards, for the coverage check that every one has a filing. */
export const CARDED_SUBJECTS = SUBJECTS.map(s => s.id);
