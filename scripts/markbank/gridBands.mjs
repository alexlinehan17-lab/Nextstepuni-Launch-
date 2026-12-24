/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

/**
 * The marks a marking grid's printed bands must cover (build-deck.mjs spanishGridFault).
 *
 * Every grid subject's bands cover every mark from 0 to the criterion's maximum exactly once.
 * Junior Cycle Irish prints grids whose lowest band starts above 0 (2026 Higher scheme: Q6's
 * blag runs 50 down to 5, Q5(b)'s Forbairt 6 down to 1, Q9(b)'s Cúis 3 down to 1, Q10(b)'s
 * Míniú 6 down to 2), and Irish T1 does the same (2026 Higher scheme p16: Q8's grid runs 50
 * down to 10). For each the bands cover every mark once from their lowest printed mark to
 * the maximum, with no gap and no overlap. No band is made up for the marks below it: the
 * criterion's permitted marks stay 0 to the maximum, so no mark is taken from the student.
 */
export const BANDS_FROM_LOWEST = new Set(['jc-irish', 'jc-irish-t1']);

/** The fault in a criterion's bands, or '' when they cover the marks they must. */
export function bandsCoverFault(subjectId, bands, maxMarks) {
  const marks = bands.flatMap(band => band.marks ?? []).sort((a, b) => a - b);
  const from = BANDS_FROM_LOWEST.has(subjectId) && marks.length ? marks[0] : 0;
  const covers = Number.isInteger(from) && from >= 0 && from <= maxMarks
    && marks.length === maxMarks - from + 1 && marks.every((mark, i) => mark === from + i);
  return covers ? '' : `bands do not cover ${from} to ${maxMarks} once`;
}
