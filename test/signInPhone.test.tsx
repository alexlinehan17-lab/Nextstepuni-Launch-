/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The sign-in on the iPhone app (Alex, 7 Dec 2026; decisions.md, "Sign-in on the phone"): A's layout ("I love A")
 * with D1's type ("Direction D1 is the best"). No card: the form lies on the page, the headline is set large on two
 * lines ending in the wordmark's orange full stop, the main button is in the pinned footer (Continue with Apple
 * directly under Sign in on Log in), one back arrow top left on every screen but Log in, "No account yet? Create an
 * account" in place of the switch, and For schools with the two documents on the bottom line. The website and the
 * iPad keep the card exactly as it was. Behaviour (validation, sending, Back) is the same on both.
 */
import React from 'react';
import type * as CapacitorCore from '@capacitor/core';
import type * as FirebaseAuth from 'firebase/auth';
import type * as FirebaseFirestore from 'firebase/firestore';
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import LoginPage from '../components/LoginPage';
import { headlineLines } from '../components/SignInHeadline';
import { isNativePhone } from '../hooks/useNativePhone';

// Native from the first import, so the page's module-level Apple check sees the iOS app.
const device = vi.hoisted(() => ({ native: true }));
vi.mock('@capacitor/core', async importOriginal => {
  const real = await importOriginal<typeof CapacitorCore>();
  return { ...real, Capacitor: { ...real.Capacitor, isNativePlatform: () => device.native, getPlatform: () => (device.native ? 'ios' : 'web') } };
});
const { signIn, resetEmail } = vi.hoisted(() => ({ signIn: vi.fn(), resetEmail: vi.fn() }));
vi.mock('firebase/auth', async importOriginal => ({ ...(await importOriginal<typeof FirebaseAuth>()), signInWithEmailAndPassword: signIn, sendPasswordResetEmail: resetEmail }));
vi.mock('firebase/firestore', async importOriginal => ({ ...(await importOriginal<typeof FirebaseFirestore>()), doc: () => ({}), getDoc: vi.fn(), setDoc: vi.fn() }));
vi.mock('firebase/functions', () => ({ getFunctions: () => ({}), httpsCallable: () => vi.fn().mockResolvedValue({ data: { ok: true } }) }));
vi.mock('../utils/funnel', () => ({ trackFunnel: vi.fn() }));

function holding(agent: string, platform: string, touches: number, width: number) {
  vi.spyOn(navigator, 'userAgent', 'get').mockReturnValue(agent);
  vi.spyOn(navigator, 'platform', 'get').mockReturnValue(platform);
  Object.defineProperty(navigator, 'maxTouchPoints', { configurable: true, value: touches });
  vi.spyOn(window, 'innerWidth', 'get').mockReturnValue(width);
}
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 26_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148';
const IPAD = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko)';
const iPhoneApp = () => { device.native = true; holding(IPHONE, 'iPhone', 5, 402); };

beforeEach(() => {
  localStorage.clear();
  sessionStorage.clear();
  window.scrollTo = vi.fn();
  signIn.mockReset();
  signIn.mockRejectedValue(Object.assign(new Error('bad'), { code: 'auth/invalid-credential' }));
  resetEmail.mockReset();
  resetEmail.mockResolvedValue(undefined);
  iPhoneApp();
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); });

const foot = (container: HTMLElement) => container.querySelector<HTMLElement>('.auth-phone-foot')!;
const words = (container: HTMLElement) => [...container.querySelectorAll('h1 .auth-phone-word')].map(word => word.textContent);

describe('which devices wear the phone sign-in', () => {
  it('is the native app on a phone only: not a browser, not an iPad, not a wide window', () => {
    expect(isNativePhone()).toBe(true);
    device.native = false;
    expect(isNativePhone()).toBe(false);
    device.native = true;
    holding(IPAD, 'MacIntel', 5, 744);
    expect(isNativePhone()).toBe(false);
    holding('Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X)', 'iPad', 5, 390);
    expect(isNativePhone()).toBe(false);
    holding(IPHONE, 'iPhone', 5, 900);
    expect(isNativePhone()).toBe(false);
  });

  it('keeps the card, the switch and Back beside Sign in on the website', () => {
    device.native = false;
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    expect(container.querySelector('.auth-phone')).toBeNull();
    expect(container.querySelector('.auth-live-card')).not.toBeNull();
    expect(screen.getByRole('button', { name: 'Create account' })).toBeInTheDocument();
  });

  it('keeps the card exactly as it was in the iPad app', async () => {
    holding(IPAD, 'MacIntel', 5, 820);
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    expect(container.querySelector('.auth-phone')).toBeNull();
    expect(container.querySelector('.auth-live-card')).not.toBeNull();
    expect(container.querySelectorAll('.auth-live-sheet')).toHaveLength(2);
    expect(screen.getByRole('button', { name: 'Create account' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Back' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Good to see you.', level: 1 }).querySelector('.auth-phone-word')).toBeNull();
  });
});

describe('Log in on the iPhone app', () => {
  it('lies on the page: no card, no tilted sheets, no switch, no Back; the wordmark and the sound switch in the bar', () => {
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    const page = container.querySelector('main.auth-phone')!;
    expect(page).not.toBeNull();
    expect(page.querySelector('.auth-live-card, .auth-live-sheet, .auth-live-switch, .auth-live-identity')).toBeNull();
    expect(screen.queryByRole('button', { name: 'Create account' })).toBeNull();
    expect(screen.queryByRole('button', { name: 'Back' })).toBeNull();
    const bar = page.querySelector('.auth-phone-bar')!;
    expect(bar.textContent).toContain('nextstepuni.');
    expect(within(bar as HTMLElement).getByRole('button', { name: 'Mute sounds' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.queryByRole('button', { name: 'NextStepUni welcome' })).toBeNull();
  });

  it('sets the headline on two lines, word by word, ending in the orange full stop, read as one sentence', () => {
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    const heading = screen.getByRole('heading', { name: 'Good to see you.', level: 1 });
    const lines = heading.querySelectorAll('.auth-phone-headline-line');
    expect([...lines].map(line => line.textContent)).toEqual(['Good to', 'see you.']);
    expect(words(container)).toEqual(['Good', 'to', 'see', 'you']);
    expect([...heading.querySelectorAll<HTMLElement>('.auth-phone-word')].map(word => word.style.getPropertyValue('--auth-word'))).toEqual(['0', '1', '2', '3']);
    expect(heading.querySelector('.auth-phone-word-end .auth-phone-stop')).toHaveTextContent('.');
    expect(heading.textContent).toBe('Good to see you.');
  });

  it('pins Sign in at the foot, with "or" and Continue with Apple directly under it, then the way to a new account and the bottom line', () => {
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    const footer = foot(container);
    const signInButton = within(footer).getByRole('button', { name: 'Sign in' });
    expect(signInButton).toHaveAttribute('form', 'auth-login-form');
    expect(signInButton.closest('form')).toBeNull();
    const order = [...footer.querySelectorAll('button, .auth-live-divider')].map(node => node.textContent?.trim());
    expect(order).toEqual(['Sign in', 'or', 'Continue with Apple', 'Create an account', 'For schools', 'Privacy Notice', 'Terms of Use']);
    expect(footer.querySelector('.auth-phone-account')).toHaveTextContent('No account yet? Create an account');
    expect(within(footer).getByRole('navigation', { name: 'Legal documents' })).toBeInTheDocument();
    expect(container.querySelector('.auth-phone-body .auth-live-legal')).toBeNull();
  });

  it('sends the form from the pinned Sign in, with the same checks and messages', async () => {
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    const signInButton = within(foot(container)).getByRole('button', { name: 'Sign in' });
    fireEvent.click(signInButton);
    expect(await screen.findByText('Enter your email or username.')).toBeInTheDocument();
    expect(signIn).not.toHaveBeenCalled();
    fireEvent.change(screen.getByLabelText('Email or username'), { target: { value: 'aoife@example.com' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'a long password' } });
    fireEvent.click(signInButton);
    await waitFor(() => expect(signIn).toHaveBeenCalledWith(expect.anything(), 'aoife@example.com', 'a long password'));
    expect(await screen.findByRole('alert')).toHaveTextContent('Invalid email or password.');
    // The footer already offers a new account, so the card's second offer is not added.
    expect(container.querySelector('.auth-live-no-account')).toBeNull();
  });

  it('marks the page while a box is being typed in, so the headline tightens and only Sign in rides the keyboard', async () => {
    vi.spyOn(window, 'matchMedia').mockImplementation(query => ({
      matches: query === '(pointer: coarse)', media: query, onchange: null,
      addEventListener: () => {}, removeEventListener: () => {}, addListener: () => {}, removeListener: () => {}, dispatchEvent: () => false,
    }) as unknown as MediaQueryList);
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    const page = container.querySelector('main.auth-phone')!;
    expect(page).not.toHaveAttribute('data-typing');
    act(() => { screen.getByLabelText('Email or username').focus(); });
    await waitFor(() => expect(page).toHaveAttribute('data-typing'));
    act(() => { screen.getByLabelText('Email or username').blur(); });
    await waitFor(() => expect(page).not.toHaveAttribute('data-typing'));
  });

  it('takes the height still showing above the keyboard, and follows iOS when it scrolls the document', () => {
    // As measured in the iPhone 17 Pro simulator, 7 Dec 2026: 874 tall, then 471 showing, scrolled 101.
    const viewport = Object.assign(new EventTarget(), { height: 874, scale: 1, offsetTop: 0, pageTop: 0 });
    vi.stubGlobal('visualViewport', viewport);
    try {
      const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
      const page = container.querySelector<HTMLElement>('main.auth-phone')!;
      expect(page.style.getPropertyValue('--auth-viewport')).toBe('874px');
      expect(page.style.getPropertyValue('--auth-viewport-top')).toBe('0px');
      expect(page).not.toHaveAttribute('data-keyboard');
      Object.assign(viewport, { height: 471 });
      act(() => { viewport.dispatchEvent(new Event('resize')); });
      Object.assign(viewport, { offsetTop: 101, pageTop: 101 });
      act(() => { viewport.dispatchEvent(new Event('scroll')); });
      expect(page.style.getPropertyValue('--auth-viewport')).toBe('471px');
      expect(page.style.getPropertyValue('--auth-viewport-top')).toBe('101px');
      expect(page).toHaveAttribute('data-keyboard');
      Object.assign(viewport, { height: 874, offsetTop: 0, pageTop: 0 });
      act(() => { viewport.dispatchEvent(new Event('resize')); });
      expect(page.style.getPropertyValue('--auth-viewport-top')).toBe('0px');
      expect(page).not.toHaveAttribute('data-keyboard');
      // A browser toolbar coming and going is not a keyboard.
      Object.assign(viewport, { height: 820 });
      act(() => { viewport.dispatchEvent(new Event('resize')); });
      expect(page).not.toHaveAttribute('data-keyboard');
    } finally {
      vi.unstubAllGlobals();
    }
  });
});

describe('the other sign-in screens on the iPhone app', () => {
  it('Create an account: one back arrow, the four steps, sentence case, Continue at the foot; back returns to Log in', async () => {
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Create an account' }));
    expect(await screen.findByLabelText('Your name')).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Let’s start with you.', level: 1 }).querySelectorAll('.auth-phone-headline-line')).toHaveLength(2);
    expect(screen.getAllByRole('button', { name: 'Back' })).toHaveLength(1);
    expect(screen.getByRole('button', { name: 'Back' }).closest('.auth-phone-bar')).not.toBeNull();
    expect(container.querySelector('.auth-phone-count')).toHaveTextContent('1 / 4');
    expect(container.querySelectorAll('.auth-phone-steps > i[data-done]')).toHaveLength(1);
    expect(screen.getByRole('status', { name: 'Account creation, step 1 of 4' })).toBeInTheDocument();
    const footer = foot(container);
    expect(within(footer).getByRole('button', { name: 'Continue' })).toHaveAttribute('form', 'auth-register-form');
    fireEvent.click(within(footer).getByRole('button', { name: 'Continue' }));
    expect(await screen.findByText('Enter your name.')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Your name'), { target: { value: 'Aoife' } });
    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'aoife@example.com' } });
    fireEvent.click(within(footer).getByRole('button', { name: 'Continue' }));
    expect(await screen.findByLabelText('School')).toBeInTheDocument();
    expect(container.querySelector('.auth-phone-count')).toHaveTextContent('2 / 4');
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(await screen.findByLabelText('Your name')).toHaveValue('Aoife');
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(await screen.findByRole('heading', { name: 'Good to see you.', level: 1 })).toBeInTheDocument();
  });

  it('keeps Privacy Notice and Terms of Use within reach on every Create an account step, before the student agrees', async () => {
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    const bothInFooter = () => {
      const legal = within(foot(container)).getByRole('navigation', { name: 'Legal documents' });
      expect(within(legal).getByRole('button', { name: 'Privacy Notice' })).toBeInTheDocument();
      expect(within(legal).getByRole('button', { name: 'Terms of Use' })).toBeInTheDocument();
    };
    fireEvent.click(screen.getByRole('button', { name: 'Create an account' }));
    await screen.findByLabelText('Your name');
    bothInFooter();
    fireEvent.click(within(foot(container)).getByRole('button', { name: 'Privacy Notice' }));
    expect(await screen.findByRole('dialog')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Close legal document' }));
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
    fireEvent.change(screen.getByLabelText('Your name'), { target: { value: 'Aoife' } });
    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'aoife@example.com' } });
    fireEvent.click(within(foot(container)).getByRole('button', { name: 'Continue' }));
    await screen.findByLabelText('School');
    bothInFooter();
    await userEvent.click(screen.getByLabelText('School'));
    await userEvent.click(await screen.findByRole('option', { name: /Marino/ }));
    fireEvent.change(screen.getByLabelText('School join code'), { target: { value: 'preview-only' } });
    fireEvent.click(within(foot(container)).getByRole('button', { name: 'Continue' }));
    await screen.findByLabelText('Password', { selector: 'input' });
    bothInFooter();
    fireEvent.change(screen.getByLabelText('Password', { selector: 'input' }), { target: { value: 'A memorable password phrase' } });
    fireEvent.click(within(foot(container)).getByRole('button', { name: 'Continue' }));
    // The last step: the consent sentence itself carries both, beside the box the student ticks.
    await screen.findByRole('radiogroup', { name: 'Choose your Star Crew character' });
    const consent = container.querySelector<HTMLElement>('.auth-live-consent')!;
    expect(within(consent).getByRole('button', { name: 'Privacy Notice' })).toBeInTheDocument();
    expect(within(consent).getByRole('button', { name: 'Terms of Use' })).toBeInTheDocument();
    expect(within(foot(container)).getByRole('button', { name: 'Create my account' })).toBeDisabled();
  });

  it('Forgot password: one back arrow and "Send reset link" at the foot', async () => {
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Forgot password?' }));
    expect(await screen.findByRole('heading', { name: 'Let’s get you back in.', level: 1 })).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: 'Back' })).toHaveLength(1);
    const send = within(foot(container)).getByRole('button', { name: 'Send reset link' });
    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'aoife@example.com' } });
    fireEvent.click(send);
    await waitFor(() => expect(resetEmail).toHaveBeenCalledWith(expect.anything(), 'aoife@example.com'));
    expect(await screen.findByRole('heading', { name: 'Check your inbox.', level: 1 })).toBeInTheDocument();
    expect(within(foot(container)).getByRole('button', { name: /Resend in 90s/ })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(await screen.findByRole('heading', { name: 'Good to see you.', level: 1 })).toBeInTheDocument();
  });

  it('For schools, from the bottom line: the roles, one back arrow, Sign in at the foot', async () => {
    const { container } = render(<LoginPage handleLoginSuccess={vi.fn()} />);
    fireEvent.click(within(foot(container)).getByRole('button', { name: 'For schools' }));
    const heading = await screen.findByRole('heading', { name: 'Hello, school team.', level: 1 });
    expect([...heading.querySelectorAll('.auth-phone-headline-line')].map(line => line.textContent)).toEqual(['Hello,', 'school team.']);
    expect(screen.getByRole('radiogroup', { name: 'School role' })).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: 'Back' })).toHaveLength(1);
    const legal = within(foot(container)).getByRole('navigation', { name: 'Legal documents' });
    expect(within(legal).getAllByRole('button').map(button => button.textContent)).toEqual(['Privacy Notice', 'Terms of Use']);
    fireEvent.click(within(foot(container)).getByRole('button', { name: 'Sign in' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Please select your school and enter your password.');
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(await screen.findByRole('heading', { name: 'Good to see you.', level: 1 })).toBeInTheDocument();
  });
});

describe('where each headline breaks', () => {
  it('follows the boards, and breaks any other headline in the middle', () => {
    expect(headlineLines('Good to see you.')).toEqual({ lines: [['Good', 'to'], ['see', 'you']], stop: true });
    expect(headlineLines('Let’s get you back in.').lines).toEqual([['Let’s', 'get'], ['you', 'back', 'in']]);
    expect(headlineLines('Hello, school team.').lines).toEqual([['Hello,'], ['school', 'team']]);
    expect(headlineLines('One two three four five six').lines).toEqual([['One', 'two', 'three'], ['four', 'five', 'six']]);
    expect(headlineLines('Welcome').lines).toEqual([['Welcome']]);
  });
});
