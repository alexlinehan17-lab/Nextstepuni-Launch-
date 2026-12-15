/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

/**
 * How a grid band names its marks: "3–5 marks" for a range, and "5 marks" (or
 * "1 mark") when the band is a single printed mark, never "5–5 marks".
 */
export const bandMarksLabel = (marks: readonly number[]): string => {
  const first = marks[0];
  const last = marks.at(-1);
  if (first === undefined || last === undefined) return '';
  if (first === last) return `${first} ${first === 1 ? 'mark' : 'marks'}`;
  return `${first}–${last} marks`;
};
