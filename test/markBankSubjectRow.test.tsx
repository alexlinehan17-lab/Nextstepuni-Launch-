/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import React from 'react';
import { afterEach, describe, expect, it } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import MarkBank from '../components/MarkBank/MarkBank';

afterEach(() => { cleanup(); localStorage.removeItem('mb:choice:anon'); });

// Alex, 9 Dec 2026: the board showed one subject and nothing said the others were there. Every subject the
// student takes is a tile on the page, and one tap moves the library to it.
describe('Mark Bank: Your subjects', () => {
  it('puts every one of the student’s subjects on the page and switches with one tap', async () => {
    render(<MarkBank studentSubjects={[
      { subjectName: 'Japanese', level: 'higher' }, { subjectName: 'English', level: 'higher' },
      { subjectName: 'Irish', level: 'higher' }, { subjectName: 'French', level: 'higher' },
    ]} />);
    const row = screen.getByRole('radiogroup', { name: 'Your subjects' });
    const tiles = within(row).getAllByRole('radio');
    expect(tiles.map(tile => tile.textContent)).toEqual(['Japanese', 'English', 'Irish', 'French']);
    expect(within(row).getByRole('radio', { name: 'Japanese' })).toHaveAttribute('aria-checked', 'true');
    fireEvent.click(within(row).getByRole('radio', { name: 'Irish' }));
    expect(await screen.findByRole('button', { name: /^Change subject or level: Irish/ })).toBeInTheDocument();
  });
  it('shows no row for a student with one subject', () => {
    render(<MarkBank studentSubjects={[{ subjectName: 'Biology', level: 'higher' }]} />);
    expect(screen.queryByRole('radiogroup', { name: 'Your subjects' })).toBeNull();
  });
});
