/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Where the key date calendar keeps its items: the Firestore collection
 * `adminCalendar`, which firestore.rules opens to the platform admin alone
 * (read and write) and to nobody else. One document per item. The loader
 * (scripts/load-key-dates.mjs) writes an item's own facts; the app writes only
 * what the admin does to it (done, removed, renamed, a day, "do this week") and
 * the items the admin adds.
 *
 * The screen talks to a `KeyDateStore`, so its dev harness can hand it a store
 * that lives in memory and never touches Firestore.
 */
import { collection, deleteField, doc, getDocs, setDoc } from 'firebase/firestore';
import { db } from '../firebase';
import type { KeyDateChange, KeyDateItem } from './keyDateCalendar';

export const KEY_DATE_COLLECTION = 'adminCalendar';

export interface KeyDateStore {
  load(): Promise<KeyDateItem[]>;
  /** Change what the admin may change on one item; null clears a field. */
  change(id: string, change: KeyDateChange): Promise<void>;
  add(item: KeyDateItem): Promise<void>;
}

export const firestoreKeyDateStore: KeyDateStore = {
  async load() {
    const snapshot = await getDocs(collection(db, KEY_DATE_COLLECTION));
    return snapshot.docs
      .map(entry => ({ ...(entry.data() as Omit<KeyDateItem, 'id'>), id: entry.id }))
      .filter(item => typeof item.month === 'string' && typeof item.title === 'string');
  },
  // The two writes hand back the write itself and never wait for it: offline it does not settle until the
  // connection returns, and the screen has already shown the change (utils/firestoreWrite.ts).
  change(id, change) {
    const fields: Record<string, unknown> = {};
    for (const [key, value] of Object.entries(change)) fields[key] = value === null ? deleteField() : value;
    return setDoc(doc(db, KEY_DATE_COLLECTION, id), fields, { merge: true });
  },
  add(item) {
    const { id, ...fields } = item;
    return setDoc(doc(db, KEY_DATE_COLLECTION, id), fields);
  },
};

/** The same change, applied to the copy the screen holds. */
export function applyChange(item: KeyDateItem, change: KeyDateChange): KeyDateItem {
  const next: KeyDateItem = { ...item };
  for (const [key, value] of Object.entries(change) as [keyof KeyDateChange, unknown][]) {
    if (value === null) delete next[key];
    else (next as unknown as Record<string, unknown>)[key] = value;
  }
  return next;
}

/** A store that lives in memory (the dev harness and the tests). */
export function memoryKeyDateStore(seed: KeyDateItem[]): KeyDateStore {
  let items = seed.map(item => ({ ...item }));
  return {
    async load() { return items.map(item => ({ ...item })); },
    async change(id, change) { items = items.map(item => (item.id === id ? applyChange(item, change) : item)); },
    async add(item) { items = [...items, { ...item }]; },
  };
}
