import React from 'react';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import AuthContext, { useAuth } from '../contexts/AuthContext';
import { CourseworkLogout, COURSEWORK_LOOK_WAIT_MS } from '../components/CourseworkStudio/CourseworkLogout';

const mocks = vi.hoisted(() => ({
  auth: { currentUser: { uid: 'A' } as null | { uid: string } }, load: vi.fn(), remove: vi.fn(), download: vi.fn(), native: false, order: [] as string[],
}));
vi.mock('../firebase', () => ({ auth: mocks.auth }));
vi.mock('@capacitor/core', () => ({ Capacitor: { isNativePlatform: () => mocks.native, getPlatform: () => (mocks.native ? 'ios' : 'web') } }));
vi.mock('../utils/logError', () => ({ logError: vi.fn() }));
vi.mock('../components/CourseworkStudio/store', () => ({ courseworkStore: { load: mocks.load }, removeCoursework: mocks.remove }));
vi.mock('../components/CourseworkStudio/model', () => ({ download: mocks.download }));

const work = (n = 1) => ({ version: 1, revision: 4, projects: Array.from({ length: n }, (_, i) => ({ id: `p${i}` })) });
const logOut = vi.fn(async () => { mocks.order.push('out'); });
const Out: React.FC<{ ask?: boolean }> = ({ ask }) => { const { handleLogout } = useAuth(); return <button onClick={() => { void handleLogout(ask === false ? { ask } : undefined); }}>Out</button>; };
const tree = (uid: string | null = 'A', ask?: boolean) => (
  <AuthContext.Provider value={{ user: uid ? { uid } : null, handleLogout: logOut } as never}><CourseworkLogout><Out ask={ask} /></CourseworkLogout></AuthContext.Provider>
);
const press = (name: RegExp | string) => fireEvent.click(screen.getByRole('button', { name }));
const KEEP = /Keep it on this device/; const COPY = /Download a copy and remove it/;

beforeEach(() => {
  mocks.auth.currentUser = { uid: 'A' }; mocks.native = false; mocks.order = []; logOut.mockClear();
  mocks.load.mockReset().mockResolvedValue(work()); mocks.download.mockReset();
  mocks.remove.mockReset().mockImplementation(async () => { mocks.order.push('removed'); });
  Object.assign(navigator, { share: undefined, canShare: undefined });
});

describe('logging out with coursework on this device', () => {
  it('asks first, and keeps it when told to', async () => {
    render(tree()); press('Out');
    await screen.findByText(/1 project/); expect(logOut).not.toHaveBeenCalled(); expect(mocks.load).toHaveBeenCalledWith('A');
    press(KEEP); await waitFor(() => expect(logOut).toHaveBeenCalledOnce());
    expect(mocks.remove).not.toHaveBeenCalled(); expect(mocks.download).not.toHaveBeenCalled();
  });
  it('downloads a copy, and removes the work only when the student says they have it', async () => {
    render(tree()); press('Out'); await screen.findByText(/1 project/); press(COPY);
    await screen.findByText('Have you got your copy?');
    expect(JSON.parse(mocks.download.mock.calls[0][0])).toEqual(work());
    expect(mocks.remove).not.toHaveBeenCalled(); expect(logOut).not.toHaveBeenCalled();
    press('Remove and log out'); await waitFor(() => expect(mocks.order).toEqual(['removed', 'out']));
    expect(mocks.remove).toHaveBeenCalledWith('A', 4);
  });
  it('stays logged in with the work still here when it is closed, before or after the download', async () => {
    render(tree()); press('Out'); await screen.findByText(/1 project/); press(COPY); await screen.findByText('Have you got your copy?');
    press('Close and stay logged in');
    expect(mocks.remove).not.toHaveBeenCalled(); expect(logOut).not.toHaveBeenCalled();
  });
  it('does not log out when the work could not be removed, and says so', async () => {
    mocks.remove.mockRejectedValue(new Error('It is still on this device.'));
    render(tree()); press('Out'); await screen.findByText(/1 project/); press(COPY); await screen.findByText('Have you got your copy?');
    press('Remove and log out'); expect(await screen.findByRole('alert')).toHaveTextContent('still on this device'); expect(logOut).not.toHaveBeenCalled();
  });
  it('goes straight out with no coursework, coursework that cannot be read, or a browser that never answers', async () => {
    mocks.load.mockResolvedValueOnce(work(0)); render(tree()); press('Out'); await waitFor(() => expect(logOut).toHaveBeenCalledTimes(1));
    mocks.load.mockRejectedValueOnce(new Error('refused')); press('Out'); await waitFor(() => expect(logOut).toHaveBeenCalledTimes(2));
    mocks.load.mockReturnValueOnce(new Promise(() => {})); press('Out');
    await waitFor(() => expect(logOut).toHaveBeenCalledTimes(3), { timeout: COURSEWORK_LOOK_WAIT_MS + 2000 });
    expect(screen.queryByRole('dialog')).toBeNull();
  });
  it('does not ask in the demo, after the account is deleted, or where the question cannot be shown', async () => {
    const { rerender } = render(tree('A', false)); press('Out'); await waitFor(() => expect(logOut).toHaveBeenCalledTimes(1));
    mocks.auth.currentUser = null; rerender(tree('A')); press('Out'); await waitFor(() => expect(logOut).toHaveBeenCalledTimes(2));
    expect(mocks.load).not.toHaveBeenCalled();
  });
  it('takes the question away when the student is signed out in another tab', async () => {
    const { rerender } = render(tree()); press('Out'); await screen.findByText(/1 project/);
    mocks.auth.currentUser = { uid: 'B' }; await act(async () => { rerender(tree('B')); });
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull()); expect(logOut).not.toHaveBeenCalled(); expect(mocks.remove).not.toHaveBeenCalled();
  });
  it('in the iPhone app, uses the save sheet: cancelled removes nothing, and with no save sheet the work just stays', async () => {
    mocks.native = true; const share = vi.fn().mockRejectedValueOnce(Object.assign(new Error('x'), { name: 'AbortError' })).mockResolvedValue(undefined);
    Object.assign(navigator, { share, canShare: () => true });
    render(tree()); press('Out'); await screen.findByText(/1 project/);
    await act(async () => { press(COPY); }); expect(screen.queryByText('Have you got your copy?')).toBeNull();
    await act(async () => { press(COPY); }); await screen.findByText('Have you got your copy?'); expect(mocks.download).not.toHaveBeenCalled();
    press('Close and stay logged in'); Object.assign(navigator, { canShare: undefined });
    press('Out'); await waitFor(() => expect(logOut).toHaveBeenCalledOnce()); expect(mocks.remove).not.toHaveBeenCalled();
  });
});
