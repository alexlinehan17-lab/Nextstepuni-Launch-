/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Saving a question in Mark Bank (Alex, 29 Nov 2026: "Let's not leave this until later, it should be
 * built"). The bookmark on the practice card saves and unsaves the card on screen; "Saved questions" on
 * the subject home lists them with their count and starts a practice with the one pressed first; the row
 * is not there when nothing is saved. Kept on this device per student and per deck, as saved papers are,
 * so it survives a reload and a second subject has its own.
 */
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import MarkBank from '../components/MarkBank/MarkBank';
import { isQuestionSaved, listSavedQuestions, toggleSavedQuestion } from '../components/MarkBank/savedQuestions';

vi.mock('../hooks/useMobileAppDesign', () => ({ useMobileAppDesign: () => true }));
beforeEach(() => { localStorage.clear(); Element.prototype.scrollIntoView = vi.fn(); });
afterEach(() => { cleanup(); localStorage.clear(); });

describe('the saved questions store', () => {
  it('saves, unsaves, lists newest first and keeps each deck and student apart', () => {
    expect(toggleSavedQuestion('s1', 'biology-higher', 'card-a', 1000)).toBe(true);
    expect(toggleSavedQuestion('s1', 'biology-higher', 'card-b', 2000)).toBe(true);
    expect(listSavedQuestions('s1', 'biology-higher').map(entry => entry.id)).toEqual(['card-b', 'card-a']);
    expect(isQuestionSaved('s1', 'biology-higher', 'card-a')).toBe(true);
    // A second subject, a second level and a second student each have their own list.
    expect(listSavedQuestions('s1', 'geography-higher')).toEqual([]);
    expect(listSavedQuestions('s1', 'biology-ordinary')).toEqual([]);
    expect(listSavedQuestions('s2', 'biology-higher')).toEqual([]);
    expect(toggleSavedQuestion('s1', 'biology-higher', 'card-a', 3000)).toBe(false);
    expect(listSavedQuestions('s1', 'biology-higher').map(entry => entry.id)).toEqual(['card-b']);
    // Kept as saved papers are: on this device, so a fresh read (a reload) finds it.
    expect(JSON.parse(localStorage.getItem('mb:saved:s1:biology-higher') ?? '[]')).toEqual([{ id: 'card-b', at: 2000 }]);
  });
});

describe('saving from the practice card', () => {
  it('the bookmark saves the card on screen, the home row counts it, a reload keeps it, and pressing it practises it first', async () => {
    const first = render(<MarkBank studentSubjects={[{ subjectName: 'Geography', level: 'higher' }]} />);
    const start = await screen.findByRole('button', { name: /^Practise \d+ questions/ }, { timeout: 10000 });
    // Nothing saved: no row.
    expect(screen.queryByRole('button', { name: /Saved questions/ })).toBeNull();
    fireEvent.click(start);
    const bookmark = await screen.findByRole('button', { name: 'Save this question' }, { timeout: 5000 });
    expect(bookmark).toHaveAttribute('aria-pressed', 'false');
    const cite = () => document.querySelector('.mb-practice .mb-p-cite .ui-readout')?.textContent;
    const ref = cite();
    expect(ref).toBeTruthy();
    fireEvent.click(bookmark);
    expect(screen.getByRole('button', { name: 'Save this question' })).toHaveAttribute('aria-pressed', 'true');
    // Unsave and save again: the same button does both.
    fireEvent.click(screen.getByRole('button', { name: 'Save this question' }));
    expect(screen.getByRole('button', { name: 'Save this question' })).toHaveAttribute('aria-pressed', 'false');
    fireEvent.click(screen.getByRole('button', { name: 'Save this question' }));
    const saved = listSavedQuestions(undefined, 'geography-higher').map(entry => entry.id);
    expect(saved).toHaveLength(1);

    // Leave the practice: the home shows the row with its count.
    fireEvent.click(screen.getByRole('button', { name: 'Close practice' }));
    fireEvent.click(await screen.findByRole('button', { name: 'Leave review' }));
    const row = await screen.findByRole('button', { name: /Saved questions/ }, { timeout: 5000 });
    expect(row).toHaveTextContent('1 you marked to come back to');
    first.unmount();

    // A reload: the row is still there.
    render(<MarkBank studentSubjects={[{ subjectName: 'Geography', level: 'higher' }]} />);
    fireEvent.click(await screen.findByRole('button', { name: /Saved questions/ }, { timeout: 10000 }));
    const list = await screen.findByRole('list', { name: 'Saved questions' });
    const items = within(list).getAllByRole('button');
    expect(items).toHaveLength(1);
    fireEvent.click(items[0]);
    // The practice opens on that question, still marked saved.
    expect(await screen.findByRole('button', { name: 'Save this question' }, { timeout: 5000 })).toHaveAttribute('aria-pressed', 'true');
    expect(cite()).toBe(ref);
  });

  it('a second subject has its own saved questions', async () => {
    toggleSavedQuestion(undefined, 'geography-higher', 'geography-somewhere', 1000);
    render(<MarkBank studentSubjects={[{ subjectName: 'Biology', level: 'higher' }]} />);
    await screen.findByRole('button', { name: /^Practise \d+ questions/ }, { timeout: 10000 });
    expect(screen.queryByRole('button', { name: /Saved questions/ })).toBeNull();
  });
});
