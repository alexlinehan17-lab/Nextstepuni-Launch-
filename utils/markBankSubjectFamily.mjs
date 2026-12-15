/**
 * Junior Cycle decks marked the way a Leaving Certificate subject is.
 *
 * Junior Cycle Mathematics schemes price parts on the same lettered A/B/C/D
 * scales (5, 10, 15 and 20 marks) as Leaving Certificate Mathematics, and are
 * printed as question pages read the same way. Where the app or the deck
 * builder chooses a reader or a card-shape rule by subject id, it asks for the
 * marking family, so a Junior Cycle deck uses the Leaving Certificate panel and
 * rule rather than a copy of either. A subject not listed is its own family,
 * so no Leaving Certificate deck's behaviour can move through this table.
 *
 * Shared by the runtime (components/MarkBank) and scripts/markbank/build-deck.mjs.
 */
export const MARKING_FAMILY = Object.freeze({
  'jc-mathematics': 'maths',
  'jc-english': 'english',
});

/** The Leaving Certificate subject whose readers and rules this deck shares, or itself. */
export function markingFamily(subjectId) {
  return Object.prototype.hasOwnProperty.call(MARKING_FAMILY, subjectId) ? MARKING_FAMILY[subjectId] : subjectId;
}

/** A Junior Cycle deck: its subject id is the Paper Trail and curriculum id, `jc-…`. */
export function isJuniorDeck(subjectId) {
  return typeof subjectId === 'string' && subjectId.startsWith('jc-');
}
