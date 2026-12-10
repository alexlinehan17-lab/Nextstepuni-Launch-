/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Set-up's "Picture your future" (area 13, piece 2; register CAT1-020). The list of ideas was the browser's own
 * select (a heavy native arrow) with the names in Title Case; the agreed board draws the app's menu button with a
 * thin chevron and the names in sentence case ("Keep my options open", "Having real choices"). The step now uses
 * the set-up's own menu (SetupSelect, as the grade menus), and shows the names through utils/sentenceCase. Only
 * what is shown changes: what is saved (the idea ids, the reason the student chose) is exactly what it was.
 */
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Onboarding from '../components/Onboarding';
import { draftKey, initialDraft, readDraft, type SetupDraft } from '../components/onboarding/model';

vi.mock('../utils/funnel', () => ({ trackFunnel: vi.fn() }));
const device = vi.hoisted(() => ({ phone: true }));
vi.mock('../hooks/useMobileAppDesign', () => ({ useMobileAppDesign: () => device.phone, isMobileAppDesign: () => device.phone }));

const uid = 'ideas-menu-qa';
const visionDraft = (): SetupDraft => ({ ...initialDraft(), step: 'vision', year: '6th', category: 'options-freedom', vision: [] });
function mount(draft: SetupDraft) {
  localStorage.setItem(draftKey(uid, 'fresh'), JSON.stringify(draft));
  return render(<Onboarding userId={uid} userName="Alex" onComplete={vi.fn()} onSkip={vi.fn()} />);
}
beforeEach(() => localStorage.clear());

describe.each([['a phone', true], ['a laptop', false]])('Picture your future on %s', (_name, phone) => {
  beforeEach(() => { device.phone = phone; });

  it('is the app\'s menu, not the browser\'s select, and shows the reasons and ideas in sentence case', async () => {
    const { container } = mount(visionDraft());
    expect(container.querySelector('select')).toBeNull();
    const menu = screen.getByRole('combobox', { name: 'Explore ideas' });
    expect(menu).toHaveTextContent('Keep my options open');
    expect(screen.getByRole('button', { name: 'Having real choices' })).toBeInTheDocument();
    expect(screen.queryByText('Having Real Choices')).not.toBeInTheDocument();
    await userEvent.click(menu);
    expect(await screen.findByRole('option', { name: 'A career I love' })).toBeInTheDocument();
    expect(screen.getByRole('option', { name: 'Keep my options open' })).toBeInTheDocument();
  });

  it('a choice applies at once, and what is saved stays the ids it always was', async () => {
    mount(visionDraft());
    await userEvent.click(screen.getByRole('combobox', { name: 'Explore ideas' }));
    await userEvent.click(await screen.findByRole('option', { name: 'Keep learning' }));
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Explore ideas' })).toHaveTextContent('Keep learning'));
    await userEvent.click(screen.getByRole('button', { name: 'Walking onto campus' }));
    await waitFor(() => expect(readDraft(uid, 'fresh').vision).toEqual(['campus']));
    // The menu only shows another group's ideas: the reason the student chose is untouched.
    expect(readDraft(uid, 'fresh').category).toBe('options-freedom');
    expect(JSON.stringify(readDraft(uid, 'fresh'))).not.toMatch(/Walking onto campus|Keep learning/);
  });

  it('the keyboard still works: the menu opens from the keyboard and an option is chosen with Enter', async () => {
    mount(visionDraft());
    const menu = screen.getByRole('combobox', { name: 'Explore ideas' });
    menu.focus();
    await userEvent.keyboard('{Enter}');
    await screen.findByRole('option', { name: 'My own path' });
    // The list opens on the current group (the last of six); one up is the one before it.
    await userEvent.keyboard('{ArrowUp}{Enter}');
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Explore ideas' })).toHaveTextContent('Prove them wrong'));
    expect(screen.getByRole('button', { name: 'Results day feeling' })).toBeInTheDocument();
  });
});
