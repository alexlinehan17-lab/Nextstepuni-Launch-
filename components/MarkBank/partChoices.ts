/** A question's tick-box parts, each split into its own words and its printed options. */
export interface PartChoice { part: string; options: string[] }

/** Every choice is a single letter ("A", "B", "C"): the words they stand for are printed elsewhere on the card. */
export const choicesAreBareLetters = (parts: readonly PartChoice[] | undefined): boolean =>
  Boolean(parts?.length) && parts!.every(({ options }) => options.length > 1 && options.every(option => /^[A-Z]$/.test(option)));

/** Where each named part starts, searched in order. A part is a letter ("a") or a letter and a roman
 *  sub-part ("a-i"). A letter, or the first sub-part named under a new letter, starts at its `(a) ` line
 *  (which may run on as `(a) (i) ` or be a lead-in above `(i) `); a later sub-part of the same letter starts
 *  at its `(ii) ` line. build-deck.mjs (partStarts) repeats this rule: change both together. */
export function partStarts(lines: readonly string[], names: readonly string[]): number[] {
  const starts: number[] = [];
  let from = 0;
  let letter: string | null = null;
  for (const name of names) {
    const [own, sub] = name.split('-');
    const mark = sub && own === letter ? `(${sub}) ` : `(${own}) `;
    const at = lines.findIndex((line, index) => index >= from && line.startsWith(mark));
    starts.push(at);
    from = at + 1;
    letter = own;
  }
  return starts;
}

/** A part's name as the paper prints it: "a-i" is "(a)(i)". */
export const partLabel = (name: string) => name.split('-').map(piece => `(${piece})`).join('');

/** Split `(a) words / option / option / (b) words ...` at the named parts and take each part's options off
 *  the end of its lines. The build refuses a card whose parts and options do not match its text (build-deck.mjs). */
export function splitPartChoices(text: string, parts: readonly PartChoice[]): (PartChoice & { text: string })[] {
  const lines = text.split('\n');
  const starts = partStarts(lines, parts.map(({ part }) => part));
  return parts.map((choice, index) => {
    const end = index + 1 < parts.length ? starts[index + 1] : lines.length;
    return { ...choice, text: lines.slice(starts[index], end - choice.options.length).join('\n') };
  });
}
