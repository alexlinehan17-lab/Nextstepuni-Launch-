// The receipt on each cards/pictures/<subject>.json: a short hash of what its cuts were measured FROM.
//
// A cut says "this box on page 4 of this file is the card's own question". If the card's reference, its paper or
// the pages it attaches change later, the cut may be standing on the wrong part of the page and nothing would say
// so. The build stamps the receipt; test/markBankPicturesOnCard.test.ts works it out again from the cards as they
// are now, and a difference means: rebuild that subject's cuts (never edit them by hand).
//
//   node scripts/markbank/pictures/receipt.mjs --stamp <authored runtime.json> [subject ...]
//
// The words and the marks of a card are deliberately not in the receipt: a spelling correction does not move a
// question on its page. The one exception is a card in the file's printedWords, which shows its printed extract in
// place of its typed words: the build checked that the print holds every word, so a change to the words means
// measuring again, or a new word would be hidden.
import { createHash } from 'node:crypto';
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const sourcesOf = card => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])];

/** What one card's cut was measured from. */
export function cardKey(card, entries, printedWords = false) {
  const sources = entries.map(([index]) => {
    if (index < 0) return 'added';
    const source = sourcesOf(card)[index];
    if (!source) return 'missing';
    return [source.kind, source.sourceFileid ?? '', source.sourceYear ?? '', (source.pages ?? []).join(','), JSON.stringify(source.regions ?? null)].join(';');
  });
  const words = printedWords ? [createHash('sha256').update(`${card.stem ?? ''}\n${card.questionText ?? ''}`).digest('hex').slice(0, 12)] : [];
  return [card.id, card.questionRef ?? '', card.paperFileid ?? '', card.year ?? '', ...sources, ...words].join('|');
}

/** The receipt for one subject file, from that subject's cards before cuts (id -> card). */
export function receiptFor(cardsById, file) {
  const hash = createHash('sha256');
  const printed = new Set(file.printedWords ?? []);
  for (const id of Object.keys(file.cards).sort()) {
    const card = cardsById.get(id);
    hash.update(card ? cardKey(card, file.cards[id], printed.has(id)) : `${id}|gone`);
    hash.update('\n');
  }
  return hash.digest('hex').slice(0, 16);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const [flag, runtime, ...only] = process.argv.slice(2);
  if (flag !== '--stamp' || !runtime) {
    console.error('usage: node scripts/markbank/pictures/receipt.mjs --stamp <authored runtime.json> [subject ...]');
    process.exit(2);
  }
  const dir = join(dirname(fileURLToPath(import.meta.url)), '..', '..', '..', 'components', 'MarkBank', 'cards', 'pictures');
  const bySubject = new Map();
  for (const deck of JSON.parse(readFileSync(runtime, 'utf8'))) {
    const cards = bySubject.get(deck.subjectId) ?? new Map();
    for (const card of deck.cards) cards.set(card.id, card);
    bySubject.set(deck.subjectId, cards);
  }
  let stamped = 0;
  for (const name of readdirSync(dir).filter(f => f.endsWith('.json')).sort()) {
    const subject = name.slice(0, -5);
    if (only.length && !only.includes(subject)) continue;
    const path = join(dir, name);
    const file = JSON.parse(readFileSync(path, 'utf8'));
    file.meta = { ...file.meta, receipt: receiptFor(bySubject.get(subject) ?? new Map(), file) };
    writeFileSync(path, JSON.stringify(file));
    stamped += 1;
  }
  console.log(JSON.stringify({ stamped }));
}
