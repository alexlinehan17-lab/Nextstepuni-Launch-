/** A question's tick-box parts, each split into its own words and its printed options. A part is a letter
 *  ("a"), a letter and a roman sub-part ("a-i"), or a row of a printed tick table that prints no letters,
 *  named by its place in the table ("1", "2", ...). */
export interface PartChoice { part: string; options: string[] }

/** Every choice is a single letter ("A", "B", "C"): the words they stand for are printed elsewhere on the card. */
export const choicesAreBareLetters = (parts: readonly PartChoice[] | undefined): boolean =>
  Boolean(parts?.length) && parts!.every(({ options }) => options.length > 1 && options.every(option => /^[A-Z]$/.test(option)));

/** A row of a printed tick table (Business Studies' true-or-false and column tables): it has no printed letter. */
export const isTableRow = (name: string) => /^[1-9]\d*$/.test(name);

/** How many of the pictures or texts drawn on a card come before its tick parts, counted from the first. What the
 *  ticks are about is seen before the ticks (Alex, 23 December 2026: "picture first"): it sits straight under the
 *  card's opening words, ahead of the first part.
 *  - A printed tick table has no words of its own beyond its rows, so everything drawn on the card comes first.
 *  - Lettered parts each have their own words. The card's first picture is the one its opening words introduce and
 *    comes first; a later picture belongs to a later part ("the diagram below") and stays under the parts.
 *  - Bare letters (A, B, C) mean nothing until the table that names them has been read: it always comes first.
 *  - A card with no opening words keeps its parts' own words first, and one with nothing to tick is read like any
 *    other card: words, then picture. */
export function sourcesBeforeParts(parts: readonly PartChoice[] | undefined, openingWords: string | undefined, drawn: number): number {
  if (!parts?.length || drawn <= 0) return 0;
  if (choicesAreBareLetters(parts)) return drawn;
  if (!openingWords?.trim() || parts.every(({ options }) => options.length === 0)) return 0;
  return parts.every(({ part }) => isTableRow(part)) ? drawn : 1;
}

/** Where each row of a printed tick table starts. A row is its own printed words (none where the row is a
 *  picture, such as a logo) followed by its options, the table's column heads; the next row starts where its
 *  options end. -1 where a row's options are not found. build-deck.mjs (rowStarts) repeats this rule: change
 *  both together. */
export function rowStarts(lines: readonly string[], parts: readonly PartChoice[]): number[] {
  const starts: number[] = [];
  let from = 0;
  for (const { options } of parts) {
    starts.push(from);
    if (from < 0) continue;
    const at = lines.findIndex((_, index) => index >= from && options.length > 0
      && options.every((option, k) => lines[index + k] === option));
    from = at < 0 ? -1 : at + options.length;
  }
  return starts;
}

/** Where each named part starts, searched in order. A part is a letter ("a") or a letter and a roman
 *  sub-part ("a-i"). A letter, or the first sub-part named under a new letter, starts at its `(a) ` line
 *  (which may run on as `(a) (i) ` or be a lead-in above `(i) `); a later sub-part of the same letter starts
 *  at its `(ii) ` line. A card that holds only the later sub-parts of a letter ("a-iii", "a-iv") prints no
 *  `(a) ` line at all: its first part starts at its own `(iii) ` line. build-deck.mjs (partStarts) repeats
 *  this rule: change both together. */
export function partStarts(lines: readonly string[], names: readonly string[]): number[] {
  const starts: number[] = [];
  let from = 0;
  let letter: string | null = null;
  for (const name of names) {
    const [own, sub] = name.split('-');
    const mark = sub && own === letter ? `(${sub}) ` : `(${own}) `;
    let at = lines.findIndex((line, index) => index >= from && line.startsWith(mark));
    if (at < 0 && sub && letter === null) at = lines.findIndex(line => line.startsWith(`(${sub}) `));
    starts.push(at);
    from = at + 1;
    letter = own;
  }
  return starts;
}

/** A part's name as the paper prints it: "a-i" is "(a)(i)". */
export const partLabel = (name: string) => name.split('-').map(piece => `(${piece})`).join('');

/** What a set of options is called to a screen reader, and above a table row that has no words of its own. */
export const partName = (name: string) => (isTableRow(name) ? `Row ${name}` : `Part ${partLabel(name)}`);

/** Split `(a) words / option / option / (b) words ...` at the named parts and take each part's options off
 *  the end of its lines. The build refuses a card whose parts and options do not match its text (build-deck.mjs). */
export function splitPartChoices(text: string, parts: readonly PartChoice[]): (PartChoice & { text: string })[] {
  const lines = text.split('\n');
  const starts = parts.length && parts.every(({ part }) => isTableRow(part))
    ? rowStarts(lines, parts)
    : partStarts(lines, parts.map(({ part }) => part));
  return parts.map((choice, index) => {
    const end = index + 1 < parts.length ? starts[index + 1] : lines.length;
    return { ...choice, text: lines.slice(starts[index], end - choice.options.length).join('\n') };
  });
}
