/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The paper viewer's marking scheme on a phone (Alex, 29 Nov 2026: self-mark scrolls with the scheme):
 * self-mark, and the reasons and next reps that follow a low score, sit in the sheet's scrolling body
 * under the scheme, so the scheme has the whole sheet; "View full scheme" stays pinned in the sheet's foot.
 * On a tablet and a laptop the panel is as it was: self-mark in the pinned foot.
 */
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import { RevealContent } from '../components/PaperTrail/Viewer';
import type { PaperAnswerQuestion } from '../types/paperTrail';

afterEach(cleanup);

const question = { n: '1', label: 'Question 1', mode: 'pagejump', region: [{ p: 3, y0: 0, y1: 1 }] } as unknown as PaperAnswerQuestion;
const panel = (wide: boolean) => (
  <RevealContent q={question} wide={wide} reduced schemePdf={null} schemeErrored={false} selfMark
    existingMark={{ score: 50, max: 100, gap: 'process', ts: 1 }} siblings={[]} onRecordMark={vi.fn()}
    onClose={vi.fn()} onFullScheme={vi.fn()} />
);

describe('self-mark under the marking scheme', () => {
  it('on a phone scrolls with the scheme in the sheet body; View full scheme stays in the foot', () => {
    render(panel(false));
    const bands = screen.getByRole('group', { name: 'How did you do against the scheme?' });
    const reasons = screen.getByRole('group', { name: 'What went wrong?' });
    const body = document.querySelector('.pv-reveal-sheet .ui-sheet-body') as HTMLElement;
    const foot = document.querySelector('.pv-reveal-sheet .ui-sheet-foot') as HTMLElement;
    expect(body).toContainElement(bands);
    expect(body).toContainElement(reasons);
    expect(foot).not.toContainElement(bands);
    expect(foot).toContainElement(screen.getByRole('button', { name: /View full scheme/ }));
    // The scheme comes first in the body, self-mark after it.
    const crop = body.querySelector('.pv-reveal-crop') as HTMLElement;
    expect(crop.compareDocumentPosition(bands) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  it('on a tablet or a laptop stays pinned in the foot, as before', () => {
    render(panel(true));
    const foot = document.querySelector('.pv-reveal-foot') as HTMLElement;
    expect(foot).toContainElement(screen.getByRole('group', { name: 'How did you do against the scheme?' }));
    expect(foot).toContainElement(screen.getByRole('button', { name: /View full scheme/ }));
    expect(document.querySelector('.pv-reveal-body')).not.toContainElement(screen.getByRole('group', { name: 'How did you do against the scheme?' }));
  });
});
