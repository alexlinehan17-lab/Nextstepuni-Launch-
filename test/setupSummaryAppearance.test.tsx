/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Area 12 (the owner, 29 Nov 2026: "Fix"). On set-up's last page ("You're ready") the student's own
 * Light or Dark pick is the whole page, at once on the tap: when the device prefers dark (case A) and
 * when the app is already in dark, <html> carrying the dark class (case B). A page is dark when the flow
 * or anything above it carries `dark`: that is what the tokens, every `.dark` rule and Tailwind's `dark:`
 * styles key off. The white steps before the summary still follow the device and the app; leaving the
 * summary gives <html> back the app's own setting; finishing saves the pick as before.
 */
import React, { useEffect, useState } from 'react';
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import DesktopSetup from '../components/onboarding/DesktopSetup';
import SetupFlow from '../components/onboarding/SetupFlow';
import { draftKey, initialDraft, type SetupDraft } from '../components/onboarding/model';
import { SettingsContext } from '../contexts/SettingsContext';
import { useSettings } from '../hooks/useSettings';

const mocks = vi.hoisted(() => ({ getDoc: vi.fn(), setDoc: vi.fn() }));
vi.mock('firebase/firestore', () => ({
  doc: (_db: unknown, collection: string, uid: string) => `${collection}/${uid}`,
  getDoc: mocks.getDoc,
  setDoc: mocks.setDoc,
}));
vi.mock('../utils/funnel', () => ({ trackFunnel: vi.fn() }));

const uid = 'summary-appearance';
const root = document.documentElement;
const realMatchMedia = window.matchMedia;

function summaryDraft(): SetupDraft {
  return {
    ...initialDraft(), step: 'summary', year: '6th', category: 'college-learning', vision: ['campus'],
    subjects: ['English', 'Irish'],
    configs: { English: { level: 'higher', current: 'H3', target: 'H1', reviewed: true }, Irish: { level: 'higher', current: 'H4', target: 'H2', reviewed: true } },
    date: '2030-06-05', dateEdited: true, rest: ['Sunday'], gradeSubject: 'English',
  };
}
function prefersDark(dark: boolean) {
  window.matchMedia = vi.fn().mockImplementation((query: string) => ({
    matches: dark && query.includes('prefers-color-scheme: dark'), media: query, onchange: null,
    addEventListener: vi.fn(), removeEventListener: vi.fn(), addListener: vi.fn(), removeListener: vi.fn(), dispatchEvent: vi.fn(),
  })) as unknown as typeof window.matchMedia;
}
/** The app as set-up finds it: the account's saved setting has put `dark` on <html> (hooks/useSettings.ts). */
function savedAppDark(dark: boolean) {
  localStorage.setItem(`nextstep-settings:${uid}`, JSON.stringify({ darkMode: dark }));
  root.classList.toggle('dark', dark);
}

const flow = () => document.querySelector('.setup-flow') as HTMLElement;
/** Dark when the flow or anything above it carries `dark`; nothing inside it may carry the other theme. */
const pageIsDark = () => Boolean(flow().closest('.dark'));
const pick = (name: 'Light' | 'Dark') => fireEvent.click(screen.getByRole('radio', { name }));

beforeEach(() => {
  localStorage.clear();
  sessionStorage.clear();
  root.classList.remove('dark', 'native-ios');
  delete root.dataset.nativeStatusBarAppearance;
  prefersDark(false);
  mocks.getDoc.mockReset().mockResolvedValue({ exists: () => false });
  mocks.setDoc.mockReset().mockResolvedValue(undefined);
});
afterEach(() => {
  cleanup();
  root.classList.remove('dark', 'native-ios');
  delete root.dataset.nativeStatusBarAppearance;
  window.matchMedia = realMatchMedia;
});

describe.each([['phone', SetupFlow], ['laptop', DesktopSetup]] as const)('set-up summary on a %s: the student’s pick is the page', (_name, Setup) => {
  function Harness({ open = true }: { open?: boolean }) {
    const { settings, updateSetting } = useSettings(uid);
    const [complete, setComplete] = useState(false);
    // As in the app, the settings are in place (their class on <html>) before set-up appears.
    const [ready, setReady] = useState(false);
    useEffect(() => setReady(true), []);
    return <SettingsContext.Provider value={{ settings, updateSetting, unlockedThemes: [], unlockedCardStyles: [] }}>
      {complete ? <p>Finished</p> : !ready ? null : open ? <Setup userId={uid} userName="Aoife" onComplete={() => setComplete(true)} onSkip={vi.fn()} /> : <p>Away</p>}
    </SettingsContext.Provider>;
  }
  function mount(appearance: SetupDraft['appearance'] = 'dark', step: SetupDraft['step'] = 'summary') {
    localStorage.setItem(draftKey(uid, 'fresh'), JSON.stringify({ ...summaryDraft(), appearance, step }));
    return render(<Harness />);
  }

  it('case B, the app already in dark: Light is a light page at once, Dark a dark one, and Back gives the white step its dark back', () => {
    savedAppDark(true);
    mount('dark', 'schedule');
    expect(root).toHaveClass('dark');
    expect(flow()).toHaveAttribute('data-surface', 'paper');
    expect(pageIsDark()).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Continue' }));
    expect(flow()).toHaveAttribute('data-step', 'summary');
    expect(pageIsDark()).toBe(true);

    pick('Light');
    expect(flow()).toHaveAttribute('data-surface', 'paper');
    expect(pageIsDark()).toBe(false);
    expect(flow().querySelector('.dark')).toBeNull();

    pick('Dark');
    expect(pageIsDark()).toBe(true);
    pick('Light');
    expect(pageIsDark()).toBe(false);

    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(flow()).toHaveAttribute('data-step', 'schedule');
    expect(root).toHaveClass('dark');
    expect(flow()).toHaveClass('dark');
    expect(pageIsDark()).toBe(true);
  });

  it('case A, the device prefers dark and the app is light: the pick wins, and Back gives the white step the device’s dark', () => {
    prefersDark(true);
    mount('dark');
    expect(pageIsDark()).toBe(true);
    pick('Light');
    expect(pageIsDark()).toBe(false);
    pick('Dark');
    expect(pageIsDark()).toBe(true);
    pick('Light');
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(flow()).toHaveAttribute('data-step', 'schedule');
    expect(root).not.toHaveClass('dark');
    expect(flow()).toHaveClass('dark');
  });

  it('a light device and a light app: Dark is a dark page, and Back is light again', () => {
    mount('dark');
    expect(pageIsDark()).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(root).not.toHaveClass('dark');
    expect(flow()).not.toHaveClass('dark');
    expect(pageIsDark()).toBe(false);
  });

  it('an Edit from the summary and back keeps the pick, and the white step between follows the app', () => {
    savedAppDark(true);
    mount('light');
    expect(pageIsDark()).toBe(false);
    fireEvent.click(screen.getByRole('button', { name: 'Edit schedule' }));
    expect(flow()).toHaveAttribute('data-step', 'schedule');
    expect(pageIsDark()).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Save and review' }));
    expect(flow()).toHaveAttribute('data-step', 'summary');
    expect(screen.getByRole('radio', { name: 'Light' })).toBeChecked();
    expect(pageIsDark()).toBe(false);
  });

  it.each([[true, 'light'], [false, 'dark']] as const)('leaving set-up without finishing gives the app its own theme back (app dark: %s, picked %s)', (appDark, appearance) => {
    savedAppDark(appDark);
    const view = mount(appearance);
    expect(pageIsDark()).toBe(appearance === 'dark');
    view.rerender(<Harness open={false} />);
    expect(screen.getByText('Away')).toBeInTheDocument();
    expect(root.classList.contains('dark')).toBe(appDark);
    expect(JSON.parse(localStorage.getItem(`nextstep-settings:${uid}`)!).darkMode).toBe(appDark);
    expect(mocks.setDoc).not.toHaveBeenCalled();
  });

  it('keeps the pick when the account’s saved setting arrives while the summary shows, then gives the app that setting', async () => {
    let arrive!: (value: unknown) => void;
    mocks.getDoc.mockReturnValue(new Promise(resolve => { arrive = resolve; }));
    mount('light');
    expect(pageIsDark()).toBe(false);
    await act(async () => arrive({ exists: () => true, data: () => ({ darkMode: true }) }));
    await waitFor(() => expect(pageIsDark()).toBe(false));
    expect(root).not.toHaveClass('dark');
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(root).toHaveClass('dark');
    expect(pageIsDark()).toBe(true);
  });

  it.each([[true, 'light'], [false, 'dark']] as const)('finishing saves the pick as before and the app keeps it (app dark: %s, picked %s)', async (appDark, appearance) => {
    savedAppDark(appDark);
    mount(appearance);
    fireEvent.click(screen.getByRole('button', { name: 'Start learning' }));
    await screen.findByText('Finished');
    const dark = appearance === 'dark';
    expect(root.classList.contains('dark')).toBe(dark);
    expect(JSON.parse(localStorage.getItem(`nextstep-settings:${uid}`)!).darkMode).toBe(dark);
    expect(mocks.setDoc).toHaveBeenCalledWith(`settings/${uid}`, expect.objectContaining({ darkMode: dark }), { merge: true });
  });

  it('the iPhone status bar follows the pick on the summary', () => {
    root.classList.add('native-ios');
    savedAppDark(true);
    mount('dark');
    expect(root.dataset.nativeStatusBarAppearance).toBe('dark');
    pick('Light');
    expect(root.dataset.nativeStatusBarAppearance).toBe('light');
    pick('Dark');
    expect(root.dataset.nativeStatusBarAppearance).toBe('dark');
  });
});
