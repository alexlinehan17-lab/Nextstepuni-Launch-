/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The Journey Points trigger (functions/src/journeyLedger.ts), run for real against
 * a database held in memory. The stand-in database refuses `undefined` exactly as
 * the server's does, which is what cost five students 31 events up to 22 December
 * 2026; the rules, the trigger and its transactions are the real ones.
 */
import { beforeEach, describe, expect, it, vi } from 'vitest';

// Resolve the same Admin SDK copy as the deployed functions, which install their
// dependencies separately from the web app (as test/paperIslandAuth.test.ts does).
const sdk = await vi.hoisted(async () => {
  const { createRequire } = await import('node:module');
  const { dirname, resolve } = await import('node:path');
  const require = createRequire(resolve(process.cwd(), 'functions/package.json'));
  const adminRoot = resolve(dirname(require.resolve('firebase-admin')), '..');
  const admin = require(resolve(adminRoot, 'package.json'));

  class Stamp {
    constructor(readonly ms: number) {}
    toMillis() { return this.ms; }
  }
  class Increment {
    constructor(readonly by: number) {}
  }
  type Data = Record<string, unknown>;
  const docs = new Map<string, { data: Data; createMs: number }>();
  const clock = { ms: 0 };

  const copy = (value: unknown): unknown => {
    if (value instanceof Stamp || value instanceof Increment) return value;
    if (Array.isArray(value)) return value.map(copy);
    if (value && typeof value === 'object') return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, copy(v)]));
    return value;
  };
  /** The Admin SDK's own refusal, word for word. */
  const refuse = (value: unknown, path = ''): void => {
    if (!value || typeof value !== 'object' || value instanceof Stamp || value instanceof Increment) return;
    for (const [key, inner] of Object.entries(value)) {
      const here = path ? `${path}.${key}` : key;
      if (inner === undefined) {
        throw new Error(`Value for argument "data" is not a valid Firestore document. Cannot use "undefined" as a Firestore value (found in field "${here}").`);
      }
      refuse(inner, here);
    }
  };
  const snapshot = (path: string) => {
    const stored = docs.get(path);
    return {
      id: path.slice(path.lastIndexOf('/') + 1),
      exists: Boolean(stored),
      data: () => (stored ? (copy(stored.data) as Data) : undefined),
      createTime: new Stamp(stored?.createMs ?? 0),
      ref: reference(path),
    };
  };
  const reference = (path: string) => ({
    path,
    get: async () => snapshot(path),
    delete: async () => { docs.delete(path); },
  });
  const write = (path: string, data: Data, merge: boolean) => {
    const stored = docs.get(path);
    docs.set(path, { data: copy(merge && stored ? { ...stored.data, ...data } : data) as Data, createMs: stored?.createMs ?? clock.ms });
  };
  const update = (path: string, data: Data) => {
    const stored = docs.get(path);
    if (!stored) throw new Error(`NOT_FOUND: ${path}`);
    for (const [field, value] of Object.entries(data)) {
      const keys = field.split('.');
      let target = stored.data;
      for (const key of keys.slice(0, -1)) {
        if (!target[key] || typeof target[key] !== 'object') target[key] = {};
        target = target[key] as Data;
      }
      const last = keys[keys.length - 1];
      target[last] = value instanceof Increment ? (typeof target[last] === 'number' ? (target[last] as number) : 0) + value.by : copy(value);
    }
  };
  const query = (parent: string, order?: { field: string; desc: boolean }, max = Infinity) => ({
    orderBy: (field: string, direction = 'asc') => query(parent, { field, desc: direction === 'desc' }, max),
    limit: (n: number) => query(parent, order, n),
    get: async () => {
      const key = (path: string) => (docs.get(path)?.data[order?.field ?? ''] as { ms?: number } | undefined)?.ms;
      let found = [...docs.keys()].filter((path) => path.startsWith(`${parent}/`) && !path.slice(parent.length + 1).includes('/'));
      // Like the real database, an ordered query leaves out documents without the field.
      if (order) found = found.filter((path) => key(path) !== undefined).sort((a, b) => (key(a)! - key(b)!) * (order.desc ? -1 : 1));
      const list = found.slice(0, max).map(snapshot);
      return { docs: list, size: list.length };
    },
  });
  const db = {
    doc: reference,
    collection: (path: string) => query(path),
    /** Writes land together when the work finishes, or not at all, as in a real transaction. */
    runTransaction: async (work: (tx: unknown) => Promise<void>) => {
      const pending: (() => void)[] = [];
      await work({
        get: (ref: { path: string }) => Promise.resolve(snapshot(ref.path)),
        set: (ref: { path: string }, data: Data, options?: { merge?: boolean }) => { refuse(data); pending.push(() => write(ref.path, data, Boolean(options?.merge))); },
        update: (ref: { path: string }, data: Data) => { refuse(data); pending.push(() => update(ref.path, data)); },
      });
      pending.forEach((apply) => apply());
    },
  };
  return { firestorePath: resolve(adminRoot, admin.exports['./firestore'].import) as string, docs, clock, db, Stamp, Increment };
});
vi.mock(sdk.firestorePath, () => ({
  getFirestore: () => sdk.db,
  FieldValue: { increment: (by: number) => new sdk.Increment(by) },
  Timestamp: { fromMillis: (ms: number) => new sdk.Stamp(ms) },
}));

import { onJourneyEvent } from '../functions/src/journeyLedger';

const MIN = 60_000;
const HOUR = 60 * MIN;
const UID = 'zz-ledger-test';
const noon = (day: string) => Date.parse(`${day}T12:00:00Z`);

type Fields = Record<string, unknown>;
const read = (path: string) => sdk.docs.get(path)?.data as Fields | undefined;
const progress = () => read(`progress/${UID}`) as { pointsData: Record<string, number>; journey?: { cp: Fields } };
const waiting = () => [...sdk.docs.keys()].filter((path) => path.startsWith(`progress/${UID}/journeyEvents/`)).map((path) => path.split('/')[3]).sort();
const ledger = () => [...sdk.docs.entries()]
  .filter(([path]) => path.startsWith(`progress/${UID}/journeyLedger/`))
  .map(([path, doc]) => ({ id: path.split('/')[3], at: (doc.data.at as { ms: number }).ms, jp: doc.data.jp as number, kind: doc.data.kind as string }))
  .sort((a, b) => a.at - b.at);

/** The app (or the server) adds an event at a moment; nothing runs yet. */
function add(ms: number, id: string, kind: string, ref = '', data: Fields = {}, server = false) {
  sdk.docs.set(`progress/${UID}/journeyEvents/${id}`, {
    data: server ? { kind, data, v: 1 } : { kind, ref, data, createdAt: new sdk.Stamp(ms), v: 1 },
    createMs: ms,
  });
}
/** The trigger runs for an event that is in the database. */
async function trigger(id: string) {
  const path = `progress/${UID}/journeyEvents/${id}`;
  const stored = sdk.docs.get(path)!;
  sdk.clock.ms = stored.createMs;
  const snapshot = { data: () => ({ ...stored.data }), ref: sdk.db.doc(path), createTime: new sdk.Stamp(stored.createMs) };
  await onJourneyEvent.run({ data: snapshot, params: { uid: UID, eventId: id } } as unknown as Parameters<typeof onJourneyEvent.run>[0]);
}
const send = async (ms: number, id: string, kind: string, ref = '', data: Fields = {}) => { add(ms, id, kind, ref, data); await trigger(id); };
/** A timed session: the start, then the finish a minute after it ends. `run` false leaves both waiting. */
async function session(startMs: number, minutes: number, run = true) {
  const ref = `ss_${startMs}`;
  const end = startMs + minutes * MIN;
  add(startMs, `start-${startMs}`, 'session-start', ref);
  if (run) await trigger(`start-${startMs}`);
  add(end + MIN, `end-${startMs}`, 'session', ref, { startedAt: startMs, endedAt: end, minutes, planned: minutes, byClock: true });
  if (run) await trigger(`end-${startMs}`);
}

beforeEach(() => {
  sdk.docs.clear();
  sdk.docs.set(`progress/${UID}`, { data: { pointsData: { totalEarned: 1000, totalSpent: 0 }, subjectProfile: { restDays: ['Sunday'] } }, createMs: 0 });
});

describe('the Journey Points trigger', () => {
  it('pays an ordinary session into the ledger and the totals, and clears the event', async () => {
    await session(noon('2026-12-07'), 50);
    expect(ledger().map((line) => [line.kind, line.jp])).toEqual([['session-start', 0], ['session', 70]]);
    expect(progress().pointsData).toMatchObject({ totalEarned: 1070, journeyEarned: 70 });
    expect(read(`progress/${UID}/journey/state`)).toMatchObject({ jt: 70 });
    expect(waiting()).toEqual([]);
  });

  it('saves the first event after a win-back window has closed (the 22 December failure)', async () => {
    for (const day of ['2026-12-07', '2026-12-08', '2026-12-10', '2026-12-11']) await session(noon(day), 20);
    // Wednesday the 9th was missed. Monday the 14th settles the 11th, which closes the window.
    await session(noon('2026-12-14'), 50);
    expect(waiting()).toEqual([]);
    // Four 20-minute days (the third also pays "Streak day 3", 5), then 50 + 20 as planned + 5.
    expect(progress().pointsData.totalEarned).toBe(1000 + 20 + 20 + 25 + 20 + 75);
    expect(progress().journey?.cp).toMatchObject({ day: '2026-12-11', current: 2 });
    expect(Object.keys(progress().journey?.cp ?? {})).not.toContain('broken');
  });

  it('saves a session whose start never reached the server', async () => {
    const start = noon('2026-12-07');
    await send(start + 31 * MIN, 'end-unseen', 'session', 'ss_unseen', { startedAt: start, endedAt: start + 30 * MIN, minutes: 30 });
    expect(ledger().map((line) => line.jp)).toEqual([30]);
    expect(waiting()).toEqual([]);
  });

  it('applies waiting events first, each at the time it was received', async () => {
    await session(noon('2026-12-07'), 20);
    // Two sessions the server refused at the time: both events of each are still waiting.
    await session(noon('2026-12-08'), 50, false);
    await session(noon('2026-12-09'), 30, false);
    expect(waiting()).toHaveLength(4);
    await session(noon('2026-12-10'), 20);
    expect(waiting()).toEqual([]);
    expect(ledger().filter((line) => line.jp > 0).map((line) => [irish(line.at), line.jp])).toEqual([
      // The 9th and 10th also pay the streak's 5 for day 3 and day 4: the replayed days count.
      ['2026-12-07', 20], ['2026-12-08', 70], ['2026-12-09', 45], ['2026-12-10', 25],
    ]);
    expect(progress().pointsData.totalEarned).toBe(1160);
    // The replayed days kept the streak: four days running by the 10th.
    await session(noon('2026-12-13'), 20);
    expect(progress().journey?.cp).toMatchObject({ day: '2026-12-10', current: 4 });
  });

  it('applies waiting events on a replay from the server, and nothing else', async () => {
    await session(noon('2026-12-07'), 20);
    await session(noon('2026-12-08'), 50, false);
    add(noon('2026-12-09'), 'replay-1', 'replay', '', {}, true);
    await trigger('replay-1');
    expect(waiting()).toEqual([]);
    expect(ledger().map((line) => line.kind)).toEqual(['session-start', 'session', 'session-start', 'session']);
    expect(progress().pointsData.totalEarned).toBe(1090);
  });

  it('leaves a waiting event alone once a later one has been applied', async () => {
    await session(noon('2026-12-07'), 20);
    await session(noon('2026-12-16'), 20);
    // Found only now, from the week before: applying it would turn the streak and the week back.
    add(noon('2026-12-09') + HOUR, 'old-end', 'session', 'ss_old', { startedAt: noon('2026-12-09'), endedAt: noon('2026-12-09') + 50 * MIN, minutes: 50 });
    const before = JSON.stringify(read(`progress/${UID}/journey/state`));
    add(noon('2026-12-16') + 3 * HOUR, 'replay-2', 'replay', '', {}, true);
    await trigger('replay-2');
    expect(waiting()).toEqual(['old-end']);
    expect(JSON.stringify(read(`progress/${UID}/journey/state`))).toBe(before);
    expect(progress().pointsData.totalEarned).toBe(1040);
  });

  it('does not replay an event whose own trigger may still be running', async () => {
    const at = noon('2026-12-07');
    add(at, 'start-a', 'session-start', 'ss_a');
    await send(at + 10_000, 'start-b', 'session-start', 'ss_b');
    expect(waiting()).toEqual(['start-a']);
    expect(ledger().map((line) => line.id)).toEqual(['start-b']);
  });

  it('adds a gift as one ledger line and the same points, once, and changes nothing else', async () => {
    await session(noon('2026-12-07'), 20);
    const state = JSON.stringify(read(`progress/${UID}/journey/state`));
    const gift = { jp: 1000, label: 'A thank-you from Nextstepuni' };
    add(noon('2026-12-08'), 'gift-1', 'gift', '', gift, true);
    await trigger('gift-1');
    // Sent again by mistake: the ledger line is already there.
    add(noon('2026-12-08') + HOUR, 'gift-1', 'gift', '', gift, true);
    await trigger('gift-1');
    expect(read(`progress/${UID}/journeyLedger/gift-1`)).toMatchObject({ kind: 'gift', day: '2026-12-08', jp: 1000, spent: 0, lines: [gift] });
    expect(progress().pointsData).toEqual({ totalEarned: 2020, totalSpent: 0, journeyEarned: 20, journeySpent: 0 });
    expect(JSON.stringify(read(`progress/${UID}/journey/state`))).toBe(state);
    expect(waiting()).toEqual([]);
  });

  it('still replays what was waiting before a gift arrived', async () => {
    await session(noon('2026-12-07'), 20);
    await session(noon('2026-12-08'), 50, false);
    add(noon('2026-12-09'), 'gift-2', 'gift', '', { jp: 1000, label: 'A thank-you from Nextstepuni' }, true);
    await trigger('gift-2');
    await session(noon('2026-12-09') + HOUR, 20);
    expect(waiting()).toEqual([]);
    expect(progress().pointsData).toMatchObject({ totalEarned: 1000 + 20 + 70 + 1000 + 25, journeyEarned: 115 });
  });

  it('drops a gift it cannot read, an unknown kind, and an event for an account with no progress', async () => {
    add(noon('2026-12-07'), 'gift-bad', 'gift', '', { jp: 999_999, label: 'Too much' }, true);
    await trigger('gift-bad');
    await send(noon('2026-12-07'), 'bonus-1', 'bonus', '', { jp: 500 });
    expect(ledger()).toEqual([]);
    expect(progress().pointsData.totalEarned).toBe(1000);
    sdk.docs.delete(`progress/${UID}`);
    await send(noon('2026-12-07'), 'start-none', 'session-start', 'ss_none');
    expect([...sdk.docs.keys()]).toEqual([]);
  });
});

function irish(ms: number): string {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Dublin' }).format(ms);
}
