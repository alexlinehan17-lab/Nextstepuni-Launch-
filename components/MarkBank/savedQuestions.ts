/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank — questions a student saves to come back to (Alex, 29 Nov 2026: "Let's not leave this until
 * later, it should be built"; the agreed boards draw a bookmark on the practice card and a "Saved
 * questions" row on the subject home).
 *
 * Kept as Paper Trail keeps its saved papers (PaperTrail/recentsStore.ts): localStorage, per student, so
 * it works offline; and, since 29 Nov 2026 (Alex: "Should stay in the account, not necessarily the
 * device"), written through to the student's account and joined with it when the bank opens
 * (utils/accountSaved.ts), so the list follows the student to another device. One list per deck
 * (subject and level, MarkBank.tsx's deckId), so a second subject's saved questions are its own. An entry
 * is only the card's id and when it was saved; the card itself is looked up in the deck when shown, so a
 * saved id the bank no longer holds is simply not listed.
 */
import { noteChange, readRemoved, reconcileSaved, writeMarks, writeRemoved, type SavedMarks } from '../../utils/accountSaved';

/** One saved question: its card id and when it was saved (epoch ms). */
export interface SavedQuestion { id: string; at: number }

const PREFIX = 'mb:saved:';
const storageKey = (uid: string | undefined, deckId: string) => `${PREFIX}${uid || 'anon'}:${deckId}`;

const readList = (uid: string | undefined, deckId: string): SavedQuestion[] => {
  try {
    const raw = localStorage.getItem(storageKey(uid, deckId));
    if (!raw) return [];
    const list = JSON.parse(raw) as SavedQuestion[];
    if (!Array.isArray(list)) return [];
    return list.filter(entry => entry && typeof entry.id === 'string' && Number.isFinite(entry.at));
  } catch {
    return [];
  }
};

const writeList = (uid: string | undefined, deckId: string, list: SavedQuestion[]) => {
  try {
    localStorage.setItem(storageKey(uid, deckId), JSON.stringify(list));
  } catch {
    /* quota / private mode — degrade silently, as saved papers do */
  }
};

/** This deck's saved questions, most recently saved first. */
export const listSavedQuestions = (uid: string | undefined, deckId: string): SavedQuestion[] => readList(uid, deckId);

export const isQuestionSaved = (uid: string | undefined, deckId: string, cardId: string): boolean =>
  readList(uid, deckId).some(entry => entry.id === cardId);

/** Save the question, or unsave it if it is saved. Returns the NEW state (true = now saved). The device
 *  copy changes at once; the account copy is written after it, quietly (a failure leaves the device's). */
export function toggleSavedQuestion(uid: string | undefined, deckId: string, cardId: string, now: number): boolean {
  const list = readList(uid, deckId);
  const on = !list.some(entry => entry.id === cardId);
  writeList(uid, deckId, on ? [{ id: cardId, at: now }, ...list] : list.filter(entry => entry.id !== cardId));
  noteChange('questions', uid, deckId, cardId, on, now);
  void writeMarks('questions', uid, deckId, { [cardId]: { on, at: now } });
  return on;
}

/** This device's list as marks: what is saved, and what was removed here and when. */
function localMarks(uid: string | undefined, deckId: string): SavedMarks {
  const marks: SavedMarks = {};
  for (const [id, at] of Object.entries(readRemoved('questions', uid, deckId))) marks[id] = { on: false, at };
  for (const entry of readList(uid, deckId)) marks[entry.id] = { on: true, at: entry.at };
  return marks;
}

function writeLocalMarks(uid: string | undefined, deckId: string, marks: SavedMarks) {
  const entries = Object.entries(marks);
  writeList(uid, deckId, entries.filter(([, mark]) => mark.on).map(([id, mark]) => ({ id, at: mark.at })).sort((a, b) => b.at - a.at));
  writeRemoved('questions', uid, deckId, Object.fromEntries(entries.filter(([, mark]) => !mark.on).map(([id, mark]) => [id, mark.at])));
}

/** Join this deck's list with the account's (when the bank opens). Resolves to the joined list, most
 *  recently saved first, or null when there is no account copy to join (demo, guest, offline). */
export async function syncSavedQuestions(uid: string | undefined, deckId: string): Promise<SavedQuestion[] | null> {
  const joined = await reconcileSaved('questions', uid, deckId, () => localMarks(uid, deckId), marks => writeLocalMarks(uid, deckId, marks));
  return joined ? readList(uid, deckId) : null;
}
