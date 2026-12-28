/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank — how a marking point is compared against its marking scheme.
 *
 * The build drops any card whose rows it cannot find in the scheme, and a test
 * re-checks the shipped deck the same way. Those two had their own copies of
 * this logic and drifted: the build learned to ignore the extractor's ⟨marks⟩
 * cells and page markers, the test did not, and four correct Chemistry and
 * Physics cards were reported as untraceable by the very check that had just
 * accepted them. One implementation, imported by both — the same reason
 * paperIndex.mjs exists.
 */

import GLYPHS from './authoring/glyphmap.json' with { type: 'json' };
/** A line that is nothing but a mark. */
const MARKS_ONLY = /^\s*\d+\s*(\(\s*\d+\s*\))?\s*$/;

/**
 * A line that is nothing but a part label — "(iii)", "(B)", "(a)".
 *
 * These live in a narrow left-hand column of the scheme table and land on their
 * own row, which puts them INSIDE the marking point printed beside them:
 *
 *     Increased sales/reach a wider audience:      ⟨14m⟩
 *     (iii)
 *     When a business chooses to distribute their product via retailers, the
 *
 * A card quoting that point whole — heading and sentence, which is what the
 * (4+3) pays for — then fails provenance because of a label that is not part of
 * the answer at all. Same reasoning as MARKS_ONLY: it carries no marking content.
 */
const LABEL_ONLY = /^\s*\(?\s*([ivx]{1,4}|[a-z]|\d{1,2})\s*\)\s*$/i;

/**
 * The same left-hand label, but sharing a line with the answer beside it.
 *
 * LABEL_ONLY catches the label that lands on its own row. It does not catch the
 * one whose y-band happens to line up with a WRAPPED line of the answer, which
 * the converter then emits as a single line:
 *
 *     The gearing ratio improved from 0.6:1 in 2020
 *     (iii) to 0.25:1in 2021.
 *
 * In the printed scheme (Business 2022 HL p.52) that "(iii)" sits at x≈96 in the
 * narrow Question column while the answer text starts at x≈127 — it is not a
 * word of the SEC's answer. Left in, it splits the one sentence the examiner
 * underlined, the literal answer to "improved or disimproved?", so no card can
 * quote it. Physics 2025 HL loses C = q/V the same way: the fraction sets over
 * two lines and "(i)" lands between numerator and denominator.
 */
const LEADING_LABEL = /^\s*\(\s*(?:[ivx]{1,4}|[a-z]|\d{1,2})\s*\)\s+(?=\S)/i;

/**
 * A marks cell that extract-scheme.py lifted out of the prose, e.g. ⟨2@5m(3+2)⟩.
 * It has to come out before normalising, or its digits fuse onto the words either
 * side of it and the sentence stops matching — the corruption the bracketing was
 * added to undo.
 */
const MARKS_CELL = /⟨[^⟩]*⟩/g;

/**
 * The descending tariff spelled out in words -- "1st @ 8", "2nd x 6" -- which
 * the SEC prints beside the question rather than in the marks column, and which
 * lands in the MIDDLE of a marking point when the extractor flattens the page:
 * "if there is affordable housing available in an area, this may encourage
 * 2nd @ 4 people to move".
 *
 * Stripped as an ADDED scheme form rather than in normalise(), for the reason
 * every other fold here is: a fold applied to both sides is symmetric, and a
 * symmetric fold once cost a card that was genuinely in its scheme. An added
 * form can only ever let more through.
 */
const ORDINAL_TARIFF = /\b\d+\s*(?:st|nd|rd|th)\s*[@x]\s*\d+\b/gi;

/**
 * The scheme's own bracketed aside, and the tariff it prints inside an answer.
 *
 * A Spanish scheme prices every answer in line and clarifies inside the answer
 * itself. Its own explanatory page says so: "Square brackets [ ] show a
 * breakdown of marks within the question or give further clarifications for
 * marks to be awarded". Both land in the MIDDLE of a marking point:
 *
 *     We don't have enough courts (to satisfy the demand)/ there are only 50
 *     courts [2m]and we have 6000 players [1m] (3m)
 *     (There is no doubt that physical exercise) has lots of benefits for
 *     everybody (2m) and it is something we should start at a young age (2m)
 *
 * so a card quoting the SEC's own sentence cannot be found in the SEC's own
 * scheme. Stripped as an ADDED form, for the reason ORDINAL_TARIFF is: a fold
 * applied to both sides is symmetric and a symmetric fold has cost a card
 * before, while an added form can only ever let more of the SEC's own text
 * through. No claim contains a marks cell or a square bracket.
 */
const INLINE_ASIDE = /\[[^\]]*\]|\(\s*\d{1,2}(?:\s*\+\s*\d{1,2})*\s*(?:m|marks?)\s*\)/gi;

/**
 * A split printed inside an answer that wraps: older Italian schemes print the
 * ask's split at the end of the answer's first line, "They give up their free
 * time/ they volunteer (2m) to be tourist (2+2+1)" over "guides/ to do tours
 * (2m)" (2020 Higher Dialogue 3 Q1), so the lifted point "to be tourist
 * guides/ to do tours" is cut in two by digits normalise() keeps. Only a
 * bracket holding digits joined by plus signs and nothing else - never "(2m)",
 * never marks with words. Stripped as an ADDED form, for the reason
 * ORDINAL_TARIFF and INLINE_ASIDE are: it only removes printed characters, so
 * no wording the SEC did not print can pass (coordinator ruling, 19 Nov 2026).
 * (ADDED FORMS, below: 4.)
 */
const SPLIT_ONLY = /\(\s*\d+(?:\s*\+\s*\d+)+\s*\)/g;

/**
 * The extractor's own page markers.
 *
 * A marking point does not stop at a page break — the SEC prints "Less Risk /
 * Proven Business Model:" at the foot of one page and the sentence developing it
 * at the head of the next. Leave "## Page 14" in the comparison text and those
 * halves are no longer adjacent, so a card quoting the whole point is rejected
 * for quoting it whole. This is our annotation, not the SEC's words.
 */
const PAGE_MARKER = /^##\s*Page\s*\d+\s*$/gm;

/**
 * The SEC's own running footer, letter-spaced: "17 | P a g e".
 *
 * Same reasoning as PAGE_MARKER above, for the SEC's furniture rather than
 * ours: a marking point does not stop at a page break, and Economics wraps them
 * across one often enough that leaving the footer in splits a point down the
 * middle so no card can quote it whole. It is page furniture either way — the
 * one thing on the page that is certainly not a marking point.
 */
const PAGE_FOOTER = /\d+\s*\|\s*P\s*a\s*g\s*e/g;

/**
 * Junior Cycle English's older running footer, on two lines: "Junior Cycle 23" over "English – Ordinary level".
 *
 * The 2017-2019 schemes print it at the foot of every page, where 2022 on prints a bare page number (dropped as a
 * marks-only line). A marking point carried over a page (2019 OL Q15's "... can create interest and encourage" /
 * "readers to read further.") has the footer between its halves, so a card quoting the point whole could not be
 * traced. Same reasoning as PAGE_FOOTER; held to English's own wording, so no other subject's text changes.
 */
const JC_ENGLISH_FOOTER = /^Junior Cycle \d{1,2}[ \t]*\nEnglish[ \t]*[–-][ \t]*(?:Higher|Ordinary) level[ \t]*$/gm;

/**
 * Digits that are drawn differently but ARE digits.
 *
 * SEC PDFs extract formulae as plain ASCII — "H2SO4", not "H₂SO₄" — while an
 * author writing the answer out is liable to typeset it properly. And the SEC's
 * own equation editor sets answers in Mathematical Bold: "𝟎. 𝟓: 𝟏", every
 * character of which normalise() would otherwise strip as non-alphanumeric,
 * reducing a correct answer to the empty string. Folding maps a character to the
 * digit it already means; it does not loosen what counts as a match.
 */
/**
 * Ligature glyphs an SEC font encodes with no sensible Unicode mapping.
 *
 * The same map markbank_text.py folds on extraction, applied at comparison time
 * as well, because two scheme files converted before that fold existed still
 * carry the raw glyphs: Physics 2025 HL prints "paƩern" for "pattern" sixteen
 * times, and the card quoting "electric field pattern" could not be traced.
 * Folding here rather than rewriting the converted schemes keeps the extraction
 * output exactly as the extractor produced it, and a claim can never contain
 * one of these, so folding both sides changes nothing else.
 */
export const LIGATURES = { 'Ɵ': 'ti', 'Ŧ': 'ti', 'Ʃ': 'tt', 'ƫ': 'tti', 'Ō': 'ft', 'ϐ': 'f', 'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬃ': 'ffi', 'ﬄ': 'ffl', 'ﬅ': 'st', 'ﬆ': 'st' };

const SUP = { '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9' };
const collapseDoubledMathsLetters = (text) => {
  let out = text;
  for (let pass = 0; pass < 4; pass++) {
    const next = out.replace(/([\u{1D400}-\u{1D7CD}])\1/gu, '$1');
    if (next === out) break;
    out = next;
  }
  return out;
};

export const foldDigits = (t) => collapseDoubledMathsLetters(t)
  .replace(/[ƟŦƩƫŌϐﬀﬁﬂﬃﬄﬅﬆ]/g, (c) => LIGATURES[c] ?? c)
  .replace(/[₀-₉]/g, (c) => String(c.charCodeAt(0) - 0x2080))
  .replace(/[⁰¹²³⁴-⁹]/g, (c) => SUP[c] ?? c)
  // Mathematical Alphanumeric Symbols, the whole block. The SEC typesets
  // formulae in it -- "Kc = [𝐍𝐇𝟑]𝟐" is bold capital N, bold capital H, bold
  // three, bold two -- and the LETTERS were being stripped as punctuation while
  // the digits folded, so "[NH3]²" could never match "[𝐍𝐇𝟑]𝟐". NFKD maps each
  // back to the character it already is. Same principle as the digit folding
  // above, and it does not loosen what counts as a match: 𝐇 IS H.
  .replace(/[\u{1D400}-\u{1D7FF}]/gu, (c) => c.normalize('NFKD'));

/**
 * The digits of a stacked fraction, as the SEC's equation font encodes them.
 *
 * Its ToUnicode map sends the ten digits into the Oriya letter block, so
 * 22.50/187.5 extracts as "ଶଶ.ହ଴ / ଵ଼଻.ହ" — each digit is exactly U+0B34 plus
 * its value. Eleven Chemistry calculations whose working was correct were
 * dropped over it.
 *
 * NOT folded in foldDigits, which runs on both sides. Tried that first and it
 * COST a card: Chemistry 2022 HL Q7(b)(ii) matched precisely because normalise()
 * threw the Oriya characters away as punctuation, and turning them into digits
 * put digits back in the middle of the phrase it quotes. An added form cannot do
 * that. No claim contains an Oriya letter, so folding one side is enough.
 */
const ORIYA_DIGIT = /[\u0B34-\u0B3D]/g;
const foldOriya = (t) => t.replace(ORIYA_DIGIT, (c) => String(c.charCodeAt(0) - 0x0B34));

/**
 * The scheme with every broken subset glyph repaired.
 *
 * build-deck.mjs repairs a card's own text -- the mangling belongs to the PDF's
 * ToUnicode map, not to the examiner, and a card reading "h^(ᇱᇱ)(x)" where the
 * scheme prints "h''(x)" is the wrong card. Repairing one side alone would then
 * stop the repaired card matching the scheme it came from, which is how "theft"
 * stopped matching "theŌ".
 *
 * An ADDED form, for the reason foldOriya gives: some marking points match
 * precisely BECAUSE normalise() throws an unresolved glyph away as punctuation,
 * and putting a character back in the middle of a phrase would break them.
 * Searching both forms keeps those and admits the repaired ones.
 */

const BROKEN_GLYPH = /[\u0100-\u1FFF\uE000-\uF8FF\uFB00-\uFB4F]/;
export const repairGlyphs = (t) => (BROKEN_GLYPH.test(t)
  ? [...t].map((c) => GLYPHS[c] ?? c).join('') : t);

/**
 * The degree sign as SEC PDFs actually print it.
 *
 * "17 °C to 32 °C" comes out of the scheme as "17oC to 32oC" — the degree mark
 * is set as a superscript letter o, and the extractor faithfully reports a
 * letter. An author who types the temperature properly then cannot match the
 * scheme that priced it, which is what dropped the Biology 2022 OL alcohol
 * preparation and the 2021 HL enzyme denaturation.
 *
 * Folded into a third form of the scheme rather than into normalise(). Doing it
 * symmetrically would also eat a real leading "o" — "2 oxygen atoms" would
 * reduce to "2xygen", and a card quoting "oxygen atoms" would stop matching.
 * Adding a form can only add matches.
 */
const DEGREE_O = /(\d)oc/g;

/** Case, spacing and punctuation removed; every character of an answer must
 *  still appear, in order.
 *
 * CYRILLIC IS KEPT. The class was Latin letters and digits alone, which meant a
 * marking point written in Russian normalised to the EMPTY STRING and matched
 * every scheme ever printed: "стать" and "стоять" were the same claim, and so
 * was a word the SEC never wrote. Russian's language-awareness answers are
 * Russian words, so the gate that exists to stop a card quoting what the
 * examiner did not say was, for that whole deck, not checking anything.
 *
 * LATIN EXTENDED-A IS KEPT, for the same reason and at the same cost. ą ć ę ł
 * ń ó ś ź ż are letters of the POLISH alphabet, not accents on Latin ones:
 * they have no combining decomposition, so the class threw each of them away
 * whole. "łódź" reduced to "d" and "Księgarnia była mała" to "ksigarniabyamaa"
 * — a gate that cannot tell one Polish marking point from another is not
 * checking the thing it exists to check.
 *
 * Widening the class can only make matching STRICTER — a claim keeps more of
 * its own characters and so must find more of them in the scheme — and it is
 * identical on text that has no Cyrillic or Latin Extended-A in it, which is
 * every other subject in the bank. */
export const normalise = (t) =>
  foldDigits(t).toLowerCase().replace(/[‐-―]/g, '-')
    .replace(/[^a-z0-9\u0100-\u017f\u0400-\u04ff]+/g, '');

/**
 * A whole scheme file reduced to the text a marking point is searched in.
 *
 * Several forms of it, not one, joined by a character normalise() can never
 * produce so that nothing matches across the seam: the scheme as printed, the
 * scheme with inline part labels removed, the scheme with the degree sign read
 * as a degree sign, and the scheme with a stacked fraction's digits read as
 * digits.
 *
 * Deleting the inline labels outright would be simpler and wrong: some marking
 * points ARE printed behind one, and quote it — "(i) PAYE which Gemma has to
 * pay: 17,325" is the answer in Business 2025 HL, and sixteen other shipped rows
 * read the same way. Searching every form keeps all of those matching while
 * letting a point quoted across an intruding label match too. Nothing is added
 * to any form, so no wording the SEC did not print can pass — the guard only
 * stops rejecting the SEC's own.
 */
/**
 * The double t an SEC font prints once.
 *
 * The 2024 Ordinary Chemistry scheme embeds a font whose "tt" ligature maps to a
 * single t, so it reads "pipete", "atraction", "leters", "writen". Unlike the
 * ligature glyphs above there is nothing in the text to say which t should be
 * two, so it cannot be repaired — only compared around, by collapsing tt on BOTH
 * sides. Restricted to tt because tt is what the evidence shows; collapsing every
 * doubled letter would loosen matching far past the defect.
 */
const collapseTT = (t) => t.replace(/tt/g, 't');

/**
 * The MARKS COLUMN, where the converter rejoined it into the middle of a
 * marking point.
 *
 * An SEC scheme laid out as a table prints the marks in their own narrow
 * right-hand column, and extract-scheme.py puts each cell back on the printed
 * row it shared — which is right, and which lands the number in the middle of
 * a wrapped answer:
 *
 *     (c) Any valid point: goddess of the hearth, goddess of the eternal flame of 3
 *     Rome. 3 marks.
 *     (b) 1 mark each: Athena, Poseidon, Zeus, Hephaestus, Erechtheus, Cecrops, Boutes, 3
 *     Pandrosus
 *
 * A card quoting the SEC's own answer — "…the eternal flame of Rome",
 * "…Boutes, Pandrosus" — then cannot be found in the SEC's own scheme, because
 * a tariff is sitting inside the sentence. Twenty-two correct Classical Studies
 * cards were dropped over it.
 *
 * Only the column cell is stripped — a bare integer at the END of a line. An
 * ADDED form, for the reason foldOriya and ORDINAL_TARIFF give: an added form
 * can only ever let more of the SEC's own text through, while folding both
 * sides has cost a card before, and a marking point that genuinely ends in a
 * number still matches on the printed form. An inline "3 marks." is NOT
 * stripped here: a card must not quote across one, it must stop at it.
 */
const MARKS_COLUMN = /(?<=\S)[ \t]+\d{1,3}[ \t]*$/gm;

/** The last form comparableScheme() emits: the whole scheme with tt collapsed. */
const collapsedCache = new Map();

/**
 * Does this marking point appear in this scheme?
 *
 * Imported by the build and by test/markBankDeck.test.ts so the shipped deck is
 * re-checked by the rule that admitted it.
 */
export const claimMatches = (scheme, claim) => {
  // An empty crop/selector is not source evidence. Check the original text:
  // punctuation-only answers must retain the existing comparison behaviour.
  if (!claim.trim()) return false;
  const c = normalise(claim);
  if (scheme.includes(c)) return true;
  let collapsed = collapsedCache.get(scheme);
  if (collapsed === undefined) {
    collapsed = collapseTT(scheme);
    collapsedCache.set(scheme, collapsed);
  }
  return collapsed.includes(collapseTT(c));
};

/**
 * The build's whole provenance rule for one claim, as build-deck.mjs applies
 * it: the claim appears in the scheme, or -- for a MENU option only -- it
 * pairs a label with its value ("thoracic — 12", "Negative — Will increase
 * inflation: …") and each half appears. Such an option was read from a
 * scheme TABLE, names in one row and values in the next (2017 HL Biology
 * Q15(b)(i)), so the two halves are never adjacent in the text layer.
 *
 * provcheck.mjs, the authoring pre-check, uses this; build-deck.mjs keeps its
 * inline copy of the same lines (see its provenance loop). The pre-check
 * lacked the halves rule and reported 24 such Economics 2019 Ordinary options
 * as untraceable that the build accepted and shipped.
 */
export const claimTraces = (scheme, claim, { menuOption = false } = {}) => {
  if (claimMatches(scheme, claim)) return true;
  if (!menuOption) return false;
  const halves = String(claim).split(/\s—\s/);
  return halves.length === 2 && halves.every(half => half.trim() && claimMatches(scheme, half));
};

/**
 * The tariff cell an SEC scheme prints IN THE MIDDLE of what it is pricing, in
 * a language whose word for a mark is not "mark".
 *
 * The nine non-curricular EU languages carded in September 2026 set the
 * reprinted question, then the price on a line of its own, then the answer:
 *
 *     2. Hány hajó közlekedik esténként a Duna belvárosi szakaszán átlagosan?
 *     (5 pont)
 *     Válasz a 4. bekezdésben: A Duna belvárosi szakaszán esténként átlagosan
 *
 * so a card quoting the answer alone cannot be found in the scheme it was
 * lifted from — the price sits between the halves once the lines are joined.
 * Bulgarian prints the same cell without a bracket ("5 точки") and Finnish
 * abbreviates it ("5p."), and both land in the same place.
 *
 * Stripped as an ADDED form, for the reason ORDINAL_TARIFF and INLINE_ASIDE
 * are: a fold applied to both sides is symmetric and a symmetric fold has cost
 * a card before, while an added form can only ever let more of the SEC's own
 * text through. No claim ever contains a tariff cell — the authoring scripts
 * take the price off before the row is written.
 */
/** A Latvian scheme's paragraph-reference cell (ADDED FORMS, below: 5). */
const REFERENCE_CELL = /\(\s*\d{1,2}\s*\.\s*(?:fragments|rindkop[aā]|rind[aā])\s*\)/gi;

const LANGUAGE_TARIFF = new RegExp(
  String.raw`\(?\s*\d{1,3}\s*(?:[x×*]\s*\d{1,2}\s*)?`
  + `(?:pontot|pont|точки|точка|bodova|bodov|bodu|body|bod|po[äa]ng|punkti|`
  + `punkt|pistett[äa]|point|to[čc]ke|to[čc]ka|to[čc]k|puncte|punct|punten|`
  + `punt|pontos|ponto|marks?|p)\\.?\\s*\\)?`, 'gi');

/**
 * ADDED FORMS. Five readings admit scheme text that comparableScheme's own
 * filters hide. Each is built from the same raw text through the same pipeline
 * (page markers, footers and cells handled alike) and only ADDS a reading:
 * nothing the plain form offers is removed or rewritten, so a claim that traced
 * before still traces, and every authored deck rebuilt byte-identical at each
 * form's own commit.
 *
 * 1. CELLS -- comparableSchemeWithCells (ca408de7e).
 *    Admits: the words inside the marks cells, unbracketed where they were
 *    printed ("⟨10 - 13⟩" reads " 10 - 13 ").
 *    Read by: the marking-grid gate alone (build-deck.mjs spanishGridFault),
 *    beside the plain form.
 *    Forced by: the Portuguese 2023 Higher scheme p10, whose grid prints each
 *    band's range, each Content rung's price ("... on all topics. ⟨4 marks⟩")
 *    and the penalty "Did not follow the requested structure/format. ⟨-1⟩
 *    ⟨mark⟩" only in cells, which the plain form strips.
 *    Only more: the plain form drops each cell; this one keeps the cell's own
 *    printed words in place, and changes nothing else.
 *
 * 2. YEAR LINE -- YEAR_LINE, inside comparableScheme (fd2fb1dec).
 *    Admits: a scheme line that is exactly a four-digit year, 19xx or 20xx,
 *    once its marks cell and the page furniture are gone, as a form of its own.
 *    Read by: every provenance path, since comparableScheme carries it (the
 *    cells and band-range forms too).
 *    Forced by: the Portuguese 2023 Ordinary scheme p6, which answers
 *    "Quando as trotinetas chegaram a Lisboa? (parágrafo 1)" with the line
 *    "2018 ⟨1 mark⟩".
 *    Only more: MARKS_ONLY still drops every single numeric line from the
 *    prose; the year is appended as an alternative of its own, and no line of
 *    one to three or five or more digits, nor any other century, qualifies.
 *
 * 3. BAND RANGES LIFTED OUT -- comparableSchemeWithoutRangeLines
 *    (d9cc8de6a; extended to (b) by its own later commit).
 *    Admits: the prose a grid's printed band ranges split, read as one with
 *    the ranges lifted out, in two cases only:
 *    (a) a line that is exactly a band's range with its marks ("10 - 13
 *        marks"), lifted whole;
 *    (b) a line whose END is exactly two range pairs after prose -- a band's
 *        Full Scale and Lower Scale columns ("... (etc.) 11 – 15 8 – 10"):
 *        the prose kept, the two pairs dropped, so the bullet joins the line
 *        that continues it. A single trailing pair is never stripped.
 *    Read by: the marking-grid gate alone, beside the plain and cells forms.
 *    Forced by: (a) the Portuguese 2022 Higher scheme p11 (2022-hl.md lines
 *    252-254; the 2022 Ordinary scheme likewise), which centres each
 *    Communication band's range in a side cell against a bullet that wraps,
 *    so the text layer sets "10 - 13 marks" between "Comprehensible for
 *    Portuguese language native speaker although" and "with a few mistakes";
 *    (b) the Portuguese 2026 Higher scheme p10 lines 251/256/261 and p11
 *    lines 287/292/297, whose Language bands set both range columns on the
 *    first line of a wrapped bullet ("Verb endings, tenses, agreements
 *    (number, gender, etc.) 11 – 15 8 – 10" over "nearly always correct.").
 *    "After prose" means the character before the two pairs is neither a
 *    digit nor a space. Across the grid subjects' schemes, exactly two pairs
 *    after prose end 41 Portuguese lines, 27 Italian ("GRADE A 13 – 15
 *    21 - 25", 2010-2014 Higher) and 2 Music ("Mark 4 - 9 0 - 3", a column
 *    head), and no Spanish, German or Polish line; one pair after prose,
 *    never cut, ends Spanish 34, German 1, Music 1,970, Polish 5, Italian 30
 *    and Portuguese 8 lines. A lead-in of any non-space character was
 *    refused: on Music's 170 lines of four pairs ("16 – 21 10 – 15 4 - 9
 *    0 - 3") and German's 6 "Lower Ex." lines it would cut the last two pairs.
 *    Only more: only range cells are lifted -- a whole range-only line, or
 *    exactly two pairs at a line's end; a range inside a line of prose is
 *    untouched, the plain form still offers every range (a band label
 *    "10 - 13" traces there as before), and rangeLabelFault still holds every
 *    band named by a range to that range.
 *
 * 4. SPLIT ONLY -- SPLIT_ONLY, inside comparableScheme,
 *    /\(\s*\d+(?:\s*\+\s*\d+)+\s*\)/ (classics lane 092a58b26, landed via
 *    #391, 2d06c7459; coordinator ruling, 19 Nov 2026).
 *    Admits: the scheme text with a printed split such as "(3+2)" lifted out
 *    where it sits inside a wrapped answer, so the answer reads as one.
 *    Read by: comparableScheme, so every provenance path.
 *    Forced by: Italian 2020 Higher LB1/LB3 Q1: the older Italian schemes print
 *    an ask's split at the end of an answer's first line ("to be tourist
 *    (2+2+1)" over "guides/ to do tours (2m)").
 *    Proof (at its commit): 132,380 claims re-checked, exactly two flips, both
 *    Italian 2020 Higher.
 *    Only more: it is appended as an alternative reading
 *    (joined.replace(SPLIT_ONLY, ' ')); the plain reading is unchanged.
 *
 * 5. REFERENCE CELL -- REFERENCE_CELL, inside comparableScheme (small-languages
 *    lane; coordinator ruling 7, 20 Nov 2026).
 *    Admits: the scheme text with a Latvian paragraph-reference cell, "(4.fragments)",
 *    "(1.rindkopa)", "(10. rinda)", lifted out where the text layer welds it into a
 *    gloss that wraps over lines (the cell sits in the scheme's second column).
 *    Read by: comparableScheme, so every provenance path.
 *    Forced by: Latvian 2014 Q1 b)-e) and 2015 Q1 c)-d), whose live rows kept the
 *    cell mid-gloss ("tauta, kas (4.fragments) nedomā, ...") because a row is
 *    only ever one unbroken run.
 *    Proof (at its commit): every authored deck rebuilds byte-identical (the
 *    lane's all-decks rebuild before and after; no card appears or drops).
 *    Only more: it is appended as an alternative reading
 *    (joined.replace(REFERENCE_CELL, ' ')); the plain reading is unchanged.
 *
 * RULE FOR THE NEXT LANE: before adding a sixth form, record a lead or
 * coordinator ruling for it, and prove at its commit that every authored deck
 * rebuilds byte-identical; any card that appears or drops is named, and the
 * work stops until that is ruled on too.
 */

/** The scheme with its marks cells kept, in place (ADDED FORMS, above: 1). */
export const comparableSchemeWithCells = (raw) =>
  comparableScheme(String(raw).replace(MARKS_CELL, cell => ` ${cell.slice(1, -1)} `));

/** A line that is exactly a band's printed range with its marks, "10 - 13 marks". */
const BAND_RANGE_LINE = /^\s*\d{1,2}\s*[-–]\s*\d{1,2}\s*marks?\s*$/i;

/** Exactly two range pairs ending a line after prose (the character before
 *  them neither a digit nor a space): a band's Full Scale and Lower Scale
 *  columns ("... (etc.) 11 – 15 8 – 10"). One pair, or three or more, never match. */
const TWO_RANGE_COLUMNS = /([^\d\s])\s+\d{1,2}\s*[–-]\s*\d{1,2}\s+\d{1,2}\s*[–-]\s*\d{1,2}\s*$/;

/** The scheme with its band ranges lifted out (ADDED FORMS, above: 3): each
 *  range-only line dropped, and two trailing range columns cut off a line. */
export const comparableSchemeWithoutRangeLines = (raw) =>
  comparableScheme(String(raw).split('\n').filter((l) => !BAND_RANGE_LINE.test(l.trim()))
    .map((l) => l.replace(TWO_RANGE_COLUMNS, '$1')).join('\n'));

/**
 * A band the scheme names by nothing but its printed range ("10 - 13", "4"):
 * such a label traces too easily on its own, so its marks must be exactly the
 * range it names (lo..hi, or the single mark). Returns the reason a band
 * fails, or null; a band with any other label is not this rule's.
 */
export const rangeLabelFault = (band) => {
  const m = /^\s*(\d{1,3})(?:\s*[\u2010-\u2015-]\s*(\d{1,3}))?\s*$/.exec(String(band?.label ?? ''));
  if (!m) return null;
  const a = Number(m[1]);
  const b = m[2] === undefined ? a : Number(m[2]);
  const [lo, hi] = a <= b ? [a, b] : [b, a];
  const want = Array.from({ length: hi - lo + 1 }, (_, i) => lo + i);
  const marks = [...(band.marks ?? [])].sort((x, y) => x - y);
  return marks.length === want.length && marks.every((v, i) => v === want[i])
    ? null
    : `band "${band.label}" is placed on ${marks.join(', ')}, not the ${lo}-${hi} its label prints`;
};

/** A scheme line that is exactly a four-digit year (ADDED FORMS, above: 2). */
const YEAR_LINE = /^(?:19|20)\d\d$/;

export const comparableScheme = (raw) => {
  const textLines = (value) => value.replace(MARKS_CELL, ' ').replace(PAGE_MARKER, ' ').replace(PAGE_FOOTER, ' ')
    .replace(JC_ENGLISH_FOOTER, ' ')
    .split('\n');
  const sourceLines = textLines(raw);
  // A consecutive run of numeric-only lines can itself be the answer: the
  // 2025 OL flowchart outputs 0, 2, 4, 6, 8, 10, one value per scheme line.
  // Single numeric lines remain excluded as ambiguous mark/page cells. Requiring
  // a run of at least two preserves the exact printed sequence without making
  // an arbitrary numeric claim match an unrelated tariff elsewhere.
  const numericRuns = [];
  let numericRun = [];
  for (const line of sourceLines) {
    if (MARKS_ONLY.test(line)) numericRun.push(line.trim());
    else {
      if (numericRun.length >= 2) numericRuns.push(normalise(numericRun.join(' ')));
      numericRun = [];
    }
  }
  if (numericRun.length >= 2) numericRuns.push(normalise(numericRun.join(' ')));
  // Foundation Maths prints the last number of an addition and the
  // denominators of two calculator fractions on lines of their own. Keep
  // these whole workings together, without admitting isolated marks cells.
  const arithmetic = [];
  if (raw.includes('900 + 400 + 600 =')) {
    const sum = raw.match(/^900 \+ 400 \+ 600 =\s*\n\s*1900[ \t]*$/m);
    if (sum) arithmetic.push(normalise(sum[0]));
  }
  if (raw.includes('7∙35')) {
    const fractions = raw.match(/^\(i\)\s+7\+3\s+5 =\s+10\s+5 = 2\s+\(ii\)\s+\(7∙35\+2 ∙53\) ÷ 4 ∙6 =\s+OR\s+7∙35 \+ 2∙53\s+4∙6\s+\(or similar\)$/m);
    if (fractions) arithmetic.push(normalise(fractions[0]));
  }
  // Technology 2024 HL, page 22. The PDF stores the denominator after the result.
  // Read the two lines together only beside the exact printed break-even formula.
  if (/^BEQ \(break-even quantity\) = Fixed costs\s+Manual cost per unit – automated cost per unit\s+= 500 = 60\s+8\.5 – 0\.15[ \t]*$/m.test(raw)) {
    arithmetic.push(normalise('= 500 ÷ (8.5 – 0.15) = 60'));
  }
  const yearLines = sourceLines.map((l) => l.trim()).filter((l) => YEAR_LINE.test(l));
  const content = (values) => values.filter((l) => !MARKS_ONLY.test(l) && !LABEL_ONLY.test(l));
  // Agricultural Science 2023 Higher p.16. Three left-column action names
  // wrap around the intervening right-column description in the PDF text.
  // Read only those exact cells. Never join arbitrary lines across answers.
  const actions = [];
  if (raw.includes('Action Description')) {
    const cells = [
      /^(ASSAP \(water\))\nUndertake a water quality assessment to measure and improve the quality of water on the farm\n(assessment)$/m,
      /^(Increasing EBI)\nEBI will help farmers breed a more profitable dairy cow and lower GHG emissions\.\n(of the herd)$/m,
      /^(Improving soil)\nUse of LESS \/ sow multispecies swards\n(health)$/m,
    ];
    for (const cell of cells) {
      const match = raw.match(cell);
      if (match) actions.push(normalise(match[1] + ' ' + match[2]));
    }
  }
  const lines = content(sourceLines);
  const joined = lines.join(' ');
  const whole = normalise(joined);
  // Portuguese 2015 HL II continues on p4 across a footer with a control
  // character attached to its folio. 2022 OL A3(g) puts "Any two lines"
  // in the scoring column beside four rows of Year / Place / Medal. Keep
  // the normal reading too, including the complete selection rule.
  const layout = raw
    .replace(/^\d+\x03\n\x03\n\n(?=## Page \d+\n\n\x03\n)/gm, '')
    .replace(/(⟨6 marks: 6 x 1 marks⟩\n[^\n]+) Any two lines$/gm, '$1');
  return [
    ...(layout === raw ? [] : [normalise(content(textLines(layout)).join(' '))]),
    whole,
    normalise(lines.map((l) => l.replace(LEADING_LABEL, '')).join(' ')),
    whole.replace(DEGREE_O, '$1c'),
    normalise(foldOriya(joined)),
    normalise(joined.replace(ORDINAL_TARIFF, ' ')),
    normalise(joined.replace(INLINE_ASIDE, ' ')),
    normalise(joined.replace(SPLIT_ONLY, ' ')),
    normalise(joined.replace(LANGUAGE_TARIFF, ' ')),
    normalise(joined.replace(REFERENCE_CELL, ' ')),
    normalise(repairGlyphs(joined)),
    normalise(sourceLines.map((l) => l.replace(MARKS_COLUMN, ''))
      .filter((l) => !MARKS_ONLY.test(l) && !LABEL_ONLY.test(l)).join(' ')),
    ...arithmetic,
    ...actions,
    ...numericRuns,
    ...yearLines,
  ].join('|');
};
