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

/**
 * One measured cut: [PDF page (one-based), x0, y0, x1, y1] as fractions of the page, top-left origin. A cut may
 * add a sixth item, the parts of its box left blank ([x0, y0, x1, y1] each): print inside the box that belongs to
 * another part ("3?", the end of part (a)'s line, under a diagram's label), or a line printed for the candidate to
 * turn over.
 */
export type PictureCut = [number, number, number, number, number] | [number, number, number, number, number, Array<[number, number, number, number]>];

export interface PictureCuts {
  /** Every distinct cut in the subject; cards point into this list. */
  cuts: PictureCut[];
  /** Light pictures of heavy picture-sheet pages: [path, width, height]. */
  previews?: Array<[string, number, number]>;
  /**
   * card id -> [source index, cut indexes, { PDF page: preview index }?][]; source 0 is `sourceMaterial`, 1.. are
   * `additionalSourceMaterials`, -1 adds the printed question to a card that attached nothing. An empty cut list
   * means: draw this source on the card as it stands.
   */
  cards: Record<string, Array<[number, number[]] | [number, number[], Record<string, number>]>>;
  /** Cards whose cut prints every word the card types: the printed extract stands in place of the typed words. */
  printedWords?: string[];
}

// One loader per subject that has measured cuts; the list is written by the build with the files themselves.
export { PICTURE_CUT_FILES } from './cards/pictures';
import { PICTURE_CUT_FILES } from './cards/pictures';

export async function loadPictureCuts(subjectId: string): Promise<PictureCuts | null> {
  const load = PICTURE_CUT_FILES[subjectId];
  return load ? (await load()).default as PictureCuts : null;
}

function cutSource(source: CardSourceMaterial, cuts: PictureCut[], previewImages?: CardSourceMaterial['previewImages'], printedWords = false): CardSourceMaterial {
  const light = { ...(previewImages ? { previewImages } : {}), ...(printedWords && cuts.length ? { printedWords: true } : {}) };
  // No cut listed: the source is already exactly the card's own material (its author gave it its own
  // regions, or it is one whole picture sheet). It only moves from behind the button onto the card.
  if (!cuts.length) return { ...source, ...light, displayInline: true, onCardCut: true };
  const pages = [...new Set(cuts.map(cut => cut[0]))];
  return {
    ...source,
    ...light,
    pages,
    regions: cuts.map(([p, x0, y0, x1, y1, h]) => ({ p, r: [x0, y0, x1, y1] as [number, number, number, number], ...(h?.length ? { h } : {}) })),
    displayInline: true,
    onCardCut: true,
  };
}

/** The source index that adds the printed question to a card that attached nothing. */
export const ADDED_SOURCE = -1;

/**
 * A card whose words point at a picture and which attached nothing: its question as printed, found in its own
 * paper by the build. The cut that follows gives it its pages and regions.
 */
function printedQuestion(card: SecCard): CardSourceMaterial {
  return {
    kind: 'source-question',
    label: 'PRINTED QUESTION',
    title: 'The question as printed',
    pages: [],
    attribution: `State Examinations Commission question paper ${card.year} — © State Examinations Commission.`,
    presentationNote: 'The question as it is printed on the examination paper, with the picture it points at.',
  };
}

/** The same cards, each with its measured cut drawn on the card. Cards without a cut are returned untouched. */
const isSchemeSource = (source: CardSourceMaterial) => source.documentKind === 'scheme'
  || source.kind === 'marking-scheme' || source.kind === 'source-scheme';

export function withPictureCuts<T extends SecCard>(cards: T[], data: PictureCuts | null): T[] {
  if (!data) return cards;
  const printed = new Set(data.printedWords ?? []);
  return cards.map(card => {
    const entry = data.cards[card.id];
    if (!entry) return card;
    const next = { ...card };
    const words = printed.has(card.id);
    for (const [index, cutIndexes, lightPages] of entry) {
      const cuts = cutIndexes.map(i => data.cuts[i]).filter(Boolean);
      if (cuts.length !== cutIndexes.length) continue;
      let previewImages: CardSourceMaterial['previewImages'];
      for (const [page, previewIndex] of Object.entries(lightPages ?? {})) {
        const preview = data.previews?.[previewIndex];
        if (preview) (previewImages ??= {})[Number(page)] = { src: preview[0], w: preview[1], h: preview[2] };
      }
      // The marking scheme is the answer: no cut ever moves a scheme source onto the card's face.
      const target = index === ADDED_SOURCE ? undefined : index === 0 ? next.sourceMaterial : next.additionalSourceMaterials?.[index - 1];
      if (target && isSchemeSource(target)) continue;
      if (index === ADDED_SOURCE) {
        if (!cuts.length || !card.paperFileid) continue;
        const added = cutSource(printedQuestion(card), cuts, previewImages, words);
        if (next.sourceMaterial) next.additionalSourceMaterials = [...(next.additionalSourceMaterials ?? []), added];
        else next.sourceMaterial = added;
      } else if (index === 0) {
        if (next.sourceMaterial) next.sourceMaterial = cutSource(next.sourceMaterial, cuts, previewImages, words);
      } else if (next.additionalSourceMaterials?.[index - 1]) {
        const list = [...next.additionalSourceMaterials];
        list[index - 1] = cutSource(list[index - 1], cuts, previewImages, words);
        next.additionalSourceMaterials = list;
      }
    }
    return next;
  });
}
