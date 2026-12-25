import React from 'react';
import { act, render, renderHook, screen } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { AuthProvider, useAuth } from '../contexts/AuthContext';
import { AccountBoundary } from '../components/AccountBoundary';

/** One account's reads finish after the sign-in has moved on (a shared computer, a slow connection, a second tab). */
const mocks = vi.hoisted(() => ({
  listener: null as null | ((user: unknown) => Promise<void>),
  userDoc: vi.fn(),
  progressDoc: vi.fn(),
  clear: vi.fn(),
  clearTab: vi.fn(),
}));
vi.mock('firebase/auth', () => ({
  onAuthStateChanged: (_auth: unknown, listener: (user: unknown) => Promise<void>) => { mocks.listener = listener; return vi.fn(); },
  signOut: vi.fn(),
}));
vi.mock('../services/userRepository', () => ({ waitForUserDocument: mocks.userDoc, mergeUserDocument: vi.fn().mockResolvedValue(undefined) }));
vi.mock('../services/progressRepository', () => ({ getProgressDocument: mocks.progressDoc, progressNeedsOnboarding: () => false }));
vi.mock('../components/gc/gcNotifications', () => ({ generateAutoNotifications: vi.fn().mockResolvedValue(undefined) }));
vi.mock('../utils/adminIdentity', () => ({ isVerifiedAdminSession: (user: { uid: string }) => user.uid === 'admin' }));
vi.mock('../utils/sessionPrivacy', () => ({ clearLocalSessionData: mocks.clear, clearTabSessionData: mocks.clearTab }));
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
  mocks.clearTab.mockReset();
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

describe('an open tab whose sign-in goes from one account straight to another', () => {
  it('takes the first student off the screen at once, and empties the tab', async () => {
    const view = open();
    await act(async () => { await mocks.listener!(account('second')); });
    expect(mocks.clearTab).not.toHaveBeenCalled();
    let next!: Promise<void>;
    await act(async () => { next = mocks.listener!(account('first')); });
    expect(view.current.user).toBeNull();
    expect(view.current.userResolved).toBe(false);
    expect(mocks.clearTab).toHaveBeenCalledTimes(1);
    await act(async () => { first.resolve(profile('first')); await next; });
    expect(view.current).toMatchObject({ userResolved: true, user: { uid: 'first' } });
  });

  it('leaves the tab alone when the same account is announced again', async () => {
    const view = open();
    await act(async () => { await mocks.listener!(account('second')); });
    await act(async () => { await mocks.listener!(account('second')); });
    expect(mocks.clearTab).not.toHaveBeenCalled();
    expect(view.current.user?.uid).toBe('second');
  });
});

describe('what a screen holds in memory', () => {
  const Screen = () => {
    const { user } = useAuth();
    const [held, setHeld] = React.useState('nothing');
    return <><p data-testid="who">{user?.uid ?? 'nobody'}</p><p data-testid="held">{held}</p><button onClick={() => setHeld(`work of ${user?.uid}`)}>keep</button></>;
  };
  const show = () => render(<AuthProvider><AccountBoundary><Screen /></AccountBoundary></AuthProvider>);
  const text = (id: string) => screen.getByTestId(id).textContent;

  it.each([['with a sign-out between', true], ['with none', false]])('goes when the account changes, %s', async (_label, signOut) => {
    show();
    await act(async () => { await mocks.listener!(account('second')); });
    await act(async () => { screen.getByText('keep').click(); });
    expect(text('held')).toBe('work of second');
    if (signOut) await act(async () => { await mocks.listener!(null); });
    await act(async () => { await mocks.listener!(account('third')); });
    expect(text('who')).toBe('third');
    expect(text('held')).toBe('nothing');
  });

  it('stays when a visitor signs in, and when the same account is announced again', async () => {
    show();
    await act(async () => { await mocks.listener!(null); });
    await act(async () => { screen.getByText('keep').click(); });
    await act(async () => { await mocks.listener!(account('second')); });
    await act(async () => { await mocks.listener!(account('second')); });
    expect(text('who')).toBe('second');
    expect(text('held')).toBe('work of undefined');
  });
});
