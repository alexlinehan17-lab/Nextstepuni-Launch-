/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * ONE-OFF LOADER: puts the key dates into the admin's calendar
 * (Firestore collection `adminCalendar`; the screen is components/AdminKeyDateCalendar.tsx).
 *
 * WHY A LOADER AND NOT A FILE IN THE APP
 *   The key dates are private plans. They are kept out of this repository and
 *   out of the app's code, so nobody but the admin can ever download them. The
 *   list lives in a file on the admin's own computer; this script copies it
 *   into the one collection that only the admin can read (firestore.rules,
 *   `match /adminCalendar/{itemId}`).
 *
 * WHAT IT DOES
 *   For every item in the file it writes the loaded fields only: month, day,
 *   endDay, endMonth, title, category, source, note. It merges, so what the
 *   admin has done in the app is never touched: a tick (done, doneAt), a
 *   removed item (hidden), their own name or day for it (customTitle,
 *   customDay) and "do this week" (thisWeek) all stay as they are.
 *   A loaded field the file no longer has (a day taken off, say) is deleted.
 *   It never deletes a document. One that is in the collection but not in the
 *   file is listed, and left alone.
 *   Safe to run again: a second run with the same file changes nothing.
 *
 * USAGE
 *   Dry run (the default: reports, writes nothing):
 *     GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json \
 *       node scripts/load-key-dates.mjs /path/to/items.json
 *
 *   Apply:
 *     GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json \
 *       node scripts/load-key-dates.mjs /path/to/items.json --apply
 *
 *   With FIRESTORE_EMULATOR_HOST set it talks to the emulator and needs no
 *   credentials.
 *
 * Requires firebase-admin (available under functions/node_modules).
 */

import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const COLLECTION = 'adminCalendar';
const PROJECT_ID = 'nextstepuni-app';
/** The calendar's range: January 2027 to September 2028. */
const FIRST_MONTH = '2027-01';
const LAST_MONTH = '2028-09';
const REQUIRED = ['month', 'title', 'category', 'source'];
const OPTIONAL = ['day', 'endDay', 'endMonth', 'note'];
const LOADED = [...REQUIRED, ...OPTIONAL];

const daysIn = month => { const [y, m] = month.split('-').map(Number); return new Date(y, m, 0).getDate(); };
const isMonth = value => typeof value === 'string' && /^\d{4}-(0[1-9]|1[0-2])$/.test(value)
  && value >= FIRST_MONTH && value <= LAST_MONTH;
const isText = value => typeof value === 'string' && value.trim().length > 0;

/** Every fault in the file, so a bad file is refused whole and nothing half-loads. */
export function faultsIn(items) {
  if (!Array.isArray(items)) return ['The file must hold a list of items.'];
  const faults = [];
  const seen = new Set();
  items.forEach((item, index) => {
    const name = item && typeof item.id === 'string' ? item.id : `item ${index + 1}`;
    const fault = text => faults.push(`${name}: ${text}`);
    if (!item || typeof item !== 'object') { fault('is not an item'); return; }
    if (typeof item.id !== 'string' || !/^kd-\d{3}$/.test(item.id)) fault('its id must look like kd-001');
    else if (seen.has(item.id)) fault('its id is used twice');
    else seen.add(item.id);
    for (const key of Object.keys(item)) if (key !== 'id' && !LOADED.includes(key)) fault(`has a field the calendar does not load: ${key}`);
    if (!isMonth(item.month)) fault(`its month must be YYYY-MM between ${FIRST_MONTH} and ${LAST_MONTH}`);
    for (const key of ['title', 'category', 'source']) if (!isText(item[key])) fault(`it needs a ${key}`);
    if (item.note !== undefined && !isText(item.note)) fault('its note is empty');
    if (item.endMonth !== undefined && (!isMonth(item.endMonth) || !isMonth(item.month) || item.endMonth <= item.month)) {
      fault('its endMonth must be a later month in the range');
    }
    const dayOk = (value, month) => Number.isInteger(value) && value >= 1 && isMonth(month) && value <= daysIn(month);
    if (item.day !== undefined && !dayOk(item.day, item.month)) fault('its day is not a day of its month');
    if (item.endDay !== undefined) {
      if (item.day === undefined) fault('it has a last day but no first day');
      else if (!dayOk(item.endDay, item.endMonth ?? item.month)) fault('its endDay is not a day of its last month');
      else if (item.endMonth === undefined && item.endDay <= item.day) fault('its endDay must come after its day');
    }
    if (item.endMonth !== undefined && item.day !== undefined && item.endDay === undefined) fault('it runs to a later month, so it needs an endDay');
  });
  return faults;
}

/** The loaded fields as the file gives them, and the ones the file leaves out. */
function loadedFields(item) {
  const fields = {};
  const absent = [];
  for (const key of LOADED) {
    if (item[key] === undefined) absent.push(key);
    else fields[key] = typeof item[key] === 'string' ? item[key].trim() : item[key];
  }
  return { fields, absent };
}

/**
 * What a load would do, worked out from the file and what is stored (a Map of id to the stored fields).
 * Each write names the fields to set and the loaded fields to take away because the file no longer has
 * them. Fields the admin owns (ticks, removed, new names, chosen days, "do this week") are never named,
 * and nothing stored is ever deleted. No database is touched here, so the tests can run it.
 */
export function planLoad(items, stored) {
  const inFile = new Set(items.map(item => item.id));
  const fresh = [];
  const changed = [];
  let same = 0;
  for (const item of items) {
    const { fields, absent } = loadedFields(item);
    const now = stored.get(item.id);
    if (!now) { fresh.push({ id: item.id, set: fields, remove: [] }); continue; }
    const differs = Object.entries(fields).some(([key, value]) => now[key] !== value);
    const stale = absent.filter(key => now[key] !== undefined);
    if (!differs && !stale.length) { same += 1; continue; }
    changed.push({ id: item.id, set: fields, remove: stale });
  }
  const notInFile = [...stored.entries()].filter(([id]) => !inFile.has(id));
  const addedInApp = notInFile.filter(([, data]) => data.added === true).length;
  const others = notInFile.filter(([, data]) => data.added !== true).map(([id]) => id);
  return { fresh, changed, same, addedInApp, others };
}

async function main() {
  const args = process.argv.slice(2);
  const APPLY = args.includes('--apply');
  const file = args.find(arg => !arg.startsWith('--'));
  if (!file) {
    console.error('Give the path of the items file: node scripts/load-key-dates.mjs /path/to/items.json [--apply]');
    process.exit(2);
  }
  const items = JSON.parse(readFileSync(file, 'utf8'));
  const faults = faultsIn(items);
  if (faults.length) {
    console.error(`The file has ${faults.length} fault${faults.length === 1 ? '' : 's'}; nothing was written.`);
    for (const fault of faults.slice(0, 40)) console.error(`  ${fault}`);
    process.exit(1);
  }

  // firebase-admin lives with the Cloud Functions, not with the web app.
  const require = createRequire(new URL('../functions/', import.meta.url));
  let admin;
  try {
    admin = { app: require('firebase-admin/app'), firestore: require('firebase-admin/firestore') };
  } catch {
    console.error('firebase-admin was not found. Run "npm install" in functions/ first.');
    process.exit(2);
  }
  const emulator = !!process.env.FIRESTORE_EMULATOR_HOST;
  admin.app.initializeApp(emulator ? { projectId: PROJECT_ID }
    : { credential: admin.app.applicationDefault(), projectId: PROJECT_ID });
  const db = admin.firestore.getFirestore();
  const { FieldValue } = admin.firestore;

  const snapshot = await db.collection(COLLECTION).get();
  const stored = new Map(snapshot.docs.map(entry => [entry.id, entry.data()]));
  const { fresh, changed, same, addedInApp, others } = planLoad(items, stored);

  console.log(`${emulator ? 'Emulator' : `Project ${PROJECT_ID}`}, collection ${COLLECTION}: ${stored.size} stored, ${items.length} in the file.`);
  console.log(`  new: ${fresh.length}   changed: ${changed.length}   already the same: ${same}`);
  if (changed.length) console.log(`  changed ids: ${changed.map(entry => entry.id).join(', ')}`);
  console.log(`  added in the app, left alone: ${addedInApp}`);
  if (others.length) console.log(`  stored but not in the file, left alone: ${others.join(', ')}`);

  const writes = [...fresh, ...changed];
  if (!APPLY) {
    console.log('\nNothing was written. Run again with --apply to write.');
    return;
  }
  for (let start = 0; start < writes.length; start += 400) {
    const batch = db.batch();
    for (const { id, set, remove } of writes.slice(start, start + 400)) {
      const write = { ...set };
      for (const key of remove) write[key] = FieldValue.delete();
      batch.set(db.collection(COLLECTION).doc(id), write, { merge: true });
    }
    await batch.commit();
  }
  console.log(`\nWrote ${writes.length} item${writes.length === 1 ? '' : 's'}.`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch(error => { console.error(error instanceof Error ? error.message : error); process.exit(1); });
}
