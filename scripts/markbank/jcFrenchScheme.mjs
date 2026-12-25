/**
 * How the one Junior Cycle French answer that is only a tick is traced to its marking scheme. The deck builder
 * (build-deck.mjs) and the bank's own check (test/markBankDeck.test.ts) read this same rule. It is for this one
 * subject; every other subject's rows read as they always did.
 *
 * 2023 Question 4(c) prints a drawing of a boy with three unlabelled boxes, one above the other, each with an arrow to
 * his body. The scheme (page 7) prints the drawing again with a tick in the lowest box, "4", and no words. The cards
 * script (jc_french_cards.py) names the ticked box by its place, in one fixed wording (OWN_PLACE there), read from the
 * scheme page and gated 'tick-read-from-page', and cuts the drawing onto the card as its question figure.
 *
 * Each such answer is listed here by its card, so no other row can pass: the row must be the card's only one, in that
 * wording, at those marks, on a card that carries the drawing and the gate, and the scheme must still print nothing
 * between the parts on either side of it.
 */
const SUBJECT = 'jc-french';
const TICKED = {
  'jc-french-2023-cl-q4-c': { place: 'Third box from the top', marks: 4, around: 'skatingcdsaturday' },
};

/** The drawing is the card's question figure, and its typed question stays. */
const drawingAboveQuestion = card => card.questionFigureKey
  ? card.questionFigureIncludesPrompt === false
  : Boolean(card.questionFigure?.src) && card.questionFigure.includesPrompt === false;

/** The jc-french row naming a ticked, unlabelled box by its place. */
export function frenchTickedBoxTraces(subjectId, scheme, card, row) {
  const known = subjectId === SUBJECT ? TICKED[card?.id] : undefined;
  if (!known || !row || row.kind !== 'point' || row.verbatim !== known.place || row.marks !== known.marks) return false;
  return card.rows?.length === 1 && drawingAboveQuestion(card) && Boolean(card.qa?.gates?.includes('tick-read-from-page'))
    && String(scheme).includes(known.around);
}
