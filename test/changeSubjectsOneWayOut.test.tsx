/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Change subjects has one way out (area 15, 2 Dec 2026). Alex, 24 Nov 2026: "Back, Close, Cancel and Exit should
 * have clearly defined meanings and shouldn't be duplicated"; the system: something that comes up over has one
 * Close at its top left, and Cancel appears only beside Save. Step 1 showed Close at the top AND "Cancel" under
 * Continue, both closing the sheet; Cancel is gone. Close and Escape still close it; step 2 keeps Back to step 1
 * and Save changes; nothing is saved by leaving.
 */
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import ChangeSubjectsModal from '../components/ChangeSubjectsModal';
import { createDevStudentProfile } from '../data/devStudent';

afterEach(() => { cleanup(); vi.restoreAllMocks(); });

const open = () => {
  const profile = createDevStudentProfile(new Date());
  profile.subjects = [{ subjectName: 'English', level: 'higher', currentGrade: 'H4', targetGrade: 'H2' }];
  const onClose = vi.fn();
  const onSave = vi.fn();
  render(<ChangeSubjectsModal isOpen onClose={onClose} onSave={onSave} currentProfile={profile} />);
  return { onClose, onSave };
};

describe('Change subjects: one way out', () => {
  it('step 1 has Close at the top left and no Cancel under Continue', () => {
    open();
    expect(screen.getByRole('button', { name: 'Continue' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Cancel' })).toBeNull();
    const close = screen.getByRole('button', { name: 'Close' });
    expect(close.closest('.ui-sheet-head')).not.toBeNull();
  });

  it('Close and Escape still close it, and leaving saves nothing', () => {
    const { onClose, onSave } = open();
    fireEvent.click(screen.getByRole('button', { name: 'Close' }));
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(2);
    expect(onSave).not.toHaveBeenCalled();
  });

  it('step 2 keeps Save changes and Back, and Back returns to step 1', () => {
    open();
    fireEvent.click(screen.getByRole('button', { name: 'Continue' }));
    expect(screen.getByRole('button', { name: 'Save changes' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Cancel' })).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(screen.getByRole('button', { name: 'Continue' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Back' })).toBeNull();
  });
});
