/** @license SPDX-License-Identifier: Apache-2.0 */
import type { AccountingRubric, CardSourceMaterial, SecRubricCard } from '../../../../types/markBank';
import { resolveCurriculumSpecification } from '../../../../curriculumRegistry';
import authored from './authored.json';
import lifted from './rows.json';
import sourceOnlyIds from './source-only.json';
const ROWS = lifted.cards as Record<string, { how: string; rows: AccountingRubric['rows'] }>;
const SOURCE_ONLY = new Set(sourceOnlyIds);

type SourceRegion = { p: number; r: [number, number, number, number]; rotate?: 0 | 90 | 180 | 270 };
type AuthoredTask = Omit<(typeof authored.cards)[number], 'level' | 'schemeRegions' | 'paperRegions'> & {
  level: 'higher' | 'ordinary';
  schemeRegions: SourceRegion[];
  paperRegions?: SourceRegion[];
};

/** The SEC's deferred sittings (build.py is_deferred): their own edition, "LC032ALP000EV-deferred.pdf". */
/** A task the deferred scheme sets out no solution for (build.py schemeOmitsTask): the SEC's own page-2 note, quoted. */
const DEFERRED_SCHEME_NOTE = 'The SEC’s note on its deferred marking schemes (PDF page 2): “In the case of the deferred '
  + 'examinations, this means that the level of detail may vary by question, as the marking scheme will only have been '
  + 'finalised for the questions attempted by the candidates who sat these examinations.”';
const isDeferred = (task: AuthoredTask) => (task as { sitting?: string }).sitting === 'deferred';

const makeCard = (task: AuthoredTask): SecRubricCard => {
  const specification = resolveCurriculumSpecification('accounting', task.year);
  if (!specification || !specification.groups.some(group => group.topics.some(topic => topic.id === task.topicId))) {
    throw new Error(`${task.id}: missing canonical Accounting curriculum node`);
  }
  const sourceMaterial: CardSourceMaterial = {
    kind: 'source-table', label: `Question ${task.taskKey}`, title: 'Figures, tables and instructions',
    pages: task.paperPages, attribution: '© State Examinations Commission',
    ...(task.paperRegions ? { regions: task.paperRegions } : {}),
    presentationNote: 'Original Accounting examination pages. All figures and adjustments remain in their printed layout.',
  };
  const solution: AccountingRubric['solution'] = {
    kind: 'marking-scheme', label: `Question ${task.taskKey}`, title: 'Worked solution and mark allocation',
    sourceFileid: task.paperFileid,
    pages: [...new Set(task.schemeRegions.map(region => region.p))],
    regions: task.schemeRegions, attribution: '© State Examinations Commission',
    presentationNote: 'Original SEC marking scheme, including the workings associated with this task. Page numbers refer to the PDF.',
  };
  return {
    id: task.id, subjectId: 'accounting', level: task.level, topicId: task.topicId,
    conceptId: `accounting-${task.title.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`,
    source: 'sec', kind: 'rubric', year: task.year, paperFileid: task.paperFileid.replace(/\.pdf$/, ''),
    section: task.questionNumber <= 4 ? '1' : task.questionNumber <= 7 ? '2' : '3',
    questionRef: `${task.year} ${task.level === 'higher' ? 'HL' : 'OL'} Q${task.taskKey}${isDeferred(task) ? ' — Deferred sitting' : ''}`,
    stem: task.taskFocus ? `${task.title}. ${task.taskFocus}` : task.title,
    questionText: task.questionText, totalMarks: task.totalMarks, sourceMaterial,
    schemeCitation: `SEC Accounting ${task.year} ${task.level === 'higher' ? 'Higher' : 'Ordinary'} Level${isDeferred(task) ? ', deferred examination' : ''}, PDF pages ${solution.pages.join(', ')} — © State Examinations Commission.`,
    schemeRegion: { schemeFileid: task.paperFileid, ...task.schemeRegions[0] },
    specVersion: specification.id,
    qa: {
      gates: ['verbatim-paper-prompt', 'visual-paper-and-scheme-review', 'published-task-allocation', 'complete-source-pages', 'selection-review'],
      humanReviewedBy: 'Codex visual PDF audit (no human sign-off claimed)',
      humanReviewedAt: task.reviewedAt,
    },
    rubric: {
      system: 'accounting', solution, allocationNote: task.allocationNote, taskFocus: task.taskFocus ?? undefined,
      ...(ROWS[task.id] ? { rows: ROWS[task.id].rows } : {}),
      ...(SOURCE_ONLY.has(task.id) ? { sourceOnlyAssessment: true } : {}),
      ...((task as { schemeOmitsTask?: boolean }).schemeOmitsTask ? { unprintedAnswer: { citation: DEFERRED_SCHEME_NOTE } } : {}),
    },
  };
};

export const accountingCardsForLevel = (level: 'higher' | 'ordinary'): SecRubricCard[] =>
  (authored.cards as AuthoredTask[]).filter(task => task.level === level).map(makeCard);
