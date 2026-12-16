/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Which Junior Cycle Mark Bank subjects students may see (jc/JC-LANE.md, 15 Dec 2026).
 *
 * Its own small module, with no deck or curriculum behind it, so the landing
 * page can count only what students are shown without loading the deck list.
 */

/**
 * The ONE list of finished Junior Cycle subjects (Mark Bank, Topic Atlas and
 * Listening Studio read it through components/MarkBank/deck.ts). A Junior
 * Cycle subject is shown to students, and counted on the landing page, only
 * once it is here, and it goes here only when every paper it has is carded and
 * the desk has reviewed it. Mathematics (2022 to 2026), English (2017 to 2026)
 * and History (2022 to 2026).
 */
export const JUNIOR_RELEASED_SUBJECT_IDS: readonly string[] = ['jc-mathematics', 'jc-english', 'jc-history'];

/**
 * Junior Cycle subjects whose decks carry listening cards (cards with
 * `audioMaterial`, sat in Listening Studio). An id goes here and into
 * LISTENING_SUBJECT_IDS (components/ListeningStudio/model.ts) together. Empty.
 */
export const JUNIOR_LISTENING_SUBJECT_IDS: readonly string[] = [];

/**
 * Whether a junior student's Launchpad shows a cycle-gated practice tool: Mark
 * Bank and Topic Atlas once a Junior Cycle subject is released, Listening
 * Studio once a released one has listening cards. Senior students are not
 * asked: they see every one of these, as before.
 */
export const juniorToolOpen = (
  toolId: 'mark-bank' | 'topic-atlas' | 'listening-studio',
  released: readonly string[] = JUNIOR_RELEASED_SUBJECT_IDS,
  listening: readonly string[] = JUNIOR_LISTENING_SUBJECT_IDS,
): boolean => (toolId === 'listening-studio'
  ? released.some(id => listening.includes(id))
  : released.length > 0);

/** The practice tools that follow the student's cycle (juniorToolOpen). */
const CYCLE_GATED_TOOL_IDS: ReadonlySet<string> = new Set(['mark-bank', 'topic-atlas', 'listening-studio']);

/**
 * The tools made for Leaving Certificate students only (Alex, 15 Dec 2026:
 * "close LC only tools for JC's"): points, CAO and college planning, and
 * practice built on Leaving Cert papers. The same tools the Launchpad's own
 * list tags `curriculum: 'senior'` (test/juniorToolDoors.test.tsx holds the two
 * together), and the old names that still lead to one. What a student saved in
 * any of them is kept, and opens again when they reach senior cycle.
 */
export const SENIOR_ONLY_TOOL_IDS: ReadonlySet<string> = new Set([
  'war-room', 'syllabus-xray',
  'points-passport', 'cao-simulator',
  'college-compass',
  'future-finder-revamped',
  'your-possible-life', 'career-paths',
  'journey',
  'coursework-companion',
  'answer-architect', 'definition-drill', 'oral-trainer', 'examiners-chair',
]);

/**
 * Whether a tool is shut to this student. For a junior student that is every
 * senior-only tool, and Mark Bank, Topic Atlas or Listening Studio while
 * juniorToolOpen says no (their decks would be the Leaving Cert's, matched by
 * subject name). Every door to a tool asks this (the laptop sidebar, the
 * command palette, the site guide, a module's tool card, My Direction, Paper
 * Trail's coach), and the Launchpad sends any other way in (an old address, a
 * remembered tool) to its own front page. Senior students: never.
 */
export const toolClosedForCycle = (
  toolId: string | null | undefined,
  curriculumLevel: string | null | undefined,
  released: readonly string[] = JUNIOR_RELEASED_SUBJECT_IDS,
  listening: readonly string[] = JUNIOR_LISTENING_SUBJECT_IDS,
): boolean => {
  if (curriculumLevel !== 'junior' || !toolId) return false;
  if (SENIOR_ONLY_TOOL_IDS.has(toolId)) return true;
  return CYCLE_GATED_TOOL_IDS.has(toolId)
    && !juniorToolOpen(toolId as 'mark-bank' | 'topic-atlas' | 'listening-studio', released, listening);
};

/** Every Leaving Certificate deck, and a Junior Cycle deck once its subject is released. */
export const isShownDeck = (subjectId: string): boolean =>
  !subjectId.startsWith('jc-') || JUNIOR_RELEASED_SUBJECT_IDS.includes(subjectId);

/** The deck manifest (cards/sizes.json) without the decks students are not shown. */
export const shownDeckSizes = <T>(sizes: Record<string, T>): Record<string, T> =>
  Object.fromEntries(Object.entries(sizes).filter(([subjectId]) => isShownDeck(subjectId)));

/**
 * Whether the questions after a study session are offered. They are drawn from
 * the Leaving Certificate decks by subject name, and "Mathematics" and
 * "English" name a subject in both cycles, so a junior student gets none.
 */
export const studyQuizOpenForCycle = (curriculumLevel: string | undefined): boolean => curriculumLevel !== 'junior';
