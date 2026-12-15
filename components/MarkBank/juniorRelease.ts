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
 * the desk has reviewed it. Empty: junior students see no change from today.
 */
export const JUNIOR_RELEASED_SUBJECT_IDS: readonly string[] = [];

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
 * Whether a tool is shut to this student: Mark Bank, Topic Atlas or Listening
 * Studio for a junior student while juniorToolOpen says no (their decks would
 * be the Leaving Cert's, matched by subject name). Every door to these tools
 * asks this (the laptop sidebar, the command palette, the site guide, hand-offs
 * from other screens), and the Launchpad sends any other way in (an old
 * address, a remembered tool) to its own front page. Senior students: never.
 */
export const toolClosedForCycle = (
  toolId: string | null | undefined,
  curriculumLevel: string | null | undefined,
  released: readonly string[] = JUNIOR_RELEASED_SUBJECT_IDS,
  listening: readonly string[] = JUNIOR_LISTENING_SUBJECT_IDS,
): boolean => curriculumLevel === 'junior'
  && Boolean(toolId) && CYCLE_GATED_TOOL_IDS.has(toolId as string)
  && !juniorToolOpen(toolId as 'mark-bank' | 'topic-atlas' | 'listening-studio', released, listening);

/** Every Leaving Certificate deck, and a Junior Cycle deck once its subject is released. */
export const isShownDeck = (subjectId: string): boolean =>
  !subjectId.startsWith('jc-') || JUNIOR_RELEASED_SUBJECT_IDS.includes(subjectId);

/** The deck manifest (cards/sizes.json) without the decks students are not shown. */
export const shownDeckSizes = <T>(sizes: Record<string, T>): Record<string, T> =>
  Object.fromEntries(Object.entries(sizes).filter(([subjectId]) => isShownDeck(subjectId)));
