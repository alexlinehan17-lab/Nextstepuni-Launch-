/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Which printed Topic Atlas question each Mark Bank card belongs to, for every subject: the address rules the
 * per-subject Atlas tests and committed join files already use, gathered in one place (ported from the 17 November
 * 2026 audit's 05_resolve.mjs). Build and check code only: the app reads the generated topic record
 * (components/PaperTrail/atlasModel.ts), never these join files, so none of this reaches a student's download.
 *
 * Rule classes: 'test' = copied from a committed test; 'join' = a committed join file; 'inferred' = the printed
 * question number in the card's reference (the audit's own inference, listed as such).
 */
import spanishAtlas from '../markbank/authoring/spanish-atlas.json';
import japaneseAtlas from '../markbank/authoring/japanese-atlas.json';
import italianAtlas from '../markbank/authoring/italian-atlas.json';
import irishSectionCredit from './irish-section-credit.json';
import russianAliases from './question-aliases/russian.json';
import mathsAliases from './question-aliases/maths.json';
import coveredParents from './question-aliases/covered-parents.json';
import physicalEducationTasks from '../../data/paperTrail/physicalEducationTasks.json';
import accountingAuthored from '../../components/MarkBank/cards/accounting/authored.json';
import agsciRuntime from '../../data/examTopics/agricultural-science-question-runtime.json';
import englishHigher from '../../components/MarkBank/cards/english/published-higher.json';
import englishOrdinary from '../../components/MarkBank/cards/english/published-ordinary.json';
import frenchTasks from '../../data/examTopics/french-reviewed-tasks.json';
import politicsTasks from '../../data/examTopics/politics-tasks.json';
import { historyAtlasQuestion } from '../../components/MarkBank/historyAtlas';
import type { SecCard } from '../../types/markBank';

export interface AtlasAddress {
  /** The Atlas subject the question is filed in (History's cards span two). */
  atlas?: string;
  fileid: string;
  /** Candidate printed numbers, first match wins; {ifHas, n} applies only when the paper lists ifHas. */
  cands: Array<string | { ifHas: string; n: string }>;
  cls: 'test' | 'join' | 'inferred';
  /** Parent rows a card also counts toward in the check alone: the app shows no card on them (Irish, Maths,
   *  Accounting, Agricultural Science, French; checks.ts reports them as `creditOnly`). `aliases` replaces it. */
  extraCredit?: string[];
  /** Question aliases: other rows of the card's own booklet that list its printed question, or a part of it, again
   *  (Russian's older whole-question rows above its part rows, Japanese part rows inside a whole-section card). The
   *  card keeps its one Atlas question (`cands`); the generated record lists it on each alias row too (askTopics.ts),
   *  so the Atlas shows the card there under the card's own headings, and the check counts the row only through
   *  that. */
  aliases?: string[];
  /** Further booklets the card's question is also printed in (English). */
  extraPlacements?: Array<{ fileid: string; n: string }>;
  /** Physical Education: the Atlas question IS the reviewed task row. */
  peTask?: boolean;
}
export type AddressResult = AtlasAddress | { fail: string; cls: string };

type Json = Record<string, unknown>;
const irishFiles = import.meta.glob('../../components/MarkBank/cards/irish/*authored.json', { eager: true, import: 'default' }) as Record<string, { cards?: Json[] }>;
const economicsReviews = import.meta.glob('../markbank/authoring/reviews/economics-*-ev.json', { eager: true, import: 'default' }) as Record<string, { fileid: string; questions: Array<{ n: string; tasks?: Array<{ cardId?: string }> }> }>;

const spanish = (spanishAtlas as { cards: Record<string, { fileid: string; n: string }> }).cards;
const japanese = (japaneseAtlas as { cards: Record<string, { fileid: string; n: string | null; also?: string[] }> }).cards;
const italian = (italianAtlas as { cards: Record<string, { fileid: string; n: string | null }> }).cards;
const peByCard = new Map((physicalEducationTasks as Array<{ cardId: string; fileid: string; n: string }>).map(t => [t.cardId, t]));
const accByCard = new Map(((accountingAuthored as { cards: Json[] }).cards).map(c => [String(c.id), c]));
const agsciByCard = new Map(((agsciRuntime as { markBankCards: Json[] }).markBankCards).map(r => [String(r.cardId), r]));
const englishByCard = new Map([...(englishHigher as { cards: Json[] }).cards, ...(englishOrdinary as { cards: Json[] }).cards].map(c => [String(c.id), c]));
const frenchByCard = new Map((frenchTasks as Json[]).map(t => [String(t.cardId), t]));
const irishByCard = new Map(Object.values(irishFiles).flatMap(f => f.cards ?? []).map(c => [String(c.id), c]));
// Irish rows a card's own row also stands for: whole sections and choices, older whole-question rows, the scheme's
// language-accuracy rows (scripts/atlas-model/build-irish-section-credit.mjs; coordinator, 21 Nov).
const irishCredit = (irishSectionCredit as { papers: Record<string, Record<string, string[]>> }).papers;
const econByCard = new Map<string, { n: string }>();
for (const review of Object.values(economicsReviews)) for (const q of review.questions) for (const t of q.tasks ?? []) if (t.cardId) econByCard.set(t.cardId, { n: q.n });
const politicsByCard = new Map((politicsTasks as Json[]).map(t => [String(t.id), t]));
// Russian: the older numbered rows that list a card's printed question again (question aliases), by card.
const russianAliasRows = new Map<string, Array<{ fileid: string; n: string }>>();
for (const row of (russianAliases as { rows: Array<{ fileid: string; n: string; cards: string[] }> }).rows) {
  for (const id of row.cards) russianAliasRows.set(id, [...(russianAliasRows.get(id) ?? []), { fileid: row.fileid, n: row.n }]);
}
// Maths: an older numbered row that lists a printed option question again under a number the paper does not print
// (2010 Higher Project Maths Paper 2 prints "Question 9B"; the Atlas also lists it as row 10), by card.
const mathsAliasRows = new Map<string, Array<{ fileid: string; n: string }>>();
for (const row of (mathsAliases as { rows: Array<{ fileid: string; n: string; cards: string[] }> }).rows) {
  for (const id of row.cards) mathsAliasRows.set(id, [...(mathsAliasRows.get(id) ?? []), { fileid: row.fileid, n: row.n }]);
}
/** Nine Russian card ids kept from before their question was split: the suffix names the whole question ("c2", "l1")
 *  but the card is now its first printed part, whose Atlas row is named here (Codex's reviewed source manifest,
 *  29 Nov 2026; the 2011 summary card covers Sections 1-4 until its approved split lands, then Section 1 alone). */
const RUSSIAN_RETAINED_ID_ROW: Record<string, string> = {
  'ru-2011-hl-c2': 'c2-1',
  'ru-2019-hl-l1': 'l1-1', 'ru-2019-hl-l2': 'l2-1-i', 'ru-2019-hl-l3': 'l3-1-i', 'ru-2019-hl-l4': 'l4-1-i',
  'ru-2020-hl-l1': 'l1-1', 'ru-2020-hl-l2': 'l2-1-i', 'ru-2020-hl-l3': 'l3-1', 'ru-2020-hl-l4': 'l4-1-i',
};

/** The small languages' older Atlas rows that hold a whole Part II or III, numbered on from Part I (each read on its
 *  paper's page and answer map: Danish 2018 rows 7 and 8 are "Opgave II" and "Opgave III"; Slovenian 2018, 2023 and
 *  2024 row 7 starts at "2. DEL"). */
const SMALL_LANGUAGE_WHOLE_PART: Record<string, string> = {
  'danish|2018|II': '7', 'danish|2018|III': '8',
  'slovenian|2018|II': '7', 'slovenian|2023|II': '7', 'slovenian|2024|II': '7',
};

const pdf = (f: unknown) => `${String(f).replace(/\.pdf$/i, '')}.pdf`;
const qnum = (ref: string) => (/\bQ\s*(\d+)/.exec(ref) ?? [])[1];

// Only reviewed existing rows become navigation aliases. In particular, the
// obsolete French page-counter rows are not printed parent questions.
const coveredParentRows = new Set(coveredParents.rows.map(row => row.join('|')));
function parentRows(card: SecCard, fileid: string, rows: string[]) {
  return {
    extraCredit: rows,
    aliases: rows.filter(n => coveredParentRows.has(
      [card.subjectId, card.year, card.level, pdf(fileid), n].join('|'),
    )),
  };
}

/** Per-subject context read off the subject's own cards (German's straight-through counts, RE's printed sections). */
export function addressContext(cards: SecCard[]) {
  const GERMAN_TEXT: Record<string, string> = { T1: 'I', T2: 'II', T3: 'III' };
  const germanPrinted = new Map<string, Record<string, number>>();
  const reSections = new Map<string, string[]>();
  for (const c of cards) {
    const k = `${c.year}|${c.level}|${c.paperFileid}`;
    if (c.subjectId === 'german') {
      const m = /^\d{4} (?:HL|OL) Section (\w+) Q(\d*)/.exec(c.questionRef);
      if (m && GERMAN_TEXT[m[1]] && m[2]) { const counts = germanPrinted.get(k) ?? {}; counts[m[1]] = Math.max(counts[m[1]] ?? 0, Number(m[2])); germanPrinted.set(k, counts); }
    }
    if (c.subjectId === 'religious-education') { const set = reSections.get(k) ?? []; if (!set.includes(c.section)) set.push(c.section); reSections.set(k, set); }
  }
  for (const [k, v] of reSections) reSections.set(k, v.sort());
  return { GERMAN_TEXT, germanPrinted, reSections };
}

export function atlasAddress(c: SecCard, atlas: string, ctx: ReturnType<typeof addressContext>): AddressResult {
  const fid = pdf(c.paperFileid);
  const ref = c.questionRef;
  switch (c.subjectId) {
    case 'lca-social-education': {
      // The original paper links reserve 1–10 for listening and 11–15
      // for the last five short questions. Long questions have five tasks.
      const m = /Section (B|C[1-4]) Q(\d+)/.exec(ref);
      if (!m) return { fail: 'unreadable-ref', cls: 'test' };
      const short = +m[2] <= 10 ? 'B.' + m[2] : m[2];
      return { fileid: fid, cands: [m[1] === 'B' ? short : 'C.' + m[1][1]], cls: 'test' };
    }
    case 'history': {
      const a = historyAtlasQuestion(c);
      return a ? { atlas: a.subjectId, fileid: a.fileid, cands: [a.n], cls: 'test' } : { fail: 'unreadable-ref', cls: 'test' };
    }
    case 'technology': {
      const m = /Section ([ABC]) Q(\d+)/.exec(ref); if (!m) return { fail: 'unreadable-ref', cls: 'test' };
      return { fileid: fid, cands: [m[1] === 'A' ? m[2] : `${m[1]}${m[2]}`], cls: 'test' };
    }
    case 'dcg': {
      const m = /Section ([ABC]) Q(\d)/.exec(ref); if (!m) return { fail: 'unreadable-ref', cls: 'test' };
      return { fileid: fid, cands: [m[1] === 'A' ? m[2] : String(m[1] === 'B' ? +m[2] : +m[2] + 3)], cls: 'test' };
    }
    case 'german': {
      const m = /^\d{4} (?:HL|OL) Section (\w+) Q(\d*)(?:\(([ab])\))?/.exec(ref); if (!m) return { fail: 'unreadable-ref', cls: 'test' };
      const [, section, q, letter] = m; let n: string | null = null;
      if (ctx.GERMAN_TEXT[section]) n = `${ctx.GERMAN_TEXT[section]}${q}`;
      else if (section === 'AG') n = 'G';
      else if ((section === 'AT' || section === 'SP') && letter) n = `${section === 'AT' ? 'T' : 'P'}-${letter.toUpperCase()}`;
      else if (/^L[1-4]$/.test(section)) n = section.slice(1);
      if (!n) return { fail: 'unreadable-ref', cls: 'test' };
      const cands: AtlasAddress['cands'] = [n];
      if (ctx.GERMAN_TEXT[section] && q) {
        const counts = ctx.germanPrinted.get(`${c.year}|${c.level}|${c.paperFileid}`) ?? {};
        const before = ['T1', 'T2', 'T3'].slice(0, ['T1', 'T2', 'T3'].indexOf(section));
        cands.push({ ifHas: '1', n: String(before.reduce((s, u) => s + (counts[u] ?? 0), 0) + Number(q)) });
        cands.push(ctx.GERMAN_TEXT[section]);
      }
      return { fileid: fid, cands, cls: 'test' };
    }
    case 'spanish': { const e = spanish[c.id]; return e ? { fileid: e.fileid, cands: [e.n], cls: 'join' } : { fail: 'no-join-entry', cls: 'join' }; }
    case 'physical-education': { const t = peByCard.get(c.id); return t ? { fileid: t.fileid, cands: [t.n], cls: 'join', peTask: true } : { fail: 'no-join-entry', cls: 'join' }; }
    case 'accounting': {
      const a = accByCard.get(c.id); if (!a) return { fail: 'no-join-entry', cls: 'join' };
      return { fileid: pdf(a.paperFileid), cands: [String(a.taskKey)], cls: 'join', ...parentRows(c, pdf(a.paperFileid), [String(a.questionNumber)]) };
    }
    case 'agricultural-science': {
      const a = agsciByCard.get(c.id); if (!a) return { fail: 'no-join-entry', cls: 'join' };
      return { fileid: pdf(a.fileid), cands: [String(a.n)], cls: 'join', ...parentRows(c, pdf(a.fileid), [qnum(ref) ?? '']) };
    }
    case 'english': {
      const r = englishByCard.get(c.id) as { atlas?: { fileid: string; n: string }; atlasPlacements?: Array<{ fileid: string; n: string }> } | undefined;
      if (!r?.atlas) return { fail: 'no-join-entry', cls: 'join' };
      return { fileid: pdf(r.atlas.fileid), cands: [r.atlas.n], cls: 'join', extraPlacements: r.atlasPlacements ?? [] };
    }
    case 'french': {
      const t = frenchByCard.get(c.id);
      if (!t) {
        // A whole-question card the reviewed-task join does not list (Ordinary Section B Q1(a), the letter gap-fill,
        // 2021 and 2023-2025): the Atlas lists the question itself as B1A, over its gap rows.
        const m = /\bSection ([AB]) Q(\d+)\(([a-z])\)$/.exec(ref);
        if (!m) return { fail: 'no-join-entry', cls: 'join' };
        return { fileid: fid, cands: [`${m[1]}${m[2]}${m[3].toUpperCase()}`], cls: 'inferred' };
      }
      return { fileid: pdf(t.fileid), cands: [String(t.n)], cls: 'join', ...parentRows(c, pdf(t.fileid), t.parent && t.parent !== t.n ? [String(t.parent)] : []) };
    }
    case 'irish': {
      const a = irishByCard.get(c.id) as { atlasQuestionId?: string } | undefined;
      if (!a?.atlasQuestionId) return { fail: 'no-join-entry', cls: 'join' };
      const parts = a.atlasQuestionId.split('-'); const chain: string[] = [];
      for (let i = parts.length - 1; i > 0; i--) chain.push(parts.slice(0, i).join('-'));
      const covering = irishCredit[`${c.year}|${fid}`]?.[a.atlasQuestionId] ?? [];
      return { fileid: fid, cands: [a.atlasQuestionId], cls: 'join', ...parentRows(c, fid, [...new Set([...chain, ...covering])]) };
    }
    case 'economics': {
      const e = econByCard.get(c.id); if (e) return { fileid: fid, cands: [e.n], cls: 'join' };
      const q = qnum(ref); if (!q) return { fail: 'unreadable-ref', cls: 'inferred' };
      return { fileid: fid, cands: c.section === 'B' ? [`B${q}`, q] : [q], cls: 'inferred' };
    }
    case 'business': {
      const q = qnum(ref);
      if (/\bABQ\b/.test(ref)) return { fileid: fid, cands: ['ABQ'], cls: 'test' };
      if (!q) return { fail: 'unreadable-ref', cls: 'test' };
      if (c.year < 2020 && c.section === '3') return { fileid: fid, cands: [`S3Q${q}`], cls: 'test' };
      if (c.year < 2020 && c.section === '2') return { fileid: fid, cands: [`S2Q${q}`], cls: 'test' };
      return { fileid: fid, cands: [q], cls: 'test' };
    }
    case 'geography': {
      const m = /Part ([12]) Q(\d+)/.exec(ref); if (!m) return { fail: 'unreadable-ref', cls: 'test' };
      return { fileid: fid, cands: [c.year < 2020 && m[1] === '1' ? String(1000 + Number(m[2])) : m[2]], cls: 'test' };
    }
    case 'politics-and-society': { const t = politicsByCard.get(c.id); return t ? { fileid: pdf(t.fileid), cands: [String(t.n)], cls: 'join' } : { fail: 'no-join-entry', cls: 'join' }; }
    case 'art': { const m = /\bQ(\d+)/.exec(ref.split(' · ')[0]); return m ? { fileid: fid, cands: [m[1]], cls: 'test' } : { fail: 'unreadable-ref', cls: 'test' }; }
    case 'biology': case 'physics': case 'applied-maths': case 'construction-studies': case 'engineering': {
      const q = qnum(ref); return q ? { fileid: fid, cands: [q], cls: 'test' } : { fail: 'unreadable-ref', cls: 'test' };
    }
    case 'lcvp': {
      const q = qnum(ref); const off = ({ A: 0, B: 8, C: 11 } as Record<string, number>)[c.section];
      return q && off !== undefined ? { fileid: fid, cands: [String(off + Number(q))], cls: 'inferred' } : { fail: 'unreadable-ref', cls: 'inferred' };
    }
    case 'home-economics': {
      // Sections B and C share one booklet and both restart at Q1; the Atlas lists n 1-5 once, so a Section C card
      // has no Atlas question of its own.
      // Since the 19 Nov release some papers list Section C after Section B's five questions (2024: C Q1 is n 6).
      // The 2010-2019 paper (one booklet, LC098[AG]LP000EV) is listed straight through: Section A 1-12, Section B
      // 13-17, Section C 18-20. Where the card's own booklet lists row 13, Section B Qk is 12+k and Section C Qk 17+k;
      // the 2020-2026 Section B and C booklet (…039…) lists no row 13 and keeps the rule above (coordinator, 21 Nov).
      const k = qnum(ref); if (!k) return { fail: 'unreadable-ref', cls: 'inferred' };
      const n = Number(k);
      if (c.section === 'B') return { fileid: fid, cands: [{ ifHas: '13', n: String(12 + n) }, k], cls: 'inferred' };
      if (c.section === 'C') {
        return { fileid: fid, cands: [{ ifHas: '13', n: String(17 + n) }, { ifHas: String(5 + n), n: String(5 + n) }], cls: 'inferred' };
      }
      return { fileid: fid, cands: [k], cls: 'inferred' };
    }
    case 'religious-education': {
      const printed = ctx.reSections.get(`${c.year}|${c.level}|${c.paperFileid}`);
      const k = printed ? printed.indexOf(c.section) : -1;
      return k >= 0 ? { fileid: fid, cands: [String(k + 1)], cls: 'inferred' } : { fail: 'unreadable-ref', cls: 'inferred' };
    }
    case 'classical-studies': {
      const t = /\bTopic (\d{1,2})\(/.exec(ref); if (t) return { fileid: fid, cands: [t[1]], cls: 'inferred' };
      const q = qnum(ref); return q ? { fileid: fid, cands: [q], cls: 'inferred' } : { fail: 'unreadable-ref', cls: 'inferred' };
    }
    case 'russian': {
      // The Atlas numbers Russian parts by the card id's own suffix (c1-1-i, la1-ii, sd); 2019-2020 aural lists 1-4.
      // A card is also listed on the older numbered rows that repeat its printed question (question aliases,
      // ./question-aliases/russian.json); each must be a row of the card's own booklet.
      const m = /^ru-\d{4}-(?:hl|ol)-(?:deferred-)?(.+)$/.exec(c.id);
      if (!m) return { fail: 'unreadable-ref', cls: 'inferred' };
      const rows = (russianAliasRows.get(c.id) ?? []).filter(row => row.fileid === fid).map(row => row.n);
      const aliases = rows.length ? { aliases: rows } : {};
      const retained = RUSSIAN_RETAINED_ID_ROW[c.id];
      if (retained) return { fileid: fid, cands: [retained], cls: 'join', ...aliases };
      const aural = /^l(\d)$/.exec(m[1]);
      return { fileid: fid, cands: aural ? [m[1], { ifHas: aural[1], n: aural[1] }] : [m[1]], cls: 'inferred', ...aliases };
    }
    case 'japanese': {
      // The Atlas numbers each Japanese paper straight through, with labels that change by year: a committed join.
      // A card on a whole section also stands for the rows the Atlas lists inside it ('also', coordinator 21 Nov):
      // question aliases, so the card shows on each of them too.
      const e = japanese[c.id];
      if (!e?.n) return { fail: e ? 'no-atlas-question' : 'no-join-entry', cls: 'join' };
      return { fileid: e.fileid, cands: [e.n], cls: 'join', ...(e.also?.length ? { aliases: e.also } : {}) };
    }
    case 'italian': {
      // The Atlas numbers each Italian paper straight through by section: a committed join, like Japanese.
      const e = italian[c.id];
      return e?.n ? { fileid: e.fileid, cands: [e.n], cls: 'join' } : { fail: e ? 'no-atlas-question' : 'no-join-entry', cls: 'join' };
    }
    case 'bulgarian': case 'croatian': case 'czech': case 'danish': case 'dutch': case 'estonian': case 'finnish':
    case 'hungarian': case 'latvian': case 'maltese': case 'modern-greek': case 'romanian': case 'slovakian':
    case 'slovenian': case 'swedish': case 'ukrainian': {
      // Part I is Atlas 1-6. Parts II and III restart at Q1, so the Atlas numbers their rows by the part: "II1",
      // "III2", and "II" for a part printed as one unnumbered question (Czech and Latvian Part II). Modern Greek
      // prints its parts as 1, 2, 3. Four older papers already list a whole part as one row numbered on from Part I;
      // its cards go there, as Portuguese's do, because renumbering an Atlas row would move saved questions and tags.
      const part = /\bSection (II|III|2|3)\b/.exec(ref);
      if (part) {
        const roman = ({ '2': 'II', '3': 'III' } as Record<string, string>)[part[1]] ?? part[1];
        const whole = SMALL_LANGUAGE_WHOLE_PART[`${c.subjectId}|${c.year}|${roman}`];
        return { fileid: fid, cands: [whole ?? `${roman}${qnum(ref) ?? ''}`], cls: 'inferred' };
      }
      // Maltese 2019 prints its second Part I question with no number (the census keys it Q1A). The Atlas follows
      // the scheme, which numbers Part I 1 to 6: Q1A is Atlas 2 and the paper's Q2-Q5 are Atlas 3-6.
      if (c.subjectId === 'maltese' && c.year === 2019) {
        if (/\bQ1A\b/.test(ref)) return { fileid: fid, cands: ['2'], cls: 'inferred' };
        const k = qnum(ref); if (k && +k >= 2) return { fileid: fid, cands: [String(+k + 1)], cls: 'inferred' };
      }
      const q = qnum(ref); return q ? { fileid: fid, cands: [q], cls: 'inferred' } : { fail: 'unreadable-ref', cls: 'inferred' };
    }
    case 'mandarin-chinese': {
      // Each Aural Paper has six printed sections. Question numbers restart
      // inside a section; the Atlas row identifies its whole section A–F.
      const part = /\bSection L([A-F])\b/.exec(ref);
      if (part) return { fileid: fid, cands: [String('ABCDEF'.indexOf(part[1]) + 1)], cls: 'inferred' };
      const q = qnum(ref); return q ? { fileid: fid, cands: [q], cls: 'inferred' } : { fail: 'unreadable-ref', cls: 'inferred' };
    }
    case 'polish': case 'portuguese': case 'lithuanian': {
      // A listening card cites "Section L<A-E> Q<n>" and carries the listening booklet's file id (…LPA00…, build-deck's
      // resolver, queue 3); the Atlas lists that booklet one row per part, A to E. The card's own Q<n> numbers the
      // question inside its part, so it never addresses the booklet's rows. Lithuanian takes only this rule; its
      // written papers fall through to the printed question number, as the default does.
      const l = /\bSection L([A-E])\b/.exec(ref);
      if (l) return { fileid: fid, cands: [String('ABCDE'.indexOf(l[1]) + 1)], cls: 'inferred' };
      // The old Portuguese paper (2010-2021): Section I's questions are Atlas 1-6, then Section II (the commentary) is
      // Atlas 7 and Section III (the discursive essay) Atlas 8; their own Q<n> restarts at 1 (coordinator, 20 Nov).
      // The old Lithuanian paper (2010-2021 Higher) is the same shape (I, II, III DALIS; 2021 I and II only).
      const later = (c.subjectId === 'portuguese' || c.subjectId === 'lithuanian') && c.year <= 2021
        ? /\bSection (II|III)\b/.exec(ref) : null;
      if (later) return { fileid: fid, cands: [later[1] === 'II' ? '7' : '8'], cls: 'inferred' };
      // The Polish paper to 2021: the Atlas lists it by part. 2010-2020: Część I, II, III (two Część III rows in some
      // years, one per essay title); 2021: Section I's six questions, then Część II as row 7. A card's own Q<n> restarts
      // in every section, so it addresses its part's row, never Section I's question or part of the same number.
      const part = c.subjectId === 'polish' && c.year <= 2021 ? /\bSection (I{1,3})\b/.exec(ref)?.[1] : undefined;
      if (part && c.year === 2021 && part !== 'I') return { fileid: fid, cands: ['7'], cls: 'inferred' };
      if (part && c.year <= 2020) {
        const cands = part === 'I' ? ['1'] : part === 'II' ? ['2'] : qnum(ref) === '2' ? ['4', '3'] : ['3'];
        return { fileid: fid, cands, cls: 'inferred' };
      }
      const q = qnum(ref); return q ? { fileid: fid, cands: [q], cls: 'inferred' } : { fail: 'unreadable-ref', cls: 'inferred' };
    }
    case 'arabic': {
      // The Topic Atlas numbers an Arabic paper's rows straight through, ONE ROW PER LITERATURE ALTERNATIVE, so from
      // 2021 a printed number is not its row (answer-map labels, public/paper-anchors/<year>/LC059*LP000EV.pdf.json):
      // rows 1-6 are Q1-Q6, rows 7-15 are Q7(أ)-(ج), Q8(أ)-(ج), Q9(أ)-(ج), rows 16-20 are the grammar Q10-Q14, and
      // row 21 is the composition Q15 (added with its cards, Arabic lane 29 Nov 2026). Reading the printed number
      // as the row filed every Q10-Q14 card on a literature row (210 live cards; coordinator ruling 29 Nov 2026).
      // Papers before 2021 number Part 2 another way (answer-map labels, the same files): 2012-2019 list Q7 and Q8 as
      // rows 7 and 8 and Q9(أ)-(د) as rows 9-12; 2020 Higher lists Q7, Q8 and Q9 two alternatives each, rows 7-12. In
      // both the grammar Q10-Q14 are rows 13-17, and the composition Q15 is row 18 (added with its cards, 8 Dec 2026).
      // 2010-2011 publish no answer map: they keep the printed number until a sitting there is carded.
      const m = /\bQ(\d+)(?:\(([a-e])\))?/.exec(ref); if (!m) return { fail: 'unreadable-ref', cls: 'inferred' };
      const q = Number(m[1]); const letter = m[2];
      if (c.year < 2012) return { fileid: fid, cands: [String(q)], cls: 'inferred' };
      if (c.year < 2021) {
        let row = q <= 6 ? q : q >= 10 && q <= 14 ? q + 3 : q === 15 ? 18 : 0;
        if (q >= 7 && q <= 9) {
          const k = letter ? (c.year === 2020 ? 'ab' : 'abcd').indexOf(letter) : -1;
          row = c.year === 2020 ? (k >= 0 ? 7 + 2 * (q - 7) + k : 0) : q === 9 ? (k >= 0 ? 9 + k : 0) : (letter ? 0 : q);
        }
        return row ? { fileid: fid, cands: [String(row)], cls: 'inferred' } : { fail: 'unreadable-ref', cls: 'inferred' };
      }
      if (q >= 7 && q <= 9) {
        const k = letter ? 'abc'.indexOf(letter) : -1;
        return k >= 0 ? { fileid: fid, cands: [String(7 + 3 * (q - 7) + k)], cls: 'inferred' } : { fail: 'unreadable-ref', cls: 'inferred' };
      }
      return { fileid: fid, cands: [String(q >= 10 && q <= 14 ? q + 6 : q === 15 ? 21 : q)], cls: 'inferred' };
    }
    case 'hebrew-studies': {
      // Four sections, each restarting at Question 1: the Atlas lists a paper's eight passage questions as "A1" to
      // "D2", one row per printed question, and a card goes to its own question's row ("2019 HL Section A Q1(a)").
      const m = /\bSection ([A-D]) Q([12])\b/.exec(ref);
      return m ? { fileid: fid, cands: [`${m[1]}${m[2]}`], cls: 'inferred' } : { fail: 'unreadable-ref', cls: 'inferred' };
    }
    case 'maths': {
      // An option question prints its letter after the number ("Q9A(a)", "Q6B"); the Atlas lists the options as their
      // own rows (9A, 9B) beside the whole question's row (9), so the card opens its option and also counts toward the
      // whole question (coordinator, 21 Nov). Without a letter, the number alone.
      const q = qnum(ref); if (!q) return { fail: 'unreadable-ref', cls: 'inferred' };
      const option = /\bQ\s*(\d+)([AB])\b/.exec(ref);
      if (!option) return { fileid: fid, cands: [q], cls: 'inferred' };
      // The option's cards also show on an older row of their own booklet that lists the same printed option again
      // (./question-aliases/maths.json).
      const again = (mathsAliasRows.get(c.id) ?? []).filter(row => row.fileid === fid).map(row => row.n);
      const parent = parentRows(c, fid, [q]);
      return {
        fileid: fid, cands: [`${option[1]}${option[2]}`, q], cls: 'inferred',
        extraCredit: [...parent.extraCredit, ...again], aliases: [...parent.aliases, ...again],
      };
    }
    default: {
      void atlas;
      const q = qnum(ref); return q ? { fileid: fid, cands: [q], cls: 'inferred' } : { fail: 'unreadable-ref', cls: 'inferred' };
    }
  }
}
