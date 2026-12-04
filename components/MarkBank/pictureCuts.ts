/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Picture cuts: what a card must show ON the card, with the question, before
 * the student answers.
 *
 * A student wrote on 3 December 2026: "Connect all A,B,C,D to the relating
 * photos but there isn't a photo." The card did attach the printed page, but
 * behind a button. The rule since (Alex, 4 December 2026): what a question
 * needs in order to be answered is visible on the card.
 *
 * The cut for each card is measured from the SEC paper itself by
 * scripts/markbank/pictures/ (never typed, never drawn): the card's own
 * question on its attached page, cut at that question's boundary so the
 * neighbouring question never comes with it (CARD-STANDARD section 11). The
 * measurements live in cards/pictures/<subject>.json, one file per subject,
 * loaded with that subject's deck. They are generated: rebuild them with
 * `python3 scripts/markbank/pictures/build.py`, never edit them by hand.
 *
 * Nothing else about a card changes here: not its id, its concept, its
 * wording or its marks. A cut only says which part of the already attached
 * printed page is drawn on the card.
 */
import type { CardSourceMaterial, SecCard } from '../../types/markBank';

/** One measured cut: [PDF page (one-based), x0, y0, x1, y1] as fractions of the page, top-left origin. */
export type PictureCut = [number, number, number, number, number];

export interface PictureCuts {
  /** Every distinct cut in the subject; cards point into this list. */
  cuts: PictureCut[];
  /**
   * card id -> [source index, cut indexes][]; source 0 is `sourceMaterial`, 1.. are `additionalSourceMaterials`.
   * An empty cut list means: draw this source on the card as it stands.
   */
  cards: Record<string, Array<[number, number[]]>>;
}

type Loader = () => Promise<{ default: unknown }>;

/** One line per subject that has measured cuts. test/markBankPicturesOnCard.test.ts fails if a file is missing here. */
export const PICTURE_CUT_FILES: Record<string, Loader> = {
  geography: () => import('./cards/pictures/geography.json'),
};

export async function loadPictureCuts(subjectId: string): Promise<PictureCuts | null> {
  const load = PICTURE_CUT_FILES[subjectId];
  return load ? (await load()).default as PictureCuts : null;
}

function cutSource(source: CardSourceMaterial, cuts: PictureCut[]): CardSourceMaterial {
  // No cut listed: the source is already exactly the card's own material (its author gave it its own
  // regions, or it is one whole picture sheet). It only moves from behind the button onto the card.
  if (!cuts.length) return { ...source, displayInline: true };
  const pages = [...new Set(cuts.map(cut => cut[0]))];
  return {
    ...source,
    pages,
    regions: cuts.map(([p, x0, y0, x1, y1]) => ({ p, r: [x0, y0, x1, y1] })),
    displayInline: true,
  };
}

/** The same cards, each with its measured cut drawn on the card. Cards without a cut are returned untouched. */
export function withPictureCuts<T extends SecCard>(cards: T[], data: PictureCuts | null): T[] {
  if (!data) return cards;
  return cards.map(card => {
    const entry = data.cards[card.id];
    if (!entry) return card;
    const next = { ...card };
    for (const [index, cutIndexes] of entry) {
      const cuts = cutIndexes.map(i => data.cuts[i]).filter(Boolean);
      if (cuts.length !== cutIndexes.length) continue;
      if (index === 0) {
        if (next.sourceMaterial) next.sourceMaterial = cutSource(next.sourceMaterial, cuts);
      } else if (next.additionalSourceMaterials?.[index - 1]) {
        const list = [...next.additionalSourceMaterials];
        list[index - 1] = cutSource(list[index - 1], cuts);
        next.additionalSourceMaterials = list;
      }
    }
    return next;
  });
}
