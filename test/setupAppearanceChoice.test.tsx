/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Set-up's "Choose your view." (area 12d piece 7, with the coordinator's correction of 1 Dec 2026): what is
 * chosen carries the set-up's choice-tile treatment (the ink outline and the shared drawn tick, as the year
 * tiles), never an orange disc; the picture not chosen has no tick; the choice still works by keyboard.
 */
import React, { useState } from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import AppearanceChoice from '../components/onboarding/AppearanceChoice';

function Harness({ start }: { start: boolean }) {
  const [dark, setDark] = useState(start);
  return <AppearanceChoice darkMode={dark} onChange={setDark} />;
}
const card = (name: string) => screen.getByRole('radio', { name }).closest('label') as HTMLElement;
const mark = (name: string) => card(name).querySelector('.ui-mark') as HTMLElement;

describe('Choose your view: the chosen mark', () => {
  it('the chosen picture has the shared tick drawn on; the other has none', () => {
    render(<Harness start />);
    expect(card('Dark')).toHaveAttribute('data-selected', 'true');
    expect(mark('Dark')).toHaveAttribute('data-mark', 'on');
    expect(mark('Dark')).toHaveClass('ui-mark--on');
    expect(card('Light')).toHaveAttribute('data-selected', 'false');
    expect(mark('Light')).toHaveAttribute('data-mark', 'off');
    // The tick is drawn only on the chosen one (the ring stays, as on the year tiles).
    expect(mark('Light')).not.toHaveClass('ui-mark--on');
  });

  it('works by keyboard: an arrow key moves the choice and the mark with it', async () => {
    render(<Harness start />);
    screen.getByRole('radio', { name: 'Dark' }).focus();
    await userEvent.keyboard('{ArrowRight}');
    expect(screen.getByRole('radio', { name: 'Light' })).toBeChecked();
    expect(mark('Light')).toHaveAttribute('data-mark', 'on');
    expect(mark('Dark')).toHaveAttribute('data-mark', 'off');
  });
});
