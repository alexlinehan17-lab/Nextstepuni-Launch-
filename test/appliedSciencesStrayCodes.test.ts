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
    // Area 11 follow-up: the raised minus after the count is its character too (applied-sciences-protocol-002).
    expect(source).toContain('>Group {group} · {valence}e⁻</text>');
  });

  it('is recorded as a correction in the cut-content record', () => {
    const entry = CUT_CONTENT.find(item => item.id === 'applied-sciences-protocol-001');
    expect(entry?.action).toBe('corrected');
    expect(entry?.original).toContain(`Group IV ${STRAY} 4e`);
    expect(entry?.reframedTo).toContain('Group IV · 4e');
  });
});

const code = (hex: string) => '\\' + 'u' + hex;

describe('Applied Sciences: no other code shown as text (Alex, 29 Nov 2026: "FIX")', () => {
  it('the raised minus and the dash are the characters themselves', () => {
    for (const hex of ['207b', '2014']) expect(source).not.toContain(code(hex));
    expect(source).toContain('fill="var(--surface-paper)">e⁻</text>');
    expect(source).toContain('electrons fill holes at the boundary — forming the <b>PN Junction</b>');
  });

  it('leaves codes only inside quoted strings, which turn into their characters', () => {
    const lines = source.split('\n').filter(line => /\\u[0-9a-fA-F]{4}/.test(line));
    for (const line of lines) expect(line.replace(/'(?:[^'\\]|\\.)*'/g, "''"), line.trim()).not.toMatch(/\\u[0-9a-fA-F]{4}/);
  });

  it('is recorded as a correction, original and corrected text side by side', () => {
    const entry = CUT_CONTENT.find(item => item.id === 'applied-sciences-protocol-002');
    expect(entry?.action).toBe('corrected');
    expect(entry?.original).toContain(`4e${code('207b')}`);
    expect(entry?.original).toContain(`the boundary ${code('2014')} forming`);
    expect(entry?.reframedTo).toContain('4e⁻');
    expect(entry?.reframedTo).toContain('the boundary — forming');
  });
});
