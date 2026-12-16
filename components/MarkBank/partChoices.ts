/** A question's tick-box parts, each split into its own words and its printed options. */
export interface PartChoice { part: string; options: string[] }

/** Split `(a) words / option / option / (b) words ...` at the named parts and take each part's options off
 *  the end of its lines. The build refuses a card whose parts and options do not match its text (build-deck.mjs). */
export function splitPartChoices(text: string, parts: readonly PartChoice[]): (PartChoice & { text: string })[] {
  const lines = text.split('\n');
  const starts = parts.map(({ part }) => lines.findIndex(line => line.startsWith(`(${part}) `)));
  return parts.map((choice, index) => {
    const end = index + 1 < parts.length ? starts[index + 1] : lines.length;
    return { ...choice, text: lines.slice(starts[index], end - choice.options.length).join('\n') };
  });
}
