/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Saved questions and saved papers belong to the account (Alex, 29 Nov 2026: "Should stay in the account,
 * not necessarily the device"). The device list is the working copy, written through to the student's own
 * settings document (only the `saved` field, as a merge) and joined with it when the list is opened.
 *
 * A "device" here is one localStorage: switching device puts the other one's storage in place. The account
 * is an in-memory stand-in for Firestore that merges the way Firestore's setDoc(..., { merge: true }) does.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import type * as Firestore from 'firebase/firestore';
import { DEMO_STUDENT_UID } from '../data/devStudent';
import { listSavedQuestions, syncSavedQuestions, toggleSavedQuestion } from '../components/MarkBank/savedQuestions';
import { listPins, syncPins, togglePin, type PaperRef } from '../components/PaperTrail/recentsStore';
import { useSettings } from '../hooks/useSettings';

type Data = Record<string, unknown>;
const server = vi.hoisted(() => ({
  docs: new Map<string, Record<string, unknown>>(),
  failWrites: false,
  failReads: false,
}));
const mocks = vi.hoisted(() => ({ getDoc: vi.fn(), setDoc: vi.fn() }));

vi.mock('firebase/firestore', async importOriginal => {
  const actual = await importOriginal<typeof Firestore>();
  return { ...actual, doc: (_db: unknown, collection: string, id: string) => `${collection}/${id}`, getDoc: mocks.getDoc, setDoc: mocks.setDoc };
});

const isPlain = (value: unknown): value is Data => Boolean(value) && typeof value === 'object' && !Array.isArray(value);
const clone = <T,>(value: T): T => JSON.parse(JSON.stringify(value)) as T;
function deepMerge(into: Data, from: Data): Data {
  const out: Data = { ...into };
  for (const [key, value] of Object.entries(from)) out[key] = isPlain(value) && isPlain(out[key]) ? deepMerge(out[key] as Data, value) : clone(value);
  return out;
}

const devices = new Map<string, Record<string, string>>();
let onDeviceNow = 'phone';
function switchDevice(name: string) {
  const snapshot: Record<string, string> = {};
  for (let i = 0; i < localStorage.length; i += 1) { const key = localStorage.key(i)!; snapshot[key] = localStorage.getItem(key)!; }
  devices.set(onDeviceNow, snapshot);
  localStorage.clear();
  for (const [key, value] of Object.entries(devices.get(name) ?? {})) localStorage.setItem(key, value);
  onDeviceNow = name;
}
const settled = () => new Promise(resolve => setTimeout(resolve, 0));
const account = (uid: string) => server.docs.get(`settings/${uid}`) as { saved?: Data } | undefined;

const UID = 'student-aoife';
const DECK = 'biology-higher';
const PAPER: Omit<PaperRef, 'at'> = { key: 'biology|2019|higher|ev|LC020ALP000EV', subjectId: 'biology', year: 2019, level: 'higher', lang: 'ev', fileid: 'LC020ALP000EV', label: 'Paper One', kind: 'paper' };

beforeEach(() => {
  server.docs.clear(); server.failWrites = false; server.failReads = false;
  devices.clear(); onDeviceNow = 'phone'; localStorage.clear();
  mocks.getDoc.mockReset().mockImplementation(async (path: string) => {
    if (server.failReads) throw new Error('offline');
    const data = server.docs.get(path);
    return { exists: () => Boolean(data), data: () => clone(data) };
  });
  mocks.setDoc.mockReset().mockImplementation(async (path: string, data: Data, options?: { merge?: boolean }) => {
    if (server.failWrites) throw new Error('offline');
    server.docs.set(path, options?.merge ? deepMerge(server.docs.get(path) ?? {}, data) : clone(data));
  });
  vi.spyOn(console, 'error').mockImplementation(() => {});
});
afterEach(() => { vi.restoreAllMocks(); });

describe('saved questions follow the account', () => {
  it('a question saved on the phone is there on the laptop', async () => {
    toggleSavedQuestion(UID, DECK, 'bio-2019-q1', 1_000);
    await settled();
    switchDevice('laptop');
    expect(listSavedQuestions(UID, DECK)).toEqual([]);
    expect((await syncSavedQuestions(UID, DECK))?.map(entry => entry.id)).toEqual(['bio-2019-q1']);
    expect(listSavedQuestions(UID, DECK)).toEqual([{ id: 'bio-2019-q1', at: 1_000 }]);
  });

  it('writes only its own field, as a merge, and only the item that changed', async () => {
    toggleSavedQuestion(UID, DECK, 'bio-2019-q1', 1_000);
    await settled();
    expect(mocks.setDoc).toHaveBeenCalledTimes(1);
    expect(mocks.setDoc).toHaveBeenCalledWith('settings/student-aoife', { saved: { questions: { [DECK]: { 'bio-2019-q1': { on: true, at: 1_000 } } } } }, { merge: true });
  });

  it('joins what the device already had with what the account has, on first load, and writes the join to both', async () => {
    // Saved on this device before the account copy existed (the device-only list of yesterday).
    localStorage.setItem(`mb:saved:${UID}:${DECK}`, JSON.stringify([{ id: 'bio-q-device', at: 100 }]));
    server.docs.set(`settings/${UID}`, { darkMode: true, saved: { questions: { [DECK]: { 'bio-q-account': { on: true, at: 200 } } } } });
    expect((await syncSavedQuestions(UID, DECK))?.map(entry => entry.id)).toEqual(['bio-q-account', 'bio-q-device']);
    expect(account(UID)?.saved).toEqual({ questions: { [DECK]: { 'bio-q-account': { on: true, at: 200 }, 'bio-q-device': { on: true, at: 100 } } } });
    // Nothing else in the document moved.
    expect(server.docs.get(`settings/${UID}`)?.darkMode).toBe(true);
    // The write back carried only what the account lacked.
    expect(mocks.setDoc).toHaveBeenLastCalledWith('settings/student-aoife', { saved: { questions: { [DECK]: { 'bio-q-device': { on: true, at: 100 } } } } }, { merge: true });
  });

  it('an unsave on one device removes it on the other, and an older copy cannot bring it back', async () => {
    toggleSavedQuestion(UID, DECK, 'bio-2019-q1', 1_000);
    await settled();
    switchDevice('laptop');
    await syncSavedQuestions(UID, DECK);
    switchDevice('phone');
    expect(toggleSavedQuestion(UID, DECK, 'bio-2019-q1', 2_000)).toBe(false);
    await settled();
    switchDevice('laptop');
    expect(listSavedQuestions(UID, DECK).map(entry => entry.id)).toEqual(['bio-2019-q1']);
    expect(await syncSavedQuestions(UID, DECK)).toEqual([]);
    expect(account(UID)?.saved).toEqual({ questions: { [DECK]: { 'bio-2019-q1': { on: false, at: 2_000 } } } });
  });

  it('per item, the later change wins between two devices', async () => {
    toggleSavedQuestion(UID, DECK, 'q-a', 1_000);
    await settled();
    switchDevice('laptop');
    // The laptop, offline, saved and then removed q-a before the phone's save, and saved q-b after it.
    server.failWrites = true;
    toggleSavedQuestion(UID, DECK, 'q-a', 500);
    toggleSavedQuestion(UID, DECK, 'q-a', 600);
    toggleSavedQuestion(UID, DECK, 'q-b', 1_500);
    await settled();
    server.failWrites = false;
    expect((await syncSavedQuestions(UID, DECK))?.map(entry => entry.id)).toEqual(['q-b', 'q-a']);
  });

  it('a second account on the same computer sees its own list only', async () => {
    toggleSavedQuestion(UID, DECK, 'bio-2019-q1', 1_000);
    await settled();
    expect(listSavedQuestions('student-ben', DECK)).toEqual([]);
    expect(await syncSavedQuestions('student-ben', DECK)).toEqual([]);
    expect(listSavedQuestions(UID, DECK).map(entry => entry.id)).toEqual(['bio-2019-q1']);
  });

  it('the demo account and a guest keep their list on the device, with no document', async () => {
    expect(toggleSavedQuestion(DEMO_STUDENT_UID, DECK, 'bio-2019-q1', 1_000)).toBe(true);
    expect(toggleSavedQuestion(undefined, DECK, 'bio-2019-q2', 1_000)).toBe(true);
    await settled();
    expect(await syncSavedQuestions(DEMO_STUDENT_UID, DECK)).toBeNull();
    expect(await syncSavedQuestions(undefined, DECK)).toBeNull();
    expect(listSavedQuestions(DEMO_STUDENT_UID, DECK).map(entry => entry.id)).toEqual(['bio-2019-q1']);
    expect(listSavedQuestions(undefined, DECK).map(entry => entry.id)).toEqual(['bio-2019-q2']);
    expect(mocks.setDoc).not.toHaveBeenCalled();
    expect(mocks.getDoc).not.toHaveBeenCalled();
  });

  it('a failed write or read leaves the device copy as it is, quietly, and the next join repairs the account', async () => {
    server.failWrites = true;
    expect(toggleSavedQuestion(UID, DECK, 'bio-2019-q1', 1_000)).toBe(true);
    await settled();
    expect(listSavedQuestions(UID, DECK).map(entry => entry.id)).toEqual(['bio-2019-q1']);
    expect(account(UID)).toBeUndefined();
    server.failReads = true;
    expect(await syncSavedQuestions(UID, DECK)).toBeNull();
    expect(listSavedQuestions(UID, DECK).map(entry => entry.id)).toEqual(['bio-2019-q1']);
    server.failReads = false; server.failWrites = false;
    await syncSavedQuestions(UID, DECK);
    expect(account(UID)?.saved).toEqual({ questions: { [DECK]: { 'bio-2019-q1': { on: true, at: 1_000 } } } });
  });
});

describe('saved papers follow the account', () => {
  it('a paper saved on the phone is there on the laptop, with what it is; unsaving it removes it there too', async () => {
    togglePin(UID, PAPER, 1_000);
    await settled();
    expect(mocks.setDoc).toHaveBeenCalledWith('settings/student-aoife', { saved: { papers: { all: { [PAPER.key]: {
      on: true, at: 1_000, subjectId: 'biology', year: 2019, level: 'higher', lang: 'ev', fileid: 'LC020ALP000EV', label: 'Paper One',
    } } } } }, { merge: true });
    switchDevice('laptop');
    expect(listPins(UID)).toEqual([]);
    expect(await syncPins(UID)).toEqual([{ ...PAPER, at: 1_000 }]);
    switchDevice('phone');
    expect(togglePin(UID, PAPER, 2_000)).toBe(false);
    await settled();
    switchDevice('laptop');
    expect(await syncPins(UID)).toEqual([]);
  });

  it('joins the device\'s saved papers with the account\'s on first load', async () => {
    localStorage.setItem(`nsu-pt-pins:${UID}`, JSON.stringify([{ ...PAPER, at: 100 }]));
    const other = { ...PAPER, key: 'biology|2018|higher|ev|LC020ALP000EV', year: 2018 };
    server.docs.set(`settings/${UID}`, { saved: { papers: { all: { [other.key]: { on: true, at: 200, subjectId: 'biology', year: 2018, level: 'higher', lang: 'ev', fileid: other.fileid, label: 'Paper One' } } } } });
    expect((await syncPins(UID))?.map(r => r.key)).toEqual([other.key, PAPER.key]);
    expect(Object.keys((account(UID)?.saved as { papers: { all: Data } }).papers.all).sort()).toEqual([other.key, PAPER.key].sort());
  });

  it('the demo account keeps its saved papers on the device', async () => {
    expect(togglePin(DEMO_STUDENT_UID, PAPER, 1_000)).toBe(true);
    await settled();
    expect(await syncPins(DEMO_STUDENT_UID)).toBeNull();
    expect(listPins(DEMO_STUDENT_UID).map(r => r.key)).toEqual([PAPER.key]);
    expect(mocks.setDoc).not.toHaveBeenCalled();
  });
});

describe('a setting change never writes the saved lists back', () => {
  it('useSettings leaves `saved` out of the settings it keeps and writes', async () => {
    server.docs.set(`settings/${UID}`, { darkMode: true, saved: { questions: { [DECK]: { 'bio-2019-q1': { on: true, at: 1_000 } } } } });
    const { result } = renderHook(() => useSettings(UID));
    await waitFor(() => expect(result.current.isLoaded).toBe(true));
    expect('saved' in (result.current.settings as unknown as Data)).toBe(false);
    result.current.updateSetting('darkMode', false);
    await settled();
    const written = mocks.setDoc.mock.calls.at(-1)![1] as Data;
    expect(written).not.toHaveProperty('saved');
    expect(account(UID)?.saved).toEqual({ questions: { [DECK]: { 'bio-2019-q1': { on: true, at: 1_000 } } } });
  });
});
