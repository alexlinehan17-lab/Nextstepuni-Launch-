/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank — questions a student saves to come back to (Alex, 29 Nov 2026: "Let's not leave this until
 * later, it should be built"; the agreed boards draw a bookmark on the practice card and a "Saved
 * questions" row on the subject home).
 *
 * Kept exactly as Paper Trail keeps its saved papers (PaperTrail/recentsStore.ts): localStorage, per
 * student, on this device, so it works offline and asks nothing new of the server. One list per deck
 * (subject and level, MarkBank.tsx's deckId), so a second subject's saved questions are its own. An entry
 * is only the card's id and when it was saved; the card itself is looked up in the deck when shown, so a
 * saved id the bank no longer holds is simply not listed.
 */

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

/** Save the question, or unsave it if it is saved. Returns the NEW state (true = now saved). */
export function toggleSavedQuestion(uid: string | undefined, deckId: string, cardId: string, now: number): boolean {
  const list = readList(uid, deckId);
  if (list.some(entry => entry.id === cardId)) {
    writeList(uid, deckId, list.filter(entry => entry.id !== cardId));
    return false;
  }
  writeList(uid, deckId, [{ id: cardId, at: now }, ...list]);
  return true;
}
