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

/** Every Leaving Certificate deck, and a Junior Cycle deck once its subject is released. */
export const isShownDeck = (subjectId: string): boolean =>
  !subjectId.startsWith('jc-') || JUNIOR_RELEASED_SUBJECT_IDS.includes(subjectId);

/** The deck manifest (cards/sizes.json) without the decks students are not shown. */
export const shownDeckSizes = <T>(sizes: Record<string, T>): Record<string, T> =>
  Object.fromEntries(Object.entries(sizes).filter(([subjectId]) => isShownDeck(subjectId)));
