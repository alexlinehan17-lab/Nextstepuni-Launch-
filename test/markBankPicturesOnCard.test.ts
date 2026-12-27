/**
 * What a question needs in order to be answered is visible on the card, with the question, before the student
 * answers (Alex, 4 December 2026).
 *
 * A student wrote on 3 December 2026: "Connect all A,B,C,D to the relating photos but there isn't a photo." The
 * card attached the printed page, but only behind a button. This file is the automatic check that keeps the fault
 * from coming back, in every subject and at every level:
 *
 *   1. a card whose words point at a printed picture or table shows it on the card, or is listed with its reason
 *      in scripts/markbank/pictures/residue.json (and that list may only hold cards that still have the fault);
 *   2. the cuts in components/MarkBank/cards/pictures/ are well formed, belong to real cards and real sources,
 *      and were measured from the cards as they are now (the receipt): otherwise rebuild them with
 *      `python3 scripts/markbank/pictures/build.py --subject <subject>`, never edit them by hand;
 *   3. a cut changes nothing about a card but where its printed source is drawn: not its id, its concept, its
 *      words or its marks;
 *   4. nothing from a marking scheme is drawn on a card before the reveal.
 *
 * It reads the same decks the app loads. Whether a cut stands on the right part of the printed page is checked
 * against the papers themselves by scripts/markbank/pictures/verify.py, whose result is pinned in point 5.
 */
import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { beforeAll, describe, expect, test } from 'vitest';
import { builtDecks, loadAuthoredCards } from '../components/MarkBank/deck';
import { ADDED_SOURCE, PICTURE_CUT_FILES, withPictureCuts, type PictureCuts } from '../components/MarkBank/pictureCuts';
import type { CardSourceMaterial, SecCard } from '../types/markBank';
import { isPictureDocument, pictureFault, shownAsFigure, showsBeforeAnswer } from '../scripts/markbank/pictures/pointsAt.mjs';
import { receiptFor } from '../scripts/markbank/pictures/receipt.mjs';

const ROOT = join(__dirname, '..');
const PICTURES = join(ROOT, 'components/MarkBank/cards/pictures');
const TOOLS = join(ROOT, 'scripts/markbank/pictures');
const SHEETS = join(ROOT, 'public');

type CutFile = PictureCuts & { meta: { receipt?: string } };
const readJson = <T,>(path: string): T => JSON.parse(readFileSync(path, 'utf8')) as T;
const subjectsOnDisk = readdirSync(PICTURES).filter(name => name.endsWith('.json')).map(name => name.slice(0, -5)).sort();
const files = new Map<string, CutFile>(subjectsOnDisk.map(subject => [subject, readJson<CutFile>(join(PICTURES, `${subject}.json`))]));
const residue = readJson<{ cards: Record<string, string> }>(join(TOOLS, 'residue.json')).cards;
// Cards that carry a measured cut on the card (the 4 December 2026 build put it on 6,500 and more). A floor.
const CUT_FLOOR = 6000;

const isScheme = (source: CardSourceMaterial) => source.documentKind === 'scheme' || source.kind === 'marking-scheme' || source.kind === 'source-scheme';
const sourcesOf = (card: SecCard) => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])];

// One pass over the bank, deck by deck, keeping only what the tests below read.
const found = {
  cards: 0,
  cut: 0,
  faults: new Map<string, string>(),             // card id -> the fault it still has after its cut
  changed: [] as string[],                       // a cut changed something other than a source
  scheme: [] as string[],                        // a marking-scheme source drawn on a card before the reveal
  printedWords: 0,                               // cards whose printed extract stands in place of their typed words
  printedWordsWrong: [] as string[],             // ... where that would hide a recording's parts or the choices
  badEntries: [] as string[],                    // an entry that names no real source of its card
  twice: [] as string[],                         // a picture drawn on the card that its own figure already shows
  seen: new Map<string, Set<string>>(),          // subject -> ids of its cards that have an entry
  measuredFrom: new Map<string, Map<string, SecCard>>(),
  shown: new Map<string, SecCard>(),             // the named cards, as the app shows them
  ownFiguresLeft: [] as string[],                // figures and tables cut by their author, left behind the button (rule 4)
};

// build.py rule 4 (own_regions.own_figure_cuts): the figures and tables a question works from, cut by the source's
// author to the question's own regions, go on the card as cut, whether or not the card's words say "the table"
// (finding 3ac98797: an Accounting part (b) that asks for advice "using relevant ratios").
const ownFigureRegions = (card: SecCard) => {
  const source = card.sourceMaterial;
  if (!source || source.kind !== 'source-table' || isScheme(source) || source.displayInline || source.sourceFileid) return null;
  const regions = source.regions ?? [];
  if (!regions.length || regions.some(region => !Array.isArray(region) && region.rotate)) return null;
  const shows = showsBeforeAnswer(card);
  if (shows.printedQuestion || shows.picture || shows.onCard.length) return null;
  return regions.map((region, i) => Array.isArray(region) ? [source.pages[i], ...region] : [region.p, ...region.r]);
};
// The card the report started from, and the three blemishes Alex asked to have fixed (5 December 2026: "(2) Yes").
// And the two Codex Serving found on 10 December 2026 (finding 8687b9ad): a picture shown twice, and pictures not shown.
const NAMED = ['geography-2010-hl-p1-q1', 'econ-2016-hl-sa-q1-b-ii', 'eng-2025-ol-q7-a-i', 'de-2022-ol-at-b', 'clas-2026-hl-q1a', 'irish-2026-fl-w-4b'];

beforeAll(async () => {
  for (const { subjectId, level } of builtDecks()) {
    const authored = await loadAuthoredCards(subjectId, level);
    const file = files.get(subjectId) ?? null;
    const shown = withPictureCuts(authored, file);
    const seen = found.seen.get(subjectId) ?? new Set<string>();
    const measuredFrom = found.measuredFrom.get(subjectId) ?? new Map<string, SecCard>();
    found.seen.set(subjectId, seen);
    found.measuredFrom.set(subjectId, measuredFrom);
    authored.forEach((before, index) => {
      const after = shown[index];
      found.cards += 1;
      const entry = file?.cards[before.id];
      if (entry) {
        seen.add(before.id);
        measuredFrom.set(before.id, before);
        if (after !== before) found.cut += 1;
        for (const [sourceIndex] of entry) {
          if (sourceIndex === ADDED_SOURCE ? !before.paperFileid : !sourcesOf(before)[sourceIndex]) found.badEntries.push(`${before.id}: source ${sourceIndex}`);
        }
        const keys = new Set([...Object.keys(before), ...Object.keys(after)]);
        for (const key of keys) {
          if (key === 'sourceMaterial' || key === 'additionalSourceMaterials') continue;
          if ((before as unknown as Record<string, unknown>)[key] !== (after as unknown as Record<string, unknown>)[key]) found.changed.push(`${before.id}: ${key}`);
        }
        for (const source of sourcesOf(after)) {
          if (source?.onCardCut && isScheme(source)) found.scheme.push(before.id);
          if (source?.onCardCut && isPictureDocument(source) && shownAsFigure(after, source)) found.twice.push(before.id);
        }
        if (sourcesOf(after).some(source => source?.printedWords)) {
          found.printedWords += 1;
          if (before.audioMaterial || ('questionChoices' in before && before.questionChoices)) found.printedWordsWrong.push(before.id);
          if (!sourcesOf(after).some(source => source?.printedWords && source.onCardCut && source.regions?.length)) found.printedWordsWrong.push(`${before.id}: no cut`);
        }
      }
      const own = ownFigureRegions(before);
      if (own) {
        const drawn = after.sourceMaterial;
        const pieces = (drawn?.regions ?? []).map(region => Array.isArray(region) ? null : [region.p, ...region.r]);
        const same = pieces.length === own.length && pieces.every((piece, i) => piece !== null
          && piece.every((value, j) => Math.abs(value - own[i][j]) <= 1e-4));
        if (!(drawn?.displayInline && drawn.onCardCut && same)) found.ownFiguresLeft.push(before.id);
      }
      const fault = pictureFault(after);
      if (fault) found.faults.set(after.id, `${fault.fault}: ${fault.why}`);
      if (NAMED.includes(after.id)) found.shown.set(after.id, after);
    });
  }
}, 600000);

describe('Mark Bank: what a question points at is on the card', () => {
  test('a card whose words point at a printed picture or table shows it, or is listed with its reason', () => {
    const unlisted = [...found.faults].filter(([id]) => !(id in residue)).map(([id, fault]) => `${id} (${fault})`);
    // A new card that points at a picture needs its cut: python3 scripts/markbank/pictures/build.py --subject <subject>
    expect(unlisted).toEqual([]);
    const stale = Object.keys(residue).filter(id => !found.faults.has(id));
    // A card that no longer has the fault comes off the list.
    expect(stale).toEqual([]);
    for (const reason of Object.values(residue)) expect(reason.length).toBeGreaterThan(20);
  });

  test('the figures and tables a question works from are on the card as their author cut them', () => {
    // A card here was authored after its subject's cuts were measured:
    // python3 scripts/markbank/pictures/build.py --subject <subject>, then verify.py (test/markBankPicturesOwnFigures.test.ts).
    expect(found.ownFiguresLeft).toEqual([]);
  });

  test('the card the report started from shows its photographs on the card', () => {
    const card = found.shown.get('geography-2010-hl-p1-q1');
    expect(card?.sourceMaterial?.displayInline).toBe(true);
    expect(card?.sourceMaterial?.pages).toEqual([2]);
    // Its own question (which fills seven tenths of its page), not the whole page: the notice printed over it is left out.
    const regions = card?.sourceMaterial?.regions ?? [];
    expect(regions.length).toBeGreaterThan(0);
    for (const region of regions) {
      const [, y0, , y1] = Array.isArray(region) ? region : region.r;
      expect(y0).toBeGreaterThan(0.15);
      expect(y1 - y0).toBeLessThan(0.8);
    }
    expect(card?.questionText).toContain('photographs above');
    // Its printed extract holds every word it types, so the extract stands in place of the words.
    expect(card?.sourceMaterial?.printedWords).toBe(true);
  });

  test('a picture the card already shows as its own figure is not drawn on the card again', () => {
    // Classical Studies 2026 HL Q1(a) showed Image A, the Temple of Vesta, twice: its figure, then the same picture from
    // the Paper X booklet (Codex Serving, 10 December 2026). The booklet page keeps its button.
    expect(found.twice).toEqual([]);
    const temple = found.shown.get('clas-2026-hl-q1a');
    expect((temple as { questionFigure?: { alt?: string } } | undefined)?.questionFigure?.alt).toMatch(/^Image A\b/);
    expect(temple?.sourceMaterial?.label).toBe('Image A');
    expect(temple?.sourceMaterial?.displayInline).toBeFalsy();
  });

  test('a question set to pictures in Irish shows them on the card', () => {
    // Gaeilge Bonnleibhéal 2026, Scríobh, Ceist 4(b): "Féach ar na pictiúir thíos." The four pictures were behind Read
    // source (Codex Serving, 10 December 2026): the wording check read English only.
    const letter = found.shown.get('irish-2026-fl-w-4b');
    expect(letter?.sourceMaterial?.displayInline).toBe(true);
    expect(letter?.sourceMaterial?.pages).toEqual([15]);
    expect(letter?.sourceMaterial?.regions?.length).toBe(1);
    expect(letter && pictureFault(letter)).toBeNull();
    // An image in a poem ("íomhá") is imagery, not a printed picture.
    expect(pictureFault({ ...letter!, questionText: 'Cén íomhá (thíos) a chruthaíonn an file?', sourceMaterial: { ...letter!.sourceMaterial!, displayInline: false } })).toBeNull();
  });

  test('a cut leaves blank the print inside its box that belongs to another part', () => {
    type Piece = { p: number; r: [number, number, number, number]; h?: Array<[number, number, number, number]> };
    const regionsOf = (id: string): Piece[] => (found.shown.get(id)?.sourceMaterial?.regions ?? [])
      .filter((region): region is Piece => !Array.isArray(region));
    // Economics 2016 HL Q1(b)(ii): "3?", the end of part (a)'s line, is printed under the diagram's Price label.
    const econ = regionsOf('econ-2016-hl-sa-q1-b-ii');
    expect(econ.filter(region => region.h?.length).length).toBe(1);
    // Engineering 2025 OL Q7(a)(i): the label "axle bracket" whole, the ends of part (a)(i)'s lines left blank.
    const eng = regionsOf('eng-2025-ol-q7-a-i');
    expect(eng.length).toBe(1);
    expect(eng[0].h?.length).toBe(1);
    // German 2022 OL part (b): the English part with its points, then the advertisement; the Irish version beside it
    // is not cut through. Every word the card types is printed in it, so the extract stands in place of the words.
    const german = found.shown.get('de-2022-ol-at-b');
    const pieces = (german?.sourceMaterial?.regions ?? []).filter(region => !Array.isArray(region));
    expect(pieces.length).toBe(2);
    expect(german?.sourceMaterial?.printedWords).toBe(true);
  });

  test('a light picture loads at once, at its full size', () => {
    // Lazy loading left pieces low on their page blank in Safari and the iPhone app (5 December 2026): before it loads
    // the picture has no height, its empty box sits above the clip, and WebKit never fetches it.
    const reader = readFileSync(join(ROOT, 'components/MarkBank/SourceMaterialReader.tsx'), 'utf8');
    const previewCuts = reader.slice(reader.indexOf('const PreviewCuts'), reader.indexOf('const SourceMaterialReader'));
    expect(previewCuts).toContain('<img');
    expect(previewCuts).not.toMatch(/loading=["{]/);
    expect(previewCuts).toContain('height: `${100 / height}%`');
  });

  test('a printed extract stands in place of the typed words only where it prints them all', () => {
    // The build checks word by word (build.py printed_words); the receipt holds those cards' words, so a change to
    // them means measuring again. A recording's parts and a card's choices are never hidden.
    expect(found.printedWordsWrong).toEqual([]);
    // A floor: 4,036 cards on 4 December 2026.
    expect(found.printedWords).toBeGreaterThanOrEqual(3800);
  });

  test('the fix stays in place across the bank', () => {
    expect(found.cards).toBeGreaterThan(80000);
    // Cards that carry their printed picture on the card. A floor: authoring adds to it.
    expect(found.cut).toBeGreaterThanOrEqual(CUT_FLOOR);
  });
});

describe('Mark Bank: the picture cut files', () => {
  test('every file is registered, and every registered file exists', () => {
    expect(Object.keys(PICTURE_CUT_FILES).sort()).toEqual(subjectsOnDisk);
  });

  test.each(subjectsOnDisk)('%s: cuts are well formed and belong to real cards', subject => {
    const file = files.get(subject)!;
    for (const [page, x0, y0, x1, y1, holes] of file.cuts) {
      expect(Number.isInteger(page) && page >= 1).toBe(true);
      expect(x0 >= 0 && y0 >= 0 && x1 <= 1 && y1 <= 1 && x1 - x0 > 0.01 && y1 - y0 > 0.004).toBe(true);
      // A part of the cut left blank lies inside it and leaves most of it drawn.
      for (const [hx0, hy0, hx1, hy1] of holes ?? []) {
        expect(hx0 >= x0 && hy0 >= y0 && hx1 <= x1 && hy1 <= y1 && hx1 > hx0 && hy1 > hy0).toBe(true);
        expect((hx1 - hx0) * (hy1 - hy0)).toBeLessThan(0.25 * (x1 - x0) * (y1 - y0));
      }
    }
    const seen = found.seen.get(subject) ?? new Set<string>();
    expect(Object.keys(file.cards).filter(id => !seen.has(id))).toEqual([]);
    for (const [id, entries] of Object.entries(file.cards)) {
      expect(entries.length, id).toBeGreaterThan(0);
      for (const [, cutIndexes, light] of entries) {
        for (const index of cutIndexes) expect(file.cuts[index], id).toBeDefined();
        for (const index of Object.values(light ?? {})) expect(file.previews?.[index], id).toBeDefined();
        const pieces = cutIndexes.map(index => file.cuts[index]);
        // Every page a cut stands on is drawn from its light picture, so the card never waits for the whole paper
        // (Alex, 4 December 2026: "All pages").
        for (const [page] of pieces) expect(light?.[String(page)], `${id}: page ${page} has no light picture`).toBeDefined();
        // No piece is drawn twice: none lies (four fifths or more) inside another piece of the same cut.
        const area = ([, x0, y0, x1, y1]: PictureCuts['cuts'][number]) => Math.max(0, x1 - x0) * Math.max(0, y1 - y0);
        pieces.forEach((piece, i) => {
          const repeated = pieces.some((other, j) => j !== i && other[0] === piece[0] && area(other) >= area(piece)
            && Math.max(0, Math.min(piece[3], other[3]) - Math.max(piece[1], other[1]))
              * Math.max(0, Math.min(piece[4], other[4]) - Math.max(piece[2], other[2])) >= 0.8 * area(piece));
          expect(repeated, `${id}: piece ${i + 1} is drawn twice`).toBe(false);
        });
      }
    }
    for (const [path, width, height] of file.previews ?? []) {
      expect(path.startsWith('/exam-figures/markbank-sheets/')).toBe(true);
      expect(width > 0 && height > 0).toBe(true);
      // A sparse checkout leaves public/exam-figures out; the full checkout the checks run on has it.
      if (existsSync(join(SHEETS, 'exam-figures', 'markbank-sheets'))) expect(existsSync(join(SHEETS, path)), path).toBe(true);
    }
  });

  test('every entry names a real source of its card', () => {
    expect(found.badEntries).toEqual([]);
  });

  test.each(subjectsOnDisk)('%s: the cuts were measured from the cards as they are now', subject => {
    const file = files.get(subject)!;
    // A difference: a card with a cut changed its reference, its paper or its attached pages.
    // Rebuild: python3 scripts/markbank/pictures/build.py --subject <subject>
    expect(file.meta.receipt).toBe(receiptFor(found.measuredFrom.get(subject) ?? new Map(), file));
  });

  test('a cut changes only where a printed source is drawn: never an id, a concept, words or marks', () => {
    expect(found.changed).toEqual([]);
  });

  test('nothing from a marking scheme is drawn on a card before the reveal', () => {
    expect(found.scheme).toEqual([]);
  });

  test('every choice read off the paper by hand names a real card', () => {
    const choices = readJson<Record<string, { why?: string; contextOnly?: boolean }>>(join(TOOLS, 'page-choices.json'));
    const onPaper = new Set([...files.values()].flatMap(file => file.printedWords ?? []));
    const all = new Set([...found.seen.values()].flatMap(ids => [...ids]));
    for (const [id, choice] of Object.entries(choices)) {
      if (id.startsWith('_')) continue;
      expect(all.has(id), id).toBe(true);
      expect((choice.why ?? '').length, id).toBeGreaterThan(10);
      if (choice.contextOnly) expect(onPaper.has(id), id).toBe(false);
    }
  });
});

describe('Mark Bank: the cuts checked against the papers', () => {
  // scripts/markbank/pictures/verify.py reads every cut on the printed page itself (it needs the paper corpus, so it
  // runs where the papers are) and writes verify-receipt.json. The receipt names the files it read.
  const receipt = readJson<{ files: Record<string, string>; neighbours: Record<string, string>; unreadable: Record<string, string>;
    furniture: Record<string, string>; lead_ins: Record<string, string> }>(join(TOOLS, 'verify-receipt.json'));
  // Cuts the paper check flags that were looked at and are right, each with why.
  const reviewed = readJson<{ cards: Record<string, string> }>(join(TOOLS, 'verify-reviewed.json')).cards;

  test('the check was run on the cut files as they are now', () => {
    const now = Object.fromEntries(subjectsOnDisk.map(subject => [subject, createHash('sha256').update(readFileSync(join(PICTURES, `${subject}.json`))).digest('hex').slice(0, 16)]));
    // A difference: run python3 scripts/markbank/pictures/verify.py after rebuilding the cuts.
    expect(receipt.files).toEqual(now);
  });

  test('no cut shows a neighbouring question, and every cut stands on a page that exists', () => {
    expect(Object.keys(receipt.neighbours).filter(id => !(id in reviewed))).toEqual([]);
    expect(Object.keys(reviewed).filter(id => !(id in receipt.neighbours))).toEqual([]);
    for (const why of Object.values(reviewed)) expect(why.length).toBeGreaterThan(20);
    expect(receipt.unreadable).toEqual({});
  });

  test('no cut draws a line printed for the candidate to turn over, or a strip holding only a marks total', () => {
    // "This question continues on the next page." was a strip of its own on 65 cards until 5 December 2026, and
    // "75 marks" on 17 Economics cards until 7 December 2026 (Alex: "yes to removing the thin 75 marks").
    expect(receipt.furniture).toEqual({});
  });

  test('an unlabelled lead-in goes with the part it opens, not with the part before', () => {
    // "Another student carried out this experiment…" printed between part (v) and part (vi) (2021 Physics HL Q2): the
    // labels alone give it to part (v). question_blocks.lead_in_above finds it; the check reads every cut for it.
    expect(receipt.lead_ins).toEqual({});
  });
});
