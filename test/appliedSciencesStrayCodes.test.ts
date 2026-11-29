/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Applied Sciences, the doping simulator's label (Alex, 29 Nov 2026: fix the stray codes): the six
 * characters "·" written in the diagram's markup showed as text, where a middle dot belongs. Only those
 * characters changed, and the change is in the cut-content record (the repo's accreditation rule).
 */
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { CUT_CONTENT } from '../data/cutContent';

const source = readFileSync(resolve(__dirname, '../components/AppliedSciencesModule.tsx'), 'utf8');
const STRAY = '\\' + 'u00b7';

describe('Applied Sciences: no stray middle-dot codes shown as text', () => {
  it('the label carries the middle dot itself, and no other word changed on its line', () => {
    expect(source).not.toContain(STRAY);
    expect(source).toContain('>Group {group} · {valence}e\\u207b</text>');
  });

  it('is recorded as a correction in the cut-content record', () => {
    const entry = CUT_CONTENT.find(item => item.id === 'applied-sciences-protocol-001');
    expect(entry?.action).toBe('corrected');
    expect(entry?.original).toContain(`Group IV ${STRAY} 4e`);
    expect(entry?.reframedTo).toContain('Group IV · 4e');
  });
});
