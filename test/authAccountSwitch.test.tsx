import React from 'react';
import { act, renderHook } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { AuthProvider, useAuth } from '../contexts/AuthContext';

/** One account's reads finish after the sign-in has moved on (a shared computer, a slow connection, a second tab). */
const mocks = vi.hoisted(() => ({
  listener: null as null | ((user: unknown) => Promise<void>),
  userDoc: vi.fn(),
  progressDoc: vi.fn(),
  clear: vi.fn(),
}));
vi.mock('firebase/auth', () => ({
  onAuthStateChanged: (_auth: unknown, listener: (user: unknown) => Promise<void>) => { mocks.listener = listener; return vi.fn(); },
  signOut: vi.fn(),
}));
vi.mock('../services/userRepository', () => ({ waitForUserDocument: mocks.userDoc, mergeUserDocument: vi.fn().mockResolvedValue(undefined) }));
vi.mock('../services/progressRepository', () => ({ getProgressDocument: mocks.progressDoc, progressNeedsOnboarding: () => false }));
vi.mock('../components/gc/gcNotifications', () => ({ generateAutoNotifications: vi.fn().mockResolvedValue(undefined) }));
vi.mock('../utils/adminIdentity', () => ({ isVerifiedAdminSession: (user: { uid: string }) => user.uid === 'admin' }));
vi.mock('../utils/sessionPrivacy', () => ({ clearLocalSessionData: mocks.clear }));
vi.mock('../utils/logError', () => ({ logError: vi.fn() }));

const held = <T,>() => {
  let resolve!: (value: T) => void;
  let reject!: (reason: unknown) => void;
  const promise = new Promise<T>((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
};
const account = (uid: string, token: () => Promise<unknown> = async () => ({ claims: {} })) => ({ uid, displayName: uid, getIdTokenResult: token });
const profile = (uid: string) => ({ name: `Student ${uid}`, role: 'student', curriculumLevel: 'senior' });
const open = () => renderHook(() => useAuth(), { wrapper: ({ children }: { children: React.ReactNode }) => <AuthProvider>{children}</AuthProvider> }).result;
let first: ReturnType<typeof held<unknown>>;

beforeEach(() => {
  first = held();
  mocks.userDoc.mockReset().mockImplementation((uid: string) => (uid === 'first' ? first.promise : Promise.resolve(profile(uid))));
  mocks.progressDoc.mockReset().mockImplementation(async (uid: string) => ({ northStar: { statement: `goal of ${uid}` } }));
  mocks.clear.mockReset().mockResolvedValue(undefined);
});

describe('an account that is still loading when the sign-in changes', () => {
  it.each([
    ['finishes', () => first.resolve(profile('first'))],
    ['fails', () => first.reject(new Error('offline'))],
  ])('is not shown to the next student when it %s late', async (_label, end) => {
    const view = open();
    let late!: Promise<void>;
    await act(async () => { late = mocks.listener!(account('first')); });
    await act(async () => { await mocks.listener!(account('second')); });
    await act(async () => { end(); await late; });
    expect(view.current.user).toMatchObject({ uid: 'second', name: 'Student second' });
    expect(view.current.loadedDataUid).toBe('second');
    expect(view.current.loadedData.northStar).toEqual({ statement: 'goal of second' });
    expect(view.current.loadedDataStatus).toBe('loaded');
  });

  it('is not shown after signing out', async () => {
    const view = open();
    let late!: Promise<void>;
    await act(async () => { late = mocks.listener!(account('first')); });
    await act(async () => { await mocks.listener!(null); });
    await act(async () => { first.resolve(profile('first')); await late; });
    expect(view.current.user).toBeNull();
    expect(view.current.loadedDataUid).toBeNull();
    expect(view.current.userResolved).toBe(true);
  });

  it('does not open the admin pages for the next student when the admin check comes late', async () => {
    const view = open();
    const token = held<unknown>();
    let late!: Promise<void>;
    await act(async () => { late = mocks.listener!(account('admin', () => token.promise)); });
    await act(async () => { await mocks.listener!(account('second')); });
    await act(async () => { token.resolve({ claims: {} }); await late; });
    expect(view.current.user).toMatchObject({ uid: 'second', isAdmin: false });
  });

  it('keeps the next student signed in when the clearing after a sign-out ends late', async () => {
    const view = open();
    const clearing = held<undefined>();
    mocks.clear.mockReturnValue(clearing.promise);
    let late!: Promise<void>;
    await act(async () => { late = mocks.listener!(null); });
    await act(async () => { await mocks.listener!(account('second')); });
    await act(async () => { clearing.resolve(undefined); await late; });
    expect(view.current.user?.uid).toBe('second');
  });
});
