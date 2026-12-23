/**
 * How a Junior Cycle Irish picture-tick answer is traced to its marking scheme. The deck builder (build-deck.mjs) and
 * the bank's own check (test/markBankDeck.test.ts) read this same rule. It is for this one subject; every other
 * subject's rows read as they always did.
 *
 * Some questions ask which of a row of pictures goes with what was heard (2026 Ordinary Q1(a)). The paper numbers no
 * picture, and the scheme prints only its tick and the marks ("√= 5 mharc") under the ticked one, so no answer word is
 * printed anywhere. The cards script (jc_irish_cards.py) names the ticked picture by its place, in one fixed wording
 * (OWN_PLACE there), read from the scheme page and gated 'tick-read-from-page', and cuts the pictures onto the card as
 * its question figure, drawn above the typed question (questionFigureIncludesPrompt false; beside a recording the card
 * screen draws no source-illustration). The authored card names the figure by questionFigureKey, the built card
 * carries it as questionFigure: the rule reads either.
 * Here such a row traces when it is the card's one row in that wording, the card carries the cut pictures and the
 * gate, and the scheme prints the card's question with, straight after it, this row's marks and nothing else.
 */
import { normalise } from './schemeText.mjs';

const SUBJECT = 'jc-irish';
const PLACE = /^(First|Second|Third|Fourth) picture from the left$/;

/** The pictures are the card's question figure, and its typed question stays. */
const picturesAboveQuestion = card => card.questionFigureKey
  ? card.questionFigureIncludesPrompt === false
  : Boolean(card.questionFigure?.src) && card.questionFigure.includesPrompt === false;

/** A jc-irish row naming a ticked, unnumbered picture by its place. */
export function irishPictureTickTraces(subjectId, scheme, card, row) {
  if (subjectId !== SUBJECT || !row || row.kind !== 'point' || !PLACE.test(String(row.verbatim))) return false;
  if (card.rows?.length !== 1 || !picturesAboveQuestion(card) || card.sourceMaterial || card.questionChoices?.length
    || !card.qa?.gates?.includes('tick-read-from-page')) return false;
  const asked = normalise(String(card.questionText ?? ''));
  return Boolean(asked) && [`${row.marks} mharc`, `${row.marks} marc`]
    .some(marks => String(scheme).includes(asked + normalise(marks)));
}
