/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

/**
 * Notes written for whoever built a card never reach a student (audit S10, package P02).
 *
 * Card files keep these notes: they are kept for whoever maintains a card. The screen shows
 * a note through `studentNote`, which works one SHAPE at a time (never one broad filter):
 *
 *  - hide     the builder's sentence (or clause) is removed; anything else in the note stays.
 *  - plain    the builder's words become one plain line; any quoted scheme words stay.
 *  - relabel  the builder's label before the scheme's own list becomes "The scheme's list:";
 *             every word of the list stays.
 *  - once     a line repeated on every row is shown on one row only (`studentRows`).
 *  - keep     counted so nobody removes it ("The scheme prints no answer here, only what
 *             earns the marks." was approved by Alex on 23 Oct 2026).
 *
 * The rule that cannot be broken: words lifted from the exam paper or the marking scheme are
 * never hidden or reworded. Only text the app's builders wrote is. Each shape's `find` is the
 * audit detector's regex (handoff/detectors/s10_builder_notes.py, in its match order), narrowed
 * where it would catch exam words; `edits` are the exact spans removed or reworded. The counts
 * in the comments are cards (strings) on the export of main 08ebc2413 (80,356 cards).
 *
 * Pure and table-driven: test/markBankStudentNotes.test.ts walks NOTE_SHAPES over every deck,
 * and scripts/markbank/student_notes_after.mjs re-runs the detector's hit list through it.
 */

import type { MarkRow } from '../../types/markBank';

export type NoteAction = 'hide' | 'plain' | 'relabel' | 'once' | 'keep';
type Replacer = string | ((match: string, ...groups: string[]) => string);

export interface NoteShape {
  /** The detector's shape name. */
  shape: string;
  action: NoteAction;
  /** Nothing a student sees may still match this after `studentNote` (hide, plain, relabel). */
  find: RegExp;
  /** The builder's words, removed ('' ) or reworded, in order. Global regexes. */
  edits: ReadonlyArray<readonly [RegExp, Replacer]>;
}

/** Marks a removal so only the seam around it is tidied, never the words either side (a private-use
 *  character: no card text holds one). */
const CUT = '\uE000';

export const NOTE_SHAPES: readonly NoteShape[] = [
  {
    // 1,496 cards (1,839 strings), e.g. phys-2018-hl-q6-a. Alex approved this line on 23 Oct 2026.
    shape: 'keep: no answer, only what earns the marks',
    action: 'keep',
    find: /The scheme prints no answer (?:here|for this part)/,
    edits: [],
  },
  {
    // 1,196 cards (1,770 strings: Home Economics 1,439, Link Modules 331), e.g. he-2014-ol-sb-q2c.
    // The words AFTER the label are the scheme's own full list: only the label goes. A label
    // with no colon is a builder's sentence ("Original historical 2016 wording retained.").
    shape: 'Complete original / historical / published ... (label only)',
    action: 'relabel',
    find: /\b(?:Complete (?:original|historical|published|guidance|source)|Original historical \d{4})/,
    edits: [
      [/\b(?:Complete (?:original|historical|published|guidance|source)|Original historical \d{4})(?:[^:.]|\.(?=\S)|\d:\d)*?:(?!\d)/g, 'The scheme\u2019s list:'],
      [/\b(?:Complete (?:original|historical|published|guidance|source)|Original historical \d{4})(?:[^.]|\.(?=\S))*?(?:\.(?=\s|$)|$)/g, ''],
      // The same label in a "Preserve" wording, before the scheme's list (he-2019-hl-sc-q1bii).
      [/\bPreserve each [\w/]+ relationship in the complete source pool:/g, 'The scheme\u2019s list:'],
    ],
  },
  {
    // 296 cards (296 strings, Irish), e.g. irish-2018-hl-p2-reading-b-q5. The builder's sentence goes.
    shape: 'Complete printed question. Score each published part ...',
    action: 'hide',
    find: /Complete printed question/,
    edits: [
      // Also its lower-case form after "Retained" (cards that carry the approved line, so not in the hit list).
      [/(?:Retained c|C)omplete printed question(?:: [^.]*)?\./g, ''],
      // The instruction after it stays, in plain words: on 176 cards it is the whole of the note the
      // Irish panel draws under "How to use this guide", which would otherwise be an empty box.
      [/Score each published (?:part|term) separately using these SEC allocations\./g, 'Score each part separately, using the marks the scheme gives it.'],
    ],
  },
  {
    // 251 cards (251 strings: Geography 212, Accounting 39), e.g. geography-2010-hl-p1-q4.
    shape: 'preserved at its published resolution / source page preserves',
    action: 'hide',
    find: /preserved at its published resolution|source page preserves/,
    edits: [
      [/The exact official examination photograph, preserved at its published resolution in a single-page reader document\./g, ''],
      [/The source page preserves the printed partial-credit allocations\./g, ''],
    ],
  },
  {
    // 60 cards (75 strings), e.g. ru-2021-hl-c1-1-i. NARROWED: a sentence that tells the student
    // what their own answer must keep is left alone (Construction Studies' "Preserve the printed
    // 400x50 mm rafters ...", Maths "Keep both points in one response.", Home Economics "Keep every
    // detail about the SAME chosen disease."): it is advice, not a note on how the card was made.
    shape: 'Preserve / Keep both / Keep every',
    action: 'hide',
    find: /\b(?:Preserve (?:the|each|every|all|both|that)|Keep both|Keep every|Keep all)\b(?![^.;]*(?:\bSAME\b|\bmm\b|in one response|direction from|constraints and|heat sources|wall construction|data pairs|\bbrief\b))/,
    edits: [
      // The Irish line keeps its facts: the scheme's printed deductions (irish-2013-fl-w-4a).
      [/Preserve the printed\s*(\d+)-mark deductions for/g, 'The scheme prints $1-mark deductions for'],
      [/\b(?:Preserve (?:the|each|every|all|both|that)|Keep both|Keep every|Keep all)\b(?![^.;]*(?:\bSAME\b|\bmm\b|in one response|direction from|constraints and|heat sources|wall construction|data pairs|\bbrief\b))[^.;]*(?:; confidence review only pending authoritative clarification)?(?:[.;]|$)/g, ''],
    ],
  },
  {
    // 35 cards (36 strings: French 16, Russian 10, Japanese 10), e.g. fr-2017-ol-writing-b3b-route-123.
    // One plain line: the difference stays in the note's own words; the builder's label and the
    // sentences about what the card "retains" go.
    shape: 'Source discrepancy / wording differs',
    action: 'plain',
    find: /Source discrepancy|Source wording differs|descriptor conflict/,
    edits: [
      // The sentences about what the card "retains", only in a note that carries the label.
      [/^[\s\S]*(?:Source discrepancy|Source wording differs|descriptor conflict)[\s\S]*$/g, (note: string) => note
        .replace(/(?:This|The) (?:published typo|third-row answers?|original paper label|address|printed question)[^.]*\b(?:retained|retains|preserved in place)[^.]*\./g, '\uE000')
        .replace(/This (?:task|card) retains [^.]*\./g, '\uE000')
        .replace(/(?:Both|All) (?:literals|exact versions|original (?:spellings|options|versions|statements)|four original options)[^.]*\b(?:retained|remain(?:s)? (?:above|visible))[^.]*\./g, '\uE000')
        .replace(/This explicitly source-bound reading correction[^.]*\./g, '\uE000')
        .replace(/\s*it has not been silently replaced with [^.]*/g, '\uE000')],
      [/Source discrepancy in item\(([^)]+)\):/g, 'In item ($1) the paper and the scheme differ:'],
      [/(?:Source discrepancy|Source wording differs|Source descriptor conflict):/g, 'The printed papers differ here:'],
      [/Source discrepancy\./g, ''],
      [/\bhas a descriptor conflict:/g, 'differs within the scheme:'],
    ],
  },
  {
    // 124 cards (197 strings), e.g. he-2017-hl-sa-q6. NARROWED: exam words are not builder notes:
    // "The induction coil was invented by Dr Nicolas Callan" (Physics stems), "a telescope had been
    // invented in Flanders" (History stems), "Falsehoods have been invented/" (History scheme row).
    shape: 'invented / not invented',
    action: 'hide',
    find: /(?:\b(?:is|are|been|was|were|nothing|no \w+(?: \w+)? (?:is|are)) (?:not )?invented\b|\binvented\.)(?! by\b| in [A-Z]|\/)/,
    edits: [
      [/These cards retain the individual printed task tariffs; no missing mark is invented\./g, ''],
      [/,? (?:with|and|but) no [^.;]*?\binvented\b[^.;,]*/g, ''],
      [/,? and none (?:is|are|has been|have been) invented/g, ''],
      [/;\s*(?:it supplies )?(?:no|none|nothing)\b[^.;]*?\binvented\b[^.;]*/g, ''],
      [/(?<=^|[.!?;:]\s+|\uE000\s*)(?:[Nn]o|[Nn]one|[Nn]othing)\b[^.;]*?\binvented\b[^.;]*(?:[.;]|$)/g, ''],
    ],
  },
  {
    // 192 cards (192 strings, Home Economics), e.g. he-2010-hl-sa-q1. The detector counts 0 because
    // its "inferred" shape matches these strings first; this rule runs before that one so the one
    // distinct sentence pair becomes one plain line.
    shape: 'The scheme prints N marks for the complete question ...',
    action: 'plain',
    find: /The scheme prints \d+ marks? for the (?:complete|whole)/,
    edits: [
      [/The scheme prints (\d+) marks? for the complete question, with no per-answer allocation or partial-credit ladder\.(\s+)Check the complete response; no separate answer marks have been inferred\./g,
        'The scheme gives $1 marks for the whole question and does not split them between answers.$2Check your complete response.'],
      [/The scheme prints (\d+) (marks?) for the (?:complete|whole)/g, 'The scheme gives $1 $2 for the whole'],
    ],
  },
  {
    // 382 cards (382 strings: Home Economics 182, Russian 102, Link Modules 93), e.g. he-2016-hl-sa-q10.
    // NOT the schemes' own rules: "inferred but not stated" (Russian scheme, ru-2023-hl-c1-1-i),
    // "clearly inferred region" (Geography), "may be inferred" (Physics), and NARROWED for
    // Chemistry's printed "WOULD is inferred in correct EXPLAIN statement" (chem scheme bracket).
    // Russian "... inferred from the paper's section totals and approved on 18 November 2026": the
    // README decision is one plain line, "The scheme gives no marks for each detail; this card
    // counts 2 marks for each." (5 where the note says five).
    shape: 'inferred (builder forms only)',
    action: 'hide',
    find: /(?<!clearly )(?<!be )\binferred\b(?! but not stated)(?! region)(?! urban)(?! in correct)|silently repaired/,
    edits: [
      [/Two marks per complete requested detail are inferred from the paper\u2019s \d+-mark section totals and approved on \d+ \w+ \d{4}; two is not printed as a general per-detail award in this scheme\./g,
        'The scheme gives no marks for each detail; this card counts 2 marks for each.'],
      [/This card uses five marks per complete requested detail, inferred from the section totals and approved on \d+ \w+ \d{4}; five is not a printed per-detail award\./g,
        'The scheme gives no marks for each detail; this card counts 5 marks for each.'],
      [/;\s*[^.;]*\bsilently repaired\b[^.;]*/g, ''],
      [/,? so no [^.;]*?\binferred\b/g, ''],
      [/;\s*(?:no|none)\b[^.;]*?\binferred\b(?! but not stated)(?! in correct)[^.;]*/g, ''],
      [/(?<=^|[.!?;:]\s+|\uE000\s*)[Nn]o\b[^.;]*?\binferred\b(?! but not stated)(?! in correct)[^.;]*(?:[.;]|$)/g, ''],
    ],
  },
  {
    // 0 cards on this export (the "inferred" shape catches them first), kept so it stays at 0.
    shape: 'approved on <date>',
    action: 'hide',
    find: /approved on \d/,
    edits: [],
  },
  {
    // 453 cards (453 strings: Technology 209, Chemistry 184, Engineering 60), e.g. chem-2020-ol-q6-d-i.
    // S12 moves the drawing. The scheme's own words before the line ("(Very good sketch - 8 marks
    // Fair sketch - 4 marks)") stay.
    shape: 'text cannot carry',
    action: 'plain',
    find: /text cannot carry/,
    edits: [
      [/The scheme answers (?:this part )?with a drawing(?: or notation)? its text cannot carry; its own print is shown with the answer\./g,
        'The scheme\u2019s answer is the drawing shown with it.'],
      [/The scheme prices the answer for the whole (?:part|calculation)(?: \(\d+\))? and sets out (?:the|its) working(?: that earns it)?, with the marks for each step, in a form its text cannot carry; its own print is shown with the answer\./g,
        'The scheme\u2019s answer and working, with the marks for each step, are shown as printed.'],
      [/The scheme['\u2019]s answer and working are set in an equation font its text cannot carry; its own print is shown with the answer\./g,
        'The scheme\u2019s answer and working are shown as printed.'],
      [/The scheme answers (?:this )?with (?:the expression set as a fraction|the completed nuclear equation),? (?:which |printed in a (?:font|form) )?its text cannot carry; its own print is shown with the answer\./g,
        'The scheme\u2019s answer is shown as printed.'],
      [/,? (?:in|as) [^;.]*?its text cannot carry; its own print is shown with the answer/g, ', shown as printed'],
    ],
  },
  {
    // 393 cards (556 strings: German 298, Romanian 65, Croatian 21), e.g. nld-2010-hl-ii-1.
    // The quoted heading stays word for word; "The scheme heads" becomes plain words.
    shape: 'The scheme heads ...',
    action: 'plain',
    find: /The scheme heads\b|Under the scheme.s heading/,
    edits: [
      [/The scheme heads (?:(?:this|its|it|them|the|these)(?: (?:answers?|list|points?|task|part|grid|response|line|question))?|(\([A-Za-z]+\)|Q\.?\s?\d+|Part [IVX]+))\s*:?\s*(“[^”]*”|"[^"]*"|'[^']*')\s+(?:and|but) (\w+s)\b/g,
        (_m, part: string | undefined, quote: string, verb: string) => `Under ${part ? `${part} ` : ''}${quote}, the scheme ${verb}`],
      [/The scheme heads part of the pool\b/g, 'The scheme’s heading for part of the pool is'],
      [/The scheme heads its answer with\b/g, 'The scheme’s answer opens with'],
      [/The scheme heads (?:(?:this|its|it|them|the|these)(?: (?:answers?|list|points?|task|part|grid|response|line|question))?|(\([A-Za-z]+\)|Q\.?\s?\d+|Part [IVX]+))\s*:?\s*(?=[“"'])/g,
        (_m, part: string | undefined) => `The scheme’s heading${part ? ` for ${part}` : ''} is `],
      [/Under the scheme.s heading\b/g, 'Under the heading'],
    ],
  },
  {
    // 162 cards (303 strings, Physics), e.g. phys-2018-hl-q9-ii.
    shape: 'The scheme prints this (marking) criterion rather than ...',
    action: 'plain',
    find: /The scheme prints (?:this|the) (?:marking )?criterion rather than/,
    edits: [
      [/The scheme prints (?:this|the) (?:marking )?criterion rather than a (?:worked answer|worked example|model answer)\./g,
        'The scheme gives what earns the marks, not a worked answer.'],
    ],
  },
  {
    // 40 cards (40 strings: Irish 39, Physical Education 1), e.g. irish-2012-ol-p2-prose-2b-a.
    // Plain words: "the scheme gives", "marked as a whole"; never "price".
    shape: 'The scheme prints each price whole / no notes / no sample ...',
    action: 'plain',
    find: /The scheme prints (?:each price|no notes|no sample|no band)/,
    edits: [
      [/The scheme prints each price whole\b/g, 'The scheme gives each mark as one total'],
      // On cards that also carry the approved "no answer" line (the detector lists those under keep).
      [/The scheme prints each price, and some splits,/g, 'The scheme gives the marks for each part, and some splits,'],
      [/claimed at its printed price\b/g, 'marked at the marks printed for it'],
      [/The scheme prints no notes, band table or grade table for\b/g, 'The scheme gives no notes or grade bands for'],
      [/The scheme prints no band for this part, only an example, /g, 'The scheme gives no bands for this part, only an example: '],
      [/The scheme prints no (sample|band)\b/g, 'The scheme gives no $1'],
      [/so each judged answer is claimed whole/g, 'so each answer is marked as a whole'],
      [/so (each|the answer) is claimed whole/g, 'so $1 is marked as a whole'],
    ],
  },
  {
    // Shown once: see studentRows. 5,281 cards (9,101 strings, 3,988 of them the source panel's note,
    // which is one per card and stays), e.g. mgr-2011-hl-1-1.
    shape: 'language rule repeated inside rows (show once under the scheme heading)',
    action: 'once',
    find: /The examination (?:requires every answer|prints this question) in|The paper prints the rule on page|marking scheme halves the marks for an answer given in the language/,
    edits: [],
  },
  {
    // Shown once: see studentRows. 2,958 cards (10,094 strings), e.g. maths-2017-hl-p1-q7-c. On main
    // these rows are not drawn at all (every such card has a mathematicsScale panel instead).
    shape: 'Maths app note repeated on every row',
    action: 'once',
    find: /Each point is labelled with the part of the printed scheme/,
    edits: [],
  },
  {
    // 23 cards (23 strings: Irish 10, Business 9, French 4), e.g. bus-2022-hl-deferred-s1-q7ii.
    // Only the builder's clause goes: "The scheme restates (ii) as “...”" (lifted words) stays.
    shape: '... is its own card / one route of this card / the card follows',
    action: 'hide',
    find: /is its own card|route of this card|the card follows|so each is claimed whole|claimed whole/,
    edits: [
      [/\s*\(the other printed question, [^)]*, is its own card\)/g, ''],
      [/;\s*each is its own card(?: at \d+)?/g, ''],
      [/ and is its own card/g, ''],
      [/(?:,? and|;) the card follows (?:the paper(?:\u2019s pairs)?|it)/g, ''],
      [/Each printed alternative(?: of \([a-z]\) and of \([a-z]\))? is one route of this card[^.]*\./g, ''],
      [/, claimed whole:/g, ', marked as a whole:'],
      // Irish listening and reading cards that also carry the approved "no answer" line.
      [/does not split the price between them, so the question is claimed whole/g, 'does not split the marks between them, so the question is marked as a whole'],
      [/is claimed whole at its own printed price/g, 'is marked as a whole, at the marks printed for it'],
      [/is claimed whole at its\b/g, 'is marked as a whole at its'],
    ],
  },
];

/** The language rule a card repeats inside its rows (shown on one row only). */
export const LANGUAGE_RULE_SPAN = /(?:This question is printed in [^;.]+ and must be answered in [^;.]+; the marking scheme halves the marks for an answer given in the language not specified\.|The examination prints this question in [^.]+? and it is answered in [^.]+?\.(?:\s+The scheme awards half marks for an answer given in the wrong language\.)?|The examination requires every answer in [^.]+?\.(?:\s+The paper prints the rule on page \d+: "[^"]*"\.?)?|The paper prints the rule on page \d+: "[^"]*"\.?)/g;

/** The Maths app note repeated on every row (shown on one row only). */
export const MATHS_LABEL_SPAN = /Each point is labelled with the part of the printed scheme it comes from\.(?:\s+The original scheme reader provides the full solution, including diagrams, tables and graphs\.)?/g;

const upperFirst = (s: string) => s.replace(/^\p{Ll}/u, c => c.toUpperCase());

/** Tidy only the seams left by removals: the words either side are never changed. */
function tidy(text: string): string {
  let s = text.replace(/[ \t]*(?:\uE000[ \t]*)+/g, CUT);
  s = s.replace(/([.!?][\u201d"\u2019])\uE000\./g, '$1');
  s = s.replace(/\uE000(?=[.,;:!?)\]])/g, '');
  // A removed sentence opened the note, or followed a full stop: the next clause opens a sentence.
  s = s.replace(/(^|[.!?]\s*)\uE000([^\uE000]*)/g, (_m, before: string, rest: string) => `${before}${before ? ' ' : ''}${upperFirst(rest)}`);
  s = s.replace(/\uE000/g, ' ');
  return s.replace(/^[\s;,]+|[\s;,]+$/g, '').replace(/^[—–-]\s+(?=\S)/, '');
}

/** The note as a student sees it: null when nothing of it is left to show. */
export function studentNote(text: string | null | undefined): string | null {
  if (!text) return null;
  let s = text;
  for (const shape of NOTE_SHAPES) {
    for (const [rx, to] of shape.edits) {
      s = typeof to === 'string'
        ? s.replace(rx, to === '' ? CUT : to)
        : s.replace(rx, (match: string, ...groups: string[]) => to(match, ...groups) || CUT);
    }
  }
  if (s === text) return text;
  const out = tidy(s);
  return /[\p{L}\p{N}]/u.test(out) ? out : null;
}

/** For text that is always shown (a stem): the student's text, never null. */
export const studentText = (text: string): string => studentNote(text) ?? '';

const rowCache = new WeakMap<readonly MarkRow[], readonly MarkRow[]>();
const oneRowCache = new WeakMap<MarkRow, MarkRow>();

function withNote(row: MarkRow, note: string | null): MarkRow {
  if ((note ?? undefined) === row.contextNote) return row;
  return { ...row, contextNote: note ?? undefined };
}

/** One row with its note as a student sees it (a question bonus). Same object when unchanged. */
export function studentRow(row: MarkRow): MarkRow {
  const cached = oneRowCache.get(row);
  if (cached) return cached;
  const out = withNote(row, studentNote(row.contextNote));
  oneRowCache.set(row, out);
  return out;
}

const removeSeen = (text: string, span: RegExp, seen: Set<string>) =>
  text.replace(span, match => {
    if (seen.has(match)) return CUT;
    seen.add(match);
    return match;
  });

/**
 * A card's rows with each note as a student sees it. The language rule and the Maths note that a
 * card repeats on every row are shown on the first row that has them and dropped from later rows
 * only where a later row repeats the same words exactly, so the only copy is never dropped. Where
 * the card draws its language rule once below the rows (`answerLanguageRule.sourceText`), the rows
 * do not repeat it at all. Rows keep their ids and order; an unchanged row is the same object.
 */
export function studentRows(card: { rows: readonly MarkRow[]; answerLanguageRule?: { sourceText?: string } }): readonly MarkRow[] {
  const cached = rowCache.get(card.rows);
  if (cached) return cached;
  const languageShownBelow = Boolean(card.answerLanguageRule?.sourceText?.trim());
  const seenLanguage = new Set<string>();
  const seenMaths = new Set<string>();
  const out = card.rows.map(row => {
    if (!row.contextNote) return row;
    let note = row.contextNote;
    note = languageShownBelow ? note.replace(LANGUAGE_RULE_SPAN, CUT) : removeSeen(note, LANGUAGE_RULE_SPAN, seenLanguage);
    note = removeSeen(note, MATHS_LABEL_SPAN, seenMaths);
    const once = note === row.contextNote ? note : tidy(note);
    const shown = /[\p{L}\p{N}]/u.test(once) ? studentNote(once) : null;
    return withNote(row, shown);
  });
  rowCache.set(card.rows, out);
  return out;
}

type Loose = Record<string, unknown>;
const cardCache = new WeakMap<object, object>();

/** A list of notes as a student sees them. A list item is never dropped (requirement checks are
 *  kept by index), so an item with nothing left to show keeps its own words. */
const noteList = (list: unknown, keepWhole?: (text: string) => boolean): unknown =>
  Array.isArray(list)
    ? list.map(text => (typeof text === 'string' && !keepWhole?.(text) ? studentNote(text) ?? text : text))
    : list;

/** A field a validator needs non-empty (Accounting's allocation note) keeps its words if all would go. */
const noteOrSelf = (text: unknown) => (typeof text === 'string' ? studentNote(text) ?? text : text);
const noteOrNone = (text: unknown) => (typeof text === 'string' ? studentNote(text) ?? undefined : text);

/**
 * The card as a student sees it: every note a student can read goes through `studentNote`, and the
 * rows through `studentRows` (the once rule). Ids, marks, rows, criteria and the order of every list
 * are unchanged; only note text changes. One object per card (memoised), so it can stand in for the
 * card on the session screen. Used where the screen takes its card (SessionScreen's
 * baseAssessmentCard), so every render site below it shows the student's text: the row notes in
 * MarkRowView and SchemeNotice, the no-scheme notice, the stem, every rubric panel's marking-guide
 * note, requirements, practice notes and guidance, Accounting's allocation note, the source readers'
 * presentation notes, and the Maths marking and worked-solution notes.
 */
export function studentCard<T extends object>(card: T): T {
  const cached = cardCache.get(card);
  if (cached) return cached as T;
  const c = card as unknown as Loose;
  const out: Loose = { ...c };
  if (Array.isArray(c.rows)) out.rows = studentRows({ rows: c.rows as MarkRow[], answerLanguageRule: c.answerLanguageRule as { sourceText?: string } | undefined });
  if (Array.isArray(c.answerVariants)) {
    out.answerVariants = (c.answerVariants as Loose[]).map(variant => (Array.isArray(variant.rows)
      ? { ...variant, rows: studentRows({ rows: variant.rows as MarkRow[], answerLanguageRule: c.answerLanguageRule as { sourceText?: string } | undefined }) }
      : variant));
  }
  if (c.questionBonus && typeof c.questionBonus === 'object') {
    const bonus = c.questionBonus as MarkRow;
    const shown = studentNote(bonus.contextNote);
    if (shown) out.questionBonus = withNote(bonus, shown);
  }
  if (typeof c.stem === 'string') out.stem = studentText(c.stem) || c.stem;
  if (c.rubric && typeof c.rubric === 'object') {
    const rubric = c.rubric as Loose;
    const r: Loose = { ...rubric };
    if ('markingGuideNote' in rubric) r.markingGuideNote = noteOrNone(rubric.markingGuideNote);
    if ('allocationNote' in rubric) r.allocationNote = noteOrSelf(rubric.allocationNote);
    for (const key of ['taskRequirements', 'practiceNotes', 'guidance']) if (key in rubric) r[key] = noteList(rubric[key]);
    if (Array.isArray(rubric.criteria)) {
      r.criteria = (rubric.criteria as Loose[]).map(criterion => {
        if (!criterion || typeof criterion !== 'object' || !Array.isArray(criterion.guidance)) return criterion;
        // The language panel hides the guidance line that repeats its automatic award, by equality.
        const award = (criterion.automaticAward as { sourceText?: string } | undefined)?.sourceText;
        return { ...criterion, guidance: noteList(criterion.guidance, text => text === award) };
      });
    }
    out.rubric = r;
  }
  const source = (material: unknown) => (material && typeof material === 'object' && 'presentationNote' in material
    ? { ...(material as Loose), presentationNote: noteOrNone((material as Loose).presentationNote) ?? '' } : material);
  if (c.sourceMaterial) out.sourceMaterial = source(c.sourceMaterial);
  if (Array.isArray(c.additionalSourceMaterials)) out.additionalSourceMaterials = c.additionalSourceMaterials.map(source);
  if (c.mathematicsScale && typeof c.mathematicsScale === 'object' && 'markingNote' in c.mathematicsScale) {
    out.mathematicsScale = { ...(c.mathematicsScale as Loose), markingNote: noteOrNone((c.mathematicsScale as Loose).markingNote) };
  }
  if (c.figure && typeof c.figure === 'object' && 'sourceNote' in c.figure) {
    out.figure = { ...(c.figure as Loose), sourceNote: noteOrNone((c.figure as Loose).sourceNote) };
  }
  cardCache.set(card, out);
  return out as T;
}
