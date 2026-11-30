/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank — where a card's attached page opens.
 *
 * A card that attaches whole printed pages used to open its reader at the top
 * of the first page: a cover (every Construction Studies card), or another
 * question printed higher on the same page. scripts/markbank/attach_open_at.py
 * reads the paper and works out, per card, the page to open on and how far
 * down it the card's own question begins. Its results are small per-subject
 * files in ./openAt/, joined to the cards here when a deck loads. No card file
 * holds them, so a deck's content and its hash are untouched, and a subject
 * whose boxes are later cut to each question simply stops having entries.
 */

import type { SecCard } from '../../types/markBank';
import { OPEN_AT_FILES, type OpenAtTable } from './openAt/index';

/** The subject's table, or null when it has none (or it did not load: the reader then opens as it always did). */
export async function loadOpenAt(subjectId: string): Promise<OpenAtTable | null> {
  const load = OPEN_AT_FILES[subjectId];
  if (!load) return null;
  try { return (await load()).default; } catch { return null; }
}

const joined = new WeakMap<SecCard[], SecCard[]>();

/**
 * The same cards, each with `sourceMaterial.openAt` where the table has an
 * entry that still fits the card (the page is one it attaches, and no box has
 * been cut since). The result is remembered per deck, so loading a deck twice
 * hands back the same card objects.
 */
export function withOpenAt(cards: SecCard[], table: OpenAtTable | null): SecCard[] {
  if (!table) return cards;
  const done = joined.get(cards);
  if (done) return done;
  const out = cards.map(card => {
    const entry = table[card.id];
    const source = card.sourceMaterial;
    if (!entry || !source || source.regions?.length || !source.pages.includes(entry[0])) return card;
    const openAt = entry.length > 1 ? { page: entry[0], y: entry[1] } : { page: entry[0] };
    return { ...card, sourceMaterial: { ...source, openAt } };
  });
  joined.set(cards, out);
  return out;
}
