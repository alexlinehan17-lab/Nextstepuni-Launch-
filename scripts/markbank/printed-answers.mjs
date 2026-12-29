/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Show the scheme answer before its marks. Keep the original paper ledgers
 * intact. Each review cites the scheme and page(s). An answer is either a
 * [start, end) slice of the existing note or a checked transcription, for
 * instance when the printed columns have to be read separately.
 */
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';

function sourceRows(rows) {
  return rows.map(row => [row.id, row.verbatim, row.contextNote, row.printedAnswer]);
}

function sourceHash(card) {
  const sources = [sourceRows(card.rows), ...(card.answerVariants ?? []).map(
    variant => [variant.id, sourceRows(variant.rows)],
  )];
  return createHash('sha256').update(JSON.stringify(sources)).digest('hex');
}

function placeAnswers(id, rows, changes) {
  for (const [key, change] of Object.entries(changes)) {
    const row = rows.find(item => item.id === key);
    if (!row || row.printedAnswer != null) throw new Error(`Recheck printed answer on ${id} / ${key}`);
    const { answer, note, label } = change;
    if (Array.isArray(answer)) {
      const [start, end] = answer;
      if (answer.length !== 2 || !answer.every(Number.isInteger) || start < 0 || start >= end
          || !row.contextNote || end > row.contextNote.length) {
        throw new Error(`Invalid answer boundary on ${id} / ${key}`);
      }
      row.printedAnswer = row.contextNote.slice(start, end);
    } else if (answer != null) {
      row.printedAnswer = answer;
    }
    if (label != null) row.verbatim = label;
    if (note != null) row.contextNote = note;
    else delete row.contextNote;
    if (change.noteFirst === true) {
      if (!row.contextNote || !row.printedAnswer) throw new Error(`Incomplete qualification on ${id} / ${key}`);
      row.noteBeforeAnswer = true;
    }
    for (const text of [row.verbatim, row.printedAnswer, row.contextNote]) {
      if (text !== undefined && (typeof text !== 'string' || !text.trim())) {
        throw new Error(`Empty printed text on ${id} / ${key}`);
      }
    }
  }
}

export function applyPrintedAnswers(subject, cards) {
  if (!/^[a-z0-9-]+$/.test(subject)) return;
  const file = new URL(`./printed-answers/${subject}.json`, import.meta.url);
  if (!existsSync(file)) return;
  const { schemes, reviews } = JSON.parse(readFileSync(file, 'utf8'));
  const byId = new Map(cards.map(card => [card.id, card]));
  for (const [id, review] of Object.entries(reviews)) {
    const card = byId.get(id);
    if (!card || !schemes[review.scheme] || !review.pages.length
        || review.pages.some(page => !Number.isInteger(page) || page <= 0)
        || sourceHash(card) !== review.before) {
      throw new Error(`Recheck the scheme and answer text for ${id}`);
    }
    placeAnswers(id, card.rows, review.rows);
    for (const [key, changes] of Object.entries(review.variants ?? {})) {
      const variant = card.answerVariants?.find(item => item.id === key);
      if (!variant) throw new Error(`Missing answer variant ${id} / ${key}`);
      placeAnswers(id, variant.rows, changes);
    }
  }
}
