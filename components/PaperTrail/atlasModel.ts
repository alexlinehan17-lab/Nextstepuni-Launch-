/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The single model (plan section 5; Alex, 18 Nov 2026: "if it is under x in Mark Bank, it's under x in Topic
 * Atlas"): one topic record per ask, read by the Mark Bank and the Topic Atlas alike.
 *
 * - M1. The unit is the ask; its id is the card id. A printed question is the group of its asks.
 * - M2. One heading list per subject, shown the same in both tools (data/atlasModel/headings.json, small, eager).
 * - M3. Each ask's headings are stored once (data/atlasModel/<subject>.json, generated from
 *   scripts/atlas-model/filings/<subject>.json); a printed question's headings are its parts' headings. A subject's
 *   asks load only when that subject opens (loadAtlasModel), so no student downloads another subject's filing.
 * - M4. The link both ways: a card knows its Atlas question and heading; an Atlas question knows its cards. An older or
 *   duplicate row that lists a printed question again (a question alias) knows the cards of the question it stands
 *   for, and shows their headings; each card still links to its one question.
 *
 * Free of the Atlas's tag files and the exam-topic registry, so the Mark Bank can import it without pulling the
 * Atlas into its chunk. Curriculum ids stay where they were (card.topicId, modules, quizzes, progress).
 */
import manifest from '../../data/atlasModel/headings.json';

type AtlasAddress = [string, number, string, string, string];
interface ManifestSubject {
  listeningOnly?: string[];
  previous?: Record<string, number[]>;
  formerLevels?: Record<string, string[]>;
  formerQuestions?: AtlasAddress[];
  mixedQuestions?: AtlasAddress[];
  editionOverrides?: AtlasAddress[];
  subjectId: string;
  /** Atlas subjects that show this subject's questions (History: history and history-early-modern). */
  atlasIds: string[];
  headingSource: string;
  groups: Array<{ id: string; level: string; label: string; atlasId: string; topics: number[] }>;
  topics: Array<{ id: string; level: string; code: string; title: string }>;
}

interface AskTopicFile {
  atlasOnly?: Array<[...AtlasAddress, Array<[string, number[]]>, string[]]>;
  sections?: Record<string, string[]>;
  v: 2;
  subjectId: string;
  /** [Atlas subject, year, level, booklet, printed question number, [[card id, [topic index…]]…]] */
  questions: Array<[string, number, string, string, string, Array<[string, number[]]>]>;
  /** Asks whose printed question the Atlas does not list yet. */
  unplaced: Array<[string, number[]]>;
  /** Pre-reconciliation links point at the parts they originally selected. */
  previous?: Record<string, string[]>;
  /** Question aliases (absent for most subjects): an older or duplicate row of a booklet that lists a printed question
   *  again, with the cards filed on the question(s) it stands for. [Atlas subject, year, level, booklet, printed
   *  number, [card id…]]; the cards' headings are their own records in `questions`. */
  /** Reviewed edition-specific rows. Numbering and granularity can differ between translations. */
  translations?: Array<[string, number, string, string, string, string[]]>;
  aliases?: Array<[string, number, string, string, string, string[]]>;
}

export interface ModelHeading { id: string; level: string; code: string; title: string; label: string }
export interface ModelHeadingGroup { id: string; level: string; label: string; atlasId: string; topics: ModelHeading[] }

export interface AskRecord {
  paperSection?: string;
  cardId: string;
  subjectId: string;
  atlasSubjectId: string;
  year: number;
  level: string;
  /** The question booklet, as the Atlas files it ("LC025ALP040EV.pdf"); '' when the Atlas does not list it yet. */
  fileid: string;
  /** The printed question number the Atlas lists; '' when it does not list it yet. */
  n: string;
  topics: ModelHeading[];
}

const SUBJECTS = (manifest as { subjects: ManifestSubject[] }).subjects;
const bySubject = new Map<string, { entry: ManifestSubject; headings: ModelHeading[]; groups: ModelHeadingGroup[] }>();
const subjectOfAtlas = new Map<string, string>();
for (const entry of SUBJECTS) {
  const headings = entry.topics.map(t => ({ ...t, label: t.code ? `${t.code} ${t.title}` : t.title }));
  const groups = entry.groups.map(g => ({ id: g.id, level: g.level, label: g.label, atlasId: g.atlasId, topics: g.topics.map(i => headings[i]) }));
  bySubject.set(entry.subjectId, { entry, headings, groups });
  for (const atlasId of entry.atlasIds) subjectOfAtlas.set(atlasId, entry.subjectId);
}
// Some courses use the same element under several strands. A standalone
// title (link, search result or practice page) needs the strand for context.
for (const { headings, groups } of bySubject.values()) {
  const seen = new Set<string>();
  const repeated = new Set<string>();
  for (const h of headings) {
    if (seen.has(h.title)) repeated.add(h.title);
    seen.add(h.title);
  }
  for (const group of groups) for (const h of group.topics) {
    if (repeated.has(h.title) && group.label.includes(': ')) {
      h.label = group.label.slice(group.label.indexOf(': ') + 2) + ' · ' + h.title;
    }
  }
}
const headingById = new Map<string, ModelHeading>();
for (const { headings } of bySubject.values()) for (const h of headings) if (!headingById.has(h.id)) headingById.set(h.id, h);
/** A heading's exact title within its group. Printed codes have a field of their own. */
export const modelHeadingTitle = (topicId: string): string | undefined => headingById.get(topicId)?.title;
/** The full label when the strand or code is not otherwise visible. */
export const modelHeadingLabel = (topicId: string): string | undefined => headingById.get(topicId)?.label;

/**
 * The Paper Trail subject a Mark Bank card's documents are filed under: the folder in papers/lc/<subject>/ in
 * Storage, and the `subject=` of a Paper Trail link. It is the Atlas id this manifest gives the card's subject
 * (`home-economics` is filed as `home-economics-s-and-s`, `lcvp` as `link-modules`, `maths` as `mathematics`,
 * `applied-maths` as `applied-mathematics`, `dcg` as `design-and-communication-graphics`), as the deck build
 * reads the archive (scripts/markbank/paperIndex.mjs, CORPUS_KEY). History is examined as two papers, Later
 * Modern and Early Modern, filed as two subjects: an Early Modern card names its field in its citation
 * (paperIndex.mjs corpusSubjectFor), and its paper is filed as `history-early-modern`. The one History marking
 * scheme marks both fields and is filed under `history`. An id outside the manifest (a Paper Trail id already)
 * comes back unchanged.
 */
export function archiveSubjectId(subjectId: string, document: { questionRef?: string; scheme?: boolean } = {}): string {
  const ids = bySubject.get(subjectId)?.entry.atlasIds;
  if (!ids?.length) return subjectId;
  if (subjectId === 'history' && !document.scheme && /\bEarly Modern\b/.test(document.questionRef ?? '')
      && ids.includes('history-early-modern')) return 'history-early-modern';
  return ids[0];
}

/** The Storage cycle folder (papers/<cycle>/…) of a Mark Bank card's documents: a Junior Cycle deck's papers are
 *  filed under papers/jc/<jc-subject>/, Applied under papers/lca/ and established under papers/lc/. */
export const archiveCycle = (subjectId: string): 'lc' | 'jc' | 'lca' =>
  subjectId.startsWith('jc-') ? 'jc' : subjectId.startsWith('lca-') ? 'lca' : 'lc';

/** The model subject (Mark Bank id) behind a Mark Bank or Atlas subject id. */
const modelSubjectOf = (id: string): string | undefined => (bySubject.has(id) ? id : subjectOfAtlas.get(id));

// Vite (the app, the checks) turns this into one lazy loader per subject. A script bundled without Vite has no
// import.meta.glob and registers the files itself (registerAtlasModelFile; scripts/landing/ask-topics.mjs).
let LOADERS: Record<string, () => Promise<unknown>> = {};
try {
  LOADERS = import.meta.glob(['../../data/atlasModel/*.json', '!../../data/atlasModel/headings.json'], { import: 'default' }) as Record<string, () => Promise<unknown>>;
} catch { LOADERS = {}; }
const loaded = new Map<string, Promise<void>>();
const ready = new Set<string>();
let version = 0;
const askById = new Map<string, AskRecord>();
const asksByQuestion = new Map<string, AskRecord[]>();
type PrintedSection = { paperSection?: string; topics: ModelHeading[] };
const printedOnly = new Map<string, { sections: PrintedSection[]; previous: string[] }>();
const asksByAlias = new Map<string, AskRecord[]>();
// Only loaded with the corresponding deck. Do not copy all of a student's
// mastery to each child of a split: the printed part determines membership.
const previousParts = new Map<string, Map<string, Set<string>>>();
export const previousTopicParts = (id: string, topic: string): ReadonlySet<string> | undefined =>
  previousParts.get(modelSubjectOf(id) ?? id)?.get(topic);
export const askInTopic = (ask: AskRecord, topic?: string | null) =>
  Boolean(topic && (ask.topics.some(t => t.id === topic) || previousTopicParts(ask.subjectId, topic)?.has(ask.cardId)));

/** Resolve an old link at boot, even before its subject's lazy file arrives. */
export function hasPreviousTopic(subject: string, topic: string): boolean {
  const prior = bySubject.get(modelSubjectOf(subject) ?? subject)?.entry.previous;
  return !!prior && Object.prototype.hasOwnProperty.call(prior, topic);
}
export function currentTopicIds(subject: string, topic: string): string[] {
  const model = bySubject.get(modelSubjectOf(subject) ?? subject);
  if (!model || !hasPreviousTopic(subject, topic)) return [topic];
  return model.entry.previous![topic].map(i => model.headings[i].id);
}

/** An Irish-language edition is the same printed question as its English one. */
export const englishBooklet = (fileid: string): string => {
  // Junior Cycle Italian 2022 has an extra E in the Irish filename. Both editions number Q1–18 alike.
  if (fileid === 'JC013CLP000EIV.pdf') return 'JC013CLP000EV.pdf';
  return fileid.replace(/IV(?=(?:-deferred)?\.pdf$)/i, 'EV');
};
const questionKey = (atlasId: string, year: number, level: string, fileid: string, n: string) =>
  `${atlasId}|${year}|${level}|${englishBooklet(fileid)}|${n}`;
// A question alias names its own booklet only: an Irish-language edition may number its rows differently (Russian's
// do), so its row of the same number is not the alias.
const aliasKey = (atlasId: string, year: number, level: string, fileid: string, n: string) =>
  `${atlasId}|${year}|${level}|${fileid}|${n}`;

export const isFormerTopic = (id: string): boolean => id.startsWith('former-');
export const isCurrentCard = (card: { id: string }): boolean =>
  !askById.get(card.id)?.topics.every(topic => isFormerTopic(topic.id));

const former = new Set<string>();
const mixed = new Set<string>();
const editionOverrides = new Set<string>();
const archiveKey = (address: AtlasAddress) =>
  editionOverrides.has(aliasKey(...address)) ? aliasKey(...address) : questionKey(...address);
for (const entry of SUBJECTS) {
  for (const address of entry.editionOverrides ?? []) editionOverrides.add(aliasKey(...address));
  for (const address of entry.formerQuestions ?? []) former.add(archiveKey(address));
  for (const address of entry.mixedQuestions ?? []) mixed.add(archiveKey(address));
}
export const isFormerQuestion = (...address: AtlasAddress) => former.has(archiveKey(address));
export const hasFormerParts = (...address: AtlasAddress) =>
  isFormerQuestion(...address) || mixed.has(archiveKey(address));

// These old French Ordinary page numbers sit beside the actual tasks (Section I Q1–4 and Section II options).
// Keep their raw addresses and marks intact, but never borrow an English task with the same number for an Irish page.
const pageCounters = new Set([
  ...['1', '2', '3', '4', '5', '6', '7', '8', '9'].map(n => aliasKey('french', 2015, 'ordinary', 'LC010GLP000EV.pdf', n)),
  ...['1', '2', '3', '4', '5', '6', '7', '8'].flatMap(n => [
    aliasKey('french', 2017, 'ordinary', 'LC010GLP000EV.pdf', n),
    aliasKey('french', 2016, 'ordinary', 'LC010GLP000IV.pdf', n),
    aliasKey('french', 2017, 'ordinary', 'LC010GLP000IV.pdf', n),
  ]),
]);
export const isPageCounter = (...address: AtlasAddress) =>
  address[0] === 'french' && pageCounters.has(aliasKey(...address));

function register(file: AskTopicFile) {
  const subject = bySubject.get(file.subjectId);
  if (!subject || file.v !== 2) return;
  const { headings } = subject;
  const sections = new Map<string, string>();
  for (const [name, ids] of Object.entries(file.sections ?? {})) {
    for (const id of ids) sections.set(id, name);
  }
  if (file.previous) previousParts.set(file.subjectId, new Map(
    Object.entries(file.previous).map(([id, parts]) => [id, new Set(parts)]),
  ));
  for (const [atlas, year, level, fileid, n, sections, previous] of file.atlasOnly ?? []) {
    printedOnly.set(aliasKey(atlas, year, level, fileid, n), {
      sections: sections.map(([label, ids]) => ({ paperSection: label || undefined, topics: ids.map(i => headings[i]) })),
      previous,
    });
  }
  for (const [atlasSubjectId, year, level, fileid, n, asks] of file.questions) {
    const group: AskRecord[] = [];
    for (const [cardId, topics] of asks) {
      const record: AskRecord = { cardId, paperSection: sections.get(cardId), subjectId: file.subjectId, atlasSubjectId, year, level, fileid, n, topics: topics.map(i => headings[i]) };
      askById.set(cardId, record);
      group.push(record);
    }
    asksByQuestion.set(questionKey(atlasSubjectId, year, level, fileid, n), group);
  }
  for (const [cardId, topics] of file.unplaced) {
    askById.set(cardId, { cardId, paperSection: sections.get(cardId), subjectId: file.subjectId, atlasSubjectId: subject.entry.atlasIds[0], year: 0, level: '', fileid: '', n: '', topics: topics.map(i => headings[i]) });
  }
  // An alias row shows the records already registered for its cards: each keeps its own question and headings, and
  // askById (a card's own Atlas question, its deep link) is never touched.
  for (const [atlasSubjectId, year, level, fileid, n, cardIds] of [...(file.aliases ?? []), ...(file.translations ?? [])]) {
    const group = cardIds.map(id => askById.get(id)).filter((r): r is AskRecord => r?.subjectId === file.subjectId && Boolean(r.n));
    if (group.length) asksByAlias.set(aliasKey(atlasSubjectId, year, level, fileid, n), group);
  }
}

/** Register one subject's filing that was read some other way (a build script without Vite). */
export function registerAtlasModelFile(file: unknown): void {
  const f = file as AskTopicFile;
  if (!f || f.v !== 2 || !bySubject.has(f.subjectId) || ready.has(f.subjectId)) return;
  register(f);
  ready.add(f.subjectId);
  loaded.set(f.subjectId, Promise.resolve());
  version++;
}

/** Does this subject (Mark Bank or Atlas id) read the one topic record? Known without loading anything. */
export const isModelSubject = (id: string): boolean => modelSubjectOf(id) !== undefined;

/** Have this subject's asks been loaded (loadAtlasModel)? */
export const isModelLoaded = (id: string): boolean => { const s = modelSubjectOf(id); return s !== undefined && ready.has(s); };

/** Bumped each time a subject's asks arrive, so memoised Atlas aggregates know to recompute. */
export const atlasModelVersion = (): number => version;

/** Load one subject's asks (Mark Bank or Atlas id). Resolves at once for a subject outside the model. */
export function loadAtlasModel(id: string): Promise<void> {
  const subjectId = modelSubjectOf(id);
  if (!subjectId) return Promise.resolve();
  let promise = loaded.get(subjectId);
  if (!promise) {
    const loader = Object.entries(LOADERS).find(([path]) => path.endsWith(`/${subjectId}.json`))?.[1];
    promise = (loader ? loader() : Promise.resolve(null)).then(file => {
      if (file) register(file as AskTopicFile);
      ready.add(subjectId);
      version++;
    }).catch(error => {
      loaded.delete(subjectId);
      throw error;
    });
    loaded.set(subjectId, promise);
  }
  return promise;
}

/** Every subject's asks: for build scripts and the automatic checks, never for a student's page. */
export const loadAllAtlasModels = (): Promise<void> => Promise.all(SUBJECTS.map(s => loadAtlasModel(s.subjectId))).then(() => undefined);

/** Audio practice belongs to Listening Studio. The Atlas still lists the printed parts. */
export const isListeningHeading = (subject: string, id: string): boolean =>
  Boolean(bySubject.get(modelSubjectOf(subject) ?? subject)?.entry.listeningOnly?.includes(id));

export const isListeningSection = (subject: string, part: PrintedSection): boolean =>
  part.topics.some(t => isListeningHeading(subject, t.id));

export const paperSections = (parts: readonly { paperSection?: string }[]): string[] =>
  [...new Set(parts.flatMap(p => p.paperSection ? [p.paperSection] : []))]
    .sort((a, b) => a.localeCompare(b, 'en-IE', { numeric: true }));

/** The record for one ask (card), or null outside the model or before its subject has loaded. */
export const askRecord = (cardId: string): AskRecord | null => askById.get(cardId) ?? null;

/** Every ask of one printed question (by its Atlas subject id), in card-id order. On a question alias (an older or
 *  duplicate row that lists the question again) these are the cards of the question(s) it stands for, each record
 *  still naming its card's own question. */
export const asksForQuestion = (atlasId: string, year: number, level: string, fileid: string, n: string): AskRecord[] =>
  // A reviewed address in this exact edition takes precedence over shared numbering.
  isPageCounter(atlasId, year, level, fileid, n) ? [] : asksByAlias.get(aliasKey(atlasId, year, level, fileid, n)) ?? asksByQuestion.get(questionKey(atlasId, year, level, fileid, n)) ?? [];

/** Is this Atlas row a question alias: it has no cards of its own and shows the cards filed elsewhere? */
export const isQuestionAlias = (atlasId: string, year: number, level: string, fileid: string, n: string): boolean =>
  asksByAlias.has(aliasKey(atlasId, year, level, fileid, n));

/** These sections have no card to practise, score, or add to Mark Bank totals. */
export const atlasOnlyQuestion = (...address: AtlasAddress) => printedOnly.get(aliasKey(...address));

export function sectionsInTopic(topic: string, ...address: AtlasAddress): PrintedSection[] {
  const printed = atlasOnlyQuestion(...address);
  if (printed) return printed.sections.filter(s => s.topics.some(t => t.id === topic) || printed.previous.includes(topic));
  return asksForQuestion(...address).filter(a => askInTopic(a, topic));
}

/** A printed question's headings are the union of its assessed parts. */
export function modelTopicsForQuestion(atlasId: string, year: number, level: string, fileid: string, n: string): string[] | null {
  const asks = asksForQuestion(atlasId, year, level, fileid, n);
  const parts: PrintedSection[] | undefined = asks.length ? asks : atlasOnlyQuestion(atlasId, year, level, fileid, n)?.sections;
  return parts ? [...new Set(parts.flatMap(part => part.topics.map(t => t.id)))] : null;
}

/** The Mark Bank subject's one heading list (every level). */
export function modelHeadings(subjectId: string): ModelHeading[] | null {
  const id = modelSubjectOf(subjectId);
  return id ? bySubject.get(id)!.headings : null;
}

/** Heading lists can be shared by exam levels. An Atlas 'common' topic list
 *  (Japanese) is not a Common-level exam deck: Higher and Ordinary keep their
 *  own cards. Match the topic-level rule below at the group boundary too. */
export function modelHeadingGroupLabel(group: Pick<ModelHeadingGroup, 'level' | 'label'>, examLevels: readonly string[]): string {
  return group.level === 'common' && group.label === 'Common Level' && examLevels.some(level => level !== 'common')
    ? 'Topics' : group.label;
}

/** An archived topic may have existed only at some levels of a multi-level course. */
export function offeredAtLevel(subject: string, topic: string, level: string): boolean {
  const available = bySubject.get(modelSubjectOf(subject) ?? subject)?.entry.formerLevels?.[topic];
  return !available || available.includes(level);
}

export function modelHeadingGroups(subjectId: string, level: string): ModelHeadingGroup[] {
  const id = modelSubjectOf(subjectId);
  if (!id) return [];
  return bySubject.get(id)!.groups.filter(g => g.level === level || g.level === 'all' || g.level === 'common')
    .map(g => ({ ...g,
      label: modelHeadingGroupLabel(g, [level]),
      topics: g.topics.filter(t => offeredAtLevel(subjectId, t.id, level) &&
        (t.level === level || t.level === 'all' || t.level === 'common' || level === 'common')),
    }))
    .filter(g => g.topics.length);
}

/** History has two physical paper archives. Its student-facing topic map follows
 * the complete course in syllabus order. Keep the original archive on every
 * booklet and saved question, including links into Early Modern History. */
export function atlasCourseId(archiveId: string): string {
  const subject = subjectOfAtlas.get(archiveId);
  return subject ? bySubject.get(subject)!.entry.atlasIds[0] : archiveId;
}

export function atlasArchives(atlasId: string): readonly string[] {
  const subject = subjectOfAtlas.get(atlasId);
  const archives = subject && bySubject.get(subject)!.entry.atlasIds;
  return archives && archives[0] === atlasId ? archives : [atlasId];
}

export function atlasHeadingGroups(atlasId: string): ModelHeadingGroup[] | null {
  const id = subjectOfAtlas.get(atlasId);
  if (!id) return null;
  const archives = atlasArchives(atlasId);
  return bySubject.get(id)!.groups.filter(g => archives.includes(g.atlasId));
}
export const atlasHeadings = (atlasId: string): ModelHeading[] | null => {
  const groups = atlasHeadingGroups(atlasId);
  return groups ? [...new Set(groups.flatMap(g => g.topics))] : null;
};

export const modelHeading = (id: string, topicId: string): ModelHeading | null =>
  modelHeadings(id)?.find(t => t.id === topicId) ?? null;

const LEVEL_WORD: Record<string, string> = { higher: 'Higher', ordinary: 'Ordinary', foundation: 'Foundation', common: 'Common' };

/** Where a card sits in the Topic Atlas, as a link the Mark Bank opens (the Atlas's own deep link, plus the
 *  question's year, level and number so the topic opens on it). Null until the card's subject has loaded. */
export function atlasLinkForCard(cardId: string, questionRef?: string): { href: string; heading: ModelHeading; question: string } | null {
  const ask = askRecord(cardId);
  if (!ask || !ask.topics.length || !ask.n) return null;
  const heading = ask.topics[0];
  const p = new URLSearchParams({ view: 'innovation-zone', tool: 'paper-trail', subject: ask.atlasSubjectId, topic: heading.id, year: String(ask.year), level: ask.level, q: ask.n });
  // June and deferred papers can reuse the same year, level and question
  // number. Carry the exact booklet so the Atlas can open the right one.
  if (ask.fileid) p.set('fileid', ask.fileid);
  // Some Atlas lists number a paper's questions or parts in their own way (Agricultural Science 1001, 1002…;
  // Russian c1-1-i): name the printed question only when the Atlas number is one, the card shows its own citation.
  // A 2010-2019 Geography booklet files Part One as 1000 + its printed number (topics.ts questionLabel).
  const geographyPartOne = /^LC005[AG]LP000(EV|IV)\.pdf$/.test(ask.fileid) && Number(ask.n) > 1000 ? Number(ask.n) - 1000 : 0;
  const printed = geographyPartOne ? ` Part One Question ${geographyPartOne}`
    : /^\d{1,2}[a-z]?$|^[A-Z]{1,3}\d{0,2}$|^S\dQ\d{1,2}$|^\d{1,2}[A-Z]?\([a-z]+\)/.test(ask.n) ? ` Question ${ask.n}` : '';
  // The card's source citation is authoritative. Atlas keys can also be small
  // ordinal numbers (Arabic Q11(e) is key17), so their shape alone proves nothing.
  return { href: `/?${p.toString()}`, heading, question: questionRef || `${ask.year} ${LEVEL_WORD[ask.level] ?? ask.level}${printed}` };
}

/** A link that opens the Mark Bank on exactly these cards (read once at boot by markBankDeepLink.ts). */
export function markBankLinkForCards(cardIds: string[]): string {
  const first = askRecord(cardIds[0] ?? '');
  const p = new URLSearchParams({ view: 'innovation-zone', tool: 'mark-bank', ...(first ? { mbsubject: first.subjectId, mblevel: first.level } : {}), cards: cardIds.join(',') });
  return `/?${p.toString()}`;
}
