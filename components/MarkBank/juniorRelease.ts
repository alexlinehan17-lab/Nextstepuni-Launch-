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
 * the desk has reviewed it. Mathematics (2022 to 2026), English (2017 to 2026),
 * History (2022 to 2026), Irish (2022 to 2026, its listening still to come),
 * Home Economics (2022 to 2026), Science (2019 to 2026), Business Studies (2019
 * to 2026), French, German, Spanish and Italian (2022 to 2026, listening still
 * to come in all four), Geography, Graphics, Engineering and Religious
 * Education (2022 to 2026), Music (2022 to 2026, listening still to come),
 * Wood Technology and Applied Technology (2022 to 2026), Irish T1 (2022 to 2026,
 * its listening still to come), Jewish Studies (2022 and 2023, the years it has
 * papers for), Classics (2022 to 2026).
 */
export const JUNIOR_RELEASED_SUBJECT_IDS: readonly string[] = ['jc-mathematics', 'jc-english', 'jc-history', 'jc-irish', 'jc-home-economics', 'jc-science', 'jc-business-studies', 'jc-french', 'jc-german', 'jc-spanish', 'jc-italian', 'jc-geography', 'jc-graphics', 'jc-engineering', 'jc-religious-education', 'jc-music', 'jc-wood-technology', 'jc-applied-technology', 'jc-irish-t1', 'jc-jewish-studies', 'jc-classics'];

/**
 * Released subjects whose listening questions are still to come, with how many
 * printed parts that is. They wait for their recordings; the subject opens
 * without them and its Mark Bank page says so (Alex, 16 Dec 2026). `parts` is
 * the subject's whole open count in scripts/markbank/coverage-baseline.json
 * (test/markBankJuniorDecks.test.ts), so nothing else can be missing. `topicIds`
 * are its listening topics in Topic Atlas, which say "Still to come" in place of
 * "0 of 5 years". Take a subject out when its listening cards are in.
 */
export const JUNIOR_LISTENING_TO_COME: Readonly<Record<string, { parts: number; topicIds: readonly string[] }>> = {
  'jc-irish': { parts: 122, topicIds: ['jc-irish-0-0'] },
  // Irish T1's listening parts (Questions 1 to 3) sit under the specification's own listening outcomes. These two are the
  // ones they ask for: what a piece is about (1.1) and particular details in it (1.2).
  'jc-irish-t1': { parts: 123, topicIds: ['jc-irish-t1-5-1', 'jc-irish-t1-5-2'] },
  'jc-french': { parts: 140, topicIds: ['jc-french-0-0', 'jc-french-0-1', 'jc-french-0-2', 'jc-french-0-3'] },
  'jc-german': { parts: 165, topicIds: ['jc-german-0-0', 'jc-german-0-1', 'jc-german-0-2', 'jc-german-0-3'] },
  'jc-spanish': { parts: 161, topicIds: ['jc-spanish-0-0', 'jc-spanish-0-1', 'jc-spanish-0-2', 'jc-spanish-0-3'] },
  'jc-italian': { parts: 155, topicIds: ['jc-italian-0-0', 'jc-italian-0-1', 'jc-italian-0-2', 'jc-italian-0-3'] },
  // Music's listening parts sit under the specification's own topics, many of them beside carded parts. These six
  // hold listening parts only: Topic Atlas has no question to show under them yet.
  'jc-music': { parts: 148, topicIds: ['jc-music-1-6', 'jc-music-1-11', 'jc-music-1-12', 'jc-music-1-13', 'jc-music-3-2', 'jc-music-3-6'] },
};

/** Whether a Topic Atlas topic is one of a released subject's listening topics, still to come. */
export const isTopicToCome = (topicId: string): boolean =>
  Object.values(JUNIOR_LISTENING_TO_COME).some(item => item.topicIds.includes(topicId));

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
