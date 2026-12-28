/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail — topic-tag runtime helpers: look up a paper's tags, compute a
 * subtopic's cross-year frequency within its (subject, level, paper-slot) pool,
 * and gather every sibling question for cross-year jumping.
 */

import { PAPER_TOPIC_TAGS, TOPIC_LABELS } from '../../data/paperTrail/topicTags';
import { type PaperTopicTags, type QuestionTopicTag } from '../../types/paperTrailTopics';
import { type PaperLang, type PaperLevel } from '../../types/paperTrail';
import { CURRICULUM } from '../../curriculum';
import {
  curriculumNodeIdsForExamQuestion,
  examTopicDefinition,
  examTopicIdsForQuestion,
  examTopicLabel,
  examTopicTaxonomyFor,
  examQuestionTopicMappingsForSubject,
} from '../../data/examTopics/registry';
import { PAPER_TRAIL_INDEX } from '../../paperTrailData';
import { lcaQuestionLabel, withLcaTasks } from './lcaTasks';
import { physicalEducationTask, withPhysicalEducationAtlasTasks } from './physicalEducationTasks';
import { isDeferredFileid } from './sitting';
import { atlasArchives, atlasOnlyQuestion, isPageCounter, isFormerQuestion, isFormerTopic, asksForQuestion, modelHeadingTitle, previousTopicParts, atlasHeadingGroups, atlasHeadings, atlasModelVersion, isModelSubject, modelHeadingGroupLabel, modelHeadingLabel, modelTopicsForQuestion, sectionsInTopic } from './atlasModel';

/** Normalise a paper label to a stable slot so P1 and P2 topic pools stay
 *  separate in the frequency counts. */
export const paperKeyOf = (label: string): string =>
  /\baural|listening\b/i.test(label)
    ? 'aural'
    : /\boral\b/i.test(label)
      ? 'oral'
      : /\b(two|2|ii)\b/i.test(label)
        ? 'p2'
        : /\b(one|1|i)\b/i.test(label)
          ? 'p1'
          : 'single';

/** One printed-question identity with translated editions collapsed. Art and
 * Music have independently selectable components that restart at Q1; legacy
 * Spanish uses one paper slot for both written and aural cards. Their
 * normalised booklet id must therefore remain in the logical key to prevent
 * false deduplication. Mathematics likewise retains standard and Project Maths
 * booklets. Home Economics restarts at Q1 in the separate B/C booklet.
 * The SEC's deferred sitting ("...-deferred.pdf") is a paper of its
 * own numbered like June's, so its questions are never collapsed into June's;
 * no other booklet's key changes. */
export const logicalQuestionIdentity = (question: Pick<
  TopicSibling,
  'subjectId' | 'level' | 'year' | 'paperKey' | 'fileid' | 'n'
>): string => [
  question.subjectId,
  question.level,
  question.year,
  question.paperKey,
  question.subjectId === 'mathematics' || question.subjectId === 'home-economics-s-and-s'
    ? question.fileid.replace(/(?:EV|IV)(?=(?:-deferred)?\.pdf$)/i, 'BV')
    : question.subjectId === 'art' || question.subjectId === 'music' || question.subjectId === 'spanish'
      // A Music deferred booklet's Irish edition collapses into its English one, as June's do, and stays apart from June's.
      ? question.fileid.replace(question.subjectId === 'music' ? /(?:EV|IV)(?=(?:-deferred)?\.pdf$)/i : /(?:EV|IV)(?=\.pdf$)/i, 'BV')
      : isDeferredFileid(question.fileid) ? 'deferred' : '',
  question.n,
].join('|');

export const topicLabel = (id: string): string => modelHeadingLabel(id) ?? examTopicLabel(id) ?? TOPIC_LABELS[id] ?? id;

const canonicalTopicIds = (q: QuestionTopicTag): string[] =>
  [q.primary, q.secondary].filter((id): id is string => Boolean(id));

/**
 * Topic identities used by the student-facing Atlas.  Subjects move to their
 * audited exam taxonomy atomically: until a subject has one, its canonical
 * curriculum tags remain the browse structure.  Once registered, every local
 * question must have an explicit exam-topic association (policed by tests), so
 * no unclassified question can silently leak into or disappear from the UI.
 */
export function browseTopicIdsForQuestion(
  paper: Pick<PaperTopicTags, 'subjectId' | 'level' | 'year' | 'paperKey' | 'lang' | 'fileid'>,
  question: QuestionTopicTag,
): string[] {
  // The single model (atlasModel.ts): a printed question's headings are its parts' headings, each part filed once.
  if (isPageCounter(paper.subjectId, paper.year, paper.level, paper.fileid, question.n)) return [];
  const modelled = modelTopicsForQuestion(paper.subjectId, paper.year, paper.level, paper.fileid, question.n);
  if (modelled) return modelled;
  const reviewedTask = physicalEducationTask({ ...paper, n: question.n });
  // A model subject's question with no card yet keeps its own tags, limited to the subject's one list.
  const list = isModelSubject(paper.subjectId) ? atlasHeadings(paper.subjectId) : null;
  const keep = (ids: string[]) => (list ? ids.filter(id => list.some(t => t.id === id)) : ids);
  if (reviewedTask) return keep(reviewedTask.examTopicIds);
  if (!examTopicTaxonomyFor(paper.subjectId)) return keep(canonicalTopicIds(question));
  return keep(examTopicIdsForQuestion(
    paper.subjectId,
    paper.level,
    paper.year,
    indexedSitting(paper.subjectId, paper.year, paper.level, paper.lang, paper.fileid),
    question.n,
    paper.paperKey,
    paper.lang,
    paper.fileid,
  ));
}

/** A chip or a new review card has room for one of the printed question's
 * headings. Keep an existing primary only if the question still belongs there. */
export function primaryBrowseTopicId(paper: PaperTopicTags, question: QuestionTopicTag, selected?: string): string | undefined {
  const ids = browseTopicIdsForQuestion(paper, question);
  // A single exam question may cover several topics. Respect the part the
  // student opened, even when their link predates a topic split.
  if (selected) {
    if (ids.includes(selected)) return selected;
    const parts = sectionsInTopic(selected, paper.subjectId, paper.year, paper.level, paper.fileid, question.n);
    const matches = parts.flatMap(part => part.topics.map(t => t.id)).filter(id => ids.includes(id));
    if (matches.length) return matches.find(id => !isFormerTopic(id)) ?? matches[0];
  }
  if (ids.includes(question.primary) && !isFormerTopic(question.primary)) return question.primary;
  return ids.find(id => !isFormerTopic(id)) ?? ids[0];
}

export const questionHasTopic = (paper: PaperTopicTags, question: QuestionTopicTag, topicId: string): boolean => {
  const previous = previousTopicParts(paper.subjectId, topicId);
  if (previous) return !!atlasOnlyQuestion(paper.subjectId, paper.year, paper.level, paper.fileid, question.n)?.previous.includes(topicId)
    || asksForQuestion(paper.subjectId, paper.year, paper.level, paper.fileid, question.n)
    .some(ask => previous.has(ask.cardId));
  // A heading in the subject's own list holds the questions that list counts, so a topic never opens on a different number.
  if (examTopicDefinition(topicId) || atlasHeadings(paper.subjectId)?.some(topic => topic.id === topicId)) {
    return browseTopicIdsForQuestion(paper, question).includes(topicId);
  }
  return question.primary === topicId || question.secondary === topicId;
};

// ─── indices (built once) ───────────────────────────────────

const paperId = (subjectId: string, year: number, level: string, lang: string, fileid: string) =>
  `${subjectId}|${year}|${level}|${lang}|${fileid}`;

// A deferred Q1 is a different question from June's Q1. For the subjects whose
// deferred sittings Codex mapped in the exam-topic registry, resolve the sitting
// from the indexed booklet, including when reading older tag records. Every
// other subject keeps reading its questions as it always has.
const SITTING_SCOPED_SUBJECTS = new Set(['mathematics', 'physics', 'home-economics-s-and-s', 'link-modules', 'japanese', 'russian']);
const indexedSittings = new Map<string, 'main' | 'deferred' | 'sample'>();
for (const [subjectId, entries] of Object.entries(PAPER_TRAIL_INDEX)) {
  if (!SITTING_SCOPED_SUBJECTS.has(subjectId)) continue;
  for (const entry of entries) for (const item of entry.papers) {
    indexedSittings.set(paperId(subjectId, entry.year, entry.level, entry.lang, item.doc.f),
      item.sitting ?? entry.sitting ?? 'main');
  }
}
export const indexedSitting = (subjectId: string, year: number, level: string, lang: string, fileid: string) =>
  indexedSittings.get(paperId(subjectId, year, level, lang, fileid)) ?? 'main';

/**
 * Merge a completed exam-topic audit into the local corpus without mutating or
 * replacing the verified canonical tag source.  This is what lets a newly
 * audited year become browsable immediately while retaining every pre-existing
 * tag verbatim. Multi-paper subjects join on an explicit paper slot so, for
 * example, a written Q1 can never collide with an aural Q1.
 */
const runtimePapersById = new Map<string, PaperTopicTags>();
// These three audited taxonomies have valid local cards deliberately retained
// outside the StudyClix reference, and one question booklet per paper slot.
// Other subjects can have separately numbered components even when an index
// entry appears singular, so their supplementation must remain file-scoped.
const FILELESS_RETENTION_SUBJECTS = new Set([
  'agricultural-science',
  'classical-studies',
  'politics-and-society',
]);
for (const source of PAPER_TOPIC_TAGS) {
  runtimePapersById.set(
    paperId(source.subjectId, source.year, source.level, source.lang, source.fileid),
    { ...source, q: source.q.map(question => ({ ...question })) },
  );
}

for (const [subjectId, entries] of Object.entries(PAPER_TRAIL_INDEX)) {
  if (!examTopicTaxonomyFor(subjectId)) continue;
  const sittingScoped = SITTING_SCOPED_SUBJECTS.has(subjectId);
  const mappings = examQuestionTopicMappingsForSubject(subjectId)
    .filter(mapping => sittingScoped || mapping.sitting === 'main');
  for (const entry of entries) {
    for (const item of entry.papers) {
      const itemPaperKey = paperKeyOf(item.label);
      const candidateQuestions = mappings.filter(mapping =>
        mapping.year === entry.year
        && (!sittingScoped || mapping.sitting === (item.sitting ?? entry.sitting ?? 'main'))
        && mapping.level === entry.level
        && mapping.paperKey === itemPaperKey
        && (mapping.lang === 'any' || mapping.lang === entry.lang));
      const fileQuestions = candidateQuestions.filter(mapping => mapping.fileid === item.doc.f);
      // Supplementation requires exact booklet-scoped evidence. Coarser
      // year/question mappings remain useful for classifying frozen source
      // cards, but using them to invent cards would merge independently
      // numbered components (for example Biology A/B vs C or Technology A
      // vs B/C).
      // A fileless mapping is safe only when this entry has exactly one
      // answer-mapped booklet in the slot. This retains explicitly audited
      // reference omissions on single-paper subjects without reintroducing
      // the Biology/Technology bug where several same-numbered component
      // booklets were merged together.
      const answerMappedSlotCount = entry.papers.filter(candidate =>
        candidate.answers === 1 && paperKeyOf(candidate.label) === itemPaperKey).length;
      const safeFilelessQuestions = FILELESS_RETENTION_SUBJECTS.has(subjectId)
        && answerMappedSlotCount === 1
        ? candidateQuestions.filter(mapping => !mapping.fileid)
        : [];
      // Exact StudyClix-derived mappings and retained local omissions are
      // complementary. A booklet can contain both, so do not discard its
      // safe fileless retention rows merely because at least one exact row
      // exists for the same paper.
      const questions = [...fileQuestions, ...safeFilelessQuestions];
      if (!questions.length) continue;
      // Atlas question jumps require a verified answer-map anchor. A full
      // paper remains available in Paper Trail even when its per-question
      // sidecar is not ready, but inventing rows would create dead jumps.
      if (item.answers !== 1) continue;
      const id = paperId(subjectId, entry.year, entry.level, entry.lang, item.doc.f);
      // Preserve every committed source question unchanged and append only
      // audited cards that are present in the same verified answer sidecar.
      // This closes genuine coverage gaps without replacing Mark Bank history.
      const paper = runtimePapersById.get(id) ?? {
        subjectId,
        level: entry.level,
        lang: entry.lang,
        year: entry.year,
        fileid: item.doc.f,
        paperKey: itemPaperKey,
        q: [],
      };
      if (!runtimePapersById.has(id)) runtimePapersById.set(id, paper);
      for (const mapping of questions) {
        // Comma/colon identities describe a grouped reference heading or a
        // semantic sub-task, not a selectable sidecar card. Their individual
        // cards are already represented by the source tags/crosswalk target.
        if (/[:,]/.test(mapping.n)) continue;
        if (paper.q.some(question => question.n === mapping.n)) continue;
        const canonicalIds = curriculumNodeIdsForExamQuestion(
          subjectId,
          entry.level,
          entry.year,
          mapping.sitting,
          mapping.n,
          itemPaperKey,
          entry.lang,
          item.doc.f,
        );
        if (!canonicalIds[0]) continue;
        paper.q.push({
          n: mapping.n,
          primary: canonicalIds[0],
          secondary: canonicalIds[1],
        });
      }
      // Order rows by printed question number; reviewed tasks keep their
      // audited order after their printed question (Accounting 1, 1(a), 1(b),
      // 2 …). A paper whose rows are not all numbered (French sections A1 …
      // B3B and their task routes) keeps its audited order. Sort is stable.
      const printedNumber = (n: string) => n.match(/^\d+/)?.[0];
      if (paper.q.every(question => printedNumber(question.n) !== undefined)) {
        paper.q.sort((a, b) => Number(printedNumber(a.n)) - Number(printedNumber(b.n)));
      }
    }
  }
}

const RUNTIME_TOPIC_TAGS = [...runtimePapersById.values()];
const byPaper = new Map<string, PaperTopicTags>();
for (const p of RUNTIME_TOPIC_TAGS) {
  byPaper.set(paperId(p.subjectId, p.year, p.level, p.lang, p.fileid), p);
}

export function topicsForPaper(
  subjectId: string,
  year: number,
  level: PaperLevel,
  lang: PaperLang,
  fileid: string,
): PaperTopicTags | null {
  return byPaper.get(paperId(subjectId, year, level, lang, fileid)) ?? null;
}

const ATLAS_TOPIC_TAGS = withLcaTasks(withPhysicalEducationAtlasTasks(RUNTIME_TOPIC_TAGS));

// ─── frequency (within a subject/level/paper-slot pool) ─────

export interface TopicFrequency {
  /** Distinct tagged years in this pool where the subtopic appears. */
  yearsWith: number[];
  /** Distinct tagged years in this pool (the denominator). */
  totalYears: number;
}

/** How often `subtopicId` appears across the tagged years of the same subject,
 *  level and paper-slot — the honest "appeared in N of M tagged years". */
export function frequencyFor(
  subjectId: string,
  level: PaperLevel,
  paperKey: string,
  subtopicId: string,
): TopicFrequency {
  const yearsAll = new Set<number>();
  const yearsHit = new Set<number>();
  for (const p of ATLAS_TOPIC_TAGS) {
    if (p.subjectId !== subjectId || p.level !== level || p.paperKey !== paperKey) continue;
    yearsAll.add(p.year);
    if (p.q.some(q => questionHasTopic(p, q, subtopicId))) yearsHit.add(p.year);
  }
  return { yearsWith: [...yearsHit].sort((a, b) => b - a), totalYears: yearsAll.size };
}

// ─── siblings (cross-year jump) ─────────────────────────────

export interface TopicSibling {
  /** Heading the student chose when opening a multi-topic question. */
  focusTopicId?: string;
  subjectId: string;
  level: PaperLevel;
  lang: PaperLang;
  year: number;
  fileid: string;
  paperKey: string;
  n: string;
}

/** A 2010-2019 Geography booklet printed Part One (Q1-12) and then Part Two,
 *  which restarts at Q1. Part Two keeps its printed number as its Atlas and
 *  Paper Trail identity (the Viewer's chips); Part One files as
 *  n = 1000 + its printed number (scripts/markbank/authoring/geography_atlas_anchors.py). */
const GEOGRAPHY_SHARED_BOOKLET = /^LC005[AG]LP000(EV|IV)\.pdf$/;
const GEOGRAPHY_PART_ONE_OFFSET = 1000;
const SMALL_LANGUAGE_PART_ROW = /^(II|III)(\d*)$/;
const HEBREW_STUDIES_ROW = /^([A-D])([12])$/;
const SMALL_LANGUAGES = new Set([
  'bulgarian', 'croatian', 'czech', 'danish', 'dutch', 'estonian', 'finnish', 'hungarian', 'latvian', 'maltese',
  'modern-greek', 'romanian', 'slovakian', 'slovenian', 'swedish', 'ukrainian',
]);

/** The printed address of a tagged question, for any place that names one
 *  before (or without) its anchor map's own label. `short` is the compact
 *  form used in lists ("Q4", "Part One Q4"). */
export function questionLabel(
  q: Pick<TopicSibling, 'subjectId' | 'fileid' | 'n'> & { year?: number },
  { short = false }: { short?: boolean } = {},
): string {
  const lca = lcaQuestionLabel(q, undefined, short);
  if (lca) return lca;
  // These archive row numbers run on across sections within each booklet.
  const home = q.subjectId === 'home-economics-s-and-s' && /^LC098[AG]LP(000|014|039)(?:EV|IV)(?:-deferred)?[.]pdf$/i.exec(q.fileid);
  if (home && /^[1-9]\d*$/.test(q.n)) {
    const n = Number(q.n);
    const aRows = home[1] === '000' ? 12 : home[1] === '014' ? 14 : 0;
    const section = n <= aRows ? 'A' : n <= aRows + 5 ? 'B' : 'C';
    const printed = section === 'A' ? n : n - aRows - (section === 'C' ? 5 : 0);
    if (short) return `Section ${section} Q${printed}`;
    return /IV(?:-deferred)?[.]pdf$/i.test(q.fileid)
      ? `Roinn ${section} · Ceist ${printed}` : `Section ${section} · Question ${printed}`;
  }
  if (q.subjectId === 'mandarin-chinese' && /^LC566[AG]LPA00EV\.pdf$/.test(q.fileid) && /^[1-6]$/.test(q.n)) {
    return `Section ${'ABCDEF'[Number(q.n) - 1]}`;
  }
  const shared = q.subjectId === 'geography' ? GEOGRAPHY_SHARED_BOOKLET.exec(q.fileid) : null;
  const printed = Number(q.n) - GEOGRAPHY_PART_ONE_OFFSET;
  if (shared && Number.isInteger(printed) && printed >= 1) {
    const part = shared[1] === 'IV' ? 'Cuid a hAon' : 'Part One';
    if (short) return `${part} Q${printed}`;
    return shared[1] === 'IV' ? `${part} · Ceist ${printed}` : `${part} · Question ${printed}`;
  }
  // The sixteen small languages number Parts II and III by the part, since each restarts at Q1
  // (scripts/atlas-model/cardAtlasAddress.ts): "II1" is Part II, Question 1; "II" a part of one unnumbered question.
  const part = SMALL_LANGUAGE_PART_ROW.exec(q.n);
  if (part && SMALL_LANGUAGES.has(q.subjectId)) {
    if (!part[2]) return `Part ${part[1]}`;
    return short ? `Part ${part[1]} Q${part[2]}` : `Part ${part[1]} · Question ${part[2]}`;
  }
  // Hebrew Studies restarts at Question 1 in each of its four sections, so its rows are named by section and
  // number, "A1" to "D2" (scripts/atlas-model/cardAtlasAddress.ts), and printed the way the paper addresses them.
  const hebrew = q.subjectId === 'hebrew-studies' ? HEBREW_STUDIES_ROW.exec(q.n) : null;
  if (hebrew) return short ? `Section ${hebrew[1]} Q${hebrew[2]}` : `Section ${hebrew[1]} · Question ${hebrew[2]}`;
  return short ? `Q${q.n}` : `Question ${q.n}`;
}

/** Every question tagged with `subtopicId` across the subject's tagged papers —
 *  the "drill this topic across years" set. Newest first. */
export function siblingsFor(subjectId: string, subtopicId: string): TopicSibling[] {
  const out: TopicSibling[] = [];
  const archives = atlasArchives(subjectId);
  for (const p of ATLAS_TOPIC_TAGS) {
    if (!archives.includes(p.subjectId)) continue;
    for (const q of p.q) {
      if (questionHasTopic(p, q, subtopicId)) {
        out.push({
          focusTopicId: subtopicId,
          subjectId: p.subjectId,
          level: p.level,
          lang: p.lang,
          year: p.year,
          fileid: p.fileid,
          paperKey: p.paperKey,
          n: q.n,
        });
      }
    }
  }
  return out.sort((a, b) => b.year - a.year || a.level.localeCompare(b.level) || a.n.localeCompare(b.n, undefined, { numeric: true }));
}

// ─── revision hub (browse by topic) ────────────────────────

/** Subject ids that have any committed topic tags. */
export function taggedSubjects(): string[] {
  return [...new Set(ATLAS_TOPIC_TAGS.map(p => p.subjectId))];
}

/** Keep every booklet here, including translated editions and alternate
 * sittings. A saved link can name one that the revision list folds away. */
export function taggedEditions(subjectId: string): readonly PaperTopicTags[] {
  return ATLAS_TOPIC_TAGS.filter(paper => paper.subjectId === subjectId);
}

/** Distinct tagged years available for a subject — the honest denominator for a
 *  topic's "appears in N of M years" frequency. */
export function taggedYearsForSubject(subjectId: string): number {
  const years = new Set<number>();
  for (const id of atlasArchives(subjectId)) for (const p of taggedEditions(id)) years.add(p.year);
  return years.size;
}

export interface SubjectTopic {
  subtopicId: string;
  label: string;
  /** Distinct printed questions touching this topic. English and Irish
   *  editions are one question, not two. */
  count: number;
  /** Distinct tagged years it appears in. */
  years: number;
  questionKeys: ReadonlySet<string>;
}

/** A printed question can be in several topics (a skill and a theme, for
 * instance), but counts once in the group and on the level picker. */
export function countTopicQuestions(topics: readonly SubjectTopic[]): number {
  const keys = new Set<string>();
  for (const topic of topics) for (const key of topic.questionKeys) keys.add(key);
  return keys.size;
}

/** Every browse topic for a subject, with how many questions and years. An
 *  audited taxonomy is authoritative for the menu, so intentionally empty
 *  reference buckets remain visible with zero counts instead of disappearing. */
export function topicsForSubject(subjectId: string): SubjectTopic[] {
  const agg = new Map<string, { questions: Set<string>; years: Set<number> }>();
  // A subject in the single model shows its one heading list, so the other course's headings do not linger empty.
  for (const topic of atlasHeadings(subjectId) ?? examTopicTaxonomyFor(subjectId)?.topics ?? []) {
    agg.set(topic.id, { questions: new Set<string>(), years: new Set<number>() });
  }
  const archives = atlasArchives(subjectId);
  for (const p of ATLAS_TOPIC_TAGS) {
    if (!archives.includes(p.subjectId)) continue;
    for (const q of p.q) {
      const questionKey = logicalQuestionIdentity({ ...p, n: q.n });
      for (const id of browseTopicIdsForQuestion(p, q)) {
        const cur = agg.get(id) ?? { questions: new Set<string>(), years: new Set<number>() };
        cur.questions.add(questionKey);
        cur.years.add(p.year);
        agg.set(id, cur);
      }
    }
  }
  return [...agg.entries()]
    .map(([id, v]) => ({ subtopicId: id, label: modelHeadingTitle(id) ?? topicLabel(id), count: v.questions.size, years: v.years.size, questionKeys: v.questions }))
    .sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));
}

/** Candidate questions for a custom set: every tagged question in the subject
 *  (subtopicIds = null) or only those touching the chosen subtopics. Deduped by
 *  printed paper+question so overlapping topics and translated editions do not
 *  double-count the same task. English is preferred when both editions exist. */
export function questionsForTopics(subjectId: string, subtopicIds: string[] | null): TopicSibling[] {
  const want = subtopicIds?.length ? new Set(subtopicIds) : null;
  const headings = new Set(atlasHeadings(subjectId)?.map(h => h.id));
  const previous = new Set<string>();
  for (const id of want ?? []) for (const card of previousTopicParts(subjectId, id) ?? []) previous.add(card);
  // A live heading cannot pick up extra parts from a superseded planner tag.
  const legacy = new Set([...want ?? []].filter(id => !headings.has(id) && !previousTopicParts(subjectId, id)));
  const byPrintedQuestion = new Map<string, TopicSibling>();
  const archives = atlasArchives(subjectId);
  for (const p of ATLAS_TOPIC_TAGS) {
    if (!archives.includes(p.subjectId)) continue;
    for (const q of p.q) {
      if (isPageCounter(p.subjectId, p.year, p.level, p.fileid, q.n)) continue;
      const match = !want || browseTopicIdsForQuestion(p, q).some(id => want.has(id)) ||
        (legacy.size > 0 && canonicalTopicIds(q).some(id => legacy.has(id))) ||
        atlasOnlyQuestion(p.subjectId, p.year, p.level, p.fileid, q.n)?.previous.some(id => want.has(id)) ||
        (previous.size > 0 && asksForQuestion(p.subjectId, p.year, p.level, p.fileid, q.n).some(ask => previous.has(ask.cardId)));
      if (!match) continue;
      const k = logicalQuestionIdentity({ ...p, n: q.n });
      const candidate = { subjectId: p.subjectId, level: p.level, lang: p.lang, year: p.year, fileid: p.fileid, paperKey: p.paperKey, n: q.n };
      const current = byPrintedQuestion.get(k);
      if (!current || (current.lang !== 'ev' && candidate.lang === 'ev')) byPrintedQuestion.set(k, candidate);
    }
  }
  return [...byPrintedQuestion.values()];
}

export type { QuestionTopicTag };

// ─── atlas aggregates (subject shelf + unit-grouped topic map) ─────

export interface SubjectAtlasStats {
  questions: number;
  topics: number;
  yearMin: number;
  yearMax: number;
  /** Tagged years ascending — the denominator timeline for the year strips. */
  years: number[];
  /** Question count per tagged year (the shelf card's fingerprint bars). */
  perYear: Map<number, number>;
}

const statsMemo = new Map<string, SubjectAtlasStats>();

export function subjectAtlasStats(subjectId: string): SubjectAtlasStats {
  const memoKey = `${subjectId}|${atlasModelVersion()}`;
  let s = statsMemo.get(memoKey);
  if (s) return s;
  const perYearQuestions = new Map<number, Set<string>>();
  const topicIds = new Set<string>();
  const questions = new Set<string>();
  const archives = atlasArchives(subjectId);
  for (const p of ATLAS_TOPIC_TAGS) {
    if (!archives.includes(p.subjectId)) continue;
    for (const q of p.q) {
      if (isPageCounter(p.subjectId, p.year, p.level, p.fileid, q.n)) continue;
      if (isFormerQuestion(p.subjectId, p.year, p.level, p.fileid, q.n)) continue;
      const key = logicalQuestionIdentity({ ...p, n: q.n });
      questions.add(key);
      const yearQuestions = perYearQuestions.get(p.year) ?? new Set<string>();
      yearQuestions.add(key);
      perYearQuestions.set(p.year, yearQuestions);
      for (const id of browseTopicIdsForQuestion(p, q)) topicIds.add(id);
    }
  }
  const perYear = new Map([...perYearQuestions].map(([year, ids]) => [year, ids.size]));
  const years = [...perYear.keys()].sort((a, b) => a - b);
  const auditedTopicCount = atlasHeadings(subjectId)?.filter(h => !isFormerTopic(h.id)).length ?? examTopicTaxonomyFor(subjectId)?.topics.length;
  s = {
    questions: questions.size,
    topics: auditedTopicCount ?? topicIds.size,
    yearMin: years[0] ?? 0,
    yearMax: years[years.length - 1] ?? 0,
    years,
    perYear,
  };
  statsMemo.set(memoKey, s);
  return s;
}

/** Which tagged years each subtopic appears in — drives the per-topic year
 *  strip (one dot per tagged year, filled where the topic was asked). */
export function topicYearSets(subjectId: string): Map<string, Set<number>> {
  const out = new Map<string, Set<number>>();
  const archives = atlasArchives(subjectId);
  for (const p of ATLAS_TOPIC_TAGS) {
    if (!archives.includes(p.subjectId)) continue;
    for (const q of p.q) {
      for (const id of browseTopicIdsForQuestion(p, q)) {
        let set = out.get(id);
        if (!set) out.set(id, (set = new Set()));
        set.add(p.year);
      }
    }
  }
  return out;
}

export interface AtlasStrand {
  id: string;
  name: string;
  subtopicIds: string[];
}

/** Curriculum strand grouping for a subject's tagged topics — topics whose id
 *  matches no strand gather under a trailing "Other topics" strand so nothing
 *  silently disappears from the map. */
export function strandsFor(subjectId: string, taggedIds: string[]): AtlasStrand[] {
  const tagged = new Set(taggedIds);
  const out: AtlasStrand[] = [];
  const claimed = new Set<string>();
  const examTaxonomy = examTopicTaxonomyFor(subjectId);
  const modelGroups = atlasHeadingGroups(subjectId);
  if (modelGroups) {
    const examLevels = [...new Set(RUNTIME_TOPIC_TAGS.filter(paper => paper.subjectId === subjectId).map(paper => paper.level))];
    // One heading list: the groups the Mark Bank shows, named by level where the list has two levels.
    const twoLevels = new Set(modelGroups.map(g => g.level).filter(l => l !== 'all')).size > 1;
    for (const group of modelGroups) {
      const ids = group.topics.map(t => t.id).filter(id => tagged.has(id));
      if (!ids.length) continue;
      const level = group.level === 'all' ? '' : `${group.level[0].toUpperCase()}${group.level.slice(1)} Level`;
      const label = modelHeadingGroupLabel(group, examLevels);
      const name = !twoLevels || !level || label.startsWith(level) ? label : `${level} · ${label}`;
      out.push({ id: group.id, name, subtopicIds: ids });
      for (const id of ids) claimed.add(id);
    }
  } else if (examTaxonomy) {
    const labelCounts = new Map<string, number>();
    const levelLabelCounts = new Map<string, number>();
    for (const group of examTaxonomy.groups) {
      labelCounts.set(group.label, (labelCounts.get(group.label) ?? 0) + 1);
      const levelLabel = `${group.level}|${group.label}`;
      levelLabelCounts.set(levelLabel, (levelLabelCounts.get(levelLabel) ?? 0) + 1);
    }
    for (const group of examTaxonomy.groups) {
      const ids = group.topicIds.filter(id => tagged.has(id));
      if (!ids.length) continue;
      const qualifiers: string[] = [];
      if ((labelCounts.get(group.label) ?? 0) > 1) {
        qualifiers.push(group.level === 'higher' ? 'Higher Level' : 'Ordinary Level');
        if ((levelLabelCounts.get(`${group.level}|${group.label}`) ?? 0) > 1 && group.course) {
          qualifiers.push(group.course === 'new' ? 'New Course' : 'Old Course');
        }
      }
      out.push({
        id: group.id,
        name: qualifiers.length ? `${qualifiers.join(' · ')} · ${group.label}` : group.label,
        subtopicIds: ids,
      });
      for (const id of ids) claimed.add(id);
    }
  }
  const subj = CURRICULUM.find(c => c.id === subjectId);
  // A subject in the single model shows only its one list (its groups above), never the outline's strands as well.
  for (const strand of modelGroups || examTaxonomy ? [] : (subj?.strands ?? [])) {
    const ids = strand.subtopics.map(t => t.id).filter(id => tagged.has(id));
    if (!ids.length) continue;
    out.push({ id: strand.id, name: strand.name, subtopicIds: ids });
    for (const id of ids) claimed.add(id);
  }
  const rest = taggedIds.filter(id => !claimed.has(id));
  if (rest.length) out.push({ id: '__other', name: out.length ? 'Other topics' : 'Topics', subtopicIds: rest });
  return out;
}

/** Curriculum category for a subject — drives the atlas's soft identity
 *  tints (small marks only; cards and rows stay white). */
export function categoryOf(subjectId: string): string {
  return CURRICULUM.find(c => c.id === subjectId)?.category ?? 'other';
}
