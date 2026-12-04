/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Coursework Studio's Save buttons say what is missing, in the words Alex approved (29 Nov 2026, the table on
 * the before-building page): one phrase per empty box, in the order the boxes sit, a shared verb said once,
 * "and N more" past three.
 */
import { describe, expect, it } from 'vitest';
import { missingLine, type Need } from '../components/CourseworkStudio/missingLine';

const add = (object: string, alone?: string): Need => ({ verb: 'Add', object, ...(alone ? { alone } : {}) });

describe('the line above Save', () => {
  it('reads as approved, for one box and for several', () => {
    expect(missingLine([])).toBeNull();
    expect(missingLine([add('your conclusion or decision')])).toBe('Add your conclusion or decision.');
    expect(missingLine([{ verb: 'Choose', object: 'a subject' }, add('a project name')])).toBe('Choose a subject and add a project name.');
    expect(missingLine([add('a useful name'), add('what you found, did or noticed')])).toBe('Add a useful name and what you found, did or noticed.');
    const minutes = add('the minutes to set aside', 'Add the minutes to set aside, from 5 to 240.');
    expect(missingLine([minutes])).toBe('Add the minutes to set aside, from 5 to 240.');
    expect(missingLine([add('one concrete action'), minutes])).toBe('Add one concrete action and the minutes to set aside.');
    expect(missingLine([add('a detail worth keeping'), add('how it helps your question'), add('the page, section or table')]))
      .toBe('Add a detail worth keeping, how it helps your question and the page, section or table.');
    expect(missingLine([add('the claim you can defend'), add('how the evidence supports it'), add('the limit you would keep visible'), add('one thing you would investigate next'), { verb: 'Give', object: 'at least one note a role' }]))
      .toBe('Add the claim you can defend, how the evidence supports it and 3 more.');
    expect(missingLine([add('the feedback you received'), add('what your teacher is asking for'), add('one action you will take'), add('what you will be able to show afterwards')]))
      .toBe('Add the feedback you received, what your teacher is asking for and 2 more.');
  });
});
