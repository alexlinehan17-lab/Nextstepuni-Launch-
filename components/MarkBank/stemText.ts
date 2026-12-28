/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank — the line breaks a question's stem keeps on screen.
 *
 * A stem can carry a printed choice list, "Choose one of the following:" and
 * then one bulleted item to a line. Laid out as plain prose, the items ran
 * together as "• Russborough House • Casino at Marino". Only a break that
 * starts a bulleted item is kept; every other break in a stem (a paragraph gap,
 * a line from a table, a wrap carried over from the PDF) runs on as a space,
 * exactly as the stem rendered before, so no prose turns ragged.
 */

const BULLET = /[•●▪◦‣]/;

/** The stem with each break before a bullet kept and every other break a space. */
export const stemWithListBreaks = (stem: string): string =>
  stem.replace(/[^\S\n]*\n\s*/g, (gap: string, offset: number) =>
    (BULLET.test(stem.charAt(offset + gap.length)) ? '\n' : ' '));

/**
 * History's stems carry the paper's own breaks (scripts/markbank/authoring/
 * hist_paper.py, `paragraphs`): a blank line where the paper leaves a gap
 * between its instruction and the extract, and a new line where the paper
 * starts one — an indented paragraph, a dated diary entry, a bulleted item, a
 * row of a printed table. The words are the lifted words; only the breaks are
 * the paper's. Music's do too (scripts/markbank/authoring/music_cards.py): a
 * listening question's lead-in, its instruction bullets and the excerpt
 * heading are separate printed lines, as are a Q5 B essay's two printed
 * lines. Classical Studies also records source-verified passage paragraphs and
 * headings. Physics also retains source-reviewed passage paragraphs. Junior
 * Cycle Graphics prints its two general instructions ("All measurements are in
 * millimetres", "The graphics presented are not necessarily drawn to scale")
 * as lines of their own, and starts each sentence of a lead-in on a new line
 * (scripts/markbank/authoring/jc_graphics_cards.py).
 * Junior Cycle Engineering's stems are the paper's printed lines, one a line
 * (scripts/markbank/authoring/jc_engineering_cards.py).
 * Junior Cycle Music keeps a printed heading ("Composing task") on its own
 * line above the sentence that sets the task.
 * Junior Cycle Wood Technology's stems are the paper's printed lines, one a line
 * (scripts/markbank/authoring/jc_wood_technology_cards.py).
 * Junior Cycle Applied Technology's stems are the paper's printed lines, one a
 * line (scripts/markbank/authoring/jc_applied_technology_cards.py).
 * These readers record breaks like these, so their stems
 * are shown through this (stemKeepsPrintedBreaks); every other subject keeps
 * stemWithListBreaks, unchanged.
 */
export const stemWithPrintedBreaks = (stem: string): string =>
  stem.trim().replace(/[^\S\n]*\n\s*/g, (gap: string) =>
    ((gap.match(/\n/g) ?? []).length > 1 ? '\n\n' : '\n'));

/** The subjects whose stems record the paper's own line breaks. */
export const stemKeepsPrintedBreaks = (subjectId: string, stem = ''): boolean =>
  // In JC Classics a follow-up can carry the previous part's response fields, one per printed line.
  (subjectId === 'jc-classics' && stem.includes('\nName of ')) ||
  subjectId === 'history' || subjectId === 'music' || subjectId === 'classical-studies' || subjectId === 'physics'
  || subjectId === 'religious-education'
  || subjectId === 'jc-business-studies'
  || subjectId === 'jc-graphics'
  || subjectId === 'jc-engineering'
  || subjectId === 'jc-music'
  || subjectId === 'jc-wood-technology'
  || subjectId === 'jc-applied-technology';
