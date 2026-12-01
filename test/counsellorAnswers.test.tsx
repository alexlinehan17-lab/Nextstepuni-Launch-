/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The counsellor's dashboard, two of Alex's answers (29 Nov 2026). School access (the join code) opens
 * from the counsellor's account sheet on a phone, as the Admin's does, and Back returns to where it was
 * opened; a teacher's account has no School access. A date inside a warning reads "18 Nov", not
 * "2026-11-18"; when a warning is raised is worked out as before.
 */
import React from 'react';
import { afterEach, describe, expect, test, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { GCDashboard } from '../components/GCDashboard';
import { generateAlerts } from '../components/gc/gcAlerts';
import type { GCStudentFullData } from '../components/gc/gcTypes';

vi.mock('firebase/firestore', () => ({
  collection: vi.fn(() => ({})), query: vi.fn(() => ({})), where: vi.fn(), limit: vi.fn(), doc: vi.fn(() => ({})),
  getDocs: vi.fn(async () => ({ docs: [{ id: 'sam', data: () => ({ name: 'Sam Student', school: 's1', role: 'student', avatar: 'star-crew:maker' }) }] })),
  getDoc: vi.fn(async () => ({ exists: () => false, data: () => ({}) })),
  setDoc: vi.fn(async () => undefined),
}));
const callable = vi.fn(async () => ({ data: {} }));
vi.mock('firebase/functions', () => ({ getFunctions: vi.fn(() => ({})), httpsCallable: vi.fn(() => callable) }));
vi.mock('../hooks/useGCFlags', () => ({
  useGCFlags: () => ({
    flags: {}, flagStudent: vi.fn(), unflagStudent: vi.fn(), updateFlagPriority: vi.fn(),
    isFlagged: () => false, getFlagData: () => null, flaggedStudentUids: [],
  }),
}));
afterEach(() => { cleanup(); vi.useRealTimers(); });

describe('School access on a counsellor\'s phone', () => {
  test('opens from the account sheet, and Back returns to the place it was opened from', async () => {
    render(<GCDashboard school="s1" onLogout={vi.fn()} allCourses={[]} gcName="Demo Counsellor" gcUid="gc1" role="gc" />);
    await screen.findByRole('heading', { name: 'Attention' });
    fireEvent.click(screen.getByRole('button', { name: 'Students' }));
    fireEvent.click(screen.getByRole('button', { name: 'Your account' }));
    const sheet = await screen.findByRole('dialog');
    fireEvent.click(within(sheet).getByRole('button', { name: /School access/ }));
    expect(await screen.findByRole('heading', { name: 'School access' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(screen.queryByRole('heading', { name: 'School access' })).toBeNull();
    expect(screen.getByRole('button', { name: 'Students' })).toHaveAttribute('aria-current', 'page');
  });

  test('a teacher\'s account sheet has no School access, as before', async () => {
    render(<GCDashboard school="s1" onLogout={vi.fn()} allCourses={[]} gcName="Demo Teacher" gcUid="t1" role="staff" />);
    await screen.findByRole('heading', { name: 'Attention' });
    fireEvent.click(screen.getByRole('button', { name: 'Your account' }));
    const sheet = await screen.findByRole('dialog');
    expect(within(sheet).queryByRole('button', { name: /School access/ })).toBeNull();
  });
});

describe('a date inside a warning', () => {
  test('reads "18 Nov", and the warning is raised as before', () => {
    vi.useFakeTimers({ toFake: ['Date'], now: new Date(2026, 10, 29, 12) });
    const student = {
      user: { uid: 'ruth', name: 'Ruth Risk', avatar: 'star-crew:maker' },
      timetableCompletions: { '2026-11-10': {}, '2026-11-12': {}, '2026-11-18': {} },
    } as unknown as GCStudentFullData;
    const dropoff = generateAlerts([student], {}).find(alert => alert.type === 'engagement-dropoff');
    expect(dropoff?.severity).toBe('urgent');
    expect(dropoff?.description).toBe('Was previously active (3 active days), last seen 18 Nov.');
  });
});
