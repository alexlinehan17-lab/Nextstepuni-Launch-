/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail — local recents + pinned papers (quality-of-life wave).
 *
 * localStorage, per uid, so the rails work offline and never depend on a
 * Firestore round-trip. Entries carry only the paper's identity (the composite
 * recentKey pieces) + a display label; the live PaperItem is re-resolved from
 * PAPER_TRAIL_INDEX at open time, so stored data can never go stale against a
 * re-generated index.
 *
 * Pure functions over storage — unit-tested in test/ptRecentsStore.test.ts.
 *
 * Saved (pinned) papers also belong to the account (Alex, 29 Nov 2026: "Should stay in the account, not
 * necessarily the device"): each pin or unpin is written through to the student's account, and the device
 * list is joined with the account's when Paper Trail opens (syncPins; utils/accountSaved.ts). The device
 * list stays the working copy. Recents stay on the device.
 */

import { type PaperLang, type PaperLevel } from '../../types/paperTrail';
import { noteChange, readRemoved, reconcileSaved, writeMarks, writeRemoved, type SavedMark, type SavedMarks } from '../../utils/accountSaved';

/** Identity + display info for one opened/pinned paper. */
export interface PaperRef {
  /** Composite recentKey: `${subjectId}|${year}|${level}|${lang}|${fileid}`. */
  key: string;
  subjectId: string;
  year: number;
  level: PaperLevel;
  lang: PaperLang;
  fileid: string;
  /** Human label, e.g. "Paper One". */
  label: string;
  /** Which side was open when recorded (recents only; pins default 'paper'). */
  kind: 'paper' | 'scheme';
  /** Epoch ms — last opened (recents) / pinned (pins). */
  at: number;
}

const RECENTS_PREFIX = 'nsu-pt-recents:';
const PINS_PREFIX = 'nsu-pt-pins:';

export const MAX_RECENTS = 6;
export const MAX_PINS = 12;

const storageKey = (prefix: string, uid?: string) => prefix + (uid || 'anon');

const readList = (prefix: string, uid?: string): PaperRef[] => {
  try {
    const raw = localStorage.getItem(storageKey(prefix, uid));
    if (!raw) return [];
    const list = JSON.parse(raw) as PaperRef[];
    if (!Array.isArray(list)) return [];
    return list.filter(
      r =>
        r &&
        typeof r.key === 'string' &&
        typeof r.subjectId === 'string' &&
        typeof r.fileid === 'string' &&
        typeof r.label === 'string' &&
        Number.isFinite(r.year),
    );
  } catch {
    return [];
  }
};

const writeList = (prefix: string, uid: string | undefined, list: PaperRef[]) => {
  try {
    localStorage.setItem(storageKey(prefix, uid), JSON.stringify(list));
  } catch {
    /* quota / private mode — degrade silently */
  }
};

/** Recents, newest first (≤ MAX_RECENTS). */
export const listRecentOpens = (uid?: string): PaperRef[] => readList(RECENTS_PREFIX, uid);

/** Record that a paper was actually opened in the viewer. Dedupes by key,
 *  newest first, capped. */
export function recordRecentOpen(
  uid: string | undefined,
  entry: Omit<PaperRef, 'at'>,
  now: number,
): PaperRef[] {
  const next = [
    { ...entry, at: now },
    ...readList(RECENTS_PREFIX, uid).filter(r => r.key !== entry.key),
  ].slice(0, MAX_RECENTS);
  writeList(RECENTS_PREFIX, uid, next);
  return next;
}

/** Pinned papers, most recently pinned first (≤ MAX_PINS). */
export const listPins = (uid?: string): PaperRef[] => readList(PINS_PREFIX, uid);

export const isPinned = (uid: string | undefined, key: string): boolean =>
  readList(PINS_PREFIX, uid).some(r => r.key === key);

/** Saved papers are one list per account (not per subject). */
const PIN_SCOPE = 'all';

/** A pin as the account keeps it: the paper's identity and label, and when it was pinned. */
const pinMark = (r: PaperRef): SavedMark => ({ on: true, at: r.at, subjectId: r.subjectId, year: r.year, level: r.level, lang: r.lang, fileid: r.fileid, label: r.label });

const pinFrom = (key: string, mark: SavedMark): PaperRef | null =>
  typeof mark.subjectId === 'string' && typeof mark.fileid === 'string' && typeof mark.label === 'string' && Number.isFinite(mark.year)
    ? { key, subjectId: mark.subjectId, year: mark.year as number, level: mark.level as PaperLevel, lang: mark.lang as PaperLang, fileid: mark.fileid, label: mark.label, kind: 'paper', at: mark.at }
    : null;

/** Toggle a paper's pin. Returns the NEW pinned state (true = now pinned). The device list changes at
 *  once; the account copy is written after it, quietly (a failure leaves the device's). */
export function togglePin(
  uid: string | undefined,
  entry: Omit<PaperRef, 'at'>,
  now: number,
): boolean {
  const pins = readList(PINS_PREFIX, uid);
  const on = !pins.some(r => r.key === entry.key);
  writeList(PINS_PREFIX, uid, on ? [{ ...entry, at: now }, ...pins].slice(0, MAX_PINS) : pins.filter(r => r.key !== entry.key));
  noteChange('papers', uid, PIN_SCOPE, entry.key, on, now);
  void writeMarks('papers', uid, PIN_SCOPE, { [entry.key]: on ? pinMark({ ...entry, at: now }) : { on: false, at: now } });
  return on;
}

function localPinMarks(uid: string | undefined): SavedMarks {
  const marks: SavedMarks = {};
  for (const [key, at] of Object.entries(readRemoved('papers', uid, PIN_SCOPE))) marks[key] = { on: false, at };
  for (const r of readList(PINS_PREFIX, uid)) marks[r.key] = pinMark(r);
  return marks;
}

function writeLocalPinMarks(uid: string | undefined, marks: SavedMarks) {
  const entries = Object.entries(marks);
  const pins = entries.filter(([, mark]) => mark.on).map(([key, mark]) => pinFrom(key, mark)).filter((r): r is PaperRef => r !== null);
  writeList(PINS_PREFIX, uid, pins.sort((a, b) => b.at - a.at).slice(0, MAX_PINS));
  writeRemoved('papers', uid, PIN_SCOPE, Object.fromEntries(entries.filter(([, mark]) => !mark.on).map(([key, mark]) => [key, mark.at])));
}

/** Join this device's saved papers with the account's (when Paper Trail opens). Resolves to the joined
 *  list, most recently pinned first, or null when there is no account copy to join (demo, guest, offline). */
export async function syncPins(uid: string | undefined): Promise<PaperRef[] | null> {
  const joined = await reconcileSaved('papers', uid, PIN_SCOPE, () => localPinMarks(uid), marks => writeLocalPinMarks(uid, marks));
  return joined ? readList(PINS_PREFIX, uid) : null;
}
