#!/usr/bin/env node
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The audit's S10 detector, re-run AFTER the screen's filter (package P02, the detector's --after).
 *
 * Reads the detector's hit list (lists/s10.json: every builder-note string a student could see, with
 * its card id, field path and shape) and the card export it was made from, takes each hit's FULL
 * string from that card at that field, applies the app's own studentNote / studentRows
 * (components/MarkBank/studentNotes.ts, the real function, not a port), and prints per shape how
 * many strings still match a hide / plain / relabel shape after the filter (target 0), and that the
 * "keep" line is untouched.
 *
 * Usage (Node 24 runs the TypeScript module directly):
 *   node scripts/markbank/student_notes_after.mjs <s10.json> <cards-export.json>
 */
import { readFileSync } from 'node:fs';
import { NOTE_SHAPES, studentNote, studentRows } from '../../components/MarkBank/studentNotes.ts';

const [hitsFile, cardsFile] = process.argv.slice(2);
if (!hitsFile || !cardsFile) {
  console.error('usage: node scripts/markbank/student_notes_after.mjs <s10.json> <cards-export.json>');
  process.exit(2);
}
const hits = JSON.parse(readFileSync(hitsFile, 'utf8')).list;
const cards = new Map(JSON.parse(readFileSync(cardsFile, 'utf8')).map(card => [card.id, card]));

const at = (object, path) => path.match(/[^.[\]]+|\[\d+\]/g)
  .reduce((value, key) => value?.[key.startsWith('[') ? Number(key.slice(1, -1)) : key], object);

/** What the student sees at this field: a row's note goes through studentRows (the once rule). */
function shown(card, field) {
  const row = field.match(/^(?:answerVariants\[(\d+)\]\.)?rows\[(\d+)\]\.contextNote$/);
  if (row) {
    const rows = row[1] === undefined ? card.rows : card.answerVariants[Number(row[1])].rows;
    return studentRows({ rows, answerLanguageRule: card.answerLanguageRule })[Number(row[2])].contextNote ?? null;
  }
  // rows[].verbatim is the scheme's own words and is never filtered.
  if (/\.verbatim$/.test(field)) return at(card, field);
  return studentNote(at(card, field));
}

const ACTIVE = NOTE_SHAPES.filter(shape => ['hide', 'plain', 'relabel'].includes(shape.action));
const table = new Map();
for (const hit of hits) {
  const card = cards.get(hit.id);
  const before = card && at(card, hit.field);
  const t = table.get(hit.shape) ?? { action: hit.action, cards: new Set(), strings: 0, changed: 0, stillCards: new Set(), still: 0 };
  table.set(hit.shape, t);
  if (typeof before !== 'string') continue;
  t.strings++;
  t.cards.add(hit.id);
  const after = shown(card, hit.field);
  if (after !== before) t.changed++;
  if (after && ACTIVE.some(shape => shape.find.test(after))) { t.still++; t.stillCards.add(hit.id); }
}

const keep = NOTE_SHAPES.find(shape => shape.action === 'keep');
let keepStrings = 0, keepChanged = 0;
for (const card of cards.values()) {
  for (const note of [card.rubric?.markingGuideNote, ...(card.rows ?? []).map(row => row.contextNote)]) {
    if (typeof note !== 'string' || !keep.find.test(note)) continue;
    keepStrings++;
    const line = note.match(/The scheme prints no answer (?:here|for this part)[^.]*\./)[0];
    if (!studentNote(note)?.includes(line)) keepChanged++;
  }
}

const action = name => NOTE_SHAPES.find(shape => shape.shape === name)?.action ?? '?';
console.log('action   cards  strings  changed  still-matching  shape');
for (const shape of NOTE_SHAPES) {
  const t = table.get(shape.shape);
  if (!t) { console.log(`${shape.action.padEnd(8)} ${'0'.padStart(5)} ${'0'.padStart(8)} ${'0'.padStart(8)} ${'0'.padStart(15)}  ${shape.shape}`); continue; }
  console.log(`${action(shape.shape).padEnd(8)} ${String(t.cards.size).padStart(5)} ${String(t.strings).padStart(8)} ${String(t.changed).padStart(8)} ${String(t.still).padStart(15)}  ${shape.shape}`);
}
console.log(`keep line in row notes and marking-guide notes: ${keepStrings} strings, ${keepChanged} no longer show it word for word`);
