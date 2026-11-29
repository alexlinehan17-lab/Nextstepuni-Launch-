/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Saved questions (Mark Bank) and saved papers (Paper Trail) belong to the account (Alex, 29 Nov 2026:
 * "Should stay in the account, not necessarily the device"): a question saved on a phone is there on the
 * laptop, and after signing in on a new device.
 *
 * Where: the student's own settings document, `settings/{uid}`, under one field, `saved`:
 *   saved.questions.<deckId>.<cardId> = { on, at }
 *   saved.papers.all.<paperKey>       = { on, at, subjectId, year, level, lang, fileid, label }
 * `settings` is the student's private document (firestore.rules: only the student reads or writes it; small
 * UI preferences live there), where `progress` is also read by the school's staff. No rule changes.
 *
 * How, after what this app has been burnt by:
 * - The device copy stays the working copy (the stores' localStorage lists, kept per account, so the next
 *   student on a shared computer never sees them). Every change is made there first, then written through
 *   to the account; the Firestore cache here is memory only, so a write lost to a reload or to being
 *   offline is repaired the next time the list is opened (`reconcileSaved`).
 * - Only this field is written, and only the items that changed, as a merge: never the whole document, so
 *   nothing another screen has just written is wiped (useSettings keeps `saved` out of what it writes).
 * - Each item carries when it last changed; joining two copies keeps, per item, the later change, so an
 *   unsave on one device removes it on the other, and nothing saved anywhere is lost. A removal is kept
 *   as a mark ({ on: false }) so that an older copy cannot bring the item back.
 * - The demo account and a guest have no document: their lists stay on the device alone.
 * - A failed write is quiet (the console only): the student still sees the item saved on this device.
 */
import { doc, getDoc, setDoc } from 'firebase/firestore';
import { awaitWriteOrTimeout } from './firestoreWrite';
import { db } from '../firebase';
import { DEMO_STUDENT_UID } from '../data/devStudent';

export type SavedKind = 'questions' | 'papers';

/** One item's state in a saved list: saved or removed, when that last changed, and (papers) what it is. */
export interface SavedMark {
  on: boolean;
  at: number;
  [field: string]: unknown;
}
export type SavedMarks = Record<string, SavedMark>;

/** Whose lists live in the account: a signed-in student; not the demo account, not a guest. */
export const keepsAccountCopy = (uid: string | undefined): uid is string => Boolean(uid) && uid !== DEMO_STUDENT_UID;

/* ---- removals on this device (per account, per list), so a removal can travel ---- */

const removedKey = (kind: SavedKind, uid: string | undefined, scope: string) => `nsu-saved-removed:${uid || 'anon'}:${kind}:${scope}`;

export function readRemoved(kind: SavedKind, uid: string | undefined, scope: string): Record<string, number> {
  try {
    const raw = localStorage.getItem(removedKey(kind, uid, scope));
    const parsed = raw ? JSON.parse(raw) as Record<string, number> : {};
    return parsed && typeof parsed === 'object' ? Object.fromEntries(Object.entries(parsed).filter(([, at]) => Number.isFinite(at))) : {};
  } catch {
    return {};
  }
}

export function writeRemoved(kind: SavedKind, uid: string | undefined, scope: string, removed: Record<string, number>) {
  try {
    localStorage.setItem(removedKey(kind, uid, scope), JSON.stringify(removed));
  } catch {
    /* quota / private mode: degrade silently, as the lists do */
  }
}

/** Note on this device that an item was saved (clears an older removal) or removed (keeps when). */
export function noteChange(kind: SavedKind, uid: string | undefined, scope: string, id: string, on: boolean, at: number) {
  const removed = readRemoved(kind, uid, scope);
  if (on) delete removed[id];
  else removed[id] = at;
  writeRemoved(kind, uid, scope, removed);
}

/* ---- joining two copies ---- */

const isMark = (value: unknown): value is SavedMark =>
  Boolean(value) && typeof value === 'object' && typeof (value as SavedMark).on === 'boolean' && Number.isFinite((value as SavedMark).at);

export function readMarks(value: unknown): SavedMarks {
  if (!value || typeof value !== 'object') return {};
  return Object.fromEntries(Object.entries(value as Record<string, unknown>).filter((entry): entry is [string, SavedMark] => isMark(entry[1])));
}

/** Per item, the later change wins; on a tie, saved wins (nothing is lost). A winning removal keeps the
 *  item's other fields from the losing side, so the account keeps what the item was. */
export function joinMarks(a: SavedMarks, b: SavedMarks): SavedMarks {
  const out: SavedMarks = { ...b };
  for (const [id, mark] of Object.entries(a)) {
    const other = out[id];
    if (!other || mark.at > other.at || (mark.at === other.at && mark.on && !other.on)) out[id] = { ...other, ...mark };
  }
  return out;
}

const sameMark = (a: SavedMark | undefined, b: SavedMark | undefined) => Boolean(a && b && a.on === b.on && a.at === b.at);

/* ---- the account copy ---- */

const settingsDoc = (uid: string) => doc(db, 'settings', uid);
const fieldFor = (kind: SavedKind, scope: string, marks: SavedMarks) => ({ saved: { [kind]: { [scope]: marks } } });

/** Write these items' marks to the account: a merge of `saved.<kind>.<scope>.<id>` only. Quiet on failure. */
export async function writeMarks(kind: SavedKind, uid: string | undefined, scope: string, marks: SavedMarks): Promise<boolean> {
  if (!keepsAccountCopy(uid) || !Object.keys(marks).length) return false;
  // Never an unbounded await on a Firestore write: offline the promise does not settle (utils/firestoreWrite).
  // A bounded wait is enough here: the device copy already holds the change, and the next open reconciles.
  let write: Promise<unknown>;
  try {
    write = setDoc(settingsDoc(uid), fieldFor(kind, scope, marks), { merge: true });
  } catch (err) {
    console.error('Saved list: the account copy was not updated; this device keeps it.', err);
    return false;
  }
  const outcome = await awaitWriteOrTimeout(write, 'accountSaved.writeMarks');
  return outcome === 'acked';
}

/**
 * Join this device's list with the account's, keep the result on the device, and write back to the account
 * what it lacks or holds older. `readLocal` is called after the account is read, so a change made while the
 * read was pending is joined too; `writeLocal` gets the joined marks. Returns the joined marks, or null when
 * there is no account copy or it cannot be read (offline): the device copy then stands as it is.
 */
export async function reconcileSaved(
  kind: SavedKind,
  uid: string | undefined,
  scope: string,
  readLocal: () => SavedMarks,
  writeLocal: (marks: SavedMarks) => void,
): Promise<SavedMarks | null> {
  if (!keepsAccountCopy(uid)) return null;
  let remote: SavedMarks;
  try {
    const snap = await getDoc(settingsDoc(uid));
    const data = snap.exists() ? snap.data() as { saved?: Record<string, Record<string, unknown>> } : {};
    remote = readMarks(data.saved?.[kind]?.[scope]);
  } catch (err) {
    console.error('Saved list: the account copy could not be read; this device keeps its own.', err);
    return null;
  }
  const joined = joinMarks(readLocal(), remote);
  writeLocal(joined);
  const behind = Object.fromEntries(Object.entries(joined).filter(([id, mark]) => !sameMark(mark, remote[id])));
  await writeMarks(kind, uid, scope, behind);
  return joined;
}
