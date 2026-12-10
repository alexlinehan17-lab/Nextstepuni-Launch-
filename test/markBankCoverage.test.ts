/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The paper-coverage ratchet's CI half.
 *
 * The full ledger (scripts/markbank/authoring/reconcile.py) reads the exam
 * PDFs, so it runs locally, not here. What CI can hold is the coupling: the
 * committed baseline (scripts/markbank/coverage-baseline.json) records each
 * deck's card count at the moment its coverage was last measured, and this
 * test pins the shipped decks to those counts — so ANY deck change fails here
 * until `reconcile.py --all --baseline write` is re-run, and that regeneration
 * runs the ledger, which is where a coverage drop becomes loud
 * (`--baseline check`). A deck can no longer drift away from its measurement.
 *
 * It also parses every shipped questionRef under the citation grammar. An
 * unparseable citation can never be reconciled against a paper, which is how
 * cards rot invisibly — the "orphan" class of bug that once mis-addressed 19
 * Business cards.
 */
import { describe, expect, it } from 'vitest';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';

import baseline from '../scripts/markbank/coverage-baseline.json';
import { CARDS as ENGLISH_HIGHER } from '../components/MarkBank/cards/english/higher';
import { CARDS as ENGLISH_ORDINARY } from '../components/MarkBank/cards/english/ordinary';
import { CARDS as IRISH_HIGHER } from '../components/MarkBank/cards/irish/higher';
import { CARDS as IRISH_ORDINARY } from '../components/MarkBank/cards/irish/ordinary';
import { CARDS as ART_HIGHER } from '../components/MarkBank/cards/art/higher';
import { CARDS as ART_ORDINARY } from '../components/MarkBank/cards/art/ordinary';
import { CARDS as GEOGRAPHY_HIGHER } from '../components/MarkBank/cards/geography/higher';
import { CARDS as GEOGRAPHY_ORDINARY } from '../components/MarkBank/cards/geography/ordinary';
import { CARDS as APPLIED_HIGHER } from '../components/MarkBank/cards/applied-maths/higher';
import { CARDS as APPLIED_ORDINARY } from '../components/MarkBank/cards/applied-maths/ordinary';

import { CARDS as POLITICS_HIGHER } from '../components/MarkBank/cards/politics-and-society/higher';
import { CARDS as POLITICS_ORDINARY } from '../components/MarkBank/cards/politics-and-society/ordinary';
import { CARDS as PE_HIGHER } from '../components/MarkBank/cards/physical-education/higher';
import { CARDS as PE_ORDINARY } from '../components/MarkBank/cards/physical-education/ordinary';

import { CARDS as ACCOUNTING_HIGHER } from '../components/MarkBank/cards/accounting/higher';
import { CARDS as ACCOUNTING_ORDINARY } from '../components/MarkBank/cards/accounting/ordinary';
import { CARDS as BUSINESS_HIGHER } from '../components/MarkBank/cards/business/higher';
import { CARDS as BUSINESS_ORDINARY } from '../components/MarkBank/cards/business/ordinary';
import { CARDS as JAPANESE_HIGHER } from '../components/MarkBank/cards/japanese/higher';
import { CARDS as JAPANESE_ORDINARY } from '../components/MarkBank/cards/japanese/ordinary';
import japanese2023OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2023-ol-census.json';
import japanese2023OrdinaryReview from '../scripts/markbank/authoring/reviews/japanese-2023-ol.json';
import japanese2023HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2023-hl-census.json';
import japanese2023HigherReview from '../scripts/markbank/authoring/reviews/japanese-2023-hl.json';
import japanese2019HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2019-hl-census.json';
import japanese2019HigherReview from '../scripts/markbank/authoring/reviews/japanese-2019-hl.json';
import { CARDS as FRENCH_HIGHER } from '../components/MarkBank/cards/french/higher';
import { CARDS as RE_HIGHER } from '../components/MarkBank/cards/religious-education/higher';
import { CARDS as RE_ORDINARY } from '../components/MarkBank/cards/religious-education/ordinary';
import { CARDS as FRENCH_ORDINARY } from '../components/MarkBank/cards/french/ordinary';
import { CARDS as RUSSIAN_HIGHER } from '../components/MarkBank/cards/russian/higher';
import { CARDS as RUSSIAN_ORDINARY } from '../components/MarkBank/cards/russian/ordinary';

const SUBJECTS = Object.keys(baseline) as (keyof typeof baseline)[];

// Irish ships authored.json plus one reviewed manifest per paper component;
// mirror reconcile.py by reading exactly the manifests factory.ts imports.
const irishManifests = (): string[] => [...readFileSync(resolve(
  __dirname, '..', 'components', 'MarkBank', 'cards', 'irish', 'factory.ts'), 'utf8')
  .matchAll(/^import \w+ from '\.\/([\w-]+\.json)';/gm)].map((m) => m[1]);
// These papers print roman tasks directly beneath Part D, without a Q number.
// Accept only the independent censuses' exact source-bound IDs and references.
// Other subjects and the generic citation grammar remain unchanged.
const japaneseUnnumberedRefs = new Map(([
  [japanese2023HigherCensus, japanese2023HigherReview],
  [japanese2023OrdinaryCensus, japanese2023OrdinaryReview],
  [japanese2019HigherCensus, japanese2019HigherReview],
] as const).flatMap(([census, review]) => census.tasks
  .filter(task => task.key[0] === 'LD' && task.key[1] === null
    && (census.year === 2023 || 'paperRef' in task))
  .map(task => {
    const [section, , letter, roman] = task.key;
    const id = `ja-${census.year}-${census.level}-${task.key.filter(part => part !== null).join('-').toLowerCase()}`;
    const ref = `${census.year} ${census.level.toUpperCase()} Section ${section}(${roman})${letter === null ? '' : `(${letter})`}`;
    const reviewed = review.cards.find(card => card.id === id);
    if (reviewed?.questionRef !== ref || JSON.stringify(reviewed.sourceEvidence.paperPages) !== JSON.stringify(task.paperPages)) {
      throw new Error(`Unbound Japanese unnumbered reference: ${id}`);
    }
    return [id, ref] as const;
  })));
const isJapaneseUnnumberedRef = (id: string, ref: string) => japaneseUnnumberedRefs.get(id) === ref;

const deckCards = (subject: string): { id: string; ref: string }[] => {
  if (subject === 'russian') return [...RUSSIAN_HIGHER, ...RUSSIAN_ORDINARY].map(({id, questionRef: ref}) => ({id, ref}));
  if (subject === 'accounting') return [...ACCOUNTING_HIGHER, ...ACCOUNTING_ORDINARY].map(({ id, questionRef: ref }) => ({ id, ref }));
  if (subject === 'japanese') return [...JAPANESE_HIGHER, ...JAPANESE_ORDINARY].map(({ id, questionRef: ref }) => ({ id, ref }));
  if (subject === 'french') {
    return [...FRENCH_HIGHER, ...FRENCH_ORDINARY]
      .map(({ id, questionRef: ref }) => ({ id, ref }));
  }
  if (subject === 'applied-maths') {
    return [...APPLIED_HIGHER, ...APPLIED_ORDINARY]
      .map(({ id, questionRef: ref }) => ({ id, ref }));
  }
  if (subject === 'english') {
    return [...ENGLISH_HIGHER, ...ENGLISH_ORDINARY]
      .map(({ id, questionRef: ref }) => ({ id, ref }));
  }
  if (subject === 'irish') {
    return [...IRISH_HIGHER, ...IRISH_ORDINARY]
      .map(({ id, questionRef: ref }) => ({ id, ref }));
  }
  if (subject === 'art') {
    return [...ART_HIGHER, ...ART_ORDINARY]
      .map(({ id, questionRef: ref }) => ({ id, ref }));
  }
  if (subject === 'politics-and-society') {
    return [...POLITICS_HIGHER, ...POLITICS_ORDINARY].map(({ id, questionRef: ref }) => ({ id, ref }));
  }
  if (subject === 'business') {
    // The runtime deck appends source-reviewed rubric cards and expanded
    // printed routes to the literal cards; reconcile.py counts the same set.
    return [...BUSINESS_HIGHER, ...BUSINESS_ORDINARY]
      .map(({ id, questionRef: ref }) => ({ id, ref }));
  }
  if (subject === 'religious-education') {
    // The literal point cards plus the band-grid cards rubric.ts folds in
    // (re_lane.py); reconcile.py counts the same set, sorted.
    return [...RE_HIGHER, ...RE_ORDINARY].map(({ id, questionRef: ref }) => ({ id, ref }));
  }
  if (subject === 'geography') {
    return [...GEOGRAPHY_HIGHER, ...GEOGRAPHY_ORDINARY]
      .map(({ id, questionRef: ref }) => ({ id, ref }));
  }
  if (subject === 'physical-education') {
    return [...PE_HIGHER, ...PE_ORDINARY]
      .map(({ id, questionRef: ref }) => ({ id, ref }));
  }
  const out: { id: string; ref: string }[] = [];
  // 'common' is the level a one-level subject ships under — LCVP's Link
  // Modules. Leaving it out of this walk reported the whole deck as missing.
  // Mathematics also ships Foundation, and reconcile.py counts it.
  for (const level of ['higher', 'ordinary', 'common', ...(subject === 'maths' ? ['foundation'] : [])]) {
    const path = resolve(
      __dirname, '..', 'components', 'MarkBank', 'cards', subject, `${level}.ts`);
    let text: string;
    try {
      text = readFileSync(path, 'utf8');
    } catch {
      continue;
    }
    for (const chunk of text.split(/^\s*\.\.\.base,/m).slice(1)) {
      const id = chunk.match(/\bid: "([^"]+)"/);
      const ref = chunk.match(/questionRef: "([^"]+)"/);
      if (id && ref) out.push({ id: id[1], ref: ref[1] });
    }
  }
  return out;
};

// The head of the citation grammar, mirrored from reconcile.py. After the
// head and its part tokens, anything whitespace- or digit-led is a per-ask
// disambiguating suffix ("Q13(a)(iii) Name", "Q12(b)(ii) 1–2") — reconcile
// parses the address and ignores the suffix, and this mirror does the same.
// What CANNOT pass is a ref with no parseable address at all.
// The question number is OPTIONAL: Religious Education's Sections B-J print
// none, so its citations read "2023 HL Section E Q(b)(ii)".
// CL is LCVP's common level, the third the SEC prints; FL is Mathematics'
// Foundation level.
// History adds two things. Its two FIELDS OF STUDY are separate papers a
// candidate chooses between, so the citation names one — "2021 HL Early
// Modern ...". And its Sections 2 and 3 restart their numbering inside every
// TOPIC, so the section token carries the topic and, at Ordinary, the A/B/C
// part: "Section 2 Topic 1 A Q1". A part priced whole with nothing numbered
// beneath it drops the Q entirely ("Section 2 Topic 1 B"), and the extra Part
// A of 2023-2025 Ordinary is cited "Section Extra A Q1".
// Classical Studies' syllabus to 2022 prints no sections and no question
// numbers: ten TOPICS, each setting questions "(i)" to "(iv)" with lettered
// parts under them, so the topic and the roman together are the address and
// the citation reads "2021 HL Topic 1(i) Q(a)". Its 2023 paper numbers
// Questions 1-16 straight through Sections A and B and cites "2024 HL Q3(b)".
const ADDRESS =
  '^(\\d{4}) (HL|OL|CL|FL)'
  + '(?: (?:Later|Early) Modern)?'
  + '(?: Paper (\\d))?'
  + '(?: Topic \\d{1,2}\\((?:i{1,3}|iv|v)\\))?'
  + '(?: Section ((?:Extra )?[A-Za-z0-9]+(?: Topic \\d{1,2})?(?: [A-C]\\b)?))?'
  + '(?: E(\\d))?';
const QTOKEN = '(?: (?:Q(\\d{1,2})?(-alt)?|ABQ))';
// Either the citation carries a question token, or it ENDS at its section —
// which only a unit the paper numbers nothing beneath may do. Anchoring the
// second form is what stops "2021 HL" alone from matching every citation and
// letting the whole address through as an ignorable suffix.
const HEAD = new RegExp(`${ADDRESS}${QTOKEN}|${ADDRESS}$`);
// The bare A/B between tokens is Chemistry's printed option question —
// "Q11(d)A(i)" answers option A of part (d).
// A sub-marker may be a DIGIT: the Baltic languages number the rows of a
// true/false table "1." to "5." where every science paper numbers them "(i)"
// to "(v)", and the citation names the address the candidate saw.
// A part marker may be CYRILLIC: the Bulgarian paper letters Question 1's five
// expressions "а) б) в) г) д)", which look like Latin letters and are not.
// Same class as reconcile.py's PART_TOKEN, which this mirrors.

// A part letter is not always a LATIN letter either: Maltese letters the five
// expressions of every Question 1 "a) b) ċ) d) e)", because ċ is the third
// letter of the Maltese alphabet, and the citation names the marker the
// candidate saw. The four accented letters that alphabet adds — ċ ġ ħ ż —
// join the class here and in reconcile.py's PART_TOKEN, which is its mirror.
const TAIL =
  /^(?:\s*(?:\(\s*(?:[A-Za-zċĊġĠħĦżŻ\u0430-\u044f\u0410-\u042f]{1,4}|\d{1,2})\s*\)|[AB]\b|[,–—-]|and\b))*(?:[\s\d].*)?$/;

describe('Mark Bank paper-coverage ratchet', () => {
  it.each(SUBJECTS)('%s deck matches its measured baseline', (subject) => {
    const cards = deckCards(subject);
    const remeasure =
      `Re-measure before shipping: python3 scripts/markbank/authoring/` +
      `reconcile.py --all --baseline write (and read what --baseline check ` +
      `says about the change).`;
    expect(
      cards.length,
      `${subject}: deck has ${cards.length} cards but the coverage baseline ` +
      `recorded ${baseline[subject].cards}. ${remeasure}`,
    ).toBe(baseline[subject].cards);
    // The count alone leaves a hole: a re-cited card changes coverage with
    // no size change. The hash moves when any citation does.
    const identities = cards.map(({ id, ref }) => `${id}\t${ref}`);
    // English overlays 19 hand-enriched cards onto a generated corpus, so its
    // display ordering is not the manifest ordering. Coverage pins identity,
    // not presentation order.
    if (subject === 'english' || subject === 'irish' || subject === 'art'
      || subject === 'geography' || subject === 'politics-and-society' || subject === 'physical-education' || subject === 'applied-maths' || subject === 'accounting' || subject === 'business' || subject === 'religious-education' || subject === 'russian' || subject === 'japanese') identities.sort();
    const digest = createHash('sha256')
      .update(identities.join('\n'))
      .digest('hex').slice(0, 16);
    expect(
      digest,
      `${subject}: a questionRef changed since coverage was measured. ${remeasure}`,
    ).toBe((baseline[subject] as { refsHash?: string }).refsHash);
  });

  it.each(SUBJECTS)('%s citations all parse under the grammar', (subject) => {
    const bad = deckCards(subject)
      .filter(({ id, ref }) => {
        if (subject === 'japanese' && isJapaneseUnnumberedRef(id, ref)) return false;
        // A deferred sitting's task (accounting/build.py) cites the same grammar and says so: "… — Deferred sitting".
        if (subject === 'accounting') return !/^\d{4} (?:HL|OL) Q[1-9][A-Z]?(?:\([a-z0-9]+\))*(?:-[a-z0-9()-]+)?(?: — Deferred sitting)?$/.test(ref);
        if (subject === 'english') {
          // Legacy 2021-2025 cards bundle linked parts; reviewed published
          // papers are atomic, so a part label may follow the question and a
          // finite route appends its label after " · ".
          return !/^\d{4} (?:HL|OL) Paper [12] (?:Text [1-3] Q(?:A|B)(?:\((?:i|ii|iii)\)(?:\((?:a|b)\))?)?|Composing [1-7]|Single Text [A-I](?:\((?:i|ii)\)| Q[1-4](?:\((?:a|b|c|i|ii|iii)\))?)|Comparative [A-C] Q[12](?:\((?:a|b)\)(?:\((?:i|ii)\))?)?|Unseen Poetry Q[1-3](?:\((?:a|b)\))?|Prescribed Poetry (?:Q?[1-5]|[A-F] Q[12](?:\((?:a|b|c|i|ii|iii)\))?))(?: · .+)?(?: — Deferred sitting)?$/.test(ref);
        }
        if (subject === 'irish') {
          // Generated 2021–2025 corpus plus the reviewed components: listening
          // segments and their printed questions (the 2026 papers drop the
          // "Cluastuiscint" prefix), reading parts down to an answer slot,
          // and Irish-headed literature routes named after their text. A slot is
          // named by the scheme's own unit (2023 HL A 6(b) prices "Tréith 1/2", 2020 HL A 6(b) "Aidhm 1/2", 2016 HL B 6(b) "Pointe eolais 1/2", 2014 HL B 6(b) "Ábhar imní 1/2", 2013 HL A 6(b) "Fáth 1/2"). The 2020
          // Higher paper prints one question for each of 2A, 2B, 3A and 3B, so those routes carry no option letter.
          // 2010-2011 print the listening as its own paper (Triail Chluastuisceana: "2011 OL Cluastuiscint Cuid A · Fógra a Trí")
          // and the literature as Prós/Filíocht Ainmnithe or Roghnach (a)/(b); Higher Paper 2 prints Ceist 1 Prós, Ceist 2 Próstéacs
          // Breise (A-D), Ceist 3 Filíocht (A-C) and Ceist 4 Stair na Gaeilge. A deferred sitting's card (irish_deferred.py) cites
          // the same grammar and says so: "… — Deferred sitting".
          return !/^\d{4} (?:HL|OL) (?:Paper [12] |(?=Cluastuiscint ))(?:(?:Cluastuiscint )?Cuid [ABC] · (?:Fógra|Comhrá|Píosa) a (?:hAon|Dó|Trí)(?: · An (?:Chéad Mhír|Dara Mír))?(?: · Ceist [1-9](?:\([a-e]\))?)?|Ceapadóireacht [A-D]\((?:[a-e]|i{1,3})\)|Léamhthuiscint [AB] · Ceist [1-6](?:\([ab]\)(?:\((?:i|ii)\))?)?(?: · (?:Pointe(?: eolais)?|Freagra|Léargas|Dúshlán|Sampla|Ceist|Cúis|Tréith|Aidhm|Ábhar imní|Fáth) [1-9])?|(?:Prose|Poetry) [23][AB]\([a-c]\)|Literature 4\([a-f]\)|(?:Prós [12]|Próstéacs 2|Filíocht 3)[A-D](?:\([a-c]\))? · .+|Stair na Gaeilge 4|Litríocht 4[A-F](?: ·|\.) .+|(?:Prós|Filíocht) (?:Ainmnithe|Roghnach) \([ab]\)(?:\((?:i|ii)\))? · .+)(?: — Deferred sitting)?$/.test(ref);
        }
        if (subject === 'music') {
          // Three booklets, each its own address: "Listening Q5 A(d)", "Listening Q5 B(i)", "Listening Q2(e)(ii)",
          // "Listening Q6(k)" (the 2022 deferred paper runs Q1 to (m)), 2017-2018's parts numbered afresh under each excerpt, "Listening Q1 Excerpt 2(i)",
          // 2011 HL Q6's restarting again under a printed bars heading, "Listening Q6 Excerpt 1 Bars 9–16(i)",
          // "Composing Section A Q1", Ordinary's "Composing Section A Q1(a)" and the one card
          // over parts the scheme marks together, "Composing Section A Q2(a)–(b)", and the elective's one card over
          // its five asks, "Elective Q1–Q4(b)" (2010 prints Q4(b)(i)-(ii): "Elective Q1–Q4(b)(ii)"). A deferred
          // sitting's card ends " — Deferred sitting".
          return !/^\d{4} (?:HL|OL) (?:Listening Q[1-7](?: [AB])?(?: Excerpt [1-9](?: Bars \d{1,2}–\d{1,2})?)?(?:\([a-m]\))?(?:\((?:i|ii|iii|iv|v|vi)\))?|Composing Section [AB] Q[1-6](?:\([ab]\)(?:–\([ab]\))?)?|Elective Q[1-4](?:\([ab]\))?(?:–Q[1-4](?:\([ab]\))?(?:\((?:i|ii)\))?)?)(?: — Deferred sitting)?$/.test(ref);
        }
        if (subject === 'geography') {
          // Reviewed sittings cite the printed part: "Q2(ii)(a)", "Q5A(iii)", "Q8A(vii)";
          // 2017 Ordinary prints four lettered statements under Q4(i), (a)-(d). A deferred sitting's card
          // (geography_review_<year>_hl_deferred.py) cites the same grammar and says so: "… — Deferred sitting".
          return !/^\d{4} (?:HL|OL) Part [12] Q(?:[1-9]|1\d|2[0-4])(?:[ABC])?(?:\((?:i|ii|iii|iv|v|vi|vii|viii)\))?(?:\([a-d]\))?(?: · .+)?(?: — Deferred sitting)?$/.test(ref);
        }
        // As reconcile.py reads a Mathematics citation: the booklet is pinned by
        // its review, so "(Project Maths)" before the address goes; a deferred
        // card ends " — Deferred sitting", read like every other subject's.
        // Foundation 2010 and 2012 Paper 1 Q7 end with an unlettered graph the
        // scheme marks on its own, cited "Q7(graph)"; reconcile.py reads Q7.
        const cited = subject === 'maths'
          ? ref.replace(' (Project Maths) Q', ' Q').replace(/\(graph\)$/, '') : ref;
        const core = cited.split(/\s+[—–-]\s+/)[0];
        const m = core.match(HEAD);
        return !m || !TAIL.test(core.slice(m[0].length));
      })
      .map(({ id, ref }) => `${id}: "${ref}"`);
    expect(bad, `${subject}: unparseable questionRef(s)`).toEqual([]);
  });

  it('japanese unnumbered references reject another year, sibling, order or suffix', () => {
    expect(japaneseUnnumberedRefs.size).toBe(22);
    for (const [id, ref] of japaneseUnnumberedRefs) {
      expect(isJapaneseUnnumberedRef(id, ref)).toBe(true);
      expect(isJapaneseUnnumberedRef(id, ref.replace(/^\d{4}/, year => String(Number(year) + 1)))).toBe(false);
      expect(isJapaneseUnnumberedRef(id, ref + ' — unrelated')).toBe(false);
    }
    expect(isJapaneseUnnumberedRef('ja-2023-hl-ld-a-iv', '2023 HL Section LD(iv)(b)')).toBe(false);
    expect(isJapaneseUnnumberedRef('ja-2023-hl-ld-a-iv', '2023 HL Section LD(a)(iv)')).toBe(false);
    expect(isJapaneseUnnumberedRef('unbound-id', '2023 HL Section LD(i)')).toBe(false);
    expect(isJapaneseUnnumberedRef('ja-2019-hl-ld-a-v', '2019 HL Section LD(v)(b)')).toBe(false);
    expect(isJapaneseUnnumberedRef('ja-2019-hl-ld-a-v', '2019 HL Section LD(a)(v)')).toBe(false);
  });

  it('every subject with a deck is measured', () => {
    // A tenth subject added without entering the ledger would ship unmeasured
    // — enumerate the actual deck directories, not the baseline's own keys.
    const dirs = readdirSync(resolve(__dirname, '..', 'components', 'MarkBank', 'cards'),
      { withFileTypes: true })
      .filter((d) => d.isDirectory())
      // cards/pictures/ holds the printed pictures drawn on cards, one file per subject: not a deck.
      .filter((d) => d.name !== 'pictures')
      .map((d) => d.name);
    const unmeasured = dirs.filter((d) => !(d in baseline));
    expect(unmeasured, 'deck directories with no coverage baseline entry').toEqual([]);
  });

  it.each(SUBJECTS)('%s deck content matches its measured baseline', (subject) => {
    // The refs hash pins addresses; this pins everything else — questionText,
    // rows, figure bindings. A card gutted in place trips here.
    const h = createHash('sha256');
    for (const level of ['higher', 'ordinary', 'common', ...(subject === 'maths' ? ['foundation'] : [])]) {
      const path = resolve(
        __dirname, '..', 'components', 'MarkBank', 'cards', subject, `${level}.ts`);
      try { h.update(readFileSync(path)); } catch { /* single-level deck */ }
    }
    if (subject === 'english' || subject === 'irish' || subject === 'art'
      || subject === 'geography' || subject === 'politics-and-society' || subject === 'accounting') {
      // Geography's claimable rows are cut from its lines at load (allocation.ts); Art's from its printed table (answers.ts).
      const names = subject === 'english'
        ? ['factory.ts', 'authored.json', 'published-higher.json', 'published-ordinary.json']
        : subject === 'geography' ? ['factory.ts', 'authored.json', 'allocation.ts']
          : subject === 'art' ? ['factory.ts', 'authored.json', 'answers.ts']
            : subject === 'politics-and-society' ? ['factory.ts', 'authored.json', 'answers.ts', 'corrections.ts', 'corrections.json', 'ownQuestions.ts', 'ownQuestions.json']
            : subject === 'irish' ? ['factory.ts', ...irishManifests(), 'answers.ts', 'tariffs.ts']
            : subject === 'accounting' ? ['factory.ts', 'authored.json', 'rows.json']
            : ['factory.ts', 'authored.json'];
      for (const name of names) {
        h.update(readFileSync(resolve(
          __dirname, '..', 'components', 'MarkBank', 'cards', subject, name)));
      }
    }
    if (subject === 'physical-education' || subject === 'applied-maths' || subject === 'russian' || subject === 'japanese') {
      // PE's bands and rows are cut from the reviewed guidance at load (answers.ts).
      for (const name of subject === 'physical-education' ? ['factory.ts', 'reviewed.json', 'answers.ts'] : ['reviewed.ts', 'reviewed.json']) {
        h.update(readFileSync(resolve(
          __dirname, '..', 'components', 'MarkBank', 'cards', subject, name)));
      }
    }
    if (subject === 'religious-education') {
      // Same files and order as reconcile.py's content hash.
      for (const name of ['rubric-authored.json', 'rubric.ts']) {
        h.update(readFileSync(resolve(
          __dirname, '..', 'components', 'MarkBank', 'cards', subject, name)));
      }
    }
    if (subject === 'japanese') {
      h.update(readFileSync(resolve(__dirname, '..', 'components', 'MarkBank', 'cards', subject, 'aliases.json')));
    }
    if (subject === 'business') {
      // Same files and order as reconcile.py's content hash.
      for (const name of ['rubric-authored.json', 'route-pools.json', 'routes.mjs', 'rubric.ts']) {
        h.update(readFileSync(resolve(
          __dirname, '..', 'components', 'MarkBank', 'cards', subject, name)));
      }
      // Deferred cards and source-image bindings follow the same order as reconcile.py.
      const deferred = resolve(__dirname, '..', 'components', 'MarkBank', 'cards', subject, 'deferred-authored.json');
      if (existsSync(deferred)) h.update(readFileSync(deferred));
      const imageAnswers = resolve(__dirname, '..', 'components', 'MarkBank', 'cards', subject, 'image-answers.json');
      if (existsSync(imageAnswers)) h.update(readFileSync(imageAnswers));
    }
    if (subject === 'french') {
      // Same files and order as reconcile.py's content hash, listening included.
      for (const name of ['writing.ts', 'writing.json', 'reading.ts', 'reading.json', 'cloze.ts', 'cloze.json', 'listening.ts', 'listening.json', 'answers.ts']) {
        h.update(readFileSync(resolve(
          __dirname, '..', 'components', 'MarkBank', 'cards', subject, name)));
      }
      // The deferred sittings' reviewed cards (reconcile.py's FRENCH_DEFERRED_FILES), where present.
      for (const name of ['deferred-writing.json', 'deferred-reading.json', 'deferred-cloze.json', 'deferred-listening.json']) {
        const file = resolve(__dirname, '..', 'components', 'MarkBank', 'cards', subject, name);
        if (existsSync(file)) h.update(readFileSync(file));
      }
    }
    expect(
      h.digest('hex').slice(0, 16),
      `${subject}: deck content changed since coverage was measured — ` +
      `python3 scripts/markbank/authoring/reconcile.py --all --baseline write`,
    ).toBe((baseline[subject] as { contentHash?: string }).contentHash);
  });
});
