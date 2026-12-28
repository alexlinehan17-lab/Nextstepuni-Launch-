/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank — the session screen's own wording, kept out of the component so
 * each rule can be tested on its own.
 */

import type { MarkRow } from '../../types/markBank';

/** "1 mark", "3 marks": a heading that says "1 marks" reads as a typo on the scheme. */
export const marksWord = (n: number) => (n === 1 ? 'mark' : 'marks');

/**
 * The heading over a bounded "Any N" menu.
 *
 * A descending tariff is stated as it is paid ("6 then 4 marks"); a menu the
 * scheme prices only as a whole has no per-option value, so it states the
 * choice alone.
 *
 * A one-pick menu reads "One of these — 2 marks": "Any 1 of these — 2 marks
 * each" (1,965 menus on main, Spanish 2010 HL Section L Q2(b) among them) said "each"
 * of a single answer. A menu of one option offers no choice at all ("All 1 of
 * these — 5 marks each", 172 menus), so it states just its marks.
 *
 * Steps that hold a 0 are stated as what each number of right answers comes
 * to (stepTotals): "All 7 of these — 4 then 0 then 0 then 0 then 1 then 1 then
 * 4 marks" (Junior Cycle Italian 2023 Q14(c)(ii)) read as a sum to work out,
 * and "0 then 0 then 3 marks" as a typo.
 */
export function anyNHeading(group: NonNullable<MarkRow['group']>): string {
  const price = (marks: number) => `${marks} ${marksWord(marks)}`;
  if (group.options.length === 1) {
    const step = group.perOptionSteps?.[0] ?? group.perOption;
    const only = group.optionMarks?.[0] !== undefined && Number.isFinite(step)
      ? Math.min(group.optionMarks[0], step) : group.optionMarks?.[0] ?? step;
    if (Number.isFinite(only) && only > 0) return price(only);
  }
  const one = group.claimMax === 1;
  const choice = group.responseSlotsOnly ? `${group.claimMax} valid ${one ? 'point' : 'points'}` : one ? 'One of these'
    : group.claimMax === group.options.length ? `All ${group.claimMax} of these` : `Any ${group.claimMax} of these`;
  // Options priced one by one (a full answer and the part of it the scheme
  // also credits): the menu pays the best one claimed, at its own marks. A
  // menu with steps states its steps; an option's own lower price shows on
  // the option (ladderGroupMarks).
  if (group.optionMarks && !group.perOptionSteps) {
    return `${one ? 'One of these' : `Any ${group.claimMax} of these`} — each at its own marks`;
  }
  if (group.perOptionSteps) {
    const steps = group.perOptionSteps.slice(0, group.claimMax);
    if (steps.length > 1 && steps.includes(0) && steps.some(step => step > 0)) {
      return `${choice} — ${stepTotals(steps, group.claimMax === group.options.length)}`;
    }
    return `${choice} — ${steps.length === 1 ? price(steps[0]) : `${steps.join(' then ')} marks`}`;
  }
  if (!Number.isFinite(group.perOption) || group.perOption === 0) return choice;
  return one ? `${choice} — ${price(group.perOption)}` : `${choice} — ${price(group.perOption)} each`;
}

/**
 * What each number of right answers comes to, for steps that hold a 0:
 * [4, 0, 0, 0, 1, 1, 4] is "4 marks for 1 to 4, 5 for 5, 6 for 6, 10 for all
 * 7", and an all-or-nothing [0, 0, 3] is "3 marks for all 3". The scheme
 * prints one mark for such a set and no split, so the line says what the
 * scheme prints and nothing about fewer answers.
 * `all` is whether the menu asks for every option it lists; where it asks for
 * some of them the last count is the bare number ("3 marks for 3"). The rule
 * behind the numbers is the scheme's own note under the row.
 */
function stepTotals(steps: number[], all: boolean): string {
  const bands: { from: number; to: number; total: number }[] = [];
  let total = 0;
  steps.forEach((step, index) => {
    total += step;
    const last = bands[bands.length - 1];
    if (last && last.total === total) last.to = index + 1;
    else bands.push({ from: index + 1, to: index + 1, total });
  });
  const count = (band: { from: number; to: number }) => {
    if (band.from !== band.to) return `${band.from} ${band.to - band.from === 1 ? 'or' : 'to'} ${band.to}`;
    if (all && band.to === steps.length) return steps.length === 2 ? 'both' : `all ${steps.length}`;
    return `${band.from}`;
  };
  const said = bands.filter(band => band.total > 0)
    .map((band, index) => `${band.total}${index === 0 ? ` ${marksWord(band.total)}` : ''} for ${count(band)}`);
  return said.join(', ');
}

/**
 * The label a menu row carries of its own, shown above the menu's heading:
 * "For — any one" over one Economics menu and "Against — any one" over its
 * neighbour, which otherwise read as two identical "One of these" lists.
 *
 * Shown exactly as the card prints it, and only where it is a label: never
 * where the row's text is one of its options or the options run together
 * (the menu already shows those), and never the generic "The answers the
 * scheme accepts…" the language decks give their menus, or LCVP's "Any 3 of
 * the answers the scheme states", which only repeat the heading.
 */
const GENERIC_MENU_LABEL = /^(?:The answers the scheme accepts|Any \d+ of the answers the scheme states)\b/;

export function menuLabel(row: Pick<MarkRow, 'verbatim' | 'group'>): string | null {
  const label = row.verbatim.trim();
  const options = (row.group?.options ?? []).map(option => option.trim());
  if (!label) return null;
  // An explicitly open task may print only the requirement, with no example
  // answers. Its complete guidance is still needed above the response slots.
  if (!options.length) return row.group?.unlistedAnswersOnly || row.group?.responseSlotsOnly ? label : null;
  if (options.includes(label)) return null;
  if (label.startsWith(options[0].slice(0, 30))) return null;
  if (GENERIC_MENU_LABEL.test(label)) return null;
  return label;
}

/**
 * The marks an orderedSplit notation pays, answer by answer, or null where
 * the notation is not one this can read. "2(5) + 5(2)" is two answers at 5
 * and five at 2; "4 + 4" two at 4; "5 + (5 + 5)" three at 5; "5 × 1" five
 * at 1; square brackets and grouping parentheses only group.
 */
export function splitSteps(notation: string): number[] | null {
  const text = notation.trim().replace(/\.$/, '')
    .replace(/(\d+)\s*\(\s*(\d+)\s*\)/g, '$1×$2')
    .replace(/[[\]()]/g, '');
  const steps: number[] = [];
  for (const term of text.split('+').map(t => t.trim())) {
    const times = /^(\d+)\s*[×x]\s*(\d+)$/.exec(term);
    if (times) {
      for (let k = 0; k < Number(times[1]); k++) steps.push(Number(times[2]));
    } else if (/^\d+$/.test(term)) {
      steps.push(Number(term));
    } else {
      return null;
    }
  }
  return steps.length ? steps : null;
}

/**
 * Whether an orderedSplit pays every answer the same ("4 + 4", "10 + 10 +
 * 10"). The session's "the examiner marks the first correct answers higher
 * than the rest" is false of such a split, so it is not said.
 */
export const uniformSplit = (notation: string): boolean => {
  const steps = splitSteps(notation);
  return !!steps && steps.length > 1 && steps.every(step => step === steps[0]);
};

/** Only a genuine descending allocation supports the first-correct copy. */
export const descendingSplit = (notation: string): boolean => {
  const steps = splitSteps(notation);
  return !!steps && steps.length > 1 && steps[0] > steps[steps.length - 1]
    && steps.every((step, index) => step > 0 && (index === 0 || step <= steps[index - 1]));
};

/** The most a "Not claimed yet" name runs to before it is cut at a word. */
export const UNCLAIMED_NAME_MAX = 64;

/** A spaced hyphen between two numbers is a minus or a range ("108 - 82", "18 - 24"), never a label break. */
const ARITHMETIC_DASH = /[\d)%°]\s-\s[\d(€£$−-]/;

/**
 * How the "Not claimed yet" band names one unclaimed row: the scheme's own
 * wording, minus a "Label — " prefix where the row carries one.
 *
 * The band used to keep only the text after the LAST spaced dash, which cut
 * working ("82 ÷ 2 = 41 • 108 - 82 = 26 …" became "82 = 26 • …") and dates
 * ("Ferdinand Porsche (1875 - 1951) was …" became "1951) was …"). A prefix is
 * stripped only where it is unambiguous: one em dash, or failing that one
 * spaced hyphen that is not arithmetic. Where what follows the label is a
 * letter, a verdict or a bare number it names nothing on its own, so the
 * label stays. Case is kept as printed.
 */
export function unclaimedName(verbatim: string, max = UNCLAIMED_NAME_MAX): string {
  const text = verbatim.replace(/\s+/g, ' ').trim().replace(/^[•·]\s*/, '');
  const emDashes = text.split(' — ');
  let tail: string | null = null;
  if (emDashes.length === 2) tail = emDashes[1];
  else if (emDashes.length === 1) {
    const hyphens = text.split(' - ');
    if (hyphens.length === 2 && !ARITHMETIC_DASH.test(text)) tail = hyphens[1];
  }
  const name = tail !== null && tail.trim().length > 6 && /[A-Za-zÀ-￿]{3}/.test(tail) ? tail.trim() : text;
  if (name.length <= max) return name;
  const cut = name.slice(0, max);
  const word = cut.lastIndexOf(' ');
  return `${(word > max * 0.6 ? cut.slice(0, word) : cut).replace(/[\s,;:·•—-]+$/, '')}…`;
}
