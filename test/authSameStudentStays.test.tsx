import React from 'react';
import { act, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { initializeApp, deleteApp, type FirebaseApp } from 'firebase/app';
import { browserLocalPersistence, initializeAuth, signInWithEmailAndPassword, type Auth } from 'firebase/auth';

/**
 * AccountBoundary rebuilds the app when the user becomes nobody, so nothing may make them nobody while the same student
 * is still signed in: that would lose unsaved typing. The sign-in code here is Firebase's own; only its server is played.
 */
const held = vi.hoisted(() => {
  // Firebase takes hold of fetch as it loads, so it is replaced before then: nothing here may reach the network.
  const serve = vi.fn();
  globalThis.fetch = ((...args: unknown[]) => serve(...args)) as typeof fetch;
  return { auth: null as unknown, read: vi.fn(), serve };
});
vi.mock('../firebase', () => ({ get auth() { return held.auth; }, db: {}, default: {} }));
vi.mock('../services/userRepository', () => ({ waitForUserDocument: held.read, mergeUserDocument: vi.fn().mockResolvedValue(undefined) }));
vi.mock('../services/progressRepository', () => ({ getProgressDocument: vi.fn().mockResolvedValue({}), progressNeedsOnboarding: () => false }));
vi.mock('../components/gc/gcNotifications', () => ({ generateAutoNotifications: vi.fn().mockResolvedValue(undefined) }));
vi.mock('../utils/logError', () => ({ logError: vi.fn() }));
import { AuthProvider, useAuth } from '../contexts/AuthContext';
import { AccountBoundary } from '../components/AccountBoundary';

let app: FirebaseApp;
let auth: Auth;
let count = 0;
/** What the token server does next. */
let server: 'well' | 'offline' | 'broken' | 'busy' | 'ended' = 'well';
const part = (value: object) => btoa(JSON.stringify(value)).replace(/=/g, '').replace(/\+/g, '-').replace(/\//g, '_');
const token = () => { const now = Math.floor(Date.now() / 1000); return `${part({ alg: 'none' })}.${part({ sub: 'student', user_id: 'student', iat: now, exp: now + 3600, n: count += 1 })}.x`; };
const reply = (status: number, body: object) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });

beforeEach(async () => {
  localStorage.clear();
  server = 'well';
  held.read.mockReset().mockResolvedValue({ name: 'Test Student', role: 'student', curriculumLevel: 'senior' });
  vi.spyOn(console, 'error').mockImplementation(() => {});
  held.serve.mockReset().mockImplementation(async (input: RequestInfo | URL) => {
    const url = String(input);
    if (server === 'offline') throw new TypeError('Failed to fetch');
    if (server === 'broken') return reply(503, { error: { code: 503, message: 'UNAVAILABLE' } });
    if (server === 'busy') return reply(400, { error: { code: 400, message: 'TOO_MANY_ATTEMPTS_TRY_LATER' } });
    if (server === 'ended') return reply(400, { error: { code: 400, message: 'TOKEN_EXPIRED' } });
    if (url.includes('signInWithPassword')) return reply(200, { localId: 'student', idToken: token(), refreshToken: 'r', expiresIn: '3600' });
    if (url.includes('accounts:lookup')) return reply(200, { users: [{ localId: 'student', email: 'student@example.com', providerUserInfo: [] }] });
    return reply(200, { id_token: token(), access_token: token(), refresh_token: 'r', expires_in: '3600', user_id: 'student' });
  });
  app = initializeApp({ apiKey: 'test', projectId: 'test', appId: 'test' }, `stays-${count += 1}`);
  auth = initializeAuth(app, { persistence: browserLocalPersistence });
  held.auth = auth;
  await auth.authStateReady();
});
afterEach(async () => { await deleteApp(app); vi.restoreAllMocks(); });

const seen: Array<string | null> = [];
const Screen = () => {
  const { user, patchUser } = useAuth();
  seen.push(user?.uid ?? null);
  return <><p data-testid="who">{user?.uid ?? 'nobody'}</p><input aria-label="Notes" /><button onClick={() => patchUser({ avatar: 'x' })}>patch</button></>;
};
const signedInAndTyping = async () => {
  render(<AuthProvider><AccountBoundary><Screen /></AccountBoundary></AuthProvider>);
  await act(async () => { await signInWithEmailAndPassword(auth, 'student@example.com', 'password'); });
  await waitFor(() => expect(screen.getByTestId('who').textContent).toBe('student'));
  const notes = screen.getByLabelText<HTMLInputElement>('Notes');
  notes.value = 'half a sentence';
  seen.length = 0;
  return notes;
};
const settle = () => act(async () => { await new Promise(done => setTimeout(done, 30)); });
const stays = (notes: HTMLInputElement) => {
  expect(seen).not.toContain(null);
  expect(screen.getByLabelText('Notes')).toBe(notes);
  expect(notes.value).toBe('half a sentence');
};

describe('the same student stays signed in, and nothing on the screen is rebuilt', () => {
  it.each(['well', 'offline', 'broken', 'busy'] as const)('when the sign-in is refreshed and the server is %s', async state => {
    const notes = await signedInAndTyping();
    server = state;
    await act(async () => { await auth.currentUser!.getIdToken(true).catch(() => {}); });
    await act(async () => { await auth.currentUser!.reload().catch(() => {}); });
    await settle();
    stays(notes);
  });

  it('when the page is hidden, wakes, and loses and regains its connection', async () => {
    const notes = await signedInAndTyping();
    server = 'offline';
    await act(async () => {
      for (const event of ['visibilitychange', 'freeze', 'resume']) document.dispatchEvent(new Event(event));
      for (const event of ['pagehide', 'pageshow', 'offline', 'online', 'focus']) window.dispatchEvent(new Event(event));
    });
    await settle();
    stays(notes);
  });

  it('when another tab writes a newer sign-in for the same student', async () => {
    const notes = await signedInAndTyping();
    const key = Object.keys(localStorage).find(name => name.startsWith('firebase:authUser'))!;
    const before = localStorage.getItem(key)!;
    const after = JSON.stringify({ ...JSON.parse(before), lastLoginAt: String(Date.now()) });
    localStorage.setItem(key, after);
    await act(async () => { window.dispatchEvent(new StorageEvent('storage', { key, oldValue: before, newValue: after, storageArea: localStorage })); });
    await settle();
    stays(notes);
  });

  it('when their profile changes', async () => {
    const notes = await signedInAndTyping();
    await act(async () => { screen.getByText('patch').click(); });
    stays(notes);
  });

  it('when their profile could not be read', async () => {
    held.read.mockRejectedValue(new Error('offline'));
    stays(await signedInAndTyping());
  });

  it('and does rebuild when Firebase says the sign-in has ended', async () => {
    const notes = await signedInAndTyping();
    server = 'ended';
    await act(async () => { await auth.currentUser!.getIdToken(true).catch(() => {}); });
    await waitFor(() => expect(screen.getByTestId('who').textContent).toBe('nobody'));
    expect(screen.getByLabelText('Notes')).not.toBe(notes);
  });
});
