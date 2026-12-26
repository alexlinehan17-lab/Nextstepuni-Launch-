import { examinationYearFromDate, resolveCurriculumSpecification, type CanonicalCurriculumSpecification } from '../../curriculumRegistry';
import { strandHeading } from '../../data/curriculum/studyTopics';
import { canonicalNodeIds } from '../../services/studyTopicHistory';
import type { SecCard } from '../../types/markBank';
import type { StrandRef, Level } from './deck';
import { libraryGroups, libraryTopicIds } from './libraryGroups';
import { askRecord, isListeningHeading, previousTopicParts, isModelSubject, modelHeadingGroups, modelHeadings } from '../PaperTrail/atlasModel';

/** The menus that group a level's headings by the paper that printed each question (Alex, 29 Nov 2026: Maths
 *  in Mark Bank as Paper 1 and Paper 2, as before-building shots/5-mb-*.png). Higher and Ordinary sit two
 *  papers; Foundation has sat one since 2015 and stays one row. The paper is a grouping above the Topic
 *  Atlas headings, in Mark Bank only: the headings and their names are the Atlas's. */
const PAPER_LEVELS: Record<string, readonly Level[]> = { maths: ['higher', 'ordinary'] };

/** The paper a card's question was printed on, where its citation ("2021 HL Paper 1 Q1(a)") and its id
 *  ("maths-2021-hl-p1-…") agree; else null. Read from these two, never from the SEC booklet id alone: the
 *  2011 Ordinary Paper 1 booklet carries "…000EV" (REPORT.md, section 4). */
export function printedPaper(card: SecCard): 1 | 2 | null {
  const cited = /\bPaper ([12])\b/.exec(card.questionRef ?? '')?.[1];
  const inId = /-p([12])-/.exec(card.id)?.[1];
  return cited && cited === inId ? (Number(cited) as 1 | 2) : null;
}

/** A heading inside one paper's row: "<heading id>~p1". A plain heading id (a link from the Topic Atlas, a
 *  studied topic) still means the heading on both papers. */
const PAPER_MARK = '~p';
const paperTopicId = (headingId: string, paper: 1 | 2) => `${headingId}${PAPER_MARK}${paper}`;
function splitPaperTopicId(id: string): { headingId: string; paper: 1 | 2 | null } {
  const at = id.lastIndexOf(PAPER_MARK);
  const paper = at > 0 ? id.slice(at + PAPER_MARK.length) : '';
  return paper === '1' || paper === '2' ? { headingId: id.slice(0, at), paper: Number(paper) as 1 | 2 } : { headingId: id, paper: null };
}

type Menu = { model?: boolean; papers?: boolean; spec?: CanonicalCurriculumSpecification };

/** A Topic Atlas heading of a subject in the single model (atlasModel.ts): the cards filed under it, else null. */
function cardsForModelHeading(id: string, cards: SecCard[]): SecCard[] | null {
  const subjectId = cards[0]?.subjectId;
  const { headingId, paper } = splitPaperTopicId(id);
  const previous = subjectId && previousTopicParts(subjectId, headingId);
  if (previous) return cards.filter(c => previous.has(c.id) && (paper === null || printedPaper(c) === paper));
  if (!subjectId || !modelHeadings(subjectId)?.some(t => t.id === headingId)) return null;
  return cards.filter(card => askRecord(card.id)?.topics.some(t => t.id === headingId) && (paper === null || printedPaper(card) === paper));
}

/** The headings a card is listed under in this menu: its own topic record in the single model (inside the row
 *  of the paper that printed it, where the menu is split by paper), otherwise its curriculum topics
 *  (libraryTopicIds). Curriculum ids stay behind the scenes for modules and progress. */
export function menuTopicIds(card: SecCard, menu: Menu): string[] {
  if (menu.model) {
    const headings = askRecord(card.id)?.topics.map(t => t.id) ?? [];
    if (!menu.papers) return headings;
    const paper = printedPaper(card);
    return paper ? headings.map(id => paperTopicId(id, paper)) : [];
  }
  return libraryTopicIds(card, menu.spec);
}

/** The cards under one topic of a Mark Bank menu: in the single model, the cards filed under that heading (only
 *  its paper's, for a heading inside a paper's row); otherwise the cards of that curriculum topic. Only the menu
 *  reads headings: a curriculum id elsewhere (a studied topic, a quiz scope) keeps its curriculum meaning, even
 *  where a subject's heading list reuses curriculum ids (Russian). */
export function cardsForMenuTopic(id: string, cards: SecCard[], menu: Menu): SecCard[] {
  if (menu.model) return cardsForModelHeading(id, cards) ?? [];
  return cardsForCurriculumNode(id, cards, menu.spec);
}

/** The cards of one curriculum topic (card.topicId and its library aliases), for modules, quizzes and progress. */
export function cardsForCurriculumNode(id: string, cards: SecCard[], spec?: CanonicalCurriculumSpecification): SecCard[] {
  const nodes = new Set(spec ? canonicalNodeIds(spec, id) : [id]);
  return cards.filter(card => nodes.has(card.topicId) || libraryTopicIds(card, spec).some(topicId => nodes.has(topicId)));
}

/** Current-cohort menus and explicitly retained original-paper topics coexist. */
export function markBankCurriculumMenu(subjectId: string, level: Level, examDate: string | null | undefined, cards: SecCard[]) {
  const resolved = resolveCurriculumSpecification(subjectId, examinationYearFromDate(examDate));
  const spec = resolved?.status === 'verified' && resolved.levels.includes(level) ? resolved : undefined;
  // The single model: the Mark Bank shows the Topic Atlas's headings, so a topic reads the same in both tools.
  if (isModelSubject(subjectId) && modelHeadingGroups(subjectId, level).length) {
    if (PAPER_LEVELS[subjectId]?.includes(level)) return { spec, strands: paperStrands(subjectId, level, cards), current: Boolean(spec), model: true as const, papers: true as const };
    const modelStrands: StrandRef[] = modelHeadingGroups(subjectId, level).map(group => {
      return { id: group.id, ...strandHeading(group.label),
        topics: group.topics.filter(topic => !isListeningHeading(subjectId, topic.id))
          .map(topic => ({ id: topic.id, title: topic.title, code: topic.code })) };
    }).filter(strand => strand.topics.length > 0);
    return { spec, strands: modelStrands, current: Boolean(spec), model: true as const, papers: false as const };
  }
  const strands: StrandRef[] = libraryGroups(subjectId, cards, examDate, level).map((group, index) => ({
    id: group.id, label: group.label ?? `Area ${index + 1}`, title: group.title,
    topics: group.topics.map((topic, topicIndex) => ({ id: topic.id, title: topic.title, code: topic.code ?? `${index + 1}.${topicIndex + 1}` })),
  }));
  return { spec, strands, current: Boolean(spec), model: false as const, papers: false as const };
}

/** Paper 1 and Paper 2 as the level's two rows: in each, every heading that paper printed a question of, with
 *  only that paper's questions, the biggest first (the agreed shots/5-mb-paper1-light-whole.png). The rows
 *  are numbered by place, not by heading code. */
function paperStrands(subjectId: string, level: Level, cards: SecCard[]): StrandRef[] {
  const groups = modelHeadingGroups(subjectId, level);
  const headings = groups.flatMap(group => group.topics);
  const levelLabel = groups[0]?.label ?? '';
  return ([1, 2] as const).map(paper => {
    const counts = new Map<string, number>();
    for (const card of cards) {
      if (printedPaper(card) !== paper) continue;
      for (const topic of askRecord(card.id)?.topics ?? []) counts.set(topic.id, (counts.get(topic.id) ?? 0) + 1);
    }
    const topics = headings
      .map((topic, order) => ({ topic, order, count: counts.get(topic.id) ?? 0 }))
      .filter(item => item.count > 0)
      .sort((a, b) => b.count - a.count || a.order - b.order)
      // No printed code: a paper's list is numbered by place, biggest first.
      .map(({ topic }) => ({ id: paperTopicId(topic.id, paper), title: topic.title, code: '' }));
    return { id: `${subjectId}-${level}${PAPER_MARK}${paper}`, label: levelLabel, title: `Paper ${paper}`, paper, topics };
  });
}
