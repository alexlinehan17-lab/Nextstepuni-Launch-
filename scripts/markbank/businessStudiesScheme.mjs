/**
 * How a Junior Cycle Business Studies answer is traced to its marking scheme. The deck builder
 * (build-deck.mjs) and the bank's own check (test/markBankDeck.test.ts) read these same rules.
 * Every rule here is for this one subject; every other subject's scheme reads as it always did.
 */
import { claimMatches, comparableScheme } from './schemeText.mjs';

const isBusinessStudies = subjectId => subjectId === 'jc-business-studies';

/** A mark printed bare after an answer, or welded to a euro sign ("5,175 2m O.F.", "€1m 364"). */
const BARE_MARKS = /(?<=[\s€])\d{1,2}m(?=[ \t]|$)/gm;

/** The 2025 scheme prints its marks bare inside an answer line, not in brackets as 2026 does: "VAT (23%) 5,175 2m
 *  O.F.", "Answer: €1m 364 1m O.F.". The scheme also reads with those mark tokens lifted out. This is added to
 *  the scheme's usual text, so no claim that traced before is lost. */
export const businessStudiesSchemeForm = (subjectId, raw) =>
  isBusinessStudies(subjectId) ? `|${comparableScheme(raw.replace(BARE_MARKS, ''))}` : '';

/** A tick table's rows are the question text (partChoices), so its instruction, which an ask row restates, is the
 *  card's stem (2026 Q7, the logos). */
export const askedText = (subjectId, card) =>
  isBusinessStudies(subjectId) && card.partChoices ? `${card.stem ?? ''}\n${card.questionText ?? ''}` : card.questionText ?? '';

/** A row "Heading: answer" whose answer the scheme wraps around its heading. */
function wrappedHeadingMatches(scheme, claim) {
  const at = claim.indexOf(': ');
  if (at < 0) return false;
  const heading = claim.slice(0, at + 1);
  const said = claim.slice(at + 2).split(/\s+/).filter(Boolean);
  return said.some((_, i) => i > 0 && claimMatches(scheme, [...said.slice(0, i), heading, ...said.slice(i)].join(' ')));
}

/** The three ways this scheme prints an answer out of one run of text. */
export function businessStudiesRowTraces(subjectId, scheme, card, row, claim) {
  if (!isBusinessStudies(subjectId)) return false;
  const said = String(claim);
  // A tick table's column heading of two words can be printed one word over the other ("Visible" over "Export",
  // 2025 Q18(b)(i)), so the scheme's text never holds it whole. The column a row is given is read from where the
  // scheme's tick sits (jc_business_cards.py tick_answer); here a heading that is one of the row's own options
  // traces when each of its words does.
  if (card.partChoices?.some(part => part.options.includes(claim))
    && /\s/.test(said.trim()) && said.trim().split(/\s+/).every(word => claimMatches(scheme, word))) return true;
  // A heading and its answer are one row, heading first (the desk, 16 Dec 2026). Where the scheme wraps the answer
  // over two lines beside a one-line heading, its text prints the answer around the heading ("Pension, interest on
  // saving, rental / Source of income for a retired person: / income", 2025 Q16(a)(ii)): the row traces when the
  // answer, split at one word, sits either side of the heading.
  if (wrappedHeadingMatches(scheme, said)) return true;
  // A row of several printed lines that the scheme does not print together (the working, then "Answer: - €1,250
  // million" and "Deficit", 2026 Q16(c)(ii); the desk, 16 Dec 2026) traces when every line of the whole row does.
  const lines = String(row.verbatim ?? '').split('\n').filter(line => line.trim());
  return row.kind !== 'anyN' && lines.length > 1 && lines.every(line => claimMatches(scheme, line));
}
