/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Fields side by side (Alex, 29 Nov 2026, on "Author / organisation" beside "Publication, date & page /
 * timestamp": "These should be aligned"). The fix is the shared row, FieldRow: its fields share three grid
 * rows (label, box, note), so the labels start on one line and the boxes sit on one line however a label
 * wraps. jsdom does no layout, so this pins the structure and the rules; the pictures in
 * build/evidence/area-11-answers/pairs/10-* show the result.
 */
import React from 'react';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { Field, FieldRow } from '../components/ui/Field';

describe('FieldRow', () => {
  it('lays its fields out as one row of the shared part', () => {
    render(<FieldRow className="cw7-form-grid"><Field label="Author / organisation" /><Field label="Publication, date & page / timestamp" /></FieldRow>);
    const row = screen.getByLabelText('Author / organisation').closest('.ui-field-row');
    expect(row).toHaveClass('ui-part', 'ui-field-row', 'cw7-form-grid');
    expect(row?.querySelectorAll(':scope > .ui-field')).toHaveLength(2);
  });

  it('gives every field in the row the same three rows: labels from the top, boxes on one line, notes under them', () => {
    const css = readFileSync('components/ui/parts.css', 'utf8');
    expect(css).toMatch(/\.ui-field-row \{[^}]*display: grid;[^}]*grid-auto-flow: column;/);
    expect(css).toMatch(/\.ui-field-row > \.ui-field \{[^}]*grid-row: span 3;[^}]*grid-template-rows: subgrid;/);
    expect(css).toMatch(/\.ui-field-row > \.ui-field > \.ui-field-label \{ grid-row: 1; align-self: start; \}/);
    expect(css).toMatch(/\.ui-field-row > \.ui-field > :is\(\.ui-field-help, \.ui-field-error\) \{ grid-row: 3; \}/);
    // Coursework's own grid no longer pulls the fields to the bottom of the row.
    expect(readFileSync('components/CourseworkStudio/coursework-7.css', 'utf8')).not.toMatch(/\.cw7-form-grid \{[^}]*align-items: end/);
  });
});
