// The bank-wide count: cards whose words point at a printed picture or table the student cannot see on the card.
//   node scripts/markbank/pictures/measure.mjs <runtime.json> [--samples N] [--subject id] [--out file.json]
import { readFileSync, writeFileSync } from 'node:fs';
import { pictureFault, readingBehindButton, readWords, showsBeforeAnswer } from './pointsAt.mjs';

const args = process.argv.slice(2);
const opt = name => { const i = args.indexOf(name); return i < 0 ? null : args[i + 1]; };
const decks = JSON.parse(readFileSync(args[0], 'utf8'));
const only = opt('--subject');
const samples = Number(opt('--samples') ?? 0);
const rows = [];
const shown = [];          // cards that already put a picture or their printed question in front of the student
const bySubject = {};
let total = 0;
for (const deck of decks) {
  if (only && deck.subjectId !== only) continue;
  const tally = bySubject[deck.subjectId] ??= { cards: 0, nothing: 0, button: 0, buttonPicture: 0, buttonTable: 0, reading: 0 };
  for (const card of deck.cards) {
    total += 1; tally.cards += 1;
    const f = pictureFault(card);
    const shows = showsBeforeAnswer(card);
    if (shows.printedQuestion || shows.picture || shows.onCard.length) shown.push(card.id);
    if (f) {
      tally[f.fault] += 1;
      if (f.fault === 'button') tally[f.kind === 'table' ? 'buttonTable' : 'buttonPicture'] += 1;
      rows.push({ id: card.id, subject: deck.subjectId, level: deck.level, fault: f.fault, kind: f.kind, why: f.why, match: f.points[0]?.match ?? '', text: readWords(card).replace(/\s+/g, ' ').slice(0, 260) });
    } else if (readingBehindButton(card)) tally.reading += 1;
  }
}
const sum = key => Object.values(bySubject).reduce((n, t) => n + t[key], 0);
console.log(`cards ${total} | nothing attached ${sum('nothing')} | behind a button ${sum('button')} (picture ${sum('buttonPicture')}, table ${sum('buttonTable')}) | reading behind a button (apart) ${sum('reading')}`);
for (const [subject, t] of Object.entries(bySubject).sort((a, b) => (b[1].button + b[1].nothing) - (a[1].button + a[1].nothing))) {
  if (t.button + t.nothing + t.reading === 0) continue;
  console.log(`${subject.padEnd(34)} cards ${String(t.cards).padStart(5)}  nothing ${String(t.nothing).padStart(4)}  button ${String(t.button).padStart(5)} (pic ${t.buttonPicture}, table ${t.buttonTable})  reading ${t.reading}`);
}
if (samples) {
  const seen = {};
  let seed = 20261204;
  const rand = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  for (const row of [...rows].sort(() => rand() - 0.5)) {
    const key = `${row.subject}/${row.fault}`;
    if ((seen[key] ??= 0) >= samples) continue;
    seen[key] += 1;
    console.log(`\n[${row.subject} ${row.fault} ${row.kind}: ${row.why}] ${row.id}\n   «${row.match}»  ${row.text}`);
  }
}
if (opt('--out')) writeFileSync(opt('--out'), JSON.stringify({ total, bySubject, rows, shown }));
