/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Study Passport on the shared Sheet (area 15, 2 Dec 2026). It was a centred card with a serif title, an X at the top
 * right, an orange progress fill and a charcoal-filled tab. It keeps what it does: the count of stamps, All /
 * Remaining / Complete, each world opening and closing, a stamp opening its module.
 */
import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import StudyPassportModal from '../components/StudyPassportModal';

afterEach(() => cleanup());

const courses = [
  { id: 'a', category: 'architecture-mindset', title: 'The Driver’s Manual', subtitle: '', sectionsCount: 5 },
  { id: 'b', category: 'architecture-mindset', title: 'Controlling the Controllables', subtitle: '', sectionsCount: 5 },
  { id: 'c', category: 'science-growth', title: 'The Science of Hope', subtitle: '', sectionsCount: 4 },
] as never[];
const titles = { 'architecture-mindset': 'The Architecture of Your Mindset', 'science-growth': 'The Science of Growth', 'learning-cheat-codes': 'Learning', 'subject-specific-science': 'Subjects', 'exam-zone': 'Exam' } as never;

const open = () => {
  const onClose = vi.fn(); const onSelectModule = vi.fn();
  render(<StudyPassportModal isOpen onClose={onClose} userProgress={{ a: { unlockedSection: 5 }, b: { unlockedSection: 2 } }} allCourses={courses} categoryTitles={titles} onSelectModule={onSelectModule} />);
  return { onClose, onSelectModule };
};

describe('Study Passport', () => {
  it('is the shared sheet with Close at the top left, its title and its count', () => {
    const { onClose } = open();
    const sheet = screen.getByRole('dialog', { name: 'Study Passport' });
    expect(sheet).toHaveClass('ui-sheet');
    expect(sheet).toHaveTextContent('1 of 3 stamps collected');
    expect(sheet.outerHTML).not.toMatch(/font-serif|shadow-\[|accent-hex/);
    fireEvent.click(within(sheet).getByRole('button', { name: 'Close' }));
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('filters All / Remaining / Complete with the selection bar', () => {
    open();
    expect(screen.getByRole('button', { name: 'Open The Driver’s Manual' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('tab', { name: 'Remaining' }));
    expect(screen.queryByRole('button', { name: 'Open The Driver’s Manual' })).toBeNull();
    expect(screen.getByRole('button', { name: 'Open Controlling the Controllables' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('tab', { name: 'Complete' }));
    expect(screen.getByRole('button', { name: 'Open The Driver’s Manual' })).toBeInTheDocument();
  });

  it('opens and closes a world, and a stamp opens its module', () => {
    const { onClose, onSelectModule } = open();
    const world = screen.getByRole('button', { name: /The Science of Growth/ });
    expect(world).toHaveAttribute('aria-expanded', 'false');
    fireEvent.click(world);
    expect(screen.getByRole('button', { name: 'Open The Science of Hope' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Open Controlling the Controllables' }));
    expect(onClose).toHaveBeenCalled();
    expect(onSelectModule).toHaveBeenCalledWith('b');
  });
});
